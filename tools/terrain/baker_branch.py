"""Offline Baker Boulevard geometry audit. No network, lane or access inference.

Use Python 3.12, pyshp 3.2.0 and pyproj 3.8.0. Supply the original Census ZIP
https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06071_roads.zip
and the I15B file documented in docs/world/I15ROUTE.md. The latter includes
OpenStreetMap contributors' Mt. Pass correction, outside this Census branch.
Caltrans lists the Baker ramps at 248 and 245 on page 1 of
https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/f0017849-15-a11y.pdf
"""
import argparse
import csv
from hashlib import sha256
from itertools import pairwise
import math
from pathlib import Path
import struct

import shapefile

if __package__:
    from . import i15_route as drive
else:
    import i15_route as drive


ROOT = Path(__file__).resolve().parents[2]
MAIN = 11020508601175
EXIT, BOULEVARD, ENTRY = 1104260276070, 1104259378293, 1104260252866
BUSINESS = 1104260275759
# Expected Census name, MTFCC and unsimplified vertex count.
EXPECTED = {
    MAIN: ("I- 15", "S1100", 2040),
    EXIT: ("", "S1630", 49),
    BOULEVARD: ("Baker Blvd", "S1200", 87),
    BUSINESS: ("I- 15 Bus", "S1200", 87),
    ENTRY: ("", "S1630", 13),
}
FIRST, LAST = 935, 984  # zero-based I15B vertices
START_CM, END_CM = 13888413, 14427500
# SHA-256 of the 109 little-endian <4I> rows (branch cm, easting cm,
# northing cm, outgoing leg). Wire-level audit only, no new runtime format.
PIN = "6929116a461876ca9c6308d42efed5050d3620d930f33a291b348e6fcb0dc135"


