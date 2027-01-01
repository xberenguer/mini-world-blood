"""Build or verify the private destination atlas. No network or guessed access.

Map data © OpenStreetMap contributors, ODbL 1.0. The only output is SQLite.
LA preparation runs separately to release PBF allocations before GEOS.
"""

import argparse
import csv
import gzip
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from ..refuel import source as fuel_source
from ..refuel.check import array_rows, require, table
from ..refuel.routing_source import CANOPIES, MANIFEST
from . import catalog, entrances, source

DOORS = "19d2b539877f6a98f0cd68e7a57d0b53a24b8cf10daea5af6012ccc43c28d229"
ROUTES = "ece219c7402a38175fcdccc7495a310ce8144a7a7a90a1cc10e495ca2a9416fa"
LA_USES = (
    catalog.FOOD | catalog.SHIPPING | {"pharmacy", "bank", "car_wash", "car_rental"}
)
LA_KEYS = ["shop", "amenity", *(s + ":shop" for s in source.LIFE)]
LA_TAGS = source.KEEP | {
    "foot",
    "entrance",
    "layer",
    "access:conditional",
    "wheelchair",
}


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def peak():
    if sys.platform.startswith("linux"):
        return (
            next(
                line.split()[1]
                for line in Path("/proc/self/status").read_text().splitlines()
                if line.startswith("VmHWM:")
            )
            + " KiB"
        )
    return "unmeasured"


def writer(path):
    db = sqlite3.connect(path)
    db.executescript("""
        PRAGMA journal_mode=OFF;
        PRAGMA temp_store=MEMORY;
        PRAGMA cache_size=-12288;
        PRAGMA foreign_keys=ON;
        PRAGMA mmap_size=0;
    """)
    return db


def la_tags(o):
    if (
        o.tags.get("shop") in (None, "no")
        and o.tags.get("amenity") not in LA_USES
        and not any(k.endswith(":shop") for k, v in o.tags)
    ):
        return None
    return {k: v for k, v in o.tags if k in LA_TAGS}


def stage_la(pbf, output):
    """Keep full source geometry and roles until the exact UTM crop."""
    import osmium as osm

    require(not output.exists(), "destination already exists")
    pool = fuel_source.verify("la", pbf)
    db = writer(output)
    db.executescript("""
        CREATE TABLE pending(uid TEXT PRIMARY KEY, version INTEGER, tags TEXT, members TEXT);
        CREATE TABLE outline(id INTEGER PRIMARY KEY, nodes TEXT);
        CREATE TABLE fixes(id INTEGER PRIMARY KEY, x INTEGER, y INTEGER);
        CREATE TABLE phase(name TEXT PRIMARY KEY);
    """)
    needed, member_ways = set(), set()

    def read(kind, filtered):
        rows = osm.FileProcessor(pbf, kind, thread_pool=pool)
        return rows.with_filter(osm.filter.KeyFilter(*LA_KEYS)) if filtered else rows

    def feature(uid, o, tags, detail):
        db.execute(
            "INSERT INTO pending VALUES (?,?,?,?)",
            (uid, o.version, compact(tags), compact(detail)),
        )

    for rel in read(osm.osm.RELATION, True):
        if rel.tags.get("type") != "multipolygon" or not (tags := la_tags(rel)):
            continue
        parts = [
            (m.ref, m.role)
            for m in rel.members
            if m.type == "w" and m.role in ("", "outer", "inner")
        ]
        if parts:
            member_ways.update(k for k, _ in parts)
            feature("r" + str(rel.id), rel, tags, parts)
    for way in read(osm.osm.WAY, False):
        member = way.id in member_ways
        if not member and not way.is_closed():
            continue
        tags = la_tags(way) if not member or way.is_closed() else None
        if not tags and not member:
            continue
        ns = [n.ref for n in way.nodes]
        if len(ns) < 2:
            continue
        needed.update(ns)
        db.execute("INSERT INTO outline VALUES (?,?)", (way.id, compact(ns)))
        if tags:
            feature("w" + str(way.id), way, tags, [(way.id, "outer")])
    print("LA outline vertices requested", len(needed), peak(), flush=True)
    for n in read(osm.osm.NODE, True):
        p = n.location
        if -119 < p.lon < -117.3 and 33 < p.lat < 35 and (tags := la_tags(n)):
            feature("n" + str(n.id), n, tags, [p.x, p.y])
    print(
        "LA source features",
        db.execute("SELECT COUNT(*) FROM pending").fetchone()[0],
        peak(),
        flush=True,
    )
    for n in read(osm.osm.NODE, False):
        if n.id in needed:
            needed.remove(n.id)
            db.execute(
                "INSERT INTO fixes VALUES (?,?,?)", (n.id, n.location.x, n.location.y)
            )
        if not needed:
            break
    require(not needed, "incomplete source outline")
    db.execute("INSERT INTO phase VALUES ('staged')")
    db.commit()
    db.close()
    print("LA staged", peak(), flush=True)


