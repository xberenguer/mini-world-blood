"""Private, *inferred* two-city passenger-car forecourt ledger.

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 17 python -B -m \
    tools.terrain.refuel.forecourts REFUEL CANOPIES.csv ATLAS.sqlite NEW.json.gz

Offline only. REFUEL includes its original routing/ folder. No writes to those
inputs, no approvals, products, opening decisions, new driveways or lateral
moves. An EV aisle stop is a handoff for review, never a modeled cable reach.
The atlas is a veto layer of known obstructions, not a complete building or
curb survey. Unmarked constraints and geometry outside the extracts remain
unknown. © OpenStreetMap contributors, ODbL 1.0.
"""

import argparse
import csv
import gc
import gzip
import itertools
import json
import math
import os
import sqlite3
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

import shapely as sh

from . import evidence, routing, routing_check, source
from . import routing_graph as road
from . import routing_source as inputs
from . import routing_targets as survey
from .check import array_rows, require

EDITION = "ece219c7402a38175fcdccc7495a310ce8144a7a7a90a1cc10e495ca2a9416fa"
ATLAS_BRAND = "492ebc580afc9f61e7b96b928bd3122c3a70a60ae6b1a1845efc3b14fe48c426"
EXPECTED = {"vegas": (606, 71), "la": (2057, 715)}
DRIVE_THROUGH = {"drive-through", "drive_through"}
OPEN_ROOF = {"roof", "canopy"}
DUPLICATE_M = 2.5
CAR_HALF_WIDTH = 1.0
# Sorting is also the tie breaker for coincident observations, never a claim
# that any one station carries more products than another.
RANK = {
    k: i
    for i, k in enumerate(
        (
            "equipment_lane",
            "canopy",
            "charging_aisle",
            "frontage",
            "charging_area",
            "station_node",
            "canopy_loop",
            "covered_roof",
            "covered_lane",
            "paired_lanes",
            "canopy_edge",
            "charger_aisle",
        )
    )
}


def validate(root, csv_path):
    folder = root / "routing"
    manifest = folder / "manifest.json"
    require(source.digest(manifest) == EDITION, "unknown routing edition")
    info = json.loads(manifest.read_text())
    inputs.validate(root, csv_path)
    for file, expected in {**info["inputs"], **info["sha256"]}.items():
        require(source.digest(folder / file) == expected, "routing checksum " + file)
    return info


def check_atlas(db, manifest):
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA cache_size=-2048")
    db.execute("PRAGMA temp_store=MEMORY")
    meta = {k: json.loads(v) for k, v in db.execute("SELECT * FROM metadata")}
    for key, value in {
        "schema": 1,
        "epsg": 32611,
        "brand_manifest_sha256": ATLAS_BRAND,
        "routing_manifest_sha256": EDITION,
        "fuel_manifest_sha256": inputs.MANIFEST,
        "canopies_sha256": inputs.CANOPIES,
        "source_pbf": manifest["pins"],
    }.items():
        require(meta.get(key) == value, "atlas edition " + key)
    for city in EXPECTED:
        for layer in ("building", "site", "lot", "station"):
            (actual,) = db.execute(
                "SELECT count(*) FROM features WHERE city=? AND layer=?", (city, layer)
            ).fetchone()
            require(actual == meta["counts"][city][layer], "incomplete atlas " + layer)
    return meta


def register(root, city, db):
    objects = {}
    for obj in array_rows(root, "objects"):
        if obj["city"] == city:
            obj["access_class"] = evidence.access(obj["tags"])
            objects[obj["object_id"]] = obj
    sites = {k: v for k, v in objects.items() if v["station_id"] == k}
    totals = Counter(v["kind"] for v in sites.values())
    require(
        totals == dict(zip(("fuel", "charging_station"), EXPECTED[city])), "site counts"
    )
    with (root / "routing/stations.csv").open(encoding="utf8") as f:
        previous = {s["station_id"]: s for s in csv.DictReader(f) if s["city"] == city}
    require(previous.keys() == sites.keys(), "incomplete route ledger")
    rows = db.execute(
        "SELECT osm_id,version,kind,status FROM features "
        "WHERE city=? AND layer='station'",
        (city,),
    )
    require(
        {k: (ver, kind, status) for k, ver, kind, status in rows}
        == {k: (o["version"], o["kind"], o["status"]) for k, o in sites.items()},
        "atlas station mismatch",
    )
    return objects, sites, previous


def open_roof(tags):
    return tags.get("building") in OPEN_ROOF or tags.get("building:part") == "roof"


def solid(tags):
    return tags.get("building", "no") != "no" and not open_roof(tags)


def restricted(tags):
    return road.blocked(tags) or any(
        not road.access(tags, side, True) for side in ("forward", "backward")
    )


