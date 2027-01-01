"""Audit explicit entrances on registered Vegas business outlines, offline.

python -B -m tools.terrain.brands.entrances NEVADA_PBF BRANDS [--check]
© OpenStreetMap contributors, ODbL 1.0. Never snap doors to walls or paths.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from . import source

MANIFEST = "492ebc580afc9f61e7b96b928bd3122c3a70a60ae6b1a1845efc3b14fe48c426"
HEAD = [
    "building_id",
    "door_id",
    "kind",
    "access",
    "world_x",
    "world_y",
    "utm_e",
    "utm_n",
    "label",
    "evidence",
    "eligibility",
    "hold_reasons",
    "access_class",
    "path_status",
    "path_ids",
    "exterior_path_ids",
    "path_eligibility",
    "trip_eligibility",
    "business_site_ids",
    "site_ids",
    "scopes",
    "ring",
    "boundary_way_ids",
    "building_version",
    "door_version",
    "building_access",
    "entrance",
    "door",
    "foot",
    "level",
    "layer",
    "wheelchair",
    "exit",
    "automatic_door",
    "name",
    "ref",
    "unit",
    "label_source",
    "fixme",
    "lon",
    "lat",
    "source_stamp",
    "url",
    "path_edges",
]
WALK = {"footway", "path", "pedestrian", "steps"}
POSITIVE = {"public", "customers"}
KEEP = {
    "highway",
    "footway",
    "pedestrian",
    "steps",
    "indoor",
    "level",
    "level:ref",
    "layer",
    "bridge",
    "tunnel",
    "surface",
    "width",
    "crossing",
    "sidewalk",
    "incline",
    "conveying",
    "wheelchair",
    "lit",
    "covered",
    "name",
    "ref",
    "access",
    "foot",
    "oneway",
    "entrance",
    "exit",
    "door",
    "barrier",
    "locked",
    "opening_hours",
    "construction",
    "disused",
    "abandoned",
    "demolished",
    "private",
    "seasonal",
    "conditional",
    "service",
    "area",
    "fixme",
    "location",
    "ford",
    "fee",
    "membership",
    "noexit",
    "emergency",
}


def limits():
    source.limit()
    for key in ("INPUT", "OSMDATA", "WORK"):
        os.environ["OSMIUM_MAX_" + key + "_QUEUE_SIZE"] = "2"
    if sys.platform == "linux":
        import resource

        old, hard = resource.getrlimit(resource.RLIMIT_AS)
        resource.setrlimit(resource.RLIMIT_AS, (min(old, 480_000_000), hard))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(folder, name):
    with (folder / name).open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def registry(folder):
    path = folder / "manifest.json"
    require(source.digest(path) == MANIFEST, "unrecognized brand register")
    meta = json.loads(path.read_text())
    for file in ("buildings.csv", "sites.csv"):
        require(source.digest(folder / file) == meta["sha256"][file], "wrong " + file)
    hosts = {
        h["building_id"]: h for h in rows(folder, "buildings.csv") if h["site_ids"]
    }
    occupants = defaultdict(list)
    businesses = defaultdict(list)
    for s in rows(folder, "sites.csv"):
        b = s["building_id"]
        if b:
            occupants[b].append(s["site_id"])
            if s["role"] == "business" and not s["lifecycle"]:
                businesses[b].append(s["site_id"])
    require(
        len(hosts) == meta["associated_buildings"] and set(occupants) == set(hosts),
        "missing associated building",
    )
    boundaries = defaultdict(list)
    for key, h in hosts.items():
        require(sorted(occupants[key]) == h["site_ids"].split("|"), "stale occupants")
        parts = h["members"].split("|") if key.startswith("r") else [key + ":outer"]
        for part in parts:
            wid, role = part.split(":")
            require(
                wid.startswith("w") and role in ("inner", "outer"),
                "unregistered boundary",
            )
            boundaries[int(wid[1:])].append((key, role))
    return hosts, businesses, boundaries


def door_kind(t):
    ent = t.get("entrance")
    if ent == "no":
        return ""
    if ent:
        return "entrance" if ent == "yes" else ent
    if t.get("building") == "entrance":
        return "legacy_entrance"
    if t.get("emergency") == "exit":
        return "emergency"
    if t.get("door") == "loading_dock":
        return "loading_dock"
    if (
        t.get("door", "no") != "no"
        or t.get("indoor") == "door"
        or t.get("barrier") == "door"
    ):
        return "door"
    return ""


def subset(obj):
    return {k: v for k, v in obj.tags if k in KEEP or k.split(":")[0] in KEEP}


def collect(pbf, hosts, boundaries):
    """Use source node membership on real component ways, including holes."""
    import osmium as osm

    pool = osm.io.ThreadPool(1)
    with osm.io.Reader(pbf, osm.osm.NOTHING, thread_pool=pool) as f:
        require(
            f.header().get("osmosis_replication_timestamp") == source.STAMP,
            "wrong edition",
        )

    def scan(kind, filt=None):
        reader = osm.FileProcessor(pbf, kind, thread_pool=pool)
        return reader if filt is None else reader.with_filter(filt)

    positions = defaultdict(list)
    seen = set()
    for w in scan(osm.osm.WAY, osm.filter.IdFilter(boundaries)):
        seen.add(w.id)
        for key, role in boundaries[w.id]:
            if key.startswith("w"):
                require(
                    w.version == int(hosts[key]["version"]), "building version mismatch"
                )
            for n in {ref.ref for ref in w.nodes}:
                positions[n].append((key, role, w.id))
    require(seen == set(boundaries), "missing boundary ways")
    doors, matches, excluded = {}, defaultdict(list), []
    keys = ("entrance", "door", "building", "indoor", "emergency", "barrier")
    for n in scan(osm.osm.NODE, osm.filter.KeyFilter(*keys)):
        if n.id not in positions:
            continue
        tags = dict(n.tags)
        if tags.get("entrance") == "no":
            excluded.append(n.id)
        if not door_kind(tags):
            continue
        doors[n.id] = (n.version, n.location.lon, n.location.lat, tags)
        for key, role, wid in positions[n.id]:
            matches[key, n.id].append((role, wid))
    del positions
    edges, need, neighbors = defaultdict(list), set(), {}
    for w in scan(osm.osm.WAY, osm.filter.KeyFilter("highway", "indoor")):
        if not w.tags.get("highway") and w.tags.get("indoor") != "corridor":
            continue
        for i, ref in enumerate(w.nodes):
            if ref.ref not in doors:
                continue
            for j in (i - 1, i + 1):
                if not 0 <= j < len(w.nodes):
                    continue
                adjacent = w.nodes[j].ref
                edges[ref.ref].append(
                    (w.id, w.version, min(i, j), j - i, adjacent, subset(w))
                )
                need.add(adjacent)
    # OSM node IDs are sparse. No dense ID bitmap or statewide location index.
    if need:
        for n in scan(osm.osm.NODE):
            if n.id in need:
                neighbors[n.id] = (n.location.lon, n.location.lat, subset(n))
                need.remove(n.id)
                if not need:
                    break
    require(not need, "missing neighboring node")
    return doors, matches, edges, neighbors, excluded


def permission(t):
    """Do not treat an entrance type or a footway class as access evidence."""
    values = {t[k] for k in ("access", "foot") if t.get(k)}
    for item in (
        "no",
        "private",
        "staff",
        "employees",
        "permit",
        "restricted",
        "delivery",
    ):
        if item in values:
            return item
    if values - {"yes", "public", "customers", "permissive", "designated"}:
        return "other"
    if "customers" in values:
        return "customers"
    if "permissive" in values:
        return "permissive"
    return "public" if values & {"yes", "public"} else "unknown"


def holds(t):
    why = set()
    if t.get("level", "0") != "0" or t.get("layer", "0") != "0":
        why.add("level_review")
    if any(
        t.get(k, "no") not in ("no", "false", "0")
        for k in (
            "locked",
            "construction",
            "disused",
            "demolished",
            "abandoned",
            "seasonal",
            "private",
            "membership",
            "bridge",
            "tunnel",
            "ford",
            "fee",
        )
    ):
        why.add("restricted_or_grade")
    if t.get("barrier", "no") not in ("no", "entrance", "door"):
        why.add("barrier")
    if any("conditional" in k for k in t) or t.get("opening_hours") not in (
        None,
        "24/7",
    ):
        why.add("conditional_or_hours")
    if t.get("fixme"):
        why.add("source_review")
    if t.get("exit") == "only" or t.get("entrance") in ("exit", "emergency", "no"):
        why.add("exit_or_no_entry")
    return why


def classify(t, host, roles, shared):
    kind = door_kind(t)
    perm = permission(t)
    why = holds(t)
    if perm not in POSITIVE:
        why.add("access_" + perm)
    if kind not in {"entrance", "main", "secondary", "shop", "legacy_entrance"}:
        why.add("use_" + kind)
    if shared:
        why.add("shared_boundary")
    if roles != {"outer"}:
        why.add("inner_boundary")
    if host["level"] not in ("", "0"):
        why.add("building_level")
    if host["access"] not in ("", "public", "yes", "customers"):
        why.add("building_access")
    if host["access"] == "customers" and perm == "public":
        perm = "customers"
    if t.get("noexit") == "yes":
        why.add("noexit_review")
    return ("hold" if why else perm), sorted(why)


def path_edge(edge, shape, pt, adjacent, xy):
    """The first original edge touching a door, never a nearest path."""
    import shapely as sh

    wid, version, index, direction, nid, t = edge
    lon, lat, other = adjacent
    end = [round(x, 4) for x in xy(lon, lat)]
    line = sh.LineString([pt, end])
    if line.length == 0:
        side = "collapsed"
    elif shape.boundary.covers(line):
        side = "boundary"
    elif shape.covers(line):
        side = "interior"
    elif shape.intersection(line).equals(sh.Point(pt)):
        side = "exterior"
    else:
        side = "crosses_or_touches"
    why = holds(t) | holds(other)
    if side != "exterior":
        why.add(side)
    if t.get("highway") not in WALK or t.get("area") == "yes":
        why.add("not_walking_line")
    if t.get("indoor", "no") != "no" or other.get("indoor", "no") != "no":
        why.add("indoor")
    if t.get("oneway:foot", t.get("oneway", "no")) not in ("no", "0", "false") or any(
        k in t for k in ("foot:forward", "foot:backward", "conveying")
    ):
        why.add("direction_review")
    perm, endperm = permission(t), permission(other)
    if perm not in POSITIVE:
        why.add("path_" + perm)
    if endperm not in POSITIVE | {"unknown"}:
        why.add("adjacent_" + endperm)
    if endperm == "customers" and perm == "public":
        perm = "customers"
    wx, wy = source.world(lon, lat)
    return {
        "way_id": "w" + str(wid),
        "version": version,
        "segment": index,
        "outward": direction,
        "adjacent_id": "n" + str(nid),
        "adjacent_utm": end,
        "adjacent_world": [round(wx, 8), round(wy, 8)],
        "side": side,
        "tags": t,
        "adjacent_tags": other,
        "eligibility": "hold" if why else perm,
        "reasons": sorted(why),
    }


def ids(values):
    return "|".join(sorted(set(values)))


def audit(hosts, businesses, collected):
    import shapely as sh
    from pyproj import Transformer

    xy = Transformer.from_crs(4326, 32611, always_xy=True).transform
    doors, matches, edges, neighbors, _ = collected
    multiplicity = Counter(n for _, n in matches)
    polygons = {}
    output = []
    for (b, nid), memberships in sorted(matches.items()):
        h = hosts[b]
        if b not in polygons:
            polygons[b] = sh.from_wkt(h["wkt"])
        shape = polygons[b]
        version, lon, lat, t = doors[nid]
        pt = [round(x, 4) for x in xy(lon, lat)]
        x, y = source.world(lon, lat)
        roles = {role for role, _ in memberships}
        rings = (
            [poly.exterior for poly in sh.get_parts(shape)]
            if roles == {"outer"}
            else [ring for poly in sh.get_parts(shape) for ring in poly.interiors]
        )
        require(
            any(tuple(pt) in ring.coords for ring in rings),
            "door absent from registered wall " + b,
        )
        eligibility, why = classify(t, h, roles, multiplicity[nid] > 1)
        paths = [
            path_edge(e, shape, pt, neighbors[e[4]], xy)
            for e in sorted(edges.get(nid, ()), key=lambda e: e[:5])
        ]
        outside = [e for e in paths if e["side"] == "exterior"]
        perms = {e["eligibility"] for e in outside}
        path_perm = (
            "public"
            if "public" in perms
            else "customers"
            if "customers" in perms
            else "hold"
        )
        trip = "hold"
        if eligibility in POSITIVE and path_perm in POSITIVE and businesses.get(b):
            trip = "customers" if "customers" in (eligibility, path_perm) else "public"
        label = next((k for k in ("name", "ref") if t.get(k)), "")
        proof = [
            k + "=" + t[k]
            for k in (
                "entrance",
                "door",
                "building",
                "indoor",
                "barrier",
                "emergency",
                "access",
                "foot",
                "exit",
                "amenity",
            )
            if k in t
        ]
        record = {
            "building_id": b,
            "door_id": "n" + str(nid),
            "kind": door_kind(t),
            "access": t.get("access", "unknown"),
            "access_class": permission(t),
            "world_x": round(x, 8),
            "world_y": round(y, 8),
            "utm_e": pt[0],
            "utm_n": pt[1],
            "label": t.get(label, ""),
            "label_source": label,
            "evidence": "|".join(proof),
            "eligibility": eligibility,
            "hold_reasons": ids(why),
            "path_status": "exterior"
            if outside
            else "no_exterior"
            if paths
            else "none",
            "path_ids": ids(p["way_id"] for p in paths),
            "exterior_path_ids": ids(p["way_id"] for p in outside),
            "path_eligibility": path_perm,
            "trip_eligibility": trip,
            "business_site_ids": ids(businesses.get(b, ())),
            "site_ids": h["site_ids"],
            "scopes": h["scopes"],
            "ring": ids(roles),
            "boundary_way_ids": ids("w" + str(wid) for _, wid in memberships),
            "building_version": h["version"],
            "door_version": version,
            "building_access": h["access"],
            "unit": t.get("addr:unit", ""),
            "lon": lon,
            "lat": lat,
            "source_stamp": source.STAMP,
            "url": "https://www.openstreetmap.org/node/" + str(nid),
            "path_edges": json.dumps(
                paths, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ),
        }
        for key in (
            "entrance",
            "door",
            "foot",
            "level",
            "layer",
            "wheelchair",
            "exit",
            "automatic_door",
            "name",
            "ref",
            "fixme",
        ):
            record[key] = t.get(key, "")
        require(set(record) == set(HEAD), "schema drift")
        output.append(record)
    return output


def verify(data, hosts, matches):
    seen = set()
    for r in data:
        key = r["building_id"], int(r["door_id"][1:])
        require(key in matches and key not in seen, "unknown or duplicate door key")
        seen.add(key)
        require(r["site_ids"] == hosts[key[0]]["site_ids"], "occupant mismatch")
        require(r["entrance"] != "no" and r["kind"], "negative entrance")
        require(
            math.dist((r["world_x"], r["world_y"]), source.world(r["lon"], r["lat"]))
            < 1e-7,
            "projection mismatch",
        )
        if r["eligibility"] != "hold":
            require(
                r["access_class"] in POSITIVE
                and not r["hold_reasons"]
                and r["kind"]
                in {"entrance", "main", "shop", "secondary", "legacy_entrance"}
                and r["ring"] == "outer",
                "unproven entrance",
            )
        segments = json.loads(r["path_edges"])
        require(r["path_ids"] == ids(e["way_id"] for e in segments), "path join")
        for edge in segments:
            if edge["eligibility"] in POSITIVE:
                require(
                    edge["side"] == "exterior"
                    and permission(edge["tags"]) in POSITIVE
                    and edge["tags"]["highway"] in WALK
                    and not edge["reasons"],
                    "unproven path",
                )
        if r["trip_eligibility"] != "hold":
            require(
                r["eligibility"] in POSITIVE
                and r["business_site_ids"]
                and any(e["eligibility"] in POSITIVE for e in segments),
                "unverified trip",
            )
    require(seen == set(matches), "lost link")


def render_csv(data):
    output = io.StringIO(newline="")
    out = csv.DictWriter(output, HEAD, lineterminator="\n")
    out.writeheader()
    out.writerows(data)
    payload = output.getvalue()
    require(
        len(list(csv.DictReader(io.StringIO(payload)))) == len(data),
        "CSV round-trip failure",
    )
    return payload.encode("utf8")


def note(data, hosts, businesses, excluded, payload):
    business = [r for r in data if r["business_site_ids"]]
    buildings = {r["building_id"] for r in data}
    tally = Counter(r["eligibility"] for r in data)
    paths = Counter(r["path_status"] for r in data)
    trips = Counter(r["trip_eligibility"] for r in data)
    eligible = [
        r
        for r in data
        if r["eligibility"] in POSITIVE and r["path_status"] == "exterior"
    ]
    by_kind = Counter(r["kind"] for r in data)
    by_access = Counter(r["access"] for r in data)
    combined = sum(r["path_eligibility"] in POSITIVE for r in data)
    out = [
        "# Vegas business entrances and first path segments",
        "",
        (
            f"**{len(data)} building-door pairs on {len(buildings)} of {len(hosts):,} linked footprints.** "
            f"There are {len({r['door_id'] for r in data})} distinct entrance or door nodes. "
            "The same node may lie on two buildings. Both links remain held. "
            f"{len(hosts) - len(buildings):,} footprints have no explicit on-boundary door. "
            "A missing door is a data gap."
        ),
        "",
        (
            f"Filter nonempty `business_site_ids` for {len(business)} pairs on "
            f"{len({r['building_id'] for r in business})} of {len(businesses):,} footprints with at least one "
            "business-role record without a lifecycle flag. Other linked buildings remain visible for "
            "shipping, warehouses, devices, label-only and other contexts. Candidate-only buildings are excluded."
        ),
        "",
        "| Measure | Building-door pairs |",
        "| --- | ---: |",
        f"| Public door | {tally['public']} |",
        f"| Customer door | {tally['customers']} |",
        f"| Door held | {tally['hold']} |",
        f"| Exterior shared segment | {paths['exterior']} |",
        f"| Attached ways without exterior segment | {paths['no_exterior']} |",
        f"| No shared way | {paths['none']} |",
        f"| Explicit public or customer path access alone | {combined} |",
        f"| Eligible door with exterior geometry | {len(eligible)} |",
        f"| Eligible door and explicit exterior walking permission together | {trips['public'] + trips['customers']} |",
        "",
        "## Integration",
        "",
        (
            "Use the unique pair `building_id,door_id`. IDs have OSM type prefixes. Join to buildings.csv "
            "on building_id. The site lists describe building occupants only. A shared mall door has no "
            "automatic store assignment. Look up identity, scope and holds separately in sites.csv. "
            "Do not use an occupant's point, address or brand to place or name a door."
        ),
        "",
        (
            "Use `eligibility` for the door itself. Only explicit public or customer access can qualify. "
            "Hold includes unknown, permissive, permit, private, denied, shared boundary, interior or "
            "non-ground evidence, service, loading dock, emergency and exit-only cases. "
            "Missing values stay unknown even for a main entrance. Opening state, staff assignment, "
            "hours and accessibility cannot be inferred. Check hold_reasons before considering any exception."
        ),
        "",
        (
            "Use `trip_eligibility` for the intersection of a business occupant, door permission and a "
            "shared exterior walking segment with explicit permission. **No complete trip is authorized "
            "by this snapshot.** A connection establishes only the first adjacent segment. Full pedestrian "
            "continuity, direction, crossings, the particular tenant and the schedule need separate evidence."
        ),
        "",
        (
            "* `kind` keeps the original entrance class. Generic yes becomes entrance. Explicit door-only "
            "nodes retain their door type in door. access is the literal general tag or unknown. "
            "access_class accounts for explicit foot restrictions. evidence keeps the supporting tags. "
            "label uses the door name then ref, otherwise blank. Unit, fixme and exit tags remain separate."
        ),
        (
            "* `world_x,world_y` use the same native Vegas projector as the brand survey. UTM easting and "
            "northing are EPSG 32611 metres. Membership requires the identical OSM node in an original "
            "boundary way and its projected vertex in the registered polygon ring at export precision. "
            "No distance threshold, snapping or inserted doors. boundary_way_ids and ring identify the proof."
        ),
        (
            "* `path_ids` lists shared highway and corridor ways, including indoor and service evidence. "
            "exterior_path_ids requires the complete first segment to intersect the building only at the door. "
            "path_status describes this geometry. path_eligibility additionally requires a walking line with "
            "explicit access and no conflicting controls. Unknown path access is held even on a footway."
        ),
        (
            "* `path_edges` is a JSON array. Each element has the way ID, version, zero-based source segment, "
            "adjacent node ID, world and UTM coordinate pairs, selected tags on both objects, side, eligibility "
            "and reasons. outward is +1 if source node order runs from the door to the neighbor and −1 otherwise. "
            "It records geometry only. Directional restrictions need review. Other list columns use vertical bars."
        ),
        "",
        "## Coverage checks",
        "",
        "Door classes include "
        + ", ".join(f"{k} {v}" for k, v in sorted(by_kind.items()))
        + ".",
        "",
        "Raw general access includes "
        + ", ".join(f"{k} {v}" for k, v in sorted(by_access.items()))
        + ".",
        "",
        "Exterior geometry at eligible doors still requiring path permission review follows.",
        "",
        "| Building | Door | Door permission | Exterior ways |",
        "| --- | --- | --- | --- |",
    ]
    for r in eligible:
        out.append(
            f"| {r['building_id']} | {r['door_id']} | {r['eligibility']} | "
            f"{r['exterior_path_ids'].replace('|', ', ')} |"
        )
    out.extend(
        [
            "",
            "Explicit entrance=no exclusions include "
            + ", ".join("n" + str(k) for k in sorted(excluded))
            + ".",
            "",
            "## Reproduce",
            "",
            (
                "Run from the project root with the existing survey Python environment. "
                "The directory must contain the matching brand manifest, buildings.csv and sites.csv. "
                "Omit --check to regenerate only entrances.csv and entrances.md."
            ),
            "",
            "```sh",
            'python -B -m tools.terrain.brands.entrances "$NEVADA_PBF" "$BRANDS" --check',
            "```",
            "",
            (
                "The audit verifies input hashes, boundary members, occupant IDs, projected vertices, unique "
                "pairs, decision conditions and CSV round trip. Check mode compares both complete output files."
            ),
            "",
            f"Survey epoch {source.STAMP}. Map data {source.LICENSE}.",
            "",
            f"* Nevada PBF SHA-256 `{source.SHA}`",
            f"* Brand manifest SHA-256 `{MANIFEST}`",
            f"* Entrance CSV SHA-256 `{hashlib.sha256(payload).hexdigest()}`",
            "",
        ]
    )
    return "\n".join(out).encode("utf8")


def run(pbf, folder, check):
    source.verify(pbf)
    hosts, businesses, boundaries = registry(folder)
    collected = collect(pbf, hosts, boundaries)
    data = audit(hosts, businesses, collected)
    verify(data, hosts, collected[1])
    payload = render_csv(data)
    report = note(data, hosts, businesses, collected[-1], payload)
    for name, content in (("entrances.csv", payload), ("entrances.md", report)):
        path = folder / name
        if check:
            require(path.read_bytes() == content, "stale " + name)
        else:
            require(not path.is_symlink(), "unexpected symlink")
            path.write_bytes(content)
    print(
        "Verified" if check else "Wrote",
        len(data),
        "pairs",
        len(collected[0]),
        "doors",
        Counter(r["eligibility"] for r in data),
    )
    if sys.platform == "linux":
        import resource

        print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "peak KiB")


if __name__ == "__main__":
    limits()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("brands", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run(args.pbf, args.brands, args.check)