SCHEMA = """
CREATE TABLE metadata(name TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE features(
 fid INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE, city TEXT NOT NULL, layer TEXT NOT NULL,
 osm_id TEXT, version INTEGER, name TEXT NOT NULL, kind TEXT NOT NULL, status TEXT NOT NULL,
 utm_e REAL NOT NULL, utm_n REAL NOT NULL, world_x REAL, world_y REAL,
 wkt TEXT NOT NULL, world_wkt TEXT, tags_json TEXT NOT NULL, source TEXT NOT NULL);
CREATE VIRTUAL TABLE spatial USING rtree(fid,min_e,max_e,min_n,max_n);
CREATE VIRTUAL TABLE world_spatial USING rtree(fid,min_x,max_x,min_y,max_y);
CREATE TABLE buildings(key TEXT PRIMARY KEY REFERENCES features(key),building_id TEXT,
 building_type TEXT, area_m2 REAL, height TEXT, levels TEXT, scopes TEXT, members_json TEXT);
CREATE TABLE sites(key TEXT PRIMARY KEY REFERENCES features(key),site_id TEXT,
 building_key TEXT REFERENCES buildings(key),brand_key TEXT,role TEXT,category TEXT,
 category_list TEXT,scope TEXT,identity_basis TEXT,association TEXT,lifecycle TEXT,
 reasons TEXT,access TEXT,address TEXT,unit TEXT,level TEXT);
CREATE TABLE lots(key TEXT PRIMARY KEY REFERENCES features(key),lot_id TEXT,lot_type TEXT);
CREATE TABLE lot_members(lot_key TEXT REFERENCES lots(key), member_key TEXT REFERENCES features(key),
 PRIMARY KEY(lot_key,member_key)) WITHOUT ROWID;
CREATE TABLE building_candidates(site_key TEXT REFERENCES sites(key),building_key TEXT REFERENCES buildings(key),
 relation TEXT,distance_m REAL,accepted INTEGER, PRIMARY KEY(site_key,building_key,relation)) WITHOUT ROWID;
CREATE TABLE entrances(building_key TEXT REFERENCES buildings(key),door_key TEXT REFERENCES features(key),
 door_id TEXT,kind TEXT,access TEXT,eligibility TEXT,hold_reasons TEXT,path_status TEXT,path_eligibility TEXT,
 trip_eligibility TEXT,label TEXT,evidence TEXT,boundary_ways TEXT,ring TEXT,PRIMARY KEY(building_key,door_key));
CREATE TABLE door_edges(building_key TEXT,door_key TEXT,edge_key TEXT REFERENCES features(key),
 way_id TEXT,segment INTEGER,outward INTEGER,adjacent_id TEXT,side TEXT,eligibility TEXT,reasons TEXT,
 adjacent_tags_json TEXT,FOREIGN KEY(building_key,door_key) REFERENCES entrances(building_key,door_key));
CREATE TABLE stations(key TEXT PRIMARY KEY REFERENCES features(key),station_id TEXT,kind TEXT,registered INTEGER,
 brand TEXT,network TEXT,operator TEXT,access_class TEXT,hours TEXT,holds TEXT,related TEXT,
 evidence_gaps TEXT, outcome TEXT,route_reasons TEXT,approaches INTEGER,held_paths INTEGER,
 site_key TEXT REFERENCES sites(key));
CREATE TABLE equipment(key TEXT PRIMARY KEY REFERENCES features(key),station_key TEXT REFERENCES stations(key),
 object_id TEXT,kind TEXT,basis TEXT,holds TEXT);
CREATE TABLE products(object_key TEXT REFERENCES features(key),station_key TEXT REFERENCES stations(key),
 family TEXT,product TEXT,availability TEXT,count INTEGER,power_kw REAL,output_raw TEXT,evidence_json TEXT);
CREATE TABLE canopies(key TEXT PRIMARY KEY REFERENCES features(key),station_key TEXT REFERENCES stations(key),
 roof_id TEXT,component INTEGER,evidence TEXT);
CREATE TABLE paths(key TEXT PRIMARY KEY REFERENCES features(key),way_id TEXT,nodes_json TEXT,controls_json TEXT);
CREATE TABLE path_links(path_key TEXT REFERENCES paths(key),object_key TEXT REFERENCES features(key),
 station_key TEXT REFERENCES stations(key),basis TEXT,distance_m REAL,evidence TEXT);
CREATE TABLE routes(key TEXT PRIMARY KEY REFERENCES features(key),station_key TEXT REFERENCES stations(key),
 equipment_key TEXT REFERENCES equipment(key),eligibility TEXT,ledger_index INTEGER,
 terminal TEXT,entry_way TEXT,exit_way TEXT,entry_node TEXT,exit_node TEXT,
 stop_index INTEGER,length_m REAL,flags TEXT,reasons TEXT,target_json TEXT,
 arcs_json TEXT,vertices_json TEXT,ways_json TEXT,controls_json TEXT);
CREATE TABLE source_holds(city TEXT,osm_id TEXT,reason TEXT,source TEXT);
"""

