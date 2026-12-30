"""Derive LAX taxiway paint, lighting runs and exit paths from the public survey.

See LAXTAXI.md for assumptions and to reproduce. Inputs stay out of Git.
Geometry © OpenStreetMap contributors, Open Database License 1.0.
"""
import argparse
from collections import Counter
from math import ceil, hypot
from pathlib import Path

import pyproj
import shapely as sh

if __package__:
    from .lax_osm import elements
else:
    from lax_osm import elements


# Identical to lax_strip in src/laxclock.blood. East to west, metres.
AXES = [
    ((-14832.46, -11083.36), (-17536.49, -11377.80)),
    ((-14566.69, -11268.95), (-17864.23, -11627.95)),
    ((-12801.88, -12466.88), (-16716.83, -12893.23)),
    ((-13076.99, -12742.09), (-16438.16, -13108.09)),
]
# OpenStreetMap way, runway index, west or east flow, taxiway ref.
EXITS = [
    (1301373037, 0, 1, "V"), (4341143, 0, 1, "Y"),
    (666192242, 3, 1, "H7"), (139991795, 3, 1, "H9"),
    (1301373039, 1, -1, "L"), (727108658, 2, -1, "B5"),
    (249350514, 3, -1, "H1"),
]
STRIPS = [sh.LineString(ends) for ends in AXES]
WIDTHS = [22.86, 22.86, 22.86, 30.48]
PROJECTION = pyproj.Transformer.from_crs(4326, 32611, always_xy=True)


def xy(geo):
    x, y = PROJECTION.transform(geo["lon"], geo["lat"])
    return x - 385288, y - 3768814


def survey(path):
    ways, aprons, markings = {}, [], []
    for row in elements(path):
        kind = row.get("tags", {}).get("aeroway")
        if kind not in ("taxiway", "taxilane", "holding_position", "apron"):
            continue
        if row["type"] == "node":
            continue
        if kind == "apron":
            if row["type"] == "relation":
                lines = sh.MultiLineString([[xy(p) for p in m["geometry"]] for m in row["members"]])
                aprons.append(sh.build_area(lines))
            else:
                aprons.append(sh.Polygon([xy(p) for p in row["geometry"]]))
            continue
        line = sh.LineString([xy(p) for p in row["geometry"]])
        if kind == "holding_position":
            subtype = row["tags"].get("holding_position:type")
            if subtype in ("runway", "ILS", "intermediate"):
                markings.append((subtype, line))
        else:
            ways[row["id"]] = row["tags"], line
    if len(ways) != 388 or len(markings) != 95 or len(aprons) != 24:
        raise ValueError("Unexpected survey counts")
    return ways, markings, sh.union_all(aprons)


def word(x, y, tag):
    # 15 + 14 bits in quarter metres, then a 3-bit command.
    e, n = round(4 * (x + 18000)), round(4 * (y + 13400))
    if not (0 <= e < 32768 and 0 <= n < 16384 and 0 <= tag < 8):
        raise ValueError("Out of bounds")
    return e + (n << 15) + (tag << 29)


def route_word(a, b, tag, out):
    # A move at the start of every path also prevents accidental links
    # between nearby but disconnected routes.
    if a is None:
        out.append(word(*b, 0))
    elif word(*a, 0) != word(*b, 0):
        out.append(word(*b, tag))


def ribbons(ways, aprons):
    # Keep the existing apron material under taxi guides. Split long lines
    # where they enter it so a partial overlap can't erase the whole road.
    boundary = aprons.boundary
    sh.prepare(aprons)
    result = []
    for tags, line in ways.values():
        simple = sh.simplify(line, 0.24)
        if not simple.is_simple and line.is_simple:
            raise ValueError("Taxiway became self-intersecting")
        points = list(simple.coords)
        route_word(None, points[0], 0, result)
        for a, b in zip(points, points[1:]):
            edge = sh.LineString([a, b])
            lane = tags["aeroway"] == "taxilane"
            if lane:
                route_word(a, b, 3, result)
                continue
            cuts = {0.0, edge.length}
            for point in sh.get_coordinates(edge.intersection(boundary)):
                cuts.add(edge.project(sh.Point(point)))
            cuts = sorted(cuts)
            for start, end in zip(cuts, cuts[1:]):
                mid = edge.interpolate((start + end) / 2)
                code = 2 if sh.covers(aprons, mid) else 1
                route_word(edge.interpolate(start).coords[0], edge.interpolate(end).coords[0], code, result)
    return result