class Streets:
    """Even a forbidden street or a link omitted from route search is a
    physical divider. Plan intersection cannot substitute for a shared node.
    """

    def __init__(self, pairs, xy):
        self.nodes = list(pairs)
        self.tree = sh.STRtree([sh.LineString((xy[a], xy[b])) for a, b in self.nodes])

    def crosses(self, arc, segment):
        for j in self.tree.query(segment, predicate="intersects"):
            a, b = self.nodes[j]
            shared = {a, b} & {arc.a, arc.b}
            if (
                len(shared) != 1
                or segment.intersection(self.tree.geometries[j]).geom_type != "Point"
            ):
                return True
        return False


def physical_context(folder, city):
    """Public stubs and the separate LA canopy ways from the pinned extract."""
    from pyproj import Transformer

    transform = Transformer.from_crs(4326, 32611, always_xy=True).transform
    rows, pairs = {}, []
    for row in survey.network(folder, city, b"cr"):
        if row[0] == "c":
            rows["w" + str(row[1])] = row[4]
        else:
            pairs.extend((a, b) for _, a, b in row[4] if a != b)
    need = {n for ns in rows.values() for n in ns} | {n for pair in pairs for n in pair}
    xy = {
        n: transform(x / 1e7, y / 1e7)
        for _, n, x, y, _ in survey.network(folder, city, b"n")
        if n in need
    }
    return Streets(pairs, xy), {
        k: sh.Polygon([xy[n] for n in ns]) for k, ns in rows.items()
    }


class Obstacles:
    """Use actual outlines, including holes. Never repair a ring into access."""

    def __init__(self, rows, streets=None):
        self.streets = streets
        self.meta = []
        shapes = []
        for owner, reason, shape in rows:
            require(not shape.is_empty, "empty obstacle")
            shapes.append(shape if shape.is_valid else shape.envelope)
            self.meta.append((owner, reason))
        self.tree = sh.STRtree(shapes)

    def check(self, uid, shape, radius=CAR_HALF_WIDTH, covered="", through=True):
        reasons = set()
        for i in self.tree.query(shape, predicate="dwithin", distance=radius):
            owner, reason = self.meta[i]
            if owner == uid:
                continue
            # The declared covered way may run under this open roof.
            # Its connected ways may meet the eave, never traverse it.
            if (
                covered
                and owner == ("roof", covered)
                and (through or self.tree.geometries[i].buffer(-0.02).disjoint(shape))
            ):
                continue
            reasons.add(reason)
        return reasons

    def clear_frontage(self, uid, shape, covered=""):
        if self.streets and len(self.streets.tree.query(shape, predicate="intersects")):
            return False
        return not self.check(uid, shape, 0.1, covered)


def masks(db, city, sites, zones, extra, objects):
    roofs = set()
    for uid, kind, key, _, geom in zones:
        if kind == "canopy":
            roofs.add(key)
        yield uid, "other_site", geom
    for key, geom in extra.items():
        yield ("roof", key), "unassigned_roof", geom
    for obj in objects.values():
        if obj["kind"] in {"fuel_pump", "charge_point"}:
            yield None, "equipment_collision", sh.from_wkt(obj["wkt"])
    seen = set()
    for uid, obj in sites.items():
        if solid(obj["tags"]) and obj["geometry"] != "point":
            seen.add(uid)
            yield None, "building", sh.from_wkt(obj["wkt"])
    # The atlas only knows buildings associated with surveyed businesses.
    # Supplement with actual polygons tagged building on unlinked site rows.
    for layer in ("building", "site", "lot"):
        query = (
            "SELECT osm_id,kind,wkt,tags_json FROM features WHERE city=? AND layer=? "
            "AND (wkt LIKE 'POLYGON%' OR wkt LIKE 'MULTIPOLYGON%')"
        )
        for key, kind, wkt, raw in db.execute(query, (city, layer)):
            if key in seen or (layer == "site" and '"building"' not in raw):
                continue
            tags = json.loads(raw)
            if solid(tags) or (layer == "building" and not open_roof(tags)):
                yield None, "building", sh.from_wkt(wkt)
                seen.add(key)
            elif layer == "lot" and key in sites:
                # Same OSM object appears as both site and lot. The station
                # check handles its access and elevated canopy layer once.
                # An unrelated site never gets the benefit of this match.
                yield key, "other_site", sh.from_wkt(wkt)
            elif layer == "lot" and (restricted(tags) or kind == "fuel"):
                yield None, "restricted_lot", sh.from_wkt(wkt)
            elif open_roof(tags) and key not in roofs:
                yield None, "unassigned_roof", sh.from_wkt(wkt)


