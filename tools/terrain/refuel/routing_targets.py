"""Find stop evidence on the original lanes. No nearest-road snapping."""
from bisect import bisect_right
from collections import defaultdict, Counter
import csv
import gzip
import json
import math
from pathlib import Path
import sys

from . import routing_source as inputs
from .check import array_rows
from .source import PINS

MIN_RUN = 4.0
MAX_OFFSET = 5.5


def network(directory, city, mask):
    with gzip.open(directory/(city+"-network.jsonl.gz"), "rb") as f:
        if json.loads(next(f)) != [city, *PINS[city], inputs.MANIFEST, inputs.DEPTH]:
            raise ValueError("Wrong road snapshot")
        for line in f:
            if line[2] in mask:
                yield json.loads(line)


def roofs_la(directory, stations):
    """Independent canopy only with a unique contained fuel POI or
    full containment by a single mapped fuel site. Never infer by size."""
    import shapely as sh
    from pyproj import Transformer
    xy = Transformer.from_crs(4326, 32611, always_xy=True).transform
    ids = list(stations)
    shapes = [sh.from_wkt(stations[uid]["wkt"]) for uid in ids]
    tree = sh.STRtree(shapes)
    need = {k for _, _, _, _, ns in network(directory, "la", b"c") for k in ns}
    loc = {k: xy(x/1e7, y/1e7) for _, k, x, y, _ in network(directory, "la", b"n") if k in need}
    for _, wid, _, _, ns in network(directory, "la", b"c"):
        p = sh.Polygon([loc[k] for k in ns])
        if not p.is_valid or p.is_empty:
            continue
        candidates = [ids[i] for i in tree.query(p, predicate="intersects")
                      if stations[ids[i]]["kind"] == "fuel" and
                      (p.contains(shapes[i]) if shapes[i].geom_type == "Point" else shapes[i].covers(p))]
        if len(candidates) == 1 and candidates[0] != "w"+str(wid):
            yield candidates[0], "w"+str(wid), "contained_roof", p


def zones(city, directory, canopy, stations):
    import shapely as sh
    extra = defaultdict(list)
    if city == "vegas":
        with canopy.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                extra[r["station"]].append((r["roof_osm"], r["evidence"], sh.from_wkt(r["utm_wkt"])))
    else:
        for uid, key, evidence, roof in roofs_la(directory, stations):
            extra[uid].append((key, evidence, roof))
    output, points = [], {}
    for uid, site in stations.items():
        g = sh.from_wkt(site["wkt"])
        t = site["tags"]
        if g.geom_type == "Point":
            points[int(uid[1:])] = uid
        if site["kind"] == "fuel" and extra.get(uid):
            for key, evidence, roof in extra[uid]:
                output.append((uid, "canopy", key, evidence, roof))
        if g.geom_type not in ("Polygon", "MultiPolygon"):
            continue
        if t.get("building") in ("roof", "canopy") or t.get("building:part") == "roof":
            if not extra.get(uid):
                output.append((uid, "canopy", uid, "tagged_roof", g))
        elif t.get("building", "no") == "no":
            kind = "charging_area" if site["kind"] == "charging_station" else "forecourt"
            output.append((uid, kind, uid, "site_interior", g))
    return output, points


def runs(road, shape):
    """Use continuous interior lengths on an ordered simple line, excluding
    touches, short corner clips, the hole of a multipolygon and edge rides."""
    import shapely as sh
    if not road.is_simple:
        return
    for segment in sh.get_parts(road.intersection(shape)):
        if segment.geom_type != "LineString" or segment.length < MIN_RUN:
            continue
        a, b = sorted(road.project(sh.Point(p)) for p in (segment.coords[0], segment.coords[-1]))
        if abs(b-a-segment.length) > .001:
            continue
        if shape.contains(road.interpolate((a+b)/2)):
            yield a, b