def hold_marks(markings, ways, aprons):
    # Clip marks to the displayed taxi surface. The surveyed bars can
    # span several wider fillets where the simplified pavement still has
    # a triangle of unpaved ground between two adjacent curves.
    surface = sh.union_all([sh.simplify(g, 0.24).buffer(11.43, quad_segs=4)
                            for t, g in ways.values() if t["aeroway"] == "taxiway"])
    result = []
    for subtype, line in markings:
        nearest = min(STRIPS, key=line.distance)
        parts = sh.get_parts(line.intersection(surface))
        if not len(parts):
            raise ValueError("No paved portion for holding position")
        for part in parts:
            if part.length < 0.50:
                continue
            coords = list(sh.simplify(part, 0.25).coords)
            for index, (a, b) in enumerate(zip(coords, coords[1:])):
                m = sh.LineString([a, b]).centroid
                r = nearest.interpolate(nearest.project(m))
                # The left normal faces the runway. Put both solid bars
                # on the taxi side. Isolated nodes never create a hold.
                edges = [index == 0, index == len(coords) - 2]
                if (b[0] - a[0]) * (r.y - m.y) < (b[1] - a[1]) * (r.x - m.x):
                    a, b = b, a
                    edges.reverse()
                if word(*a, 0) == word(*b, 0):
                    continue
                kind = {"runway": 1, "ILS": 2, "intermediate": 3}[subtype]
                mask = 0
                if kind == 1:
                    length = hypot(b[0] - a[0], b[1] - a[1])
                    for end, point in enumerate((a, b)):
                        offset = (3.9 if end else -3.9) / length
                        q = sh.Point(point[0] + offset * (b[0] - a[0]),
                                     point[1] + offset * (b[1] - a[1]))
                        if edges[end] and q.distance(surface) > 1.25 and q.distance(aprons) > 1.25:
                            mask |= 1 << end
                result.extend([word(*a, kind), word(*b, mask)])
    return result


def limits(ways):
    # LAWA SMGCS 2025, section 2-1-2. The two ends of non-point
    # junctions deliberately produce the shorter lit stretch.
    def trace(name):
        return sh.union_all([line for tags, line in ways.values() if tags.get("ref") == name])

    def cut(a, b, east):
        junction = trace(a).intersection(trace(b))
        if junction.is_empty:
            raise ValueError("Missing intersection")
        return junction.bounds[2 if east else 0]

    return (cut("B", "B6", True), cut("B", "J", False), cut("E", "E12", True),
            cut("D", "Y", True), cut("D", "D10", False))


def lit(ref, x, cuts):
    b6, j, e12, y, d10 = cuts
    if ref == "B":
        return x >= b6 or x <= j
    if ref == "D":
        return y <= x <= d10
    if ref == "E":
        return x >= e12
    return ref in {"H", "K", "L", "N", "Y", "R", "E6", "E7", "E8", "B1",
                   "V", "W", "H6", "H7", "H9"}