def axis(line, along, half=2.6):
    """Require a nearly straight full car length, wholly on a surveyed line."""
    if along < half or line.length - along < half or not line.is_simple:
        return None
    a, b = line.interpolate(along - half), line.interpolate(along + half)
    d = a.distance(b)
    if d < 1.99 * half:
        return None
    return (b.x - a.x) / d, (b.y - a.y) / d


def stripe(p, tangent, half, left, right):
    dx, dy = tangent
    return sh.Polygon(
        [
            (p.x + dx * i - dy * j, p.y + dy * i + dx * j)
            for i, j in ((-half, left), (half, left), (half, right), (-half, right))
        ]
    )


def locate(row, line, along, terminal, ref, proof, span, lateral=None):
    """Split one existing way segment. Store the original node order."""
    offsets = [0.0]
    for a, b in itertools.pairwise(line.coords):
        offsets.append(offsets[-1] + math.dist(a, b))
    i = min(len(offsets) - 2, bisect_right(offsets, along) - 1)
    require(
        0 <= i
        and offsets[i] <= along <= offsets[i + 1]
        and offsets[i] < offsets[i + 1],
        "bad split",
    )
    pos = line.interpolate(along)
    return {
        "way": int(row["way_id"][1:]),
        "segment": i,
        "a": row["node_ids"][i],
        "b": row["node_ids"][i + 1],
        "stop": [round(pos.x, 4), round(pos.y, 4)],
        "terminal": terminal,
        "reference": ref,
        "evidence": proof,
        "inside_m": round(span, 3),
        "equipment": "",
        "lateral_m": None if lateral is None else round(lateral, 3),
    }


class SurveyWays:
    """Use the original, more detailed directional-network tags on the seeds."""

    def __init__(self, root, city):
        self.rows = {
            int(o["way_id"][1:]): o
            for o in array_rows(root, "paths")
            if o["city"] == city and o["tags"].get("highway") == "service"
        }
        self.ids = list(self.rows)
        self.lines = {
            wid: sh.LineString(o["points_utm"]) for wid, o in self.rows.items()
        }
        self.tree = sh.STRtree(list(self.lines.values()))
        self.tags = {}
        for _, wid, ver, tags, nodes in survey.network(root / "routing", city, b"s"):
            if wid in self.rows:
                obj = self.rows[wid]
                require(
                    ver == obj["version"] and nodes == obj["node_ids"],
                    "seed way changed",
                )
                self.tags[wid] = tags
        require(self.rows.keys() == self.tags.keys(), "missing seeded way")

    def near(self, geom, metres):
        return sorted(
            self.ids[j]
            for j in self.tree.query(geom, predicate="dwithin", distance=metres)
        )

    def clear(self, wid, strip):
        # Even a rejected or private way can separate evidence from the aisle.
        return not any(other != wid for other in self.near(strip, 0.1))

    def lane(self, wid):
        return self.tags[wid].get("service", "") in {"", "driveway", "fuel"}


def point_handoff(uid, obj, ways, obstacles):
    """An EV bank may face a mapped parking aisle. A fuel pin needs an
    explicitly covered service lane. Never use an arbitrary nearest drive.
    """
    point = sh.from_wkt(obj["wkt"])
    charge = obj["kind"] == "charging_station"
    nearby = ways.near(point, 10.0)
    choices = []
    for wid in nearby:
        tags = ways.tags[wid]
        line = ways.lines[wid]
        if charge:
            if tags.get("service") != "parking_aisle":
                continue
        elif not ways.lane(wid) or tags.get("covered") != "yes":
            continue
        along = line.project(point)
        p = line.interpolate(along)
        distance = p.distance(point)
        if charge:
            # A half aisle plus one stall, never two parking rows.
            if not 3 <= distance <= 9.0:
                continue
        elif distance > 5.5 or not 5.2 <= line.length <= 50:
            continue
        tangent = axis(line, along)
        if not tangent:
            continue
        x, y = tangent
        dx, dy = point.x - p.x, point.y - p.y
        if abs(dx * x + dy * y) > 0.25:
            continue
        side = x * dy - y * dx
        strip = stripe(p, tangent, 1.45, min(0, side) - 0.3, max(0, side) + 0.3)
        if not obstacles.clear_frontage(uid, strip) or not ways.clear(wid, strip):
            continue
        # For an isolated charging pin two plausible rows are a real ambiguity.
        if charge and any(
            i != wid and ways.lines[i].distance(point) < distance + 1.0 for i in nearby
        ):
            continue
        terminal = "charger_aisle" if charge else "covered_lane"
        proof = "parking_aisle_abreast" if charge else "covered_service_abreast"
        target = locate(
            ways.rows[wid],
            line,
            along,
            terminal,
            uid,
            proof,
            0,
            distance,
        )
        if not charge:
            target["covered_m"] = round(line.length, 3)
        choices.append(target)
    if len(choices) == 1 or not charge:
        yield from choices