def aisle_runs(road, shape, side=0):
    """Measure a frontage interval on a straight, mapped parking aisle.

    Paired requires full strips 5 to 7 m either side for at least 5 m.
    A single side needs at least 9 m of continuous bank, with a clear
    carriageway strip, recorded separately as an exterior approach.
    """
    import shapely as sh
    extent = 9.05 if side else 5.05
    inner = 4.5 if side else 5
    sides = (side,) if side else (-1, 1)
    start = 0.
    for p, q in zip(road.coords, list(road.coords)[1:]):
        length = math.dist(p, q)
        base = start
        start += length
        if length < extent:
            continue
        u, v = (q[0]-p[0])/length, (q[1]-p[1])/length

        def point(d, side):
            return p[0]+u*d-v*side, p[1]+v*d+u*side

        spans = [(0., length)]
        offsets = [0] + ([1.8*side] if side else []) + [s*x for s in sides for x in (inner, 7)]
        for off in offsets:
            line = sh.LineString([point(0, off), point(length, off)])
            if abs(off) >= inner:
                overlap = list(runs(line, shape))
            else:
                # Trim away any bridge between rows, including corner clips.
                overlap = [(line.project(sh.Point(seg.coords[0])), line.project(sh.Point(seg.coords[-1])))
                           for seg in sh.get_parts(line.difference(shape)) if seg.length >= extent]
            spans = [(max(a, c), min(b, d)) for a, b in spans for c, d in overlap
                     if min(b, d)-max(a, c) >= extent]
            if not spans:
                break
        for a, b in spans:
            a, b = a+.02, b-.02
            if not shape.disjoint(sh.LineString([point(a, 0), point(b, 0)])):
                continue
            if side and not shape.disjoint(sh.Polygon([point(a, 0), point(b, 0),
                                                       point(b, 1.8*side), point(a, 1.8*side)])):
                continue
            if all(shape.covers(sh.Polygon([point(a, inner*s), point(b, inner*s),
                                            point(b, 7*s), point(a, 7*s)])) for s in sides):
                yield base+a, base+b


def targets(city, root, canopy, directory):
    import shapely as sh
    stations = {}
    equipment = defaultdict(list)
    for r in array_rows(root, "objects"):
        if r["city"] != city:
            continue
        if r["station_id"] == r["object_id"]:
            stations[r["station_id"]] = r
        elif (r["station_id"] and r["kind"] in ("fuel_pump", "charge_point")
              and r["geometry"] == "point" and not r["holds"]):
            equipment[r["station_id"]].append((r["object_id"], sh.from_wkt(r["wkt"])))
    regions, points = zones(city, directory, canopy, stations)
    tree = sh.STRtree([item[-1] for item in regions])
    candidates = defaultdict(list)
    for w in array_rows(root, "paths"):
        if w["city"] != city or w["tags"].get("highway") != "service":
            continue
        pts = w["points_utm"]
        path = sh.LineString(pts)
        if not path.length:
            continue
        offsets = [0.]
        for p, q in zip(pts, pts[1:]):
            offsets.append(offsets[-1]+math.dist(p, q))

        def record(uid, at, category, ref, proof, length=0, unit="", offset=None):
            i = min(len(pts)-2, bisect_right(offsets, at)-1)
            if i < 0 or offsets[i+1] <= offsets[i]:
                return
            point = path.interpolate(at)
            candidates[uid].append(dict(way=int(w["way_id"][1:]), segment=i,
                a=w["node_ids"][i], b=w["node_ids"][i+1], stop=[round(point.x, 4), round(point.y, 4)],
                terminal=category, reference=ref, evidence=proof, inside_m=round(length, 3),
                equipment=unit, lateral_m=round(offset, 3) if offset is not None else None))

        for i, nid in enumerate(w["node_ids"]):
            if nid in points:
                uid = points[nid]
                record(uid, offsets[i], "station_node", uid, "shared_station_node")
        for idx in sorted(tree.query(path, predicate="dwithin", distance=5)):
            uid, category, ref, proof, poly = regions[idx]
            spans = list(runs(path, poly))
            if (not spans and category == "charging_area" and path.is_simple
                    and w["tags"].get("service") == "parking_aisle"):
                paired = list(aisle_runs(path, poly))
                for a, b in paired:
                    record(uid, (a+b)/2, "charging_aisle", ref, "opposed_charging_rows", b-a)
                if not paired:
                    for side, proof in ((1, "left_bank"), (-1, "right_bank")):
                        for a, b in aisle_runs(path, poly, side):
                            record(uid, (a+b)/2, "frontage", ref, proof, b-a)
            for a, b in spans:
                # Targets are on the surveyed centerline, never at the post.
                # The same lot alone cannot establish a pump/plug approach.
                for unit, point in equipment.get(uid, ()):
                    along = path.project(point)
                    d = point.distance(path)
                    if (d <= MAX_OFFSET and a+1.5 <= along <= b-1.5 and poly.covers(point)
                            and poly.contains(path.interpolate(along))
                            and (category != "forecourt" or w["tags"].get("service") == "fuel")):
                        record(uid, along, "equipment_lane", ref, proof, b-a, unit, d)
                record(uid, (a+b)/2, category, ref, proof, b-a)
    return candidates


def run(city, root, canopy, directory):
    inputs.validate(root, canopy)
    found = targets(city, root, canopy, directory)
    path = directory/(city+"-targets.json.gz")
    with gzip.GzipFile(filename=str(path), mode="wb", mtime=0) as out:
        out.write(json.dumps(found, separators=(",", ":"), sort_keys=True).encode())
    print(city, len(found), "site contacts",
          Counter(u for group in found.values() for u in {r["terminal"] for r in group}),
          inputs.source.memory_check(), "peak KiB")


if __name__ == "__main__":
    inputs.limits()
    run(sys.argv[1], *map(Path, sys.argv[2:]))
