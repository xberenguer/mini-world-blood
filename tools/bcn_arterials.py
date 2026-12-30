"""Match open roads to BCN3 and build a metadata-only traffic extension.

Numeric geometry © OpenStreetMap contributors, ODbL 1.0. See
docs/BARCELONA-ARTERIALS.md for the survey, replay and limits.
"""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import argparse
import json
from math import dist, hypot, sqrt
import mmap
from pathlib import Path
import struct

from shapely import LineString, Point, Polygon, STRtree, box

from bcn_roads import (BORDER, DIGEST, INNER, OUTER, PBF, POINT, RECORD,
                       append_line, coordinate, style)

ROADS = "e602ea9a5e82913c0f42dcc3011fd5f0169a0d78f4343cd4dac50c24a398cabd"
ARTERIALS = "9b9a69dc9b875ccf78116b0b7841e6973accec5e94ac4fff93de920fdb562d8c"
CLASSES = ("motorway", "trunk", "primary")
HEADER = struct.Struct("<4s7I")
ROUTE = struct.Struct("<HHIBB")
PATH = struct.Struct("<IHHIBB")
COVER = struct.Struct("<HH")


def source(pbf):
    """Read way and node passes separately, avoiding a regional node index."""
    import osmium as osm

    with pbf.open("rb") as f:
        h = sha256()
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
        if h.hexdigest() != DIGEST:
            raise ValueError("Different Catalonia PBF")
    ways = []
    wanted = set()
    kinds = osm.filter.TagFilter(*[("highway", kind) for kind in CLASSES])
    for w in osm.FileProcessor(str(pbf), osm.osm.WAY).with_filter(kinds):
        t = w.tags
        # Require an explicit direction except on motorways, where
        # oneway=yes is implicit. Do not infer a permitted turn.
        direction = t.get("oneway", "yes" if t["highway"] == "motorway" else "")
        if (not t.get("ref") or direction not in ("yes", "true", "1", "-1") or
                t.get("junction") == "roundabout" or not style(t)):
            continue
        if any(t.get(k, "yes") not in ("yes", "permissive", "designated")
               for k in ("access", "motor_vehicle", "motorcar", "vehicle")):
            continue
        nodes = [n.ref for n in w.nodes]
        wanted.update(nodes)
        ways.append((w.id, dict(t), nodes))
    coords = {}
    take = osm.filter.IdFilter(wanted)
    for node in osm.FileProcessor(str(pbf), osm.osm.NODE).with_filter(take):
        x, y = coordinate(node.location)
        if (-234800 < x < 357680 and -183600 < y < 337200):
            coords[node.id] = x, y
    for wid, tags, nodes in ways:
        if len(nodes) >= 2 and all(k in coords for k in nodes):
            yield wid, tags, nodes, [coords[n] for n in nodes]