def loop_handoff(ref, roof, ways):
    """A simple ring sometimes shares one way ID with its approach stem.
    Only a repeated *source node* can define the join. Reject bow ties and
    extra contacts, keep the unsplit way's segment indices and direction.
    """
    for wid in ways.near(roof, 0.0):
        line = ways.lines[wid]
        if line.is_simple or not ways.lane(wid):
            continue
        row = ways.rows[wid]
        nodes = row["node_ids"]
        if len(set(nodes)) != len(nodes) - 1:
            continue
        coords = list(line.coords)
        if nodes.count(nodes[-1]) == 2:
            j = nodes.index(nodes[-1])
            prefix, lo, hi = True, j, len(nodes) - 1
        elif nodes.count(nodes[0]) == 2:
            j = nodes.index(nodes[0], 1)
            prefix, lo, hi = False, 0, j
        else:
            continue
        if hi - lo < 3 or not 0 < j < len(nodes) - 1:
            continue
        ring = sh.LineString(coords[lo : hi + 1])
        stem = sh.LineString(coords[: j + 1] if prefix else coords[j:])
        if (
            not ring.is_ring
            or not stem.is_simple
            or not stem.intersection(ring).equals(sh.Point(coords[j]))
        ):
            continue
        for a, b in survey.runs(ring, roof):
            distance = (a + b) / 2
            tangent = axis(ring, distance)
            if tangent and roof.covers(
                stripe(ring.interpolate(distance), tangent, 2.5, -1.0, 1.0)
            ):
                yield locate(
                    row,
                    line,
                    distance + (stem.length if prefix else 0.0),
                    "canopy_loop",
                    ref,
                    "simple_ring_under_canopy",
                    b - a,
                )


def edge_handoff(uid, ref, roof, host, ways, obstacles):
    """A car-length pass flush along the short end of an elongated roof.

    Exclude ordinary bypass drives along the long side and corner clips. No
    connector is drawn to the roof. Keep these weaker observations in review.
    """
    corners = list(roof.minimum_rotated_rectangle.exterior.coords)
    sides = [(math.dist(a, b), a, b) for a, b in itertools.pairwise(corners)]
    short, long = min(s[0] for s in sides), max(s[0] for s in sides)
    if not 6 <= short <= 20 or long < short * 1.35 or roof.area < short * long * 0.8:
        return
    for length, a, b in sides:
        if length > short * 1.01:
            continue
        middle = sh.Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for wid in ways.near(middle, 2.25):
            line = ways.lines[wid]
            if not ways.lane(wid) or not line.disjoint(roof):
                continue
            along = line.project(middle)
            tangent = axis(line, along, 3)
            if not tangent:
                continue
            ux, uy = tangent
            if abs((b[0] - a[0]) * uy - (b[1] - a[1]) * ux) > 0.14 * length:
                continue
            p = line.interpolate(along)
            side = math.copysign(
                1.0, ux * (roof.centroid.y - p.y) - uy * (roof.centroid.x - p.x)
            )
            if not roof.covers(stripe(p, tangent, 2.6, 2.5 * side, 4.5 * side)):
                continue
            contact = stripe(p, tangent, 2.6, -side, 2.5 * side)
            if host is not None and not host.covers(contact):
                continue
            if not ways.clear(wid, contact) or not obstacles.clear_frontage(
                uid, contact
            ):
                continue
            yield locate(
                ways.rows[wid],
                line,
                along,
                "canopy_edge",
                ref,
                "short_end_parallel",
                0,
                p.distance(roof),
            )


def inside_fuel(uid, items, shape, ways, obstacles):
    """Extra evidence required within a forecourt polygon. For unsigned
    geometry, require two parallel internal drives with a clear common
    5.2 m strip, not two approaches meeting near an entrance.
    """
    lanes = []
    for target in items:
        wid = target["way"]
        if not ways.lane(wid) or target["inside_m"] < 5.5:
            continue
        line = ways.lines[wid]
        p = sh.Point(target["stop"])
        tangent = axis(line, line.project(p))
        if not tangent or not shape.contains(stripe(p, tangent, 2.55, -1.0, 1.0)):
            continue
        if (
            ways.tags[wid].get("covered") == "yes"
            or ways.tags[wid].get("service") == "fuel"
        ):
            yield dict(
                target,
                terminal="covered_lane",
                evidence="tagged_fuel_or_covered_inside",
            )
        elif 6 <= target["inside_m"] <= 32 and line.length <= 55:
            lanes.append((target, p, tangent))
    for target, p, (ux, uy) in lanes:
        wid = target["way"]
        for other, q, (vx, vy) in lanes:
            if other["way"] == wid or abs(ux * vy - uy * vx) > 0.12:
                continue
            dx, dy = q.x - p.x, q.y - p.y
            side = ux * dy - uy * dx
            if not 3.2 <= abs(side) <= 8.5 or abs(dx * ux + dy * uy) > 1.5:
                continue
            span = stripe(p, (ux, uy), 2.6, 0, side)
            if not shape.contains(span) or not obstacles.clear_frontage(uid, span):
                continue
            if not road.directions(ways.tags[other["way"]], True):
                continue
            if any(i not in (wid, other["way"]) for i in ways.near(span, 0.15)):
                continue
            yield dict(
                target,
                terminal="paired_lanes",
                evidence="parallel_internal_drives",
                companion=other["way"],
            )
            break