INDEXES = """
CREATE INDEX feature_layer ON features(city,layer,status);
CREATE INDEX feature_object ON features(city,osm_id);
CREATE INDEX feature_name ON features(name COLLATE NOCASE);
CREATE INDEX site_building ON sites(building_key);
CREATE INDEX site_brand ON sites(brand_key,role);
CREATE INDEX lot_member ON lot_members(member_key);
CREATE INDEX candidate_host ON building_candidates(building_key);
CREATE INDEX door_link ON entrances(door_key);
CREATE INDEX door_building ON door_edges(building_key,door_key);
CREATE INDEX paths_station ON path_links(station_key);
CREATE INDEX paths_object ON path_links(object_key);
CREATE INDEX routes_station ON routes(station_key,eligibility);
CREATE INDEX unit_station ON equipment(station_key);
CREATE INDEX product_station ON products(station_key);
CREATE INDEX product_object ON products(object_key);
CREATE INDEX canopy_station ON canopies(station_key);
CREATE VIEW stores AS
 SELECT f.*,s.brand_key,s.building_key,s.category,s.scope,s.association,s.reasons,s.access
 FROM sites s JOIN features f USING(key)
 WHERE s.role='business' AND s.lifecycle='' AND f.status IN ('linked','unlinked','review','restricted');
CREATE VIEW linked_stores AS SELECT * FROM stores WHERE status='linked' AND building_key IS NOT NULL;
CREATE VIEW station_approaches AS SELECT * FROM routes WHERE eligibility='approach';
CREATE VIEW destinations AS
 SELECT key,city,layer,osm_id,name,kind,status,utm_e,utm_n,world_x,world_y,building_key FROM linked_stores
 UNION ALL
 SELECT f.key,f.city,f.layer,f.osm_id,f.name,f.kind,f.status,f.utm_e,f.utm_n,f.world_x,f.world_y,s.building_key
 FROM stations t JOIN features f USING(key) LEFT JOIN sites s ON s.key=t.site_key
 WHERE f.status IN ('mapped','registered') AND t.holds='';
"""


def key(city, layer, uid):
    return city + "/" + layer + "/" + uid if uid else None


def join(items):
    return "|".join(items)


def check_files(brand, fuel, canopy):
    for root, pin in [
        (brand, entrances.MANIFEST),
        (fuel, MANIFEST),
        (fuel / "routing", ROUTES),
    ]:
        manifest = root / "manifest.json"
        require(
            source.digest(manifest) == pin, "unrecognized " + root.name + " manifest"
        )
        for name, value in json.loads(manifest.read_text())["sha256"].items():
            require(source.digest(root / name) == value, "digest " + name)
    require(source.digest(brand / "entrances.csv") == DOORS, "stale doors")
    require(source.digest(canopy) == CANOPIES, "stale canopies")


