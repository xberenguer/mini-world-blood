"""Compile private, location-only cross-references for the business atlas.

Inputs are the immutable atlas, reconcile TSV and forecourts-1 gzip, in that
order. Supply their independently recorded SHA-256s in the same order. This
matters for LA host versions that have no building record in the atlas.

Only added_store_hosts adds store associations. The other views are typed
crosswalks, never extra destinations. A station's own convenience tag is
context, not a second shop. Station roof references describe physical
features, never the tenant of an enclosed shop. Path references are all
inferred, even for exact matches to pre-existing routes. No visit, access,
product, route or opening decision is supplied here.

Map data © OpenStreetMap contributors, ODbL 1.0. No network or PBF reads.
"""

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

LIMIT = 10 * 1024 * 1024
HOST_PROOF = {
    "same_osm_object",
    "interior_point+address",
    "mapped_unit+address",
    "covered_unit+address",
}
CONFLICT = {
    "ambiguous",
    "possible_duplicate",
    "different_anchor",
    "multiple_brands",
    "multiple_stations",
    "competing_shops",
    "competing_footprints",
    "same_family_same_host",
    "different_identity_same_trade",
    "different_host_label",
    "duplicate_identity",
    "possible_site_alias",
    "station_inside_station",
    "station_member",
    "competing_terminal",
}