def independent_roofs(sites, extra, ways, obstacles):
    """Review a covered service drive under a separate, mapped open canopy.

    Require a unique fuel host, tightly bounded point-to-roof gap or actual
    area overlap, a full-width crossing, and no intervening road. Do not
    equate the shop building with either the canopy or the pump island.
    """
    if not extra:
        return
    ids = [k for k, o in sites.items() if o["kind"] == "fuel"]
    shapes = [sh.from_wkt(sites[k]["wkt"]) for k in ids]
    hosts = sh.STRtree(shapes)
    refs = list(extra)
    tree = sh.STRtree(list(extra.values()))
    for wid, tags in ways.tags.items():
        if not ways.lane(wid) or tags.get("covered") != "yes":
            continue
        line = ways.lines[wid]
        for j in sorted(tree.query(line, predicate="intersects")):
            key = refs[j]
            roof = extra[key]
            if not roof.is_valid or not 40 <= roof.area <= 1100:
                continue
            near = hosts.query(roof, predicate="dwithin", distance=22)
            if len(near) != 1:
                continue
            uid, host = ids[near[0]], shapes[near[0]]
            if host.geom_type == "Point":
                if host.distance(roof) > 8:
                    continue
                link = sh.shortest_line(host, roof)
                if not obstacles.clear_frontage(uid, link, key) or not ways.clear(
                    wid, link
                ):
                    continue
            elif (
                solid(sites[uid]["tags"])
                or host.intersection(roof).area < 0.75 * roof.area
            ):
                continue
            for start, end in survey.runs(line, roof):
                along = (start + end) / 2
                tangent = axis(line, along)
                if end - start < 5.5 or not tangent:
                    continue
                p = line.interpolate(along)
                if roof.covers(stripe(p, tangent, 2.6, -1, 1)):
                    yield (
                        uid,
                        dict(
                            locate(
                                ways.rows[wid],
                                line,
                                along,
                                "covered_roof",
                                key,
                                "separate_roof_covered_service",
                                end - start,
                            ),
                            host_gap_m=round(host.distance(roof), 3),
                        ),
                    )


def terminals(root, city, sites, zones, obstacles, extra):
    """Keep original evidence intact. A plain forecourt crossing never qualifies."""
    original = routing.read_gz(root / "routing" / (city + "-targets.json.gz"))
    ways = SurveyWays(root, city)
    result = defaultdict(list)
    roofs = defaultdict(list)
    for uid, category, key, _, geom in zones:
        if category == "canopy":
            roofs[uid].append((key, geom))
    for uid, obj in sites.items():
        items = original.get(uid, [])
        for t in items:
            if t["terminal"] != "forecourt":
                result[uid].append(t)
        if result[uid]:
            continue
        if roofs[uid]:
            host = None
            if obj["geometry"] != "point" and not open_roof(obj["tags"]):
                host = sh.from_wkt(obj["wkt"])
            for key, geom in roofs[uid]:
                for part in sh.get_parts(geom):
                    result[uid].extend(loop_handoff(key, part, ways))
                    result[uid].extend(
                        edge_handoff(uid, key, part, host, ways, obstacles)
                    )
        elif obj["geometry"] == "point":
            result[uid].extend(point_handoff(uid, obj, ways, obstacles))
        elif items and obj["kind"] == "fuel" and not solid(obj["tags"]):
            result[uid].extend(
                inside_fuel(uid, items, sh.from_wkt(obj["wkt"]), ways, obstacles)
            )
    for uid, target in independent_roofs(sites, extra, ways, obstacles):
        if not roofs.get(uid):
            result[uid].append(target)
    return dict(result), set(original)


def uncertain(t):
    if t.get("gate", "no") not in road.NO or t.get("hazard") == "roadworks":
        return True
    if t.get("junction") in {"roundabout", "circular"}:
        return True
    if t.get("service") in DRIVE_THROUGH and "oneway" not in t:
        return True
    if t.get("surface") in {"sand", "mud", "grass", "ground", "dirt"}:
        return True
    if "width" in t:
        try:
            if not float(t["width"]) >= 2.5:
                return True
        except ValueError:
            return True
    return False


