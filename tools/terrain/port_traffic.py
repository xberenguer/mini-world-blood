"""San Pedro Bay water and navigation marks. See PORTTRAFFIC.md to reproduce.

Geometry © OpenStreetMap contributors (ODbL 1.0). The raw survey stays outside Git.
"""
import argparse
import collections
import math
from pathlib import Path

import pyproj
import shapely as sh

if __package__:
    from .harbor_osm import elements
else:
    from harbor_osm import elements


PROJECTION = pyproj.Transformer.from_crs(4326, 32611, always_xy=True)
EXTENT = (-6200, -48800, 11100, -30000)


def projected(lon, lat):
    x, y = PROJECTION.transform(lon, lat)
    return x - 385288, y - 3768814


def xy(p):
    return projected(p["lon"], p["lat"])


def line(feature):
    return sh.LineString([xy(p) for p in feature["geometry"]])


def tagged(rows, key, value):
    return [r for r in rows if r.get("tags", {}).get(key) == value]


def breakwaters(rows):
    parts = []
    for row in tagged(rows, "man_made", "breakwater"):
        if row["type"] == "relation":
            edges = [line(m) for m in row["members"] if m["type"] == "way"]
            parts.append(sh.build_area(sh.MultiLineString(edges)))
        elif row["type"] == "way":
            path = line(row)
            if path.is_ring:
                parts.append(sh.Polygon(path.coords))
            else:
                # A narrow rock crest for centerline-only structures.
                parts.append(path.buffer(1.5, cap_style="flat", join_style="bevel"))
    if len(parts) != 37:
        raise ValueError("Breakwater inventory changed")
    return sh.intersection(sh.union_all(parts), sh.box(*EXTENT))


def water(rows):
    coasts = sh.line_merge(sh.MultiLineString([line(r) for r in tagged(rows, "natural", "coastline")]))
    islands = [sh.Polygon(c.coords) for c in sh.get_parts(coasts) if c.is_ring]
    mainland, = [c for c in sh.get_parts(coasts) if not c.is_ring]
    a, b = mainland.coords[0][0], mainland.coords[-1][0]
    if not (a < EXTENT[0] and b > EXTENT[2]) or len(islands) != 12:
        raise ValueError("Check the extent and orientation of the shoreline")
    ocean = sh.Polygon([*mainland.coords, (b, -50000), (a, -50000)])
    if not ocean.is_valid or not all(ocean.contains(i) for i in islands):
        raise ValueError("Shoreline changed")
    # A floating pontoon need not be dry land. Retain its outline for
    # collision checks without inventing any width for linear piers.
    piers = [line(r) for r in tagged(rows, "man_made", "pier") if r["type"] == "way"]
    masks = [sh.Polygon(p.coords) for p in piers if p.is_ring]
    # The coastline crosses the mouths of the LA River, Dominguez
    # Channel and some marinas. Follow the adjoining water polygons to
    # the ferry terminal and the inner docks. Preserve every pier cutout.
    mouths = {30824975, 156701907, 159447092, 428829748, 428829750, 428829751, 1198145465}
    waterlines = {r["id"]: line(r) for r in tagged(rows, "natural", "water")
                  if r["type"] == "way" and r["id"] in mouths}
    if set(waterlines) != mouths or not all(p.is_ring for p in waterlines.values()):
        raise ValueError("Check the inner basin inventory")
    surface = sh.union_all([ocean, *(sh.Polygon(p.coords) for p in waterlines.values())])
    if surface.geom_type != "Polygon" or not surface.is_valid:
        raise ValueError("Check contiguity at river and marina mouths")
    shore = sh.intersection(surface, sh.box(*EXTENT))
    return sh.difference(shore, sh.union_all(islands + masks + [breakwaters(rows)]))


def point(e, n):
    x, y = round((e + 7000) * 2), round((n + 50000) * 2)
    if not (0 <= x <= 65535 and 0 <= y <= 65535):
        raise ValueError("Out of range")
    return x | (y << 16)


