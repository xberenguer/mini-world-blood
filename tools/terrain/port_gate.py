"""Reproduce Pier 400's public road links, covered gate lanes and clearance checks."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path

import shapely as sh
from shapely.affinity import affine_transform
from shapely.ops import substring

if __package__:
    from . import harbor_osm, port_rail, port_traffic
else:
    import harbor_osm
    import port_rail
    import port_traffic


SOURCE = Path(__file__).resolve().parents[2] / "src/portgatemap.blood"
DIGEST = "976cbabaa734be3b1eb6b10e3e6de583ec232b6b5de5c77d522ec67c3dfa9c0d"
LINKS = (173685731, 706510448, 706513497, 706519574,
         706519575, 808990400, 1014472530, 706519596, 706521851, 706521855,
         706521858, 706521860, 1178102887, 706523220)
APPROACH = (706508775, 706510444, 706519588, 706515859, 706521417, 173685717, 458942802)
NORTH = 11
SOUTH = 10
TURN = (559.1, 578.15)


def survey(path):
    data = json.loads(path.read_text())["elements"]
    rows = {}
    shapes = {}
    before, after = defaultdict(list), defaultdict(list)
    for item in data:
        if item["type"] != "way" or "highway" not in item.get("tags", {}):
            continue
        k = item["id"]
        rows[k] = item
        shapes[k] = affine_transform(port_traffic.line(item), port_rail.MATRIX)
        before[item["nodes"][-1]].append(k)
        after[item["nodes"][0]].append(k)
    ids = set(LINKS + APPROACH)
    groups = []
    for out, rect, count in [(False, sh.box(143, 510, 144, 621), 24),
                             (True, sh.box(1180, 1053, 1275, 1054), 20)]:
        gates = [k for k, shape in shapes.items() if rect.contains(sh.Point(shape.coords[0]))]
        if len(gates) != count:
            raise ValueError("Gate lane count changed")
        lanes = []
        for k in sorted(gates, key=lambda key: shapes[key].coords[0][0 if out else 1]):
            incoming, = before[rows[k]["nodes"][0]]
            outgoing, = after[rows[k]["nodes"][-1]]
            triple = (incoming, k, outgoing)
            if rows[k]["tags"].get("covered") != "yes" or any(
                    rows[t]["tags"].get("oneway") != "yes" for t in triple):
                raise ValueError(f"Review lane {k}")
            ids.update(triple)
            lanes.append(triple)
        groups.append(lanes)
    selected = [rows[k] for k in sorted(ids)]
    if hashlib.sha256(json.dumps(selected, separators=(",", ":"), sort_keys=True).encode()).hexdigest() != DIGEST:
        raise ValueError("Expected the dated 153-way Pier 400 selection")
    return shapes, groups


def rounded(points):
    """Ease the tractor around mapped junctions without a pivot in place."""
    pts = sh.LineString(points).simplify(.3).coords
    path = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        ab, bc = math.dist(a, b), math.dist(b, c)
        r = min(.44*ab, .44*bc, 15)
        start = [w + (v-w)*r/ab for v, w in zip(a, b)]
        end = [w + (v-w)*r/bc for v, w in zip(c, b)]
        for t in (0, .167, .333, .5, .667, .833, 1):
            path.append(tuple(i*(1-t)**2+2*j*t*(1-t)+k*t*t for i, j, k in zip(start, b, end)))
    path.append(pts[-1])
    return sh.LineString([(round(x*20)/20, round(y*20)/20)
                          for x, y in sh.LineString(path).simplify(.075).coords])


def road(shapes, groups):
    inbound, outbound = groups[0][NORTH], groups[1][SOUTH]
    pts = []

    def link(k, first=0, last=None):
        line = list(shapes[k].coords[first:last])
        if pts and math.dist(pts[-1], line[0]) > .05:
            raise ValueError(f"Disconnected at {k}")
        pts.extend(line[1:] if pts else line)

    for k in (173685731, *inbound):
        link(k)
    # Merge the 7.7 m lateral step between two service lanes in the
    # open turning apron. A road combination cannot pivot twice here.
    apron = shapes[706510448]
    pts.append(apron.coords[1])
    pts.append(apron.interpolate(-28).coords[0])
    aisle = shapes[706513497]
    pts.append(aisle.interpolate(28).coords[0])
    pts.append(TURN)
    pts.extend(aisle.coords[2:6])
    link(706519574, 4)
    link(706519575)
    link(808990400, 10)
    link(1014472530)
    link(706519596, 4)
    for k in (706521851, 706521855, 706521858, *outbound, 1178102887, 706523220):
        link(k)
    link(458942802, 4, 32)
    path = rounded(pts)
    stops = []
    for p in (shapes[inbound[1]].coords[0], TURN, shapes[outbound[1]].coords[0]):
        marker = sh.Point(p)
        if marker.distance(path) > .2:
            raise ValueError("Detached station")
        stops.append(path.project(marker))
    print(f"Representative drayage route {path.length:.1f} m, "
          f"gate to gate {stops[2]-stops[0]:.1f} m")
    return path, stops


def queuing(shapes, groups):
    lines = []
    for group, lanes in enumerate(groups):
        for inbound, booth, outbound in lanes:
            a = shapes[inbound].interpolate(-52 if group else -94)
            b, c = shapes[booth].coords
            d = shapes[outbound].interpolate(3)
            lines.append(sh.LineString([a, b, c, d]))
    for group in (lines[:24], lines[24:]):
        for a, b in zip(group, group[1:]):
            if a.distance(b) < 3.2:
                raise ValueError("Overlapping queue positions")
    return lines


def approaches(shapes, groups):
    roads = [shapes[k].simplify(.5) for k in APPROACH]
    for n, group in enumerate(groups):
        for incoming, _, outgoing in group:
            road = shapes[incoming]
            roads.append(substring(road, 0, -52 if n else -94).simplify(.5))
            roads.append(substring(shapes[outgoing], 3, shapes[outgoing].length).simplify(.5))
    return roads


def verify_bays(photo):
    """Cross-check the visible diagonal pitch against all five USDA strips."""
    import numpy as np
    from PIL import Image

    port_rail.verify_photo(photo)
    with Image.open(photo) as im:
        gray = np.asarray(im).mean(axis=-1)
    for first in (390, 566, 740, 913, 1094):
        x, y = np.meshgrid(np.arange(first, first+148, .5), np.arange(525, 539, .5))
        e = port_rail.E + x*port_rail.U - y*port_rail.V
        n = port_rail.N + x*port_rail.V + y*port_rail.U
        block = gray[np.floor((-35810-n)/.6).astype(int), np.floor((e+1450)/.6).astype(int)]
        residual = block-block.mean(axis=1, keepdims=True)
        # The frames repeat along the quay. Compare diagonal to square
        # rows at the same pitch to avoid matching the regular stacks.
        def strength(slope):
            return abs(np.mean(residual*np.exp(2j*np.pi*(x-y*slope)/9.9)))

        if strength(1.2) < max(4., 1.5*strength(0.0)):
            raise ValueError(f"Check diagonal exchange bays near {first}")
    print("Five diagonal banks with about 9.9 m pitch")


def clearance(path, lanes, roads, harbor, maps):
    for i, line in enumerate(lanes):
        if i not in (NORTH, 24+SOUTH) and path.distance(line) < 3.2:
            raise ValueError(f"Booked tractor too close to queue {i}")
    roofs = port_rail.roof_shapes(maps)
    shore = affine_transform(port_traffic.water(harbor_osm.elements(harbor)), port_rail.MATRIX)
    # Two gate roofs and a service canopy crossed by parallel truck lanes.
    covers = [sh.Point(150, 565), sh.Point(1230, 1048), sh.Point(1460, 1323)]
    canopies = [roof for roof in roofs if any(roof.contains(p) for p in covers)]
    if len(canopies) != len(covers):
        raise ValueError("Review the three canopy footprints")
    walls = [p for p in roofs if p not in canopies]
    tree = sh.STRtree(walls)
    for name, body in (("route", path.buffer(2.5)), ("queues", sh.MultiLineString(lanes).buffer(1.5)),
                       ("approaches", sh.MultiLineString(roads).buffer(2.5)),
                       ("exchange", sh.box(490, 486, 567, 587))):
        water = body.distance(shore)
        roof = body.distance(walls[tree.nearest(body)])
        if water < 3 or roof < 1:
            raise ValueError(f"Check {name} margins at {water:.2f} m water and {roof:.2f} m roof")
        print(f"{name} minimum shore gap {water:.2f} m, non-canopy roof {roof:.2f} m")


def point(x, y):
    east, north = round((x+200)*20), round(y*20)
    if not (0 <= east <= 65535 and 0 <= north <= 65535):
        raise ValueError("Check gate coordinate range")
    return east*65536 + north


def source(path, stops, lanes, roads):
    lines = ["namespace projector", "",
             "// Pier 400 geometry © OpenStreetMap contributors, ODbL 1.0.",
             "// Generated by tools/terrain/port_gate.py. See PORTGATE.md."]
    for name, station in zip(("INBOUND", "TURN", "OUTBOUND", "END"), [*stops, path.length]):
        lines.append(f"const PORTGATE_{name}:f64={station:.3f}")
    lane = [point(*p) for track in lanes for p in track.coords]
    route = []
    station = 0.
    prev = path.coords[0]
    for p in path.coords:
        station += math.dist(p, prev)
        route.extend((round(station*1000), point(*p)))
        prev = p
    links = [len(roads)+1]
    points = []
    for line in roads:
        points.extend(point(*p) for p in line.coords)
        links.append(len(roads)+1+len(points))
    lines.append(f"const PORTGATE_APPROACH:u64={len(APPROACH)}")
    for name, values in (("lanes", lane), ("route", route), ("links", links+points)):
        lines.extend(["", f"priv fn portgate_{name}()->[u32;{len(values)}] {{", "    ["])
        for i in range(0, len(values), 6):
            lines.append("        " + ",".join(f"0x{v:08x}" for v in values[i:i+6]) + ",")
        lines.extend(["    ]", "}"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey", type=Path)
    ap.add_argument("--harbor", type=Path)
    ap.add_argument("--maps", type=Path)
    ap.add_argument("--photo", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    shapes, groups = survey(args.survey)
    path, stops = road(shapes, groups)
    lanes = queuing(shapes, groups)
    roads = approaches(shapes, groups)
    if args.photo:
        verify_bays(args.photo)
    if args.harbor or args.maps:
        if not (args.harbor and args.maps):
            ap.error("Supply both --harbor and --maps for the clearance check")
        clearance(path, lanes, roads, args.harbor, args.maps)
    code = source(path, stops, lanes, roads)
    if args.write:
        SOURCE.write_text(code)
    elif SOURCE.read_text() != code:
        raise SystemExit("Pier 400 gate geometry differs")
    print(f"{len(groups[0])} covered inbound lanes, {len(groups[1])} covered outbound lanes")