def lamps(ways, aprons):
    cuts = limits(ways)
    pavement = sh.MultiLineString([line for _, line in ways.values()])
    runway = sh.union_all([s.buffer(w + 6, cap_style="flat") for s, w in zip(STRIPS, WIDTHS)])
    sh.prepare(runway)
    lamps = []

    def add(p, tag):
        if not sh.intersects(runway, p):
            lamps.append((p.x, p.y, tag))

    for tags, path in ways.values():
        ref = tags.get("ref")
        if tags["aeroway"] != "taxiway" or not ref:
            continue
        # A steady green row in verified runs. Alternate yellow on the
        # section leading off the runway toward the first holding area.
        n = ceil(path.length / 15.24)
        for k in range(n):
            pt = path.interpolate((k + 0.5) * path.length / n)
            if lit(ref, pt.x, cuts):
                lead = min(s.distance(pt) for s in STRIPS) < 85
                add(pt, 2 if lead and k % 2 else 1)
        # Estimate the blue rows only on named taxiway sections lacking
        # the lit centerline. Exclude parking lanes and the inside of
        # intersecting pavement, where there is no free edge for a light.
        n = ceil(path.length / 60.96)
        if path.length <= 61:
            n = max(n, 2)
        for k in range(n):
            s = (k + 0.5) * path.length / n
            m = path.interpolate(s)
            if lit(ref, m.x, cuts):
                continue
            a, b = path.interpolate(max(s - 3, 0)), path.interpolate(min(s + 3, path.length))
            distance = a.distance(b)
            if distance <= 0.01:
                continue
            for u in (-13.5 / distance, 13.5 / distance):
                pt = sh.Point(m.x - u * (b.y - a.y), m.y + u * (b.x - a.x))
                if pavement.distance(pt) < 12.0 or aprons.distance(pt) < 2:
                    continue
                add(pt, 3)
    # Avoid duplicate points where routes share pavement.
    ordered = sorted(lamps, key=lambda p: (p[2] == 3, p[0], p[1]))
    result = []
    cells = {}
    for x, y, tag in ordered:
        i, j = int(x // 5), int(y // 5)
        nearby = (p for ii in range(i - 1, i + 2) for jj in range(j - 1, j + 2)
                  for p in cells.get((ii, jj), ()))
        if any(hypot(x - e, y - n) < 4 for e, n in nearby):
            continue
        cells.setdefault((i, j), []).append((x, y))
        result.append(word(x, y, tag))
    return result


def turn_samples(ways, object_id, axis, flow, ref):
    tags, path = ways[object_id]
    if tags.get("ref") != ref:
        raise ValueError("Exit was relabeled")
    runway = STRIPS[axis]
    (x0, y0), (x1, y1) = runway.coords
    ux, uy = (x1 - x0) / runway.length, (y1 - y0) / runway.length
    points = []
    for e, n in path.coords:
        along, off = (e - x0) * ux + (n - y0) * uy, (n - y0) * ux - (e - x0) * uy
        points.append((along if flow > 0 else runway.length - along, off if axis < 2 else -off))
    if abs(points[-1][1]) < abs(points[0][1]):
        points.reverse()
    if abs(points[0][1]) > 1.0:
        raise ValueError("Exit no longer starts on the registered runway")
    points[0] = points[0][0], 0.0
    # Sparse runway links can leave the centre at a sharp angle. Bring
    # the initial tangent onto the runway while the turn is still over
    # the actual intersection pavement, rejoining the first recorded chord.
    dx, dy = points[1][0] - points[0][0], points[1][1]
    if dy > dx * 0.08:
        length = hypot(dx, dy)
        lead = min(0.85 * length, 48.0)
        knots = []
        for j in range(13):
            t = j / 12
            knots.append((points[0][0] + lead * (t*t*dx/length - (1-t)**2), lead*t*t*dy/length))
        points = knots + points[1:]
    # End before reaching the next strip or its holding position.
    index = next(i for i, (_, y) in enumerate(points) if y >= 92)
    a, b = points[index - 1], points[index]
    end = (a[0] + (b[0] - a[0]) * (92 - a[1]) / (b[1] - a[1]), 92)
    curve = sh.LineString(points[:index] + [end])
    result = []
    for i in range(17):
        q = curve.interpolate(i / 16, normalized=True)
        result.append((round(q.x * 10), round(q.y * 10)))
    if any(not (p[0] < q[0] and p[1] <= q[1]) for p, q in zip(result, result[1:])):
        raise ValueError("Exit reverses direction")
    # Each record starts with the step in millimetres followed by 17
    # equally spaced station/offset pairs in decimetres.
    return [round(curve.length * 1000 / 16)] + [x + (y << 16) for x, y in result]


def emit(name, data):
    out = [f"priv fn lax_{name}_data()->[u32;{len(data)}] {{", "    ["]
    for i in range(0, len(data), 10):
        out.append("        " + ",".join(f"0x{w:08x}" for w in data[i:i + 10]) + ",")
    out.extend(["    ]", "}", ""])
    return out


def generate(path):
    ways, markings, aprons = survey(path)
    paths = ribbons(ways, aprons)
    holds = hold_marks(markings, ways, aprons)
    lights = lamps(ways, aprons)
    turns = [w for args in EXITS for w in turn_samples(ways, *args)]
    print(f"{len(ways)} paths, {sum(g.length for _, g in ways.values()):.1f} m, "
          f"{len(paths)} path commands, {len(holds)//2} hold segments, "
          f"{len(lights)} lights (green, yellow, blue) {dict(sorted(Counter(w>>29 for w in lights).items()))}")
    out = ["namespace projector", "", "// Numeric centerlines and modeled fixture positions. Geometry © OpenStreetMap",
           "// contributors, ODbL 1.0. Generated by tools/terrain/lax_taxiways.py. See LAXTAXI.md."]
    for name, values in [("tarmac", paths), ("holding", holds), ("fixtures", lights), ("turns", turns)]:
        out.extend(emit(name, values))
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    target = Path(__file__).resolve().parents[2] / "src/laxtaxidata.blood"
    result = generate(args.survey)
    if args.write:
        target.write_text(result)
    elif result != target.read_text():
        raise SystemExit("Taxi geometry differs. Inspect projection and inputs before refreshing.")