def rings(surface, tolerance, *inland):
    # Render all rings together with even/odd fill. Round only after
    # simplification and repair subpixel collapsed segments in GEOS.
    out = []
    rings = []
    # Preserve each disjoint body's existing coastline and ring order.
    # Count scanline cuts across all of them together.
    for body in (surface, *inland):
        simple = sh.set_precision(sh.simplify(body, tolerance), 0.5).normalize()
        for poly in sh.get_parts(simple):
            if poly.area < 4:
                continue
            rings.extend(sh.get_rings(poly))
    ranks = collections.Counter()
    for ring in rings:
        pts = list(ring.coords)[:-1]
        out.extend([len(pts), *(point(*p) for p in pts)])
        # Every projected scanline corresponds to a level of this fixed
        # linear functional. Bound intersections independently of zoom.
        levels = [round(186376 * x + 195327 * y) for x, y in pts]
        for a, b in zip(levels, levels[1:] + levels[:1]):
            ranks[min(a, b)] += 1
            ranks[max(a, b)] -= 1
    count = maximum = 0
    for k in sorted(ranks):
        count += ranks[k]
        maximum = max(maximum, count)
    if maximum > 40 or count != 0:
        raise ValueError("Review scanline budget")
    print(f"{len(rings)} rings, {len(out) - len(rings)} points, up to {maximum} cuts per row")
    return out


def signals(rows):
    # Periods and pulse widths are recorded in tenths of a second.
    # Use only charted point lights with a single indicated colour.
    codes = {"white": 0, "green": 1, "red": 2, "yellow": 3}
    phase = {"F": 0, "Fl": 1, "Q": 2, "Mo": 3, "Iso": 4, "Oc": 5}
    out = []
    for row in rows:
        tags = row.get("tags", {})
        colour = tags.get("seamark:light:colour")
        if row["type"] != "node" or colour not in codes:
            continue
        x, y = xy(row)
        if not sh.box(*EXTENT).contains(sh.Point(x, y)):
            continue
        char = phase[tags["seamark:light:character"]]
        buoy = int(tags["seamark:type"].startswith("buoy_"))
        h = round(float(tags.get("seamark:light:height", "1.4" if buoy else "3")) * 10)
        period = round(float(tags.get("seamark:light:period", "0")) * 10)
        pulse = tags.get("seamark:light:sequence", "0").split("+")[0]
        width = round(float(pulse.strip("()")) * 10)
        if not (0 <= h < 1024 and 0 <= period < 128 and 0 <= width < 64):
            raise ValueError("Light record exceeded its field")
        if char == 3 and tags.get("seamark:light:sequence") != "00.4+(00.6)+02.0+(05.0)":
            raise ValueError("Verify new Morse sequence")
        out.extend([point(x, y), codes[colour] | char << 2 | buoy << 5 |
                    h << 6 | period << 16 | width << 23])
    print(f"{len(out) // 2} mapped lights")
    return out


def emit(name, data):
    out = [f"priv fn port_{name}()->[u32;{len(data)}] {{", "    ["]
    for i in range(0, len(data), 10):
        out.append("        " + ",".join(f"0x{w:08x}" for w in data[i:i + 10]) + ",")
    out.extend(["    ]", "}", ""])
    return out