class Atlas:
    def __init__(self, db):
        import shapely as sh
        from pyproj import Transformer

        self.sh = sh
        self.db = db
        self.to_geo = Transformer.from_crs(32611, 4326, always_xy=True).transform
        self.to_utm = Transformer.from_crs(4326, 32611, always_xy=True).transform

    def project(self, e, n):
        return source.world(*self.to_geo(e, n))

    def add(
        self,
        city,
        layer,
        uid,
        version,
        name,
        kind,
        status,
        shape,
        tags,
        basis,
        anchor=None,
        original=None,
    ):
        sh = self.sh
        require(not shape.is_empty and shape.is_valid, "bad geometry " + str(uid))
        center = anchor if anchor else shape.centroid.coords[0]
        vegas = city == "vegas"
        wx, wy = self.project(*center) if vegas else (None, None)
        world = sh.transform(shape, self.project, interleaved=False) if vegas else None
        ident = key(city, layer, uid)
        wkt = sh.to_wkt(shape, rounding_precision=4)
        fid = self.db.execute(
            "INSERT INTO features VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                ident,
                city,
                layer,
                original if original is not None else uid,
                version,
                name,
                kind,
                status,
                *center,
                wx,
                wy,
                wkt,
                sh.to_wkt(world, rounding_precision=7) if vegas else None,
                compact(tags),
                basis,
            ),
        ).lastrowid
        a, b, c, d = shape.bounds
        self.db.execute("INSERT INTO spatial VALUES(?,?,?,?,?)", (fid, a, c, b, d))
        if vegas:
            a, b, c, d = world.bounds
            self.db.execute(
                "INSERT INTO world_spatial VALUES(?,?,?,?,?)", (fid, a, c, b, d)
            )
        return ident

    def building(
        self, city, uid, version, name, tags, geom, status, scopes, members, basis
    ):
        k = self.add(
            city,
            "building",
            uid,
            version,
            name,
            tags.get("building", ""),
            status,
            geom,
            tags,
            basis,
        )
        self.db.execute(
            "INSERT INTO buildings VALUES(?,?,?,?,?,?,?,?)",
            (
                k,
                uid,
                tags.get("building"),
                geom.area,
                tags.get("height", ""),
                tags.get("building:levels", ""),
                scopes,
                compact(members),
            ),
        )
        return k

    def site(self, city, row, geom, basis):
        uid = row["site_id"]
        tag = row["tags"]
        building = key(city, "building", row["building_id"])
        if row["lifecycle"] or "host_lifecycle" in row["reasons"]:
            state = "inactive"
        elif row["role"] not in (
            "business",
            "warehouse",
            "distribution",
            "shipping",
            "industrial",
        ):
            state = "context"
        elif row["access"] in {
            "no",
            "employees",
            "private",
            "permit",
            "delivery",
            "restricted",
            "military",
        }:
            state = "restricted"
        elif row["scope"] == "review" or set(row["reasons"]) & {
            "brand_conflict",
            "multiple_brands",
            "possible_duplicate",
            "duplicate_identity",
            "address_conflict",
            "nested_footprint",
        }:
            state = "review"
        else:
            state = "linked" if building else "unlinked"
        k = self.add(
            city,
            "site",
            uid,
            row["version"],
            row["name"] or tag.get("brand", ""),
            row["category"],
            state,
            geom,
            tag,
            basis,
        )
        self.db.execute(
            "INSERT INTO sites VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                k,
                uid,
                building,
                row["brand_key"],
                row["role"],
                row["category"],
                join(row["categories"]),
                row["scope"],
                row["identity_basis"],
                row["association"],
                row["lifecycle"],
                join(row["reasons"]),
                row["access"],
                row["address"],
                row["unit"],
                row["level"],
            ),
        )
        return k

    def vegas(self, folder):
        sh = self.sh
        for stem in ("buildings", "sites", "lots"):
            for r, csvrow in zip(
                array_rows(folder, stem), table(folder, stem), strict=True
            ):
                uid = r[stem[:-1] + "_id"]
                require(uid == csvrow[stem[:-1] + "_id"], "geometry join")
                geom = sh.from_wkt(csvrow["wkt"])
                if stem == "buildings":
                    self.building(
                        "vegas",
                        uid,
                        r["version"],
                        r["name"],
                        r["tags"],
                        geom,
                        "associated" if r["site_ids"] else "candidate",
                        join(r["scopes"]),
                        r["members"],
                        "brands",
                    )
                elif stem == "sites":
                    self.site("vegas", r, geom, "brands")
                else:
                    k = self.add(
                        "vegas",
                        "lot",
                        uid,
                        r["version"],
                        r["name"],
                        r["lot_type"],
                        "context",
                        geom,
                        r["tags"],
                        "brands",
                    )
                    self.db.execute(
                        "INSERT INTO lots VALUES(?,?,?)", (k, uid, r["lot_type"])
                    )
                    for layer in ("building", "site"):
                        for member in r[layer + "_ids"]:
                            self.db.execute(
                                "INSERT INTO lot_members VALUES (?,?)",
                                (k, key("vegas", layer, member)),
                            )
        for r in table(folder, "candidates"):
            self.db.execute(
                "INSERT INTO building_candidates VALUES(?,?,?,?,?)",
                (
                    key("vegas", "site", r["site_id"]),
                    key("vegas", "building", r["building_id"]),
                    r["relation"],
                    r["distance_m"],
                    int(r["accepted"] in ("True", "1")),
                ),
            )
        print("Vegas premises", peak(), flush=True)

    def doors(self, folder):
        seen = set()
        for r in table(folder, "entrances"):
            b = key("vegas", "building", r["building_id"])
            uid = r["door_id"]
            k = key("vegas", "door", uid)
            pt = float(r["utm_e"]), float(r["utm_n"])
            if k not in seen:
                tags = {
                    x: r[x]
                    for x in (
                        "entrance",
                        "door",
                        "access",
                        "foot",
                        "level",
                        "layer",
                        "wheelchair",
                        "exit",
                        "automatic_door",
                        "name",
                        "ref",
                        "unit",
                        "fixme",
                    )
                    if r[x] and r[x] != "unknown"
                }
                self.add(
                    "vegas",
                    "door",
                    uid,
                    int(r["door_version"]),
                    r["label"],
                    r["kind"],
                    r["eligibility"],
                    self.sh.Point(pt),
                    tags,
                    "entrances",
                )
                seen.add(k)
            self.db.execute(
                "INSERT INTO entrances VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    b,
                    k,
                    uid,
                    *(
                        r[x]
                        for x in (
                            "kind",
                            "access",
                            "eligibility",
                            "hold_reasons",
                            "path_status",
                            "path_eligibility",
                            "trip_eligibility",
                            "label",
                            "evidence",
                            "boundary_way_ids",
                            "ring",
                        )
                    ),
                ),
            )
            for edge in json.loads(r["path_edges"]):
                wid = edge["way_id"]
                eid = "/".join((uid, wid, str(edge["segment"]), edge["adjacent_id"]))
                ek = key("vegas", "door_edge", eid)
                if ek not in seen:
                    tags = edge["tags"]
                    self.add(
                        "vegas",
                        "door_edge",
                        eid,
                        edge["version"],
                        tags.get("name", ""),
                        tags.get("highway", tags.get("indoor", "")),
                        "evidence",
                        self.sh.LineString([pt, edge["adjacent_utm"]]),
                        tags,
                        "entrances",
                        original=wid,
                    )
                    seen.add(ek)
                self.db.execute(
                    "INSERT INTO door_edges VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        b,
                        k,
                        ek,
                        wid,
                        edge["segment"],
                        edge["outward"],
                        edge["adjacent_id"],
                        edge["side"],
                        edge["eligibility"],
                        join(edge["reasons"]),
                        compact(edge["adjacent_tags"]),
                    ),
                )

    def stations(self, folder, canopy):
        counts = {
            (s["city"], s["station_id"]): s
            for s in table(folder / "routing", "stations")
        }
        keys = {}
        for r in array_rows(folder, "objects"):
            city, uid = r["city"], r["object_id"]
            tags = r["tags"]
            layer = "station" if uid == r["station_id"] else "equipment"
            name = tags.get("name", tags.get("brand", tags.get("operator", "")))
            k = self.add(
                city,
                layer,
                uid,
                r["version"],
                name,
                r["kind"],
                r["status"],
                self.sh.from_wkt(r["wkt"]),
                tags,
                "refuel",
                anchor=(r["utm_e"], r["utm_n"]),
            )
            keys[city, uid] = k
        for group in ("stations", "components"):
            for r in table(folder, group):
                city, uid = r["city"], r["object_id"]
                k = keys[city, uid]
                if group == "components":
                    self.db.execute(
                        "INSERT INTO equipment VALUES (?,?,?,?,?,?)",
                        (
                            k,
                            key(city, "station", r["station_id"]),
                            uid,
                            r["kind"],
                            r["basis"],
                            r["holds"],
                        ),
                    )
                    continue
                s = counts[city, uid]
                link = key(city, "site", uid)
                if not self.db.execute(
                    "SELECT 1 FROM sites WHERE key=?", (link,)
                ).fetchone():
                    link = None
                self.db.execute(
                    "INSERT INTO stations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        k,
                        uid,
                        r["kind"],
                        r["registered"],
                        r["brand"],
                        r["network"],
                        r["operator"],
                        r["access_class"],
                        r["hours"],
                        r["holds"],
                        r["related"],
                        r["evidence_gaps"],
                        s["outcome"],
                        s["reasons"],
                        s["approaches"],
                        s["review"],
                        link,
                    ),
                )
        for group, column in (("fuels", "product"), ("connectors", "socket")):
            for r in table(folder, group):
                self.db.execute(
                    "INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?)",
                    (
                        keys[r["city"], r["object_id"]],
                        key(r["city"], "station", r["station_id"]),
                        group,
                        r[column],
                        r["availability"],
                        r.get("count") or None,
                        r.get("power_kw") or None,
                        r.get("output_raw"),
                        compact(r),
                    ),
                )
        with canopy.open(encoding="utf8") as f:
            for r in csv.DictReader(f):
                uid = r["roof_osm"]
                k = self.add(
                    "vegas",
                    "canopy",
                    r["station"] + "/" + uid + "/" + r["component"],
                    r["roof_version"],
                    r["name"],
                    "fuel_canopy",
                    "evidence",
                    self.sh.from_wkt(r["utm_wkt"]),
                    {},
                    "canopies",
                    original=uid,
                )
                self.db.execute(
                    "INSERT INTO canopies VALUES(?,?,?,?,?)",
                    (
                        k,
                        key("vegas", "station", r["station"]),
                        uid,
                        r["component"],
                        r["evidence"],
                    ),
                )
        for r in array_rows(folder, "paths"):
            t = r["tags"]
            geom = self.sh.LineString(r["points_utm"])
            k = self.add(
                r["city"],
                "path",
                r["way_id"],
                r["version"],
                t.get("name", ""),
                t.get("service", t.get("highway", "")),
                "evidence",
                geom,
                t,
                "refuel",
            )
            self.db.execute(
                "INSERT INTO paths VALUES(?,?,?,?)",
                (k, r["way_id"], compact(r["node_ids"]), compact(r["node_tags"])),
            )
        for r in table(folder, "path_links"):
            c = r["city"]
            self.db.execute(
                "INSERT INTO path_links VALUES (?,?,?,?,?,?)",
                (
                    key(c, "path", r["way_id"]),
                    keys[c, r["object_id"]],
                    key(c, "station", r["station_id"]),
                    r["basis"],
                    r["distance_m"],
                    r["evidence"],
                ),
            )
        print("Fuel, equipment and service ways", peak(), flush=True)

    def routes(self, folder):
        for file, state in (("routes", "approach"), ("review", "review")):
            with gzip.open(folder / (file + ".json.gz")) as stream:
                rows = json.load(stream)
            for i, r in enumerate(rows):
                require(r["eligibility"] == state and r["index"] == i, "route order")
                c, uid = r["city"], r["station_id"]
                t, a, v = r["target"], r["arcs"], r["vertices"]
                rid = "/".join(
                    (
                        uid,
                        t["terminal"],
                        t["reference"],
                        str(t["way"]),
                        t["equipment"] or "-",
                    )
                )
                points = [(x / 100, y / 100) for x, y, *_ in v]
                k = self.add(
                    c,
                    "route",
                    rid,
                    None,
                    "",
                    t["terminal"],
                    state,
                    self.sh.LineString(points),
                    {},
                    "routing",
                    anchor=points[r["stop_index"]],
                    original=uid,
                )
                self.db.execute(
                    "INSERT INTO routes VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        k,
                        key(c, "station", uid),
                        key(c, "equipment", t["equipment"]),
                        state,
                        i,
                        t["terminal"],
                        "w" + str(a[0][0]),
                        "w" + str(a[-1][0]),
                        "n" + str(a[0][5]),
                        "n" + str(a[-1][4]),
                        r["stop_index"],
                        r["length_m"],
                        join(r["flags"]),
                        join(r["reasons"]),
                        compact(t),
                        compact(a),
                        compact(v),
                        compact(r["ways"]),
                        compact(r["controls"]),
                    ),
                )
            del rows
        print("Approach and held circuits", peak(), flush=True)

    def la_shape(self, uid, members):
        """Build only complete rings. A parcel or unit is never a footprint by size."""
        sh = self.sh
        if uid[0] == "n":
            return sh.Point(*self.to_utm(members[0] / 1e7, members[1] / 1e7))
        pieces = []
        for way, role in members:
            nodes = self.db.execute(
                "SELECT nodes FROM outline WHERE id=?", (way,)
            ).fetchone()
            if not nodes:
                return None
            coords = self.db.execute(
                """SELECT x,y FROM json_each(?) j JOIN fixes f ON f.id=j.value
                                        ORDER BY j.key""",
                nodes,
            ).fetchall()
            if len(coords) < 2 or len(coords) != len(json.loads(nodes[0])):
                return None
            pieces.append([(x / 1e7, y / 1e7) for x, y in coords])
        if uid[0] == "w":
            pts = pieces[0]
            if len(pts) < 4 or pts[0] != pts[-1]:
                return None
            geo = sh.Polygon(pts)
        else:
            parts = sh.MultiLineString(pieces)
            geo = sh.build_area(parts)
            if geo.is_empty or not geo.is_valid or not geo.boundary.covers(parts):
                return None
            for line, (_, role) in zip(parts.geoms, members):
                rings = (
                    [p.exterior for p in sh.get_parts(geo)]
                    if role != "inner"
                    else [h for p in sh.get_parts(geo) for h in p.interiors]
                )
                if not any(r.covers(line) for r in rings):
                    return None
        if geo.is_empty or not geo.is_valid:
            return None
        return sh.transform(geo, self.to_utm, interleaved=False)

    def los_angeles(self):
        query = "SELECT uid,version,tags,members FROM pending ORDER BY uid"
        for uid, version, raw, raw_members in self.db.execute(query):
            tags, parts = json.loads(raw), json.loads(raw_members)
            geom = self.la_shape(uid, parts)
            if geom is None or geom.is_empty or not geom.is_valid:
                self.db.execute(
                    "INSERT INTO source_holds VALUES(?,?,?,?)",
                    ("la", uid, "invalid_or_incomplete_area_before_crop", "socal"),
                )
                continue
            x, y = geom.centroid.coords[0]
            if not (320000 <= x < 448000 and 3712000 < y <= 3808000):
                continue
            active = catalog.effective(tags)
            category = catalog.category(active)
            lifecycle = catalog.historical(tags)
            brand, basis, _value, conflict = catalog.identity(active, {})
            role = catalog.role(active, brand, category) if category else "label"
            name = tags.get("name", tags.get("name:en", tags.get("brand", "")))
            address = " ".join(
                tags[k]
                for k in ("addr:housenumber", "addr:street", "addr:city")
                if k in tags
            )
            host = (
                uid[0] != "n"
                and catalog.building(tags)
                and not tags.get("building:part")
                and tags.get("building") not in catalog.PRIVATE_HOMES
            )
            if host:
                self.building(
                    "la",
                    uid,
                    version,
                    name,
                    tags,
                    geom,
                    "inactive" if lifecycle else "associated",
                    "same_source",
                    parts if uid[0] == "r" else [],
                    "socal",
                )
            if uid[0] != "n" and (lot_type := catalog.lot(tags)):
                lot = self.add(
                    "la",
                    "lot",
                    uid,
                    version,
                    name,
                    lot_type,
                    "context",
                    geom,
                    tags,
                    "socal",
                )
                self.db.execute("INSERT INTO lots VALUES(?,?,?)", (lot, uid, lot_type))
            why = ["brand_conflict"] if conflict else []
            if not host:
                why.append("no_same_object_building")
            row = {
                "site_id": uid,
                "building_id": uid if host else "",
                "tags": tags,
                "version": version,
                "name": name,
                "role": role,
                "category": category or "context",
                "categories": catalog.categories(active, category or "context"),
                "lifecycle": lifecycle,
                "brand_key": brand,
                "identity_basis": basis,
                "access": tags.get("access", ""),
                "association": "on_building" if host else "unmatched",
                "reasons": why,
                "scope": "inactive"
                if lifecycle
                else "same_source"
                if host
                else "unresolved",
                "unit": tags.get("addr:unit", tags.get("unit", "")),
                "level": tags.get("level", ""),
                "address": address,
            }
            self.site("la", row, geom, "socal")
        print("LA stores", peak(), flush=True)