class ForecourtGraph(road.Graph):
    """Tighten the existing solver. A blocked arc is removed before search so
    it cannot conceal a longer valid option. No new edge or turn is added.
    """

    def __init__(self, obstacles):
        super().__init__()
        self.obstacles = obstacles
        self.owner = None
        self.covered = None
        self.avoid = None
        self.veto = set()
        self.cache = {}

    def begin(self, uid, covered=None):
        self.owner = uid
        self.covered = covered
        self.veto.clear()
        self.cache.clear()

    def safe(self, arc):
        if arc not in self.cache:
            reasons = set()
            if uncertain(arc.t) or any(
                uncertain(self.controls.get(n, {})) for n in (arc.a, arc.b)
            ):
                reasons.add("uncertain_way")
            segment = sh.LineString((self.xy[arc.a], self.xy[arc.b]))
            covered = self.covered[1] if self.covered else ""
            through = bool(
                self.covered
                and arc.way == self.covered[0]
                and arc.t.get("covered") == "yes"
            )
            reasons.update(
                self.obstacles.check(
                    self.owner, segment, covered=covered, through=through
                )
            )
            if (
                arc.service
                and self.obstacles.streets
                and self.obstacles.streets.crosses(arc, segment)
            ):
                reasons.add("unshared_street")
            self.veto.update(reasons)
            self.cache[arc] = not reasons
        return self.cache[arc]

    def move(self, a, b):
        return (
            a is not self.avoid
            and b is not self.avoid
            and super().move(a, b)
            and self.safe(a)
            and self.safe(b)
        )


def circuit(g, chain, at):
    """Remove only a proven bidirectional common entrance for geometry tests.

    Many lots use the same two-way driveway before and after a one-way
    loop. Require the exact reverse of each approach segment on return,
    a simple interior ring through the stop, and no other point of contact.
    Never remove the driveway from the exported vertices or length.
    """
    nodes = [e.a for e in chain] + [chain[-1].b]
    xy = [g.xy[n] for n in nodes]
    if nodes[1] != nodes[-2]:
        if len(nodes) == len(set(nodes)) and sh.LineString(xy).is_simple:
            return sh.LineString(xy[1:-1])
        return None
    left, right = 1, len(nodes) - 2
    while right - left > 3 and nodes[left + 1] == nodes[right - 1]:
        a, b = chain[left], chain[right - 1]
        if (a.way, a.index, a.d) != (b.way, b.index, -b.d):
            return None
        left, right = left + 1, right - 1
    if not left <= at < right or right - left < 3:
        return None
    loop = sh.LineString(xy[left : right + 1])
    inbound = sh.LineString(xy[: left + 1])
    outbound = sh.LineString(xy[right:])
    join = sh.Point(xy[left])
    if not loop.is_ring or not inbound.is_simple or not outbound.is_simple:
        return None
    if not all(leg.intersection(loop).equals(join) for leg in (inbound, outbound)):
        return None
    if not sh.LineString([xy[0], xy[1], xy[-1]]).is_simple:
        return None
    return loop


def inspect_chain(g, chain, at, target):
    """Reject overlapping circuits, repeated nodes and stops in intersections."""
    if not (
        0 < at < len(chain) - 1
        and not chain[0].service
        and not chain[-1].service
        and all(e.service for e in chain[1:-1])
    ):
        return "street_context"
    if not all(g.move(a, b) for a, b in itertools.pairwise(chain)):
        return "turn"
    nodes = [e.a for e in chain] + [chain[-1].b]
    line = circuit(g, chain, at)
    if line is None:
        return "bad_circuit"
    point = sh.Point(target["stop"])
    along = line.project(point)
    before = sum(e.length for e in chain[1:at]) + point.distance(
        sh.Point(g.xy[chain[at].a])
    )
    after = sum(e.length for e in chain[at + 1 : -1]) + point.distance(
        sh.Point(g.xy[chain[at].b])
    )
    if min(before, after) < 5:
        return "near_mouth"
    if not axis(line, along):
        return "bend_at_stop"
    for n in nodes[1:-1]:
        if math.dist(g.xy[n], target["stop"]) > 2.6:
            continue
        neighbours = {e.a for e in g.before[n]} | {e.b for e in g.after[n]}
        if (
            n in g.mouths
            or len(neighbours) > 2
            or routing.controls(g.controls.get(n, {}))
        ):
            return "junction_at_stop"
    return ""