SCHEMA = """
PRAGMA temp_store=MEMORY;
PRAGMA foreign_keys=ON;
CREATE TABLE metadata(name TEXT PRIMARY KEY,value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE store_review(
 site_key TEXT PRIMARY KEY, city TEXT, record TEXT, action TEXT, state TEXT, reason TEXT,
 brand_key TEXT, building_key TEXT, building_id TEXT, building_version INTEGER,
 building_source TEXT, scope TEXT, prior_conflicts TEXT,
 CHECK ((state='verified')=(building_id IS NOT NULL))
) WITHOUT ROWID;
CREATE INDEX by_host ON store_review(city,building_id) WHERE building_id IS NOT NULL;
CREATE VIEW verified_store_hosts AS SELECT * FROM store_review WHERE state='verified';
CREATE VIEW added_store_hosts AS SELECT * FROM verified_store_hosts WHERE action='associate';
CREATE TABLE station_links(
 station_key TEXT PRIMARY KEY, city TEXT, station_id TEXT, version INTEGER, kind TEXT,
 site_key TEXT, dual_shop INTEGER, state TEXT, access_class TEXT, atlas_holds TEXT,
 forecourt_outcome TEXT, reasons TEXT, same_object_building_key TEXT, UNIQUE(city,station_id)
) WITHOUT ROWID;
CREATE VIEW verified_stations AS SELECT * FROM station_links WHERE state='verified';
CREATE TABLE shop_review(
 site_key TEXT PRIMARY KEY REFERENCES store_review, station_key TEXT REFERENCES station_links,
 state TEXT, reason TEXT, CHECK ((state='verified')=(station_key IS NOT NULL))
) WITHOUT ROWID;
CREATE UNIQUE INDEX single_shop ON shop_review(station_key) WHERE station_key IS NOT NULL;
CREATE VIEW verified_shop_fuel AS SELECT * FROM shop_review WHERE state='verified';
CREATE TABLE path_refs(
 city TEXT, path_index INTEGER, station_key TEXT REFERENCES station_links,
 stop_key TEXT UNIQUE, terminal TEXT, reference_id TEXT, evidence TEXT,
 geometry_grade TEXT, inferred INTEGER NOT NULL CHECK(inferred=1),
 atlas_route_key TEXT UNIQUE, overlap TEXT,
 CHECK ((overlap='same_route')=(atlas_route_key IS NOT NULL)), PRIMARY KEY(city,path_index)
) WITHOUT ROWID;
CREATE INDEX by_station ON path_refs(station_key);
CREATE VIEW matched_routes AS SELECT * FROM path_refs WHERE atlas_route_key IS NOT NULL;
CREATE TABLE roof_review(
 station_key TEXT REFERENCES station_links, city TEXT, roof_id TEXT, state TEXT, evidence TEXT,
 atlas_components INTEGER, forecourt_match INTEGER, PRIMARY KEY(station_key,roof_id)
) WITHOUT ROWID;
CREATE UNIQUE INDEX single_roof ON roof_review(city,roof_id) WHERE state='verified';
CREATE VIEW verified_station_roofs AS SELECT * FROM roof_review WHERE state='verified';
CREATE VIEW added_station_roofs AS SELECT * FROM verified_station_roofs WHERE atlas_components=0;
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def readonly(path):
    source = path.resolve(strict=True)
    require(
        not any(Path(str(source) + tail).exists() for tail in ("-wal", "-journal")),
        "Use a closed snapshot",
    )
    db = sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    db.executescript(
        "PRAGMA query_only=ON; PRAGMA temp_store=MEMORY; PRAGMA cache_size=-6144; PRAGMA mmap_size=0;"
    )
    return db


def check_sources(atlas, payload):
    meta = {
        k: json.loads(v) for k, v in atlas.execute("SELECT name,value FROM metadata")
    }
    require(
        meta["schema"] == 1
        and meta["epsg"] == payload["epsg"] == 32611
        and payload["schema"] == "forecourts-1"
        and set(payload["cities"]) == {"vegas", "la"},
        "Wrong atlas or forecourt edition",
    )
    for field, key in (
        ("pins", "source_pbf"),
        ("atlas_brand", "brand_manifest_sha256"),
        ("canopies", "canopies_sha256"),
        ("routing", "routing_manifest_sha256"),
        ("survey", "fuel_manifest_sha256"),
        ("license", "license"),
    ):
        require(
            payload["sources"][field] == meta[key],
            "Unmatched forecourt source: " + field,
        )
    return meta


def conflict(issues):
    return any(x in CONFLICT or "conflict" in x for x in issues)


def decision(row):
    issues = set(row["prior_reasons"].split("|")) | set(row["reason"].split("+"))
    if conflict(issues):
        return "conflict"
    if row["action"] == "hold":
        return "held"
    if row["record"] != "store":
        return "class_review" if row["action"] == "class_review" else "context"
    if row["status"] in {"restricted", "inactive"}:
        return "held"
    if row["confidence"] != "verified":
        return "unverified"
    require(row["reason"] in HOST_PROOF, "Unknown host evidence")
    require(
        {"associate": "unlinked", "confirm": "review", "retain": "linked"}.get(
            row["action"]
        )
        == row["status"]
        and row["atlas_role"] == "business",
        "Unexpected verified action",
    )
    return "verified"


def host(atlas, row):
    """Keep a null physical key for an external host. Never synthesize a join."""
    city, uid, version, source, key = (
        row[k]
        for k in (
            "city",
            "building_id",
            "building_version",
            "building_source",
            "building_key",
        )
    )
    require(
        re.fullmatch("[wr][1-9][0-9]*", uid)
        and int(version) > 0
        and row["scope"] in ("shared_host", "host_only"),
        "Invalid building reference",
    )
    require(
        (row["action"] == "associate" and not row["existing_building_key"])
        or (
            row["action"] in ("confirm", "retain")
            and key
            and key == row["existing_building_key"]
        ),
        "Replacement of an existing host",
    )
    found = atlas.execute(
        "SELECT f.key,f.version,b.building_id FROM features f JOIN buildings b USING(key) WHERE f.key=?",
        (city + "/building/" + uid,),
    ).fetchone()
    if source == "atlas":
        require(
            found and tuple(found) == (key, int(version), uid), "Stale atlas building"
        )
    else:
        require(
            source == "la_pbf"
            and city == "la"
            and not key
            and not found
            and row["action"] == "associate"
            and row["reason"].endswith("+address"),
            "Unregistered external host",
        )
    require(
        (row["reason"] == "same_osm_object") == (row["osm_id"] == uid),
        "Host identity mismatch",
    )
    return key or None, uid, int(version), source, row["scope"]


def site_state(station, site):
    holds = set(filter(None, station["holds"].split("|")))
    if conflict(holds | set(site["reasons"])):
        return "conflict"
    if holds or station["status"] == "hold" or site["outcome"] == "hold":
        return "held"
    return "verified"


def encode(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"))


def route_refs(atlas):
    known = {}
    stops = defaultdict(list)
    required = set()
    roofs = defaultdict(set)
    for r in atlas.execute(
        "SELECT key,station_key,target_json,arcs_json,vertices_json,eligibility,stop_index FROM routes"
    ):
        key, station, target, arcs, vertices, eligibility, offset = r
        signature = (station, target, arcs, vertices, offset)
        require(signature not in known, "Duplicate atlas route")
        known[signature] = key
        if eligibility == "approach":
            required.add(key)
        t = json.loads(target)
        stops[station].append((t["way"], json.loads(vertices)[offset][:2]))
        if t["terminal"] in ("canopy", "equipment_lane") and t["evidence"] in (
            "tagged_roof",
            "contained_roof",
        ):
            roofs[station, t["reference"]].add(t["evidence"])
    return known, required, roofs, stops


def overlap(prior, way, point, stops):
    """The same stop can survive a route change. Never link by proximity."""
    if prior:
        return "same_route"
    if any(p == point for _, p in stops):
        return "same_stop"
    if any(math.dist(p, point) <= (500 if w == way else 250) for w, p in stops):
        return "near_stop"
    return "unmatched"


def paths(db, city, entry, station, site, known, required, roofs, stops):
    grades = []
    for i in site["path_indices"]:
        require(type(i) is int and 0 <= i < len(entry["paths"]), "Invalid path index")
        p = entry["paths"][i]
        grade = p["confidence"]
        require(
            i == p["index"]
            and p["station_id"] == site["station_id"]
            and p["inferred"] is True
            and grade in ("high", "candidate")
            and p["stop_key"].startswith(city + "/"),
            "Unmatched path",
        )
        t = p["target"]
        ref, terminal, proof = t["reference"], t["terminal"], t["evidence"]
        require(0 <= p["stop_index"] < len(p["vertices"]), "Invalid stop vertex")
        signature = (
            station,
            encode(t),
            encode(p["arcs"]),
            encode(p["vertices"]),
            p["stop_index"],
        )
        prior = known.get(signature)
        point = p["vertices"][p["stop_index"]][:2]
        require(
            p["stop_key"] == f"{city}/{point[0]}/{point[1]}", "Wrong physical stop key"
        )
        relation = overlap(prior, t["way"], point, stops[station])
        db.execute(
            "INSERT INTO path_refs VALUES(?,?,?,?,?,?,?,?,1,?,?)",
            (
                city,
                i,
                station,
                p["stop_key"],
                terminal,
                ref,
                proof,
                grade,
                prior,
                relation,
            ),
        )
        grades.append(grade)
        if terminal in ("canopy", "equipment_lane") and proof in (
            "tagged_roof",
            "contained_roof",
        ):
            require(proof in roofs[station, ref], "Uncorroborated roof reference")
        required.discard(prior)
    if grades:
        require(
            site["outcome"] == ("high" if "high" in grades else "candidate"),
            "Wrong geometry grade",
        )
    else:
        require(site["outcome"] in {"hold", "unresolved"}, "Missing paths")


def stations(atlas, db, payload):
    known, required, roofs, stops = route_refs(atlas)
    # Only a previously linked whole building on exactly the same OSM
    # object and version. A point inside another building cannot qualify.
    same = dict(
        atlas.execute("""
        SELECT s.key,b.key FROM stations s JOIN features f ON f.key=s.key
        JOIN sites t ON t.key=s.site_key JOIN features b ON b.key=t.building_key
        WHERE t.association='on_building' AND b.osm_id=f.osm_id
          AND b.version=f.version AND b.city=f.city AND b.layer='building'
    """)
    )
    inventory = {
        r["key"]: r
        for r in atlas.execute(
            "SELECT f.key,f.city,f.osm_id,f.version,f.utm_e,f.utm_n,f.status,f.tags_json,s.station_id,s.kind,"
            "s.registered,s.access_class,s.site_key,s.outcome,s.route_reasons,s.holds FROM stations s JOIN features f USING(key)"
        )
    }
    for city, entry in sorted(payload["cities"].items()):
        for s in entry["sites"]:
            uid = s["station_id"]
            key = city + "/station/" + uid
            r = inventory.get(key)
            require(
                r
                and r["osm_id"] == uid
                and r["city"] == city
                and all(
                    s[k] == r[k]
                    for k in (
                        "station_id",
                        "version",
                        "kind",
                        "registered",
                        "access_class",
                        "utm_e",
                        "utm_n",
                    )
                )
                and s["source_outcome"] == r["outcome"]
                and set(s["source_reasons"])
                == set(filter(None, r["route_reasons"].split("|"))),
                "Station identity or source decision mismatch",
            )
            state = site_state(r, s)
            require(
                not (s["path_indices"] and state != "verified"),
                "Blocked station carries paths",
            )
            tags = json.loads(r["tags_json"])
            dual = int(r["kind"] == "fuel" and tags.get("shop") == "convenience")
            db.execute(
                "INSERT INTO station_links VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    key,
                    city,
                    uid,
                    s["version"],
                    s["kind"],
                    r["site_key"],
                    dual,
                    state,
                    s["access_class"],
                    r["holds"],
                    s["outcome"],
                    "|".join(s["reasons"]),
                    same.get(key) if state == "verified" else None,
                ),
            )
            paths(db, city, entry, key, s, known, required, roofs, stops)
        require(
            db.execute(
                "SELECT count(*) FROM path_refs WHERE city=?", (city,)
            ).fetchone()[0]
            == len(entry["paths"]),
            "Unreferenced paths",
        )
    require(
        not required
        and len(inventory)
        == db.execute("SELECT count(*) FROM station_links").fetchone()[0],
        "Missing stations or prior approaches",
    )
    station_roofs(atlas, db, inventory, roofs)
    return inventory


def station_roofs(atlas, db, inventory, claims):
    """Collapse components and path repeats. Unique containment is geometry only."""
    parts = Counter()
    tagged = set()
    for k, uid, evidence in atlas.execute(
        "SELECT station_key,roof_id,evidence FROM canopies"
    ):
        claims[k, uid].add(evidence)
        parts[k, uid] += 1
    for k, r in inventory.items():
        tags = json.loads(r["tags_json"])
        if r["kind"] == "fuel" and (
            tags.get("building") in {"roof", "canopy"}
            or tags.get("building:part") == "roof"
        ):
            claims[k, r["station_id"]].add("tagged_roof")
            tagged.add((k, r["station_id"]))
    matches = set()
    for k, uid, terminal, proof in db.execute(
        "SELECT station_key,reference_id,terminal,evidence FROM path_refs"
    ):
        if terminal in ("canopy", "equipment_lane") and proof != "site_interior":
            require(
                proof in claims.get((k, uid), ()), "Roof reference differs from source"
            )
            matches.add((k, uid))
        elif terminal == "covered_roof":
            claims[k, uid].add("candidate_only")
    owners = Counter((inventory[k]["city"], uid) for k, uid in claims)
    states = dict(db.execute("SELECT station_key,state FROM station_links"))
    for (k, uid), proof in sorted(claims.items()):
        city = inventory[k]["city"]
        state = states[k]
        if owners[city, uid] > 1:
            state = "conflict"
        elif state == "verified":
            if "tagged_roof" in proof:
                require((k, uid) in tagged, "Different tagged roof")
            elif parts[k, uid]:
                state = "retained"
            elif "contained_roof" in proof:
                state = "geometry_only"
            else:
                state = "unverified"
        db.execute(
            "INSERT INTO roof_review VALUES(?,?,?,?,?,?,?)",
            (
                k,
                city,
                uid,
                state,
                "|".join(sorted(proof)),
                parts[k, uid],
                int((k, uid) in matches),
            ),
        )


def shop(db, row, state):
    reason = row["station_reason"]
    key = None
    if conflict({reason}) or state == "conflict":
        status = "conflict"
    elif (
        row["record"] != "store"
        or state == "held"
        or row["station_confidence"] == "uncertain"
    ):
        status = "held"
    elif row["station_confidence"] != "verified":
        status = "unverified"
    else:
        require(
            reason in ("same_osm_object", "fuel_site+address")
            and row["shop"] == "convenience",
            "Unknown shop evidence",
        )
        r = db.execute(
            "SELECT city,kind,dual_shop,state,site_key FROM station_links WHERE station_key=?",
            (row["station_key"],),
        ).fetchone()
        require(r and r[0] == row["city"] and r[1] == "fuel", "Foreign station")
        status = r[3]
        if r[2] or r[4] == row["site_key"]:
            status = "context"
        if status == "verified":
            key = row["station_key"]
    db.execute(
        "INSERT INTO shop_review VALUES(?,?,?,?)",
        (row["site_key"], key, status, reason),
    )


def stores(atlas, db, review, inventory):
    fuels = set()
    query = """SELECT f.city,f.osm_id,f.status,s.role atlas_role,s.category,s.brand_key,s.reasons prior_reasons,
             s.identity_basis,s.building_key existing_building_key
             FROM sites s JOIN features f USING(key) WHERE s.key=?"""
    with review.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream, delimiter="\t"):
            if r["record"] in ("fuel", "fuel_shop"):
                k = r["station_key"]
                a = inventory.get(k)
                require(
                    a
                    and k not in fuels
                    and a["kind"] == "fuel"
                    and a["city"] == r["city"]
                    and a["station_id"] == r["osm_id"]
                    and (a["site_key"] or "") == r["site_key"]
                    and (r["record"] == "fuel_shop")
                    == (json.loads(a["tags_json"]).get("shop") == "convenience"),
                    "Fuel identity mismatch",
                )
                fuels.add(k)
                continue
            row = atlas.execute(query, (r["site_key"],)).fetchone()
            require(
                row and all(r[k] == (value or "") for k, value in dict(row).items()),
                "Site differs from atlas",
            )
            state = decision(r)
            link = host(atlas, r) if state == "verified" else (None,) * 5
            db.execute(
                "INSERT INTO store_review VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    r["site_key"],
                    r["city"],
                    r["record"],
                    r["action"],
                    state,
                    r["reason"],
                    r["brand_key"],
                    *link,
                    r["prior_reasons"] if state == "conflict" else None,
                ),
            )
            if r["station_confidence"]:
                shop(db, r, state)
    require(
        fuels == {k for k, r in inventory.items() if r["kind"] == "fuel"},
        "Incomplete fuel review",
    )


def check(db):
    require(
        db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        and not db.execute("PRAGMA foreign_key_check").fetchone(),
        "Damaged link database",
    )
    for query in (
        """SELECT city,building_id,brand_key FROM verified_store_hosts WHERE brand_key<>''
           GROUP BY 1,2,3 HAVING count(*)>1""",
        """SELECT 1 FROM verified_shop_fuel f JOIN station_links s USING(station_key)
           WHERE s.state!='verified' OR s.kind!='fuel' OR s.dual_shop""",
        """SELECT 1 FROM verified_station_roofs r JOIN station_links s USING(station_key)
           WHERE s.state!='verified' OR s.station_id<>r.roof_id OR s.city<>r.city""",
        """SELECT 1 FROM path_refs p JOIN station_links s USING(station_key)
           WHERE s.state!='verified' OR p.city<>s.city OR p.inferred!=1""",
    ):
        require(not db.execute(query).fetchone(), "Conflicting verified links")
    return {
        view: db.execute("SELECT count(*) FROM " + view).fetchone()[0]
        for view in (
            "store_review",
            "verified_store_hosts",
            "added_store_hosts",
            "verified_shop_fuel",
            "station_links",
            "verified_stations",
            "roof_review",
            "verified_station_roofs",
            "added_station_roofs",
            "matched_routes",
            "path_refs",
        )
    }


def compile_links(atlas, review, forecourts, pins):
    files = (atlas, review, forecourts)
    require(tuple(sha(p) for p in files) == tuple(pins), "Unregistered input digest")
    with gzip.open(forecourts, "rb") as stream:
        payload = json.loads(stream.read(32 * 1024 * 1024))
    with closing(readonly(atlas)) as source, closing(sqlite3.connect(":memory:")) as db:
        meta = check_sources(source, payload)
        db.executescript(SCHEMA)
        inventory = stations(source, db, payload)
        stores(source, db, review, inventory)
        counts = check(db)
        values = {
            "schema": "business-links-1",
            "license": meta["license"],
            "source_pbf": meta["source_pbf"],
            "atlas_sha256": pins[0],
            "review_sha256": pins[1],
            "forecourts_sha256": pins[2],
            "scope": "Location evidence only. All paths inferred. No visits or permissions.",
            "counts": counts,
        }
        db.executemany(
            "INSERT INTO metadata VALUES(?,?)",
            ((k, encode(v)) for k, v in sorted(values.items())),
        )
        db.commit()
        db.execute("VACUUM")
        image = db.serialize()
    require(len(image) < LIMIT, "Link database exceeds size budget")
    return image, counts


def write_new(output, image):
    # Exclusive create also rejects symlinks, existing DBs and any source alias.
    with open(
        output, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)
    ) as stream:
        stream.write(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("atlas", "review", "forecourts", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--sha256", nargs=3, required=True, metavar=("ATLAS", "REVIEW", "FORECOURTS")
    )
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output must be a fresh file")
    image, counts = compile_links(args.atlas, args.review, args.forecourts, args.sha256)
    write_new(args.output, image)
    print(
        json.dumps(
            {
                "bytes": len(image),
                "sha256": hashlib.sha256(image).hexdigest(),
                **counts,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
