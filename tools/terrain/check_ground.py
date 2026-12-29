"""Validate VGM1 with the standard library. Optional inputs prove registration."""
import argparse
from pathlib import Path
import struct

if __package__:
    from . import check_pavement as roads
else:
    import check_pavement as roads

pins, homes = roads.pins, roads.homes
WIDTH, HEIGHT = roads.WIDTH, roads.HEIGHT
LEFT, TOP = roads.LEFT, roads.TOP
HEADER = struct.Struct("<4s15I")
WORD = struct.Struct("<I")
START = HEADER.size + (HEIGHT + 1) * WORD.size
PREFIX = (b"VGM1", WIDTH, HEIGHT, -LEFT, -TOP, 15, 3, 1798320081, START)
EDITION = (2655920, "3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4")
COUNTS = (659099, 3712869, 4864, 510292, 2661585, 540992, 0)
CRC = 0xf3c813f9
SITES = (WIDTH * HEIGHT, "476faabbe2511fd51b3f4aa689b16004f90788de213260eae713f4a7087719b0")
# Exclude whole local registrations that reach the earth brushes. This
# includes the country club, painted gardens, pools, transport and venues.
RESERVED = roads.RESERVED + tuple((x, y, x + 2, y + 2) for x, y in roads.PROBES) + (
    (600, -640, 1168, -282), (4506, -350, 4582, -294), (-1172, 2552, -1166, 2558),
    (-779, 2241, -773, 2247), (-3131, 108, -3129, 110), (-1473, 2604, -1471, 2606),
    (3842, 2733, 3878, 2776), (-4263, 110, -4261, 112), (3805, 2816, 3810, 2819),
    (-112, -1488, -73, -1453), (284, -502, 307, -482), (-532, -1359, -484, -1311),
    (65, -700, 92, -655), (428, -228, 486, -186), (524, -246, 730, -85),
    (87, -1248, 107, -1226), (-344, -1070, -202, -965), (1777, 1198, 1846, 1256),
    (-257, -1191, -210, -1135), (-189, -1174, -110, -1115), (1700, 202, 1882, 338),
    (-1373, -747, -1280, -686), (-2102, 999, -2032, 1049), (1312, 786, 1408, 859),
)


def runs(raw):
    """Require canonical runs and count all covered samples independently."""
    if len(raw) < START or HEADER.unpack_from(raw)[:9] != PREFIX:
        raise ValueError("Unregistered VGM1 header")
    counts = HEADER.unpack_from(raw)[9:]
    rows = struct.unpack_from("<4865I", raw, HEADER.size)
    if rows[0] or not rows[-1] or rows[-1] != counts[0] or len(raw) != START + WORD.size * rows[-1]:
        raise ValueError("Incorrect extent or row directory")
    levels = [0, 0, 0, 0]
    nonempty = 0
    for v, (first, end) in enumerate(zip(rows, rows[1:])):
        if first > end or end > rows[-1]:
            raise ValueError("Non-monotone row directory")
        nonempty += first < end
        stop = previous = length = 0
        for j in range(first, end):
            value = WORD.unpack_from(raw, START + 4 * j)[0]
            u, code, w = value & 16383, (value >> 14) & 63, (value >> 20) + 1
            if (code & 15) == 0 or (code >> 4) == 0 or u < stop or u + w > WIDTH:
                raise ValueError("Invalid, overlapping or off-grid run")
            if u == stop and code == previous and length != 4096:
                raise ValueError("Unnecessary subdivision of ground run")
            previous, stop, length = code, u + w, w
            levels[code >> 4] += w
            yield v, u, w, code
    if counts != (rows[-1], sum(levels), nonempty, *levels[1:], 0):
        raise ValueError("Wrong totals or nonzero reserved field")


def lookup(raw, x, y):
    """World coordinates to packed tone and weight on a validated file."""
    u, v = x - LEFT, y - TOP
    if not 0 <= u < WIDTH or not 0 <= v < HEIGHT:
        return 0
    first, end = struct.unpack_from("<II", raw, HEADER.size + v * 4)
    while first < end:
        middle = (first + end) // 2
        value = WORD.unpack_from(raw, START + middle * WORD.size)[0]
        start = value & 16383
        if u < start:
            end = middle
        elif u > start + (value >> 20):
            first = middle + 1
        else:
            return (value >> 14) & 63
    return 0


def inspect(raw, sites=None, terrain=None, pavement=None):
    grid = bytearray(WIDTH * HEIGHT)
    for v, u, w, code in runs(raw):
        at = v * WIDTH + u
        if pavement is not None and any(pavement[at:at + w]):
            raise ValueError("VGM1 overlaps a pavement sample")
        if sites is not None:
            for tag in sites[at:at + w]:
                if not 1 <= (tag & 127) <= 97:
                    raise ValueError("Outside the registered plain ground")
        if terrain is not None:
            contact, sky = terrain
            for j in range(w):
                if contact[at + j] & 191 or not homes.clear_ground(sky, u + j, v):
                    raise ValueError("Foreground or solar conflict")
        grid[at:at + w] = bytes([code]) * w
    for l, t, r, b in RESERVED:
        for y in range(t - TOP, b - TOP):
            if any(grid[y * WIDTH + l - LEFT:y * WIDTH + r - LEFT]):
                raise ValueError("Protected ground")
    return grid


def check(pack, sites=None, ground=None, blocks=None, pavement=None):
    raw = pins.read(pack, EDITION)
    if pins.crc32c(raw) != CRC or HEADER.unpack_from(raw)[9:] != COUNTS:
        raise ValueError("Unexpected ground release")
    terrain = None
    if ground:
        city, mask = ground
        sky = [pins.read(city / name, (size, sha)) for name, size, sha in homes.SKY]
        terrain = pins.read(mask, homes.MASK), sky
    asphalt = roads.inspect(pins.read(pavement, roads.EDITION)) if pavement else None
    grid = inspect(raw, pins.read(sites, SITES) if sites else None, terrain, asphalt)
    if blocks:
        roads.clear_houses(grid, pins.read(blocks, homes.EDITION))
    print("Verified VGM1", *EDITION, f"{CRC:08x}")
    print("Runs, samples, populated rows, strengths", *COUNTS[:-1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--sites", type=Path)
    parser.add_argument("--ground", type=Path, nargs=2, metavar=("CITY", "MASK"))
    parser.add_argument("--blocks", type=Path)
    parser.add_argument("--pavement", type=Path)
    check(**vars(parser.parse_args()))
