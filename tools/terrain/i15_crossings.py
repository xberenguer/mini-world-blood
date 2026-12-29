"""Check and rebuild selected bridges spanning both I15B and I15N. See CROSSINGS.md."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import i15_return_profile as profile
else:
    import i15_return_profile as profile


# (I15N upper deck, matching I15B deck or -1, lower I15B motorway way).
# © OpenStreetMap contributors, ODbL 1.0. IDs index RETURN_SPANS/TRIP_SPANS.
CROSSINGS = [
    (12, 51, 44499754), (20, 45, 1452597086), (25, 41, 336926380),
    (32, 35, 255943281), (33, -1, 871785385), (35, 33, 1352820485),
    (36, 32, 871785452), (40, 30, 184465522), (41, 29, 674641343),
    (44, -1, 693635893), (45, -1, 1046196945), (46, -1, 1428831573),
    (48, -1, 172322585), (49, 28, 693608425), (50, 27, 119371541),
    (52, -1, 674653748), (53, 25, 674653748), (54, -1, 262486321),
    (55, -1, 1046770541), (56, -1, 1046768144), (57, 24, 1046769216),
    (58, 23, 178750386), (60, 21, 35777078), (61, 20, 178750387),
    (62, 19, 93698054), (63, 18, 856171508), (64, 17, 35777872),
    (65, 16, 35777912), (66, -1, 93676400), (67, 15, 93676388),
    (68, -1, 838389400), (69, 14, 93676381), (70, 13, 93676408),
    (71, 12, 85756687), (72, 11, 825096440), (73, 10, 825096441),
    (79, 6, 619141988), (80, 5, 830782539), (81, 4, 829702313),
    (82, 3, 829702313),
]
LOWER = "0aec39ab1c4d98eeefd58ed7ce4b734bdd7121f962fe4e41ef6967e4b3b02474"
NBI = "6e6ac3fef041d994ae4eebded0d8505a86559237a0c868089310a0091def8b50"
OUTBOUND = "5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"
STREETS = "ee72d8e503c787f420993abccbf41370f1f60cf90948497c9babffcf8f5758df"


def verify(value, digest):
    raw = value if isinstance(value, bytes) else json.dumps(
        value, sort_keys=True, separators=(",", ":")).encode()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"survey mismatch, expected {digest}")
    return value


def geometry(way):
    return sh.LineString([profile.route.UTM.transform(p["lon"], p["lat"])
                          for p in way["geometry"]])


def road_grid(data):
    # TRS1 stores decimetres within active 512 m tiles in row-major order.
    tile = np.frombuffer(data, "<u2", 576 * 480, 64).reshape(480, 576)
    y, x = np.nonzero(tile)
    index = np.frombuffer(data, "<u4", 7021, 553024)
    local = np.frombuffer(data, "<u2", offset=581108).reshape(-1, 4).copy()
    kind = local[:, 0] >> 13
    local[:, 0] &= 8191
    origins = np.repeat(np.c_[x, y] * 512 + [380928, 3763200], np.diff(index).astype(int), axis=0)
    lines = local.reshape(-1, 2, 2) / 10 + origins[:, None, :]
    return sh.STRtree(sh.linestrings(lines)), lines, kind


def at_normal(grid, point, unit, freeway=False):
    """Signed offset to the nearest parallel road at a deck approach."""
    tree, lines, tags = grid
    matches = []
    for i in tree.query(sh.Point(*point), predicate="dwithin", distance=16):
        if tags[i] < (4 if freeway else 1):
            continue
        a, b = [complex(*(p-point)) / complex(*unit) for p in lines[i]]
        if a.real*b.real > 0 or abs(b-a) < .1 or abs((b-a).real) < .924*abs(b-a):
            continue
        w = (a.imag*b.real-b.imag*a.real)/(b.real-a.real)
        if abs(w) <= 16:
            matches.append((round(w, 1), int(tags[i])))
    if not matches:
        raise ValueError("disconnected approach")
    return min(matches, key=lambda r: abs(r[0]))


def trims(grid, middle, unit, length, ramp):
    """Clip only one continuous upper-road trace across both approaches."""
    tree, lines, tags = grid
    half = length/2 + 11
    area = sh.LineString([middle-half*unit, middle+half*unit])
    parts = []
    for i in tree.query(area, predicate="dwithin", distance=12):
        if tags[i] not in ((2,) if ramp else (1, 3)):
            continue
        a, b = [complex(*(p-middle)) / complex(*unit) for p in lines[i]]
        if abs(a-b) < .02 or abs(a.real-b.real) < .94*abs(a-b):
            continue
        low, high = sorted((x-a.real)/(b.real-a.real) for x in (-half, half))
        low, high = max(0, low), min(1, high)
        if low >= high:
            continue
        p, q = sorted([a+(b-a)*low, a+(b-a)*high], key=lambda z: z.real)
        if max(abs(p.imag), abs(q.imag)) > 8:
            continue
        if 0 < low < high < 1:
            raise ValueError("two stubs on one segment")
        # Positive preserves the start, negative the end, zero neither.
        keep = low if low > 0 else -high if high < 1 else 0
        parts.append((p.real, q.real, p.imag, q.imag, int(i), round(65536*keep)))
    last, w = -half, None
    for a, b, p, q, i, keep in sorted(parts):
        if abs(a-last) > .2 or (w is not None and abs(p-w) > .2):
            raise ValueError(f"ambiguous or disconnected crossing near {i}")
        last, w = b, q
        yield i, keep
    if abs(last-half) > .2:
        raise ValueError("missing end of crossing")


def station(axis, crossing):
    q = axis.intersection(crossing)
    if q.is_empty or not isinstance(q, sh.Point):
        raise ValueError("expected one point crossing")
    s = axis.project(q)
    d = np.array(axis.interpolate(s+5).coords[0]) - axis.interpolate(s-5).coords[0]
    return q, s, d/np.linalg.norm(d)


def generate(osm, lower, census, outbound, streets):
    rows = profile.route.vertices(profile.route.path(*profile.route.survey(osm)))
    ways = {w["id"]: w for w in json.loads(osm.read_bytes())["elements"] if w["type"] == "way"}
    below = sorted(json.loads(lower.read_bytes())["elements"], key=lambda w: w["id"])
    roads = {w["id"]: w for w in verify(below, LOWER)}
    records = sorted((r["attributes"] for r in json.loads(census.read_bytes())["features"]),
                     key=lambda r: r["STRUCTURE_NUMBER_008"])
    fields = {r["STRUCTURE_NUMBER_008"].strip(): r for r in verify(records, NBI)}
    widths = {k: r["DECK_WIDTH_MT_052"] for k, r in fields.items()}
    spans = list(profile.spans(rows, ways, widths, profile.lanes(rows, ways)))
    raw = verify(outbound.read_bytes(), OUTBOUND)
    points = np.frombuffer(raw, "<u4", offset=64).reshape(-1, 3)
    metres = (points[:, 0] & 0x1fffffff) / 100
    coords = points[:, 1:] / 100
    distance = np.r_[0, np.hypot(*np.diff(coords, axis=0).T).cumsum()]
    south = sh.LineString(coords)
    north = sh.LineString([(e/100, n/100) for _, e, n, *_ in rows])
    grid = road_grid(verify(streets.read_bytes(), STREETS))
    yield "namespace projector"
    yield ""
    yield "// Both directions share one deck. © OpenStreetMap contributors (ODbL 1.0)."
    yield "// FHWA NBI 2025. See docs/world/CROSSINGS.md and tools/terrain/i15_crossings.py."
    yield f"const TRIP_BRIDGES:[TripBridge;{len(CROSSINGS)}]=["
    trim = []
    for index, (j, old, k) in enumerate(CROSSINGS):
        keys, ref, label = profile.DECKS[j]
        upper = [geometry(ways[key]) for key in keys]
        bottom = roads[k]
        real = geometry(bottom)
        if (bottom["tags"]["highway"] != "motorway" or
                not ({"I 10", "I 15"} & set(bottom["tags"]["ref"].split(";")))):
            raise ValueError(f"wrong lower motorway at {label}")
        for key, curve in zip(keys, upper):
            station(real, curve)
            station(south, curve)
            chord = sh.LineString([curve.coords[0], curve.coords[-1]])
            if profile.layer(bottom) >= profile.layer(ways[key]) or curve.hausdorff_distance(chord) > 1.7:
                raise ValueError(f"check grade and shape at {label}")
        stats = fields[ref]
        length = stats["STRUCTURE_LEN_MT_049"]
        lane = int(stats["TRAFFIC_LANES_ON_028A"])
        roadway = stats["ROADWAY_WIDTH_MT_051"]
        _, de, dn, width, _, _ = spans[j]
        # A shallow bend may give different tangents on the two
        # carriageways. Fit one aligned axis between the outer joints.
        axes = [np.array(c.coords[-1])-c.coords[0] for c in upper]
        common = sum(u*np.sign(u.dot([de, dn]))/np.linalg.norm(u) for u in axes)
        unit = np.round(common/np.linalg.norm(common), 6)
        unit /= np.linalg.norm(unit)
        middle = np.mean([c.interpolate(.5, normalized=True).coords[0] for c in upper], axis=0)
        if not 0 < roadway <= width or any(abs(c.length-length) > 20 for c in upper):
            raise ValueError(f"check NBI backwall limits at {label}")
        ends = [middle+sign*unit*length*.5 for sign in (-1, 1)]
        deck = sh.LineString(ends)
        p, s, _ = station(south, deck)
        m = np.interp(s, distance, metres)
        q, _, axis = station(north, deck)
        shift, _ = at_normal(grid, q.coords[0], axis, True)
        # Cover the three painted return lanes and the intervening
        # skew across the entire measured width at this crossing.
        run = (7 + abs(shift) + .5*width*abs(unit.dot(axis))) / abs(np.linalg.det([unit, axis]))
        if real.distance(p) > 14 or min(deck.project(q), length-deck.project(q)) < run:
            raise ValueError(f"check registration at {label}")
        joins = []
        for end, sign in zip(ends, (-1, 1)):
            w, tag = at_normal(grid, end+14*sign*unit, unit)
            if abs(w) > 6.5 or any(abs(at_normal(grid, end+r*sign*unit, unit)[0]-w) > 2.5
                                  for r in (0, 7)):
                raise ValueError(f"uncertain approach at {label}")
            joins.append((w, (2.05, 3.85, 3.25, 7.10, 6.2)[tag]))
        divided = len(keys) > 1
        one = not divided and ways[keys[0]]["tags"].get("oneway") == "yes"
        style = 1 if one else 2 if divided else 0
        ramp = all(ways[key]["tags"]["highway"] == "motorway_link" for key in keys)
        trim.extend(trims(grid, middle, unit, length, ramp))
        comma = "," if index+1 < len(CROSSINGS) else ""
        yield f"    // {label} · {ref}"
        yield (f"    TripBridge{{span:{j},legacy:{old},metre:{m:.2f},east:{middle[0]:.2f},"
               f"north:{middle[1]:.2f},")
        yield (f"        de:{unit[0]:.6f},dn:{unit[1]:.6f},length:{length:.1f},road:{roadway:.1f},lanes:{lane},style:{style},"
               f"a:{joins[0][0]:.1f},aw:{joins[0][1]:.2f},b:{joins[1][0]:.1f},bw:{joins[1][1]:.2f}}}{comma}")
    yield "]"
    if len(set(i for i, _ in trim)) != len(trim):
        raise ValueError("a street segment was assigned to two decks")
    yield ""
    yield "// Signed Q16 cut positions on individual segments of the pinned TRS1."
    yield f"const TRIP_BRIDGE_CUTS:[(u64,i32);{len(trim)}]=["
    pairs = [f"({i},{k})" for i, k in sorted(trim)]
    for i in range(0, len(pairs), 6):
        yield "    " + ",".join(pairs[i:i+6]) + ("," if i+6 < len(pairs) else "")
    yield "]"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--query", action="store_true")
    ap.add_argument("files", type=Path, nargs="*", help="osm.json lower.json lengths.json i15-route.bin i15-streets.bin")
    args = ap.parse_args()
    if args.query:
        keys = sorted({row[2] for row in CROSSINGS})
        print('[out:json][timeout:45][date:"2026-12-29T09:35:05Z"];')
        print("way(id:" + ",".join(map(str, keys)) + ");out body geom;")
    elif len(args.files) == 5:
        print("\n".join(generate(*args.files)))
    else:
        ap.error("pass --query or the five local survey files")


if __name__ == "__main__":
    main()