def summary(db):
    return {
        city: dict(
            db.execute(
                "SELECT layer,count(*) FROM features WHERE city=? GROUP BY layer",
                (city,),
            )
        )
        for city in ("vegas", "la")
    }


def verify(db):
    require(
        db.execute("PRAGMA quick_check").fetchone()[0] == "ok", "SQLite quick_check"
    )
    require(
        db.execute("PRAGMA foreign_key_check").fetchone() is None, "broken references"
    )
    stats = summary(db)
    for layer, count in (
        ("site", 14166),
        ("building", 15952),
        ("lot", 2269),
        ("door", 673),
        ("station", 677),
        ("route", 230),
        ("canopy", 454),
    ):
        require(stats["vegas"][layer] == count, "Vegas " + layer)
    require(stats["la"]["station"] == 2772 and stats["la"]["route"] == 1257, "LA fuel")
    for name, count in (
        ("entrances", 675),
        ("stations", 3449),
        ("products", 1920),
        ("paths", 20467),
        ("path_links", 23668),
        ("station_approaches", 27),
    ):
        require(
            db.execute("SELECT count(*) FROM " + name).fetchone()[0] == count,
            name + " coverage",
        )
    checks = [
        "SELECT 1 FROM features f LEFT JOIN spatial s USING(fid) WHERE s.fid IS NULL",
        "SELECT 1 FROM features f LEFT JOIN world_spatial s USING(fid) WHERE (s.fid IS NULL) != (city='la')",
        "SELECT 1 FROM stores JOIN sites USING(key) WHERE lifecycle<>''",
        "SELECT 1 FROM linked_stores WHERE building_key IS NULL OR status!='linked'",
        (
            "SELECT 1 FROM sites s JOIN features f USING(key) JOIN features b ON b.key=s.building_key "
            "WHERE b.city!=f.city OR b.layer!='building'"
        ),
        "SELECT 1 FROM entrances WHERE trip_eligibility!='hold'",
        (
            "SELECT 1 FROM station_approaches r JOIN stations t ON r.station_key=t.key "
            "WHERE r.reasons!='' OR t.holds!='' OR t.access_class NOT IN ('explicit_yes','customers','permissive')"
        ),
        (
            "SELECT 1 FROM stations s WHERE s.approaches!=(SELECT count(*) FROM station_approaches a "
            "WHERE a.station_key=s.key)"
        ),
        "SELECT 1 FROM paths p JOIN features f USING(key) WHERE f.status!='evidence'",
        "SELECT 1 FROM routes WHERE stop_index<=1 OR stop_index>=json_array_length(vertices_json)-2",
        "SELECT 1 FROM features WHERE city='la' AND (world_x IS NOT NULL OR world_y IS NOT NULL)",
    ]
    for sql in checks:
        require(not db.execute(sql + " LIMIT 1").fetchone(), "unsafe row for " + sql)
    for rt in ("spatial", "world_spatial"):
        require(
            db.execute("SELECT rtreecheck(?)", (rt,)).fetchone()[0] == "ok",
            "spatial corruption",
        )
    require(
        db.execute("SELECT count(*) FROM stations WHERE registered=1").fetchone()[0]
        == 606,
        "registered fuel",
    )
    return stats