def source(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != 17859223:
        raise ValueError("Expected the original San Bernardino County roads ZIP")
    with path.open("rb") as stream:
        if sha256(stream.read()).hexdigest() != drive.SOURCES["06071"]:
            raise ValueError("Wrong TIGER/Line edition")
    lines = {}
    with shapefile.Reader(str(path)) as reader:
        for row in reader.iterRecords():
            key = int(row.LINEARID)
            if key not in EXPECTED:
                continue
            shape = reader.shape(row.oid)
            if (key in lines or shape.shapeType != shapefile.POLYLINE or list(shape.parts) != [0]
                    or (row.FULLNAME, row.MTFCC, len(shape.points)) != EXPECTED[key]):
                raise ValueError(f"Unexpected road record {key}")
            lines[key] = shape.points
    if lines.keys() != EXPECTED.keys():
        raise ValueError("Incomplete Baker survey")
    return lines


def southbound(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != 44224:
        raise ValueError("Expected the complete I15B route")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != drive.SHA256:
        raise ValueError("Wrong southbound I15B edition")
    if drive.HEADER.unpack_from(raw)[:8] != (b"I15B", 32611, 2026, 100, 12, 3680, 42732374, 64):
        raise ValueError("Wrong I15B registration")
    return [(m & 0x1fffffff, e, n, m >> 29) for m, e, n in drive.RECORD.iter_unpack(raw[64:])]


def splice(lines):
    """Four exact NAD83 joins. The I-15 Business alias adds no geometry."""
    main = lines[MAIN]
    exit_ramp = lines[EXIT][38:49][::-1]
    road = lines[BOULEVARD]
    entry_ramp = lines[ENTRY]
    if road != lines[BUSINESS]:
        raise ValueError("Baker Boulevard and I-15 Business differ")
    if (main[351] != exit_ramp[0] or exit_ramp[-1] != road[0]
            or road[-1] != entry_ramp[0] or entry_ramp[-1] != main[400]):
        raise ValueError("Broken source join")
    raw = exit_ramp + road[1:] + entry_ramp[1:]
    if len(raw) != 109 or set(map(tuple, raw)) & set(map(tuple, main)) != {tuple(raw[0]), tuple(raw[-1])}:
        raise ValueError("Unexpected branch length or shared vertex")
    return [drive.UTM.transform(*p) for p in raw]


def cm(point):
    return tuple(round(v*100) for v in point)


def check_main(main, route):
    # Include both neighbouring freeway tangents and every replaced vertex.
    if len(route) != 3680 or (route[FIRST][0], route[LAST][0]) != (START_CM, END_CM):
        raise ValueError("Unexpected I15B chainage")
    distance = 0.
    for j in range(FIRST-1, LAST+2):
        m, e, n, stage = route[j]
        point = drive.UTM.transform(*main[351+j-FIRST])
        if stage != 2 or (e, n) != cm(point):
            raise ValueError(f"Southbound registration changed at {j}")
        if j > FIRST:
            distance += math.dist(previous, point)
            # The two independently rounded distances can differ by up to 1 cm.
            if abs(distance*100 - (m-START_CM)) > 1:
                raise ValueError(f"Freeway distance mismatch at {j}")
        previous = point


def separate(branch, freeway):
    """Both paths run southwest. At every interior northing the branch lies west.

    Check every breakpoint of both polylines. Between consecutive breakpoints
    the difference in easting is linear, so an interior crossing cannot hide.
    """
    if branch[0] != freeway[0] or branch[-1] != freeway[-1]:
        raise ValueError("I15B endpoint mismatch")
    for path in (branch, freeway):
        if any(x <= u or y <= v for (x, y), (u, v) in pairwise(path)):
            raise ValueError("Unexpected reversal or duplicate")
    for points, other, sign in ((branch, freeway, 1), (freeway, branch, -1)):
        j = 0
        for x, y in points[1:-1]:
            while other[j+1][1] > y:
                j += 1
            a, b = other[j]
            u, v = other[j+1]
            if sign*((a-x)*(b-v) + (u-a)*(b-y)) <= 0:
                raise ValueError("Interior freeway contact")


def bend(a, b, c):
    x, y = b[0]-a[0], b[1]-a[1]
    dx, dy = c[0]-b[0], c[1]-b[1]
    return math.degrees(math.atan2(abs(x*dy-y*dx), x*dx+y*dy))


def inspect(lines, route):
    check_main(lines[MAIN], route)
    points = splice(lines)
    separate(list(map(cm, points)), [r[1:3] for r in route[FIRST:LAST+1]])
    before, after = (drive.UTM.transform(*lines[MAIN][i]) for i in (350, 401))
    angles = [bend(a, b, c) for a, b, c in zip([before]+points, points, points[1:]+[after])]
    if angles[0] > 28 or angles[-1] > 18 or max(angles[1:-1]) > 20:
        raise ValueError("Unexpected heading change")
    distance = 0.
    rows = []
    for index, point in enumerate(points):
        if index:
            gap = math.dist(points[index-1], point)
            if not 3 < gap < 295:
                raise ValueError("Unexpected vertex spacing")
            distance += gap
        rows.append((round(distance*100), *cm(point), int(index >= 10) + int(index >= 96)))
    if sha256(b"".join(struct.pack("<4I", *row) for row in rows)).hexdigest() != PIN:
        raise ValueError("Baker branch vertex or distance mismatch")
    return rows, distance, angles


def export(path, rows):
    parent = path.parent.resolve(strict=True)
    if (path.suffix != ".csv" or path.is_symlink() or parent.is_relative_to(ROOT)
            or any((d / ".git").exists() for d in (parent, *parent.parents))):
        raise ValueError("Use a fresh external scratch CSV outside any checkout")
    with path.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("index", "metre_cm", "east_cm", "north_cm", "leg", "i15b_index", "i15b_cm"))
        joins = {0: (FIRST, START_CM), 108: (LAST, END_CM)}
        for index, row in enumerate(rows):
            writer.writerow((index, *row, *joins.get(index, ("", ""))))


def blood(rows):
    """The shared camera reads linearly referenced survey points in centimetres."""
    table = [
        "namespace projector",
        "",
        "// Generated by tools/terrain/baker_branch.py --blood. See docs/world/BAKER.md.",
        "// Census TIGER/Line 2026. Distance, easting, northing in cm (EPSG 32611).",
        f"const BAKER_PATH:[i32;{3*len(rows)}]=[",
    ]
    triples = [f"{s},{e},{n}" for s, e, n, _ in rows]
    for i in range(0, len(rows), 3):
        table.append("    " + ", ".join(triples[i:i+3]) + ("," if i+3 < len(rows) else ""))
    return "\n".join(table + ["]", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("county_zip", type=Path)
    parser.add_argument("i15b", type=Path)
    parser.add_argument("--csv", type=Path, help="Optional external, new CSV for test coordinates")
    parser.add_argument("--blood", action="store_true", help="Print the registered camera table on stdout")
    args = parser.parse_args()
    lines = source(args.county_zip)
    rows, length, turns = inspect(lines, southbound(args.i15b))
    if args.csv:
        export(args.csv, rows)
    if args.blood:
        print(blood(rows), end="")
        return
    original = (END_CM-START_CM)/100
    print(f"EPSG 32611, {len(rows)} vertices, checked row SHA-256 {PIN}")
    print(f"Southbound I15B {FIRST} to {LAST}, {START_CM/100:.2f} to {END_CM/100:.2f} m")
    print(f"Baker branch {length:.5f} m, freeway {original:.2f} m, change {length-original:+.2f} m")
    print("Exit / boulevard / entry / end (m)", *(f"{rows[i][0]/100:.2f}" for i in (0, 10, 96, 108)))
    print(f"Heading change (degrees) departure {turns[0]:.2f}, internal max {max(turns[1:-1]):.2f}, "
          f"return {turns[-1]:.2f}")
    print("Census road centerlines only. Source vertices are 3.17 to 294.88 m apart. "
          "Centimetres are encoding precision. "
          "Ramp bends are unsmoothed. Lane position, restrictions and current access are unknown.")


if __name__ == "__main__":
    main()