def records(road):
    """Key by every vertex, direction, width, deck and rank."""
    if (len(road) < 90265312 or road[:4] != b"BCN3" or
            struct.unpack_from("<II", road, 8) != (20854, 90265312) or
            sha256(memoryview(road)[64:90265312]).hexdigest() != ROADS):
        raise ValueError("Different BCN3 roads")
    lookup = {}
    bridges = []
    for tile in range(struct.unpack_from("<I", road, 8)[0]):
        e, n, _, _, _, _, _, at, end, _ = struct.unpack_from("<6i4I", road, 64 + 40 * tile)
        while at < end:
            width, flag, size = RECORD.unpack_from(road, at)
            if flag % 16 <= 1 or (flag % 16 <= 7 and flag >= 144):
                points = struct.iter_unpack("<HH", road[at+4:at+4+4*size])
                pts = tuple((x+e-32768, y+n-32768) for x, y in points)
                if flag % 16 <= 1:
                    lookup[width, flag, pts] = tile, at
                if flag >= 144:
                    bridges.append((LineString(pts), flag // 16, width))
            at += 4 + 4*size
    return lookup, bridges


@dataclass
class Edge:
    wid: int
    tags: dict
    points: tuple
    entry: int
    exit: int
    tile: int
    at: int
    limit: int
    lanes: int
    layer: int
    length: float


def match(ways, outline, roads):
    if sha256(outline).hexdigest() != BORDER:
        raise ValueError("Different Barcelona outline")
    ring = Polygon([(10*x, -10*z) for x, z in json.loads(outline)["ring"]])
    core, outer = [box(*(n*10 for n in bounds)) for bounds in (INNER, OUTER)]
    cuts = core.difference(ring), outer.difference(core)
    found = []
    for wid, t, nodes, coords in ways:
        line = LineString(coords)
        if ring.covers(line):
            continue
        raw = BytesIO()
        for area in cuts:
            if area.intersects(line):
                seg = line if area.covers(line) else line.intersection(area)
                append_line(raw, seg, *style(t), [0, 0])
        raw.seek(0)
        while head := raw.read(4):
            width, flag, count = RECORD.unpack(head)
            pts = tuple(POINT.iter_unpack(raw.read(count * 8)))
            tile, at = roads[width, flag, pts]
            source_node = dict(zip(coords, nodes))
            if t.get("oneway") == "-1":
                pts = tuple(reversed(pts))
            vmax = t.get("maxspeed", "")
            posted = int(vmax) if vmax.isdecimal() else 30
            # Model a free-flow pace below the posted speed. Q3 m/s.
            speed = round(posted * (0.84 if t["highway"] == "motorway" else 0.77) * 8 / 3.6)
            lanes = 2 if int(t.get("lanes", 1)) >= 2 and width >= 63 else 1
            length = LineString(pts).length * 0.1
            found.append(Edge(wid, t, pts, source_node.get(pts[0]), source_node.get(pts[-1]),
                              tile, at, speed, lanes, flag // 16, length))
    if len({e.at for e in found}) != len(found):
        raise ValueError("Duplicate road")
    return found


def straight(a, b):
    # Segments from one surveyed way can also meet at a pack clipping cut.
    if a.wid != b.wid and (a.exit is None or a.exit != b.entry):
        return False
    x, y = a.points[-1]
    dx, dy = x-a.points[-2][0], y-a.points[-2][1]
    ex, ey = b.points[1][0]-x, b.points[1][1]-y
    return dx*ex + dy*ey >= 0.8661 * hypot(dx, dy) * hypot(ex, ey)


def chains(edges):
    starts = defaultdict(list)
    ends = defaultdict(list)
    for i, e in enumerate(edges):
        starts[e.tags["ref"], e.points[0]].append(i)
        ends[e.tags["ref"], e.points[-1]].append(i)
    after = {}
    before = set()
    for key, first in starts.items():
        last = ends[key]
        if len(first) == 1 and len(last) == 1:
            a, b = last[0], first[0]
            if straight(edges[a], edges[b]):
                after[a] = b
                before.add(b)
    # Split a closed loop only once.
    used = set()
    for i in sorted(range(len(edges)), key=lambda i: (i in before, edges[i].at)):
        if i in used:
            continue
        group = []
        while i is not None and i not in used:
            group.append(edges[i])
            used.add(i)
            i = after.get(i)
        yield group


def speeds(group):
    # Limit corner speeds on signed bends as well as the posted maximum.
    # Backward and forward bounds constrain deceleration and acceleration.
    limits = []
    for e in group:
        v = e.limit
        for a, b, c in zip(e.points, e.points[1:], e.points[2:]):
            # Very short survey chords reflect 0.1 m coordinate rounding.
            if min(dist(a, b), dist(b, c)) < 30:
                continue
            cross = abs((b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0]))
            if cross > 0:
                radius = dist(a, b)*dist(b, c)*dist(a, c)/(20*cross)
                v = min(v, max(44, int(8*sqrt(2.5*radius))))
        limits.append(v)
    rates = [limits[0]] + [min(a, b) for a, b in zip(limits, limits[1:])] + [limits[-1]]
    for i in reversed(range(len(group))):
        rates[i] = min(rates[i], int(sqrt(rates[i+1]**2 + 2*1.6*64*group[i].length)))
    for i, e in enumerate(group):
        rates[i+1] = min(rates[i+1], int(sqrt(rates[i]**2 + 2*1.1*64*e.length)))
    return rates


def cover(edge, tree, bridges):
    """Projected distances under a higher carriageway, in decimetres."""
    line = LineString(edge.points)
    spans = []
    for i in tree.query(line, predicate="crosses"):
        other, layer, width = bridges[i]
        if layer <= edge.layer:
            continue
        mask = line.intersection(other.buffer(width*0.5, cap_style="flat"))
        for interval in getattr(mask, "geoms", (mask,)):
            if interval.geom_type == "LineString" and interval.length:
                p = round(line.project(Point(interval.coords[0])))
                q = round(line.project(Point(interval.coords[-1])))
                if p < q:
                    spans.append((p, q))
    return sorted(set(spans))


def encode(groups, bridges):
    tree = STRtree([b[0] for b in bridges])
    routes = bytearray()
    paths = bytearray()
    covers = bytearray()
    for group in groups:
        start = len(paths)//PATH.size
        clock = 0
        rates = speeds(group)
        for i, e in enumerate(group):
            a, b = rates[i], rates[i+1]
            clock += round(16000 * e.length / (a + b))
            paths += PATH.pack(e.at, e.tile, len(covers)//4, clock, a, b)
            for span in cover(e, tree, bridges):
                covers += COVER.pack(*span)
        rank = max(CLASSES.index(e.tags["highway"]) for e in group)
        lanes = min(e.lanes for e in group)
        routes += ROUTE.pack(start, start + len(group), clock, rank, lanes)
    a = HEADER.size
    b = a + len(routes)
    c = b + len(paths)
    header = HEADER.pack(b"BCA1", len(routes)//ROUTE.size, len(paths)//PATH.size,
                         len(covers)//COVER.size, a, b, c, c + len(covers))
    return b"".join((header, routes, paths, covers))


def arterials(root, road):
    lookup, bridges = records(road)
    data = Path(root) / "public" / "data"
    ways = source(Path(root) / "metro" / PBF)
    edges = match(ways, (data / "outline.json").read_bytes(), lookup)
    table = encode(chains(edges), bridges)
    if sha256(table).hexdigest() != ARTERIALS:
        raise ValueError("Different arterial timing or coverage")
    return table


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("pack", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose external output")
    with args.pack.open("rb") as src, mmap.mmap(src.fileno(), 0, access=mmap.ACCESS_READ) as raw:
        table = arterials(args.root, raw)
    print(HEADER.unpack_from(table), sha256(table).hexdigest())
    with args.output.open("xb") as out:
        out.write(table)