def solve(g, target, permitted):
    """Try a different portal when the shortest legal legs form a bad
    circuit together. Each retry can only remove one original street arc.
    """
    result, why = g.through(target, permitted)
    if result is None:
        return None, why
    _, chain, at = result
    problem = inspect_chain(g, chain, at, target)
    if not problem:
        return result, set()
    alternatives = []
    if problem == "bad_circuit":
        try:
            for portal in (chain[0], chain[-1]):
                g.avoid = portal
                other, _ = g.through(target, permitted)
                if other and not inspect_chain(g, other[1], other[2], target):
                    alternatives.append(other)
        finally:
            g.avoid = None
    if alternatives:
        return min(
            alternatives, key=lambda alt: (alt[0], tuple(e.key() for e in alt[1]))
        ), set()
    return None, {problem}


def confidence(g, chain, at, target, shapes):
    """High describes a through-lane supported over a full vehicle footprint."""
    kind = target["terminal"]
    if kind not in (
        "canopy",
        "equipment_lane",
        "charging_aisle",
        "charging_area",
        "frontage",
    ):
        return "candidate"
    if kind in ("charging_aisle", "frontage"):
        # Only opposed banks give strong two-sided evidence of the aisle.
        return "high" if kind == "charging_aisle" else "candidate"
    if kind == "charging_area" and chain[at].t.get("service") != "parking_aisle":
        return "candidate"
    p = sh.Point(target["stop"])
    line = circuit(g, chain, at)
    tangent = axis(line, line.project(p))
    if tangent and target["inside_m"] >= 6.0:
        box = stripe(p, tangent, 2.5, -1.0, 1.0)
        if any(s.covers(box) for s in shapes.get(target["reference"], ())):
            return "high"
    return "candidate"


def trace(g, city, uid, objects, items, shapes):
    g.begin(uid)
    permitted = {
        t["way"] for t in items if t["terminal"] in ("equipment_lane", "canopy")
    }
    failures, paths = set(), []
    for t in items:
        require(t["terminal"] in RANK, "unrecognized terminal")
        coverage = (
            (t["way"], t["reference"]) if t["terminal"] == "covered_roof" else None
        )
        if coverage != g.covered:
            failures.update(g.veto)
            g.begin(uid, coverage)
        result, why = solve(g, t, permitted)
        if result is None:
            failures.update(why)
            continue
        _, chain, at = result
        row = routing.route(g, (city, uid), objects, t, result, False)
        # Every hold is binding. Only missing general access is recorded as
        # unresolved permission while assessing geometry in this sidecar.
        stop = set(row["reasons"]) - {"access_unspecified"}
        if stop:
            failures.update(stop)
            continue
        grade = confidence(g, chain, at, t, shapes)
        reasons = set(row["reasons"])
        if grade == "candidate":
            reasons.add("terminal_review")
        # Walk every arc and split with the original RFA1 verifier while
        # the full tag dictionaries are available. Additional terminal
        # classes can only enter that verifier as review-only evidence.
        if t["terminal"] not in routing.PRIORITY:
            require(grade == "candidate", "new terminal must be reviewed")
            row.update(eligibility="review", reasons=sorted(reasons))
        routing_check.replay(g, row, objects, {uid: items})
        row.update(inferred=True, confidence=grade, reasons=sorted(reasons))
        for field in ("city", "eligibility", "ways"):
            del row[field]
        paths.append(row)
    return paths, failures | g.veto


def preference(p):
    t = p["target"]
    return (
        p["confidence"] != "high",
        RANK[t["terminal"]],
        t["lateral_m"] or 0.0,
        -t["inside_m"],
        p["length_m"],
        p["arcs"],
        t["stop"],
        t["equipment"],
    )


def deduplicate(city, paths, targets, failures):
    """A stop claimed by two station IDs stays unassigned, even if one is
    held. Collapse alternative directions, duplicate ways and unit pins at
    the same physical position. Different pump lanes can still survive.
    """
    contacts = [
        (uid, sh.Point(t["stop"])) for uid, rows in targets.items() for t in rows
    ]
    tree = sh.STRtree([p for _, p in contacts])
    winners = defaultdict(list)
    for uid in sorted(paths):
        units = set()
        pump_ways = {p["target"]["way"] for p in paths[uid] if p["target"]["equipment"]}
        for path in sorted(paths[uid], key=preference):
            t = path["target"]
            if t["way"] in pump_ways and not t["equipment"]:
                # The canopy midpoint is not an extra pump between two pins.
                continue
            vertex = path["vertices"][path["stop_index"]]
            x, y = vertex[:2]
            point = sh.Point(x / 100, y / 100)
            if any(
                contacts[j][0] != uid
                for j in tree.query(
                    point, predicate="dwithin", distance=DUPLICATE_M + 0.02
                )
            ):
                failures[uid].add("competing_terminal")
                continue
            if t["equipment"] and t["equipment"] in units:
                continue
            if any(
                math.dist((x, y), other["vertices"][other["stop_index"]][:2])
                <= (500 if t["way"] == other["target"]["way"] else DUPLICATE_M * 100)
                for other in winners[uid]
            ):
                continue
            units.add(t["equipment"])
            path["stop_key"] = f"{city}/{x}/{y}"
            winners[uid].append(path)
    return winners


