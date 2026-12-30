"""Rebuild surveyed LAX parking lines and fit the shared jet silhouettes.

Only geometry supported by a nearby gate with the same stand reference
can host an aircraft. Keep the Overpass response and LAH1 inputs local.
See LAX-STANDS.md for sources, assumptions and reproduction.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re
import struct

import pyproj
import shapely as sh
from shapely.affinity import affine_transform
from shapely.ops import substring

if __package__:
    from . import check_la_basin as wire, check_la_basin_color as reader, lax_osm
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import lax_osm


SOURCE = Path(__file__).resolve().parents[2] / "src"
ORIGIN = (385288, 3768814)
SHIFT = (18000, 13000)
TO_LOCAL = pyproj.Transformer.from_crs(4326, 32611, always_xy=True)
# Size envelopes in metres, including the longest member of each family.
# Fit smaller members too. The wings sit closer to the nose on shorter jets.
SIZES = (
    ((31.68, 28.65),),                                # E75L
    ((37.57, 35.80),),                                # A320
    ((39.50, 35.90), (42.10, 35.90), (44.51, 35.80)), # B738, B38M, B739, B39M, A321, A21N
    ((62.80, 60.10),),                                # B789
    ((73.90, 64.80),),                                # B77W
)
PUSH = 7.5


def local(pos):
    x, y = TO_LOCAL.transform(pos["lon"], pos["lat"])
    return x - ORIGIN[0], y - ORIGIN[1]


def packed(p):
    """An eighth of a metre from the local southwest anchor."""
    x, y = (round((v + s) * 8) for v, s in zip(p, SHIFT))
    if not 0 <= x < 65536 or not 0 <= y < 65536:
        raise ValueError("LAX stand point outside range")
    return (x << 16) + y


def unpack(word):
    return (word >> 16) / 8 - SHIFT[0], (word & 65535) / 8 - SHIFT[1]


def quantized(line):
    return sh.LineString([unpack(packed(p)) for p in line.coords])


def terminal():
    """Read the already published base of LARIAC 1654917, including courtyards."""
    text = (SOURCE / "laxhall.blood").read_text()
    words = iter(int(x, 16) for x in re.findall(r"0x([0-9a-f]+)", text))
    rings = []
    for _ in range(next(words) & 65535):
        path = []
        for _ in range(next(words)):
            word = next(words)
            path.append((-15800 + (word & 4095) / 4, -12600 + (word >> 12) / 4))
        rings.append(path + [path[0]])
    shape = sh.build_area(sh.MultiLineString(rings))
    if round(shape.area) != 145254:
        raise ValueError("Review the revised LAX hall")
    return shape


def roofs(maps):
    """Audit against what the renderer draws, including its County repairs."""
    yield terminal()
    for name, edition in [("la-basin-buildings.bin", wire.CORE),
                          ("la-basin-repairs.bin", wire.NORTH)]:
        raw = (maps / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != edition.sha256:
            raise ValueError("Unregistered building edition")
        columns, rows = edition.header()[10:12]
        for i in range(edition.populated if edition.sparse else columns * rows):
            pos = 64 + i * (20 if edition.sparse else 16)
            tile = i
            if edition.sparse:
                tile, = struct.unpack_from("<I", raw, pos)
                pos += 4
            e = edition.extent[0] + 250 * (tile % columns) - ORIGIN[0]
            n = edition.extent[1] + 250 * (tile // columns) - ORIGIN[1]
            if -19100 < e < -13000 and -13700 < n < -10500:
                for shape, *_ in reader.records(raw, pos, e, n, False):
                    yield affine_transform(shape, [.5, 0, 0, .5, 0, 0])


def part(x1, x2, half, length, width):
    return sh.box(x1 * length, -half * width, x2 * length + PUSH, half * width)


def sweep(length, span):
    """Cover jet_outline in nose-local coordinates through the full push."""
    scale, w = length / 32.4, span / 28
    fuselage = part(0, 32.4, 1.8, scale, w)
    tail = part(26.6, 32.4, 5.0, scale, w)
    engines = part(11.55, 14.65, 6.02, scale, w)
    wings = sh.Polygon([((11.4 + .555 * abs(y)) * scale, y * w) for y in (-14, 0, 14)] +
                       [((17 + .285 * abs(y)) * scale + PUSH, y * w) for y in (14, 0, -14)])
    return sh.union_all([fuselage, tail, wings, engines])


def envelope(key):
    start = 0 if key == 0 else 1
    return sh.union_all([sweep(*size) for group in SIZES[start:key+1] for size in group])


HULLS = [envelope(i) for i in range(len(SIZES))]


def close(shape, tree):
    return shape.distance(tree.geometries[tree.nearest(shape)])


def key(ref):
    number, suffix = re.fullmatch(r"(\d+)([A-Z]?)", ref).groups()
    return int(number) * 32 + (ord(suffix) - 64 if suffix else 0)


def capacity(num):
    if num == 52:
        return 0
    if num in range(130, 160) or num in range(201, 226) or num in (410, 412, 414, 416, 418):
        return 4
    if num in range(70, 78):
        return 3
    if 11 <= num <= 49 or 60 <= num <= 86:
        return 2
    return None


@dataclass
class Position:
    ref: str
    path: sh.LineString
    way: int
    fit: int = -1
    zone: object = None

    @property
    def nose(self):
        return self.path.coords[0]

    @property
    def direction(self):
        x, y = self.nose
        a, b = unpack(packed(self.path.interpolate(10).coords[0]))
        d = math.hypot(x - a, y - b)
        return (x - a) / d, (y - b) / d

    def place(self, shape):
        dx, dy = self.direction
        return affine_transform(shape, [-dx, -dy, -dy, dx, *self.nose])

    def cart(self):
        """Starboard path plus footprint on every supported fuselage."""
        start = 0 if self.fit == 0 else 1
        return self.place(sh.union_all([
            sh.box(.2 * length - 3.5, -11.7 - 1.9 * (length >= 52),
                   .2 * length + 3.5, -2.4 - 1.9 * (length >= 52))
            for group in SIZES[start:self.fit+1] for length, _ in group
        ]))


def survey(path):
    gates = defaultdict(list)
    ways = defaultdict(list)
    for row in lax_osm.elements(path):
        kind = row["tags"].get("aeroway")
        ref = row["tags"].get("ref")
        if row["type"] == "node" and kind == "gate":
            gates[ref].append(sh.Point(local(row)))
        if row["type"] == "way" and kind in ("jet_bridge", "parking_position", "taxiway", "taxilane"):
            line = sh.LineString([local(p) for p in row["geometry"]])
            ways[kind].append((ref, row["id"], line))
    return gates, ways


def matches(gates, ways):
    tips = sh.STRtree([sh.Point(line.coords[end]) for _, _, line in ways["jet_bridge"] for end in (0, -1)])
    best = {}
    for ref, way, line in ways["parking_position"]:
        if ref not in gates or capacity(key(ref) // 32) is None or line.length < 38:
            continue
        for sign in (1, -1):
            path = sh.LineString(list(line.coords)[::sign])
            a, b = sh.Point(path.coords[0]), sh.Point(path.coords[-1])
            for node in gates[ref]:
                distance = a.distance(node)
                if distance > 60 and not (distance <= 80 and close(a, tips) < 12):
                    continue
                if b.distance(node) < distance + 12:
                    continue
                if ref not in best or (distance, way) < best[ref][:2]:
                    best[ref] = (distance, way, path)
    return [Position(ref, quantized(best[ref][2].simplify(.20)), best[ref][1])
            for ref in sorted(best, key=key)]


def fit(stands, ways, maps):
    walls = sh.STRtree(list(roofs(maps)))
    taxi = sh.STRtree([line for kind in ("taxiway", "taxilane") for _, _, line in ways[kind]])
    # Protect the smallest supported plane first at every mapped stand,
    # then enlarge the ones with room for longer or broader aircraft.
    for size in range(len(SIZES)):
        for p in stands:
            max_size = capacity(key(p.ref) // 32)
            if size > max_size or (size == 0 and max_size != 0):
                continue
            if p.path.length < max(l for l, _ in SIZES[size]) + PUSH:
                continue
            zone = p.place(HULLS[size])
            if close(zone, walls) < 1.0 or close(zone, taxi) < 3.0:
                continue
            if any(zone.distance(q.zone) < 1.5 for q in stands if q is not p and q.zone is not None):
                continue
            p.fit, p.zone = size, zone
    for p in stands:
        if p.fit < 0:
            continue
        cart = p.cart()
        if close(cart, walls) < 1 or close(cart, taxi) < 3 or any(
            cart.distance(q.zone) < 1 for q in stands if q is not p and q.zone is not None
        ):
            raise ValueError(f"Service cart clearance at {p.ref}")
    return stands


def stow(stands, bridges):
    """Retract a surveyed bridge endpoint only where it enters a jet sweep."""
    jets = sh.STRtree([p.zone for p in stands if p.fit >= 0])
    carts = sh.STRtree([p.cart() for p in stands if p.fit >= 0])
    trimmed = 0
    for _, way, line in bridges:
        start, end = 0, line.length
        if close(line, jets) < 1.9:
            while start < end and close(line.interpolate(start), jets) < 2:
                start += .25
            while start < end and close(line.interpolate(end), jets) < 2:
                end -= .25
            trimmed += 1
        if end <= start:
            raise ValueError(f"Missing bridge passage at {way}")
        line = quantized(substring(line, start, end))
        if close(line, jets) < 1.7 or close(line, carts) < 1.7:
            raise ValueError(f"Review bridge clearance at {way}")
        yield line
    print("Partially retracted jet bridges", trimmed)


def encode(stations, bridges):
    schedules = [p for p in stations if p.fit >= 0]
    if math.gcd(47, len(schedules)) != 1:
        raise ValueError("Review the schedule permutation")
    # Spread nearby stands across dissimilar times. 4144 = 148 × 28
    # stand-days in the model. No personal or observed identities survive.
    slots = {p.ref: (2 * (i * 47 % len(schedules)) + 1) * 4144 // (2 * len(schedules))
             for i, p in enumerate(schedules)}
    lead = []
    for p in stations:
        knots = [packed(xy) for xy in p.path.coords]
        if not 2 <= len(knots) <= 255:
            raise ValueError("Review LAX stand length")
        lead.extend([key(p.ref) << 16 | (p.fit + 1) << 8 | len(knots),
                     slots.get(p.ref, 0), packed(p.path.interpolate(10).coords[0]), *knots])
    jetways = []
    for line in stow(stations, bridges):
        jetways.extend([len(line.coords), *(packed(p) for p in line.coords)])
    return lead, jetways


def table(name, words):
    out = [f"priv fn {name}()->[u32;{len(words)}] {{", "    ["]
    for i in range(0, len(words), 8):
        out.append("        " + ",".join(f"0x{k:08x}" for k in words[i:i+8]) + ",")
    return "\n".join(out + ["    ]", "}", ""])


def build(path, maps):
    gates, ways = survey(path)
    stations = fit(matches(gates, ways), ways, maps)
    bridges = ways["jet_bridge"]
    lead, jetways = encode(stations, bridges)
    print("Gate lines", len(stations), "fit by size", sorted(Counter(p.fit for p in stations).items()))
    print("Vacant", [p.ref for p in stations if p.fit < 0], "jet bridges", len(bridges))
    return "\n".join([
        "namespace projector", "",
        "// © OpenStreetMap contributors, ODbL 1.0, " + lax_osm.STAMP + ".",
        "// Generated by tools/terrain/lax_stands.py. See tools/terrain/LAX-STANDS.md.",
        table("lax_leads", lead),
        table("lax_jetways", jetways),
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("maps", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    new = build(args.survey, args.maps)
    target = SOURCE / "laxstandmap.blood"
    if args.write:
        target.write_text(new)
    elif new != target.read_text():
        raise SystemExit("LAX stand layout differs")