def reader(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.executescript(
        "PRAGMA query_only=ON; PRAGMA cache_size=-8192; PRAGMA temp_store=MEMORY;"
    )
    return db


def finish(brand, fuel, canopy, output):
    check_files(brand, fuel, canopy)
    require(output.is_file() and not output.is_symlink(), "missing stage")
    db = writer(output)
    require(
        db.execute("SELECT * FROM phase").fetchall() == [("staged",)],
        "not a staged atlas",
    )
    db.executescript(
        "PRAGMA journal_mode=MEMORY; PRAGMA secure_delete=ON; BEGIN;" + SCHEMA
    )
    builder = Atlas(db)
    try:
        builder.los_angeles()
        for name in ("pending", "fixes", "outline", "phase"):
            db.execute("DROP TABLE " + name)
        builder.vegas(brand)
        builder.doors(brand)
        builder.stations(fuel, canopy)
        builder.routes(fuel / "routing")
        for sql in INDEXES.split(";"):
            if sql.strip():
                db.execute(sql)
        meta = {
            "schema": 1,
            "epsg": 32611,
            "license": source.LICENSE,
            "brand_manifest_sha256": entrances.MANIFEST,
            "entrances_sha256": DOORS,
            "canopies_sha256": CANOPIES,
            "fuel_manifest_sha256": MANIFEST,
            "routing_manifest_sha256": ROUTES,
            "source_pbf": fuel_source.PINS,
            "la_bounds": [320000, 3712000, 448000, 3808000],
            "vegas_bounds": source.RIDGE,
            "counts": summary(db),
        }
        db.executemany(
            "INSERT INTO metadata VALUES (?,?)",
            [(k, compact(v)) for k, v in meta.items()],
        )
        db.execute("PRAGMA user_version=1")
        stats = verify(db)
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()
    print("Verified", stats, output.stat().st_size, "bytes", peak(), flush=True)


def main():
    entrances.limits()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--brands", type=Path)
    parser.add_argument("--refuel", type=Path)
    parser.add_argument("--canopies", type=Path)
    parser.add_argument("--la-pbf", type=Path)
    mode = parser.add_mutually_exclusive_group()
    for flag in ("check", "stage", "finish"):
        mode.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if args.check:
        db = reader(args.database)
        print(verify(db))
        db.close()
        return
    if args.stage:
        stage_la(args.la_pbf, args.database)
        return
    require(
        all((args.brands, args.refuel, args.canopies)),
        "need brands, refuel and canopies",
    )
    if not args.finish:
        require(args.la_pbf is not None, "need the LA extract")
        check_files(args.brands, args.refuel, args.canopies)
        subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                __spec__.name,
                args.database,
                "--stage",
                "--la-pbf",
                args.la_pbf,
            ],
            check=True,
        )
    finish(args.brands, args.refuel, args.canopies, args.database)


if __name__ == "__main__":
    main()