def compile_city(root, csv_path, db, city):
    folder = root / "routing"
    objects, sites, previous = register(root, city, db)
    zones, _ = survey.zones(city, folder, csv_path, sites)
    streets, extra = physical_context(folder, city)
    for _, kind, key, _, _ in zones:
        if kind == "canopy":
            extra.pop(key, None)
    obstacles = Obstacles(masks(db, city, sites, zones, extra, objects), streets)
    shapes = defaultdict(list)
    for _, _, key, _, shape in zones:
        shapes[key].append(shape)
    targets, contacts = terminals(root, city, sites, zones, obstacles, extra)
    del extra
    graph = ForecourtGraph(obstacles).load(folder, city, targets)
    failures = defaultdict(set)
    holds, eligible = set(), {}
    for uid, obj in sorted(sites.items()):
        issues = routing.issues(obj)
        failures[uid].update(issues)
        if issues - {"access_unspecified"}:
            holds.add(uid)
        elif not targets[uid]:
            failures[uid].add(
                "site_only_no_pump_lane" if uid in contacts else "no_mapped_terminal"
            )
        else:
            eligible[uid], why = trace(graph, city, uid, objects, targets[uid], shapes)
            if not eligible[uid]:
                failures[uid].update(why)
    winners = deduplicate(city, eligible, targets, failures)
    paths, rows = [], []
    for uid, obj in sorted(sites.items()):
        start = len(paths)
        for path in winners[uid]:
            path["index"] = len(paths)
            paths.append(path)
        outcome = "hold" if uid in holds else "unresolved"
        reasons = failures[uid]
        if winners[uid]:
            outcome = winners[uid][0]["confidence"]
            reasons = set(winners[uid][0]["reasons"])
        rows.append(
            {
                "station_id": uid,
                "version": obj["version"],
                "kind": obj["kind"],
                "utm_e": obj["utm_e"],
                "utm_n": obj["utm_n"],
                "registered": int(obj["registered"]),
                "access_class": obj["access_class"],
                "source_outcome": previous[uid]["outcome"],
                "source_reasons": list(
                    filter(None, previous[uid]["reasons"].split("|"))
                ),
                "outcome": outcome,
                "reasons": sorted(reasons),
                "path_indices": list(range(start, len(paths))),
            }
        )
    counts = {
        kind: dict(Counter(r["outcome"] for r in rows if r["kind"] == kind))
        for kind in ("fuel", "charging_station")
    }
    counts["paths"] = dict(Counter(p["confidence"] for p in paths))
    # Preserve route constraints once per original way rather than
    # duplicating them with every terminal sharing the same access road.
    way_rules = {}
    for path in paths:
        for wid, _, _, _, a, _ in path["arcs"]:
            if str(wid) not in way_rules:
                tags = next(e.t for e in graph.after[a] if e.way == wid)
                way_rules[str(wid)] = {
                    k: v for k, v in tags.items() if k not in {"name", "ref"}
                }
    require(
        len({p["stop_key"] for p in paths}) == len(paths), "duplicate physical stop"
    )
    return {"sites": rows, "paths": paths, "counts": counts, "way_rules": way_rules}


def build(root, csv_path, atlas):
    manifest = validate(root, csv_path)
    uri = atlas.resolve(strict=True).as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        meta = check_atlas(db, manifest)
        provenance = {
            "license": manifest["license"],
            "pins": manifest["pins"],
            "survey": inputs.MANIFEST,
            "routing": EDITION,
            "canopies": inputs.CANOPIES,
            "atlas_brand": meta["brand_manifest_sha256"],
            "control": manifest["control"],
        }
        cities = {}
        for city in EXPECTED:
            cities[city] = compile_city(root, csv_path, db, city)
            gc.collect()
    return {
        "schema": "forecourts-1",
        "epsg": 32611,
        "sources": provenance,
        "cities": cities,
    }


def save(path, ledger):
    require(path.name.endswith(".json.gz"), "choose a fresh .json.gz output")
    content = gzip.compress(
        json.dumps(
            ledger,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode(),
        mtime=0,
    )
    with path.open("xb") as out:
        out.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("refuel", "canopies", "atlas", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), "output exists")
    inputs.limits()
    if hasattr(os, "nice"):
        os.nice(max(0, 17 - os.nice(0)))
    result = build(args.refuel, args.canopies, args.atlas)
    save(args.output, result)
    for name, group in result["cities"].items():
        print(name, group["counts"])
    print("Peak KiB", source.memory_check())


if __name__ == "__main__":
    main()