# Quay reference, two measured OSM endpoints, distance along the quay,
# representative hull dimensions and orientation. The berth names were
# cross-checked against NOAA ENC Harbor layer 49. Occupancy at each
# real quay is illustrative. No antenna positions or vessel manifest.
QUAYS = [
    ("LA96", -3210, -33601, -3580, -32935, 193, 268, 36, 1),
    ("LA102", -3210, -33601, -3580, -32935, 554, 313, 42, 1),
    ("LA126", -3419, -32448, -3810, -31610, 194, 223, 32, 1),
    ("LA129", -3419, -32448, -3810, -31610, 587, 349, 45, 1),
    ("LA142", -2953, -31763, -3278, -32735, 289, 328, 42, 1),
    ("LA146", -2953, -31763, -3278, -32735, 743, 312, 42, 1),
    ("LA159", -2923, -32678, -2536, -32198, 399, 200, 32, -1),
    ("LA175", -2298, -32899, -2108, -32662, 149, 196, 30, 1),
    ("LA215", -1773, -32609, -2112, -33031, 212, 330, 46, -1),
    ("LA229", -2917, -33807, -3369, -34680, 347, 359, 48, 1),
    ("LA304", -2056, -35747, -894, -35359, 539, 312, 45, -1),
    ("LA305", -2056, -35747, -894, -35359, 965, 316, 46, -1),
    # Documented Pier 400 visitors. The assignments to 402 and 404
    # are representative. See PORTPAINT.md for the two IMO references.
    ("LA402", -319, -35489, -1854, -36003, 469, 366.93, 42.8, 1),
    ("LA404", -319, -35489, -1854, -36003, 1340, 366, 48.2, -1),
    ("LA406", -1854, -36003, -2068, -36535, 287, 366.47, 48.2, 1),
    ("LB96", 52, -31753, 1101, -31475, 195, 302, 41, 1),
    ("LB92", 52, -31753, 1101, -31475, 519, 265, 34, 1),
    ("LB90", 52, -31753, 1101, -31475, 829, 262, 36, -1),
    ("LB83", 1760, -31124, 2040, -30950, 152, 178, 29, 1),
    ("LB62", 1769, -31612, 2269, -31382, 214, 260.30, 35.0, -1),
    ("LB26", 2301, -32300, 2290, -33159, 200, 366.469, 48.2, -1),
    ("LB24", 2301, -32300, 2290, -33159, 597, 361, 51, -1),
    ("LB212", 2967, -33693, 2960, -34274, 242, 240, 35, 1),
    ("LB236", 3870, -34421, 4256, -34426, 197, 325, 48, 1),
    ("LB246", 3950, -34775, 3332, -34766, 214, 345, 49, 1),
    ("LB266", 4873, -35235, 4053, -35224, 610, 326, 45, -1),
    ("LB138", -539, -33569, 906, -33081, 310, 395, 59, -1),
    ("LB134", -539, -33569, 906, -33081, 863, 385, 56, 1),
    ("LB132", -539, -33569, 906, -33081, 1300, 334, 47, -1),
]


def moorings(sea):
    result = [f"priv fn port_slots()->[PortBerth;{len(QUAYS)}] {{", "    ["]
    hulls = []
    for name, x, y, endx, endy, distance, length, width, direction in QUAYS:
        size = math.hypot(endx-x, endy-y)
        u, v = (endx-x)/size, (endy-y)/size
        e = x + u*distance + v*(width/2+4)
        n = y + v*distance - u*(width/2+4)
        hull = sh.Polygon([(e+u*a*length+v*b*width, n+v*a*length-u*b*width)
                           for a, b in ((0.5, 0.5), (0.5, -0.5), (-0.5, -0.5), (-0.5, 0.5))])
        if not sea.contains(hull) or any(hull.intersects(other) for other in hulls):
            raise ValueError(f"Quay alignment changed at {name}")
        if hull.distance(sea.boundary) > 8:
            raise ValueError(f"Detached berth at {name}")
        hulls.append(hull)
        result.append(f"        PortBerth{{e: {e:.2f},n: {n:.2f},de: {u*direction:.7f},dn: {v*direction:.7f},"
                      f"length:{float(length)},width:{float(width)}}}, // {name}")
    result.extend(["    ]", "}", ""])
    return result


def generate(path):
    rows = elements(path)
    out = ["namespace projector", "",
           "// San Pedro Bay. Geometry © OpenStreetMap contributors, ODbL 1.0.",
           "// Generated with tools/terrain/port_traffic.py. See PORTTRAFFIC.md."]
    sea = water(rows)
    out.extend(moorings(sea))
    # The permanently moored Queen Mary floats in a separate basin.
    # Show its water without admitting moving AIS tracks into the pool.
    enclosure, = [r for r in tagged(rows, "natural", "water")
                  if r["type"] == "way" and r["id"] == 44687400]
    pool = sh.Polygon(line(enclosure).coords)
    if not pool.is_valid or not pool.disjoint(sea):
        raise ValueError("Check the Queen Mary basin")
    out.extend(emit("bay_data", rings(sea, 1.5, pool)))
    out.extend(emit("wall_data", rings(breakwaters(rows), 1.0)))
    out.extend(emit("light_data", signals(rows)))
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    target = Path(__file__).resolve().parents[2] / "src/porttrafficdata.blood"
    result = generate(args.survey)
    if args.write:
        target.write_text(result)
    elif result != target.read_text():
        raise SystemExit("Harbor differs. Review the survey before refreshing.")
