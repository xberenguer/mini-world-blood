"""Verify the indexed VPM1 pavement file with the Python standard library."""
import argparse
from pathlib import Path
import struct

if __package__:
    from . import check_inner_blocks as homes, check_roof_colors as pins
else:
    import check_inner_blocks as homes
    import check_roof_colors as pins

EDITION = (1466928, "3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571")
COUNTS = (5368, 160642, 933899, 387092, 355962, 190845)
CRC = 0xd0d90eb8
HEADER = struct.Struct("<4s15I")
WORD = struct.Struct("<Q")
ENTRY = struct.Struct("<I")
COLS, ROWS = 174, 76
WIDTH, HEIGHT = COLS * 64, ROWS * 64
LEFT, TOP = -6243, -1664
START = HEADER.size + ENTRY.size * COLS * ROWS
PREFIX = (b"VPM1", COLS, ROWS, 64, 8, -LEFT, -TOP, 3, 1798320081, START)
SITES = (54165504, "f70d0a9d242060c09eba8ca2733458511b2b05ed97602ad62ae03827b0ce3004")
# Illustration including wings, Fremont and STRAT corrections, KLAS,
# Country Club registration and Silverado Ranch registration and paths.
RESERVED = ((-99, 0, 1380, 832), (-221, -1220, -46, -1161), (168, -509, 290, -452),
            (1841, 160, 3051, 1520), (800, -450, 816, -434), (3996, 2560, 4111, 2619))

# 2x2 registrations in cliff215map, alexandermap and the two westtraffic
# corridors. A new tone must not become part of a traffic control.
PROBES = (
    (-6243, 693), (-6243, 708), (-6198, 743), (-6192, 772), (-6148, 830), (-6160, 833),
    (-6184, 330), (-6214, 330), (-6181, 355), (-6176, 292), (-6241, 333), (-6102, 447),
    (-2675, -992), (-2466, -967), (-2331, -950), (-2313, -951), (-2446, -967), (-2661, -993),
    (-1312, -834), (-1647, -611), (-1978, -380), (-1989, -370), (-1654, -604), (-1323, -824),
)


def population(bits):
    # Include the system Python 3.9 on macOS.
    return bits.bit_count() if hasattr(int, "bit_count") else bin(bits).count("1")


def positions(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def read_masks(raw):
    """Walk every section in order and prove unique, complete ownership."""
    if len(raw) < START or HEADER.unpack_from(raw)[:10] != PREFIX:
        raise ValueError("Wrong pavement grid or header")
    sections = masks = 0
    counts = [0, 0, 0]
    cursor = START
    for section in range(COLS * ROWS):
        start = ENTRY.unpack_from(raw, HEADER.size + section * ENTRY.size)[0]
        if not start:
            continue
        if start != cursor or cursor + 24 > len(raw):
            raise ValueError("Invalid or aliased section offset")
        sections += 1
        classes = struct.unpack_from("<3Q", raw, cursor)
        if not any(classes):
            raise ValueError("Empty occupied section")
        cursor += 24
        occupied = [0] * 64
        for tone, subblocks in enumerate(classes):
            for sub in positions(subblocks):
                if cursor + 8 > len(raw):
                    raise ValueError("Missing sample mask")
                bits = WORD.unpack_from(raw, cursor)[0]
                if not bits or bits & occupied[sub]:
                    raise ValueError("Empty or overlapping tone mask")
                occupied[sub] |= bits
                masks += 1
                cursor += 8
                counts[tone] += population(bits)
                x = section % COLS * 64 + sub % 8 * 8
                y = section // COLS * 64 + sub // 8 * 8
                yield x + LEFT, y + TOP, tone + 1, bits
    if cursor != len(raw):
        raise ValueError("Trailing pavement bytes")
    if HEADER.unpack_from(raw)[10:] != (sections, masks, sum(counts), *counts):
        raise ValueError("Inconsistent pavement coverage")


def lookup(raw, x, y):
    """Random access on a validated pack, including the negative coordinates."""
    u, v = x - LEFT, y - TOP
    if not 0 <= u < WIDTH or not 0 <= v < HEIGHT:
        return 0
    index = v // 64 * COLS + u // 64
    start = ENTRY.unpack_from(raw, HEADER.size + 4 * index)[0]
    if not start:
        return 0
    sub = 1 << ((v % 64 // 8) * 8 + u % 64 // 8)
    bit = 1 << ((v % 8) * 8 + u % 8)
    cursor = start + 24
    for tone, occupied in enumerate(struct.unpack_from("<3Q", raw, start), 1):
        if occupied & sub:
            rank = population(occupied & (sub - 1))
            if WORD.unpack_from(raw, cursor + 8 * rank)[0] & bit:
                return tone
        cursor += 8 * population(occupied)
    return 0


def inspect(raw, sites=None, terrain=None):
    grid = bytearray(WIDTH * HEIGHT)
    for x, y, tone, mask in read_masks(raw):
        for bit in positions(mask):
            u, v = x - LEFT + bit % 8, y - TOP + bit // 8
            at = v * WIDTH + u
            if sites is not None and not 1 <= (sites[at] & 63) <= 39:
                raise ValueError("Outside the verified plain brush")
            if terrain is not None:
                contact, sky = terrain
                if (contact[at] & 191) != 1 or not homes.clear_ground(sky, u, v):
                    raise ValueError("Blocked road receiver")
            grid[at] = tone
    traffic = tuple((x, y, x + 2, y + 2) for x, y in PROBES)
    for l, t, r, b in RESERVED + traffic:
        for y in range(t - TOP, b - TOP):
            if any(grid[y * WIDTH + l - LEFT:y * WIDTH + r - LEFT]):
                raise ValueError("Protected original map site")
    return grid


def clear_houses(grid, data):
    for _, x, y, row in homes.spans(data):
        top = homes.bounds(x, y, row)
        for v in range(top, y + 1):
            start = (v - TOP) * WIDTH + x - LEFT
            if any(grid[start:start + row[2]]):
                raise ValueError("Pavement overlaps a house or its raised body")


def check(pack, sites=None, ground=None, blocks=None):
    raw = pins.read(pack, EDITION)
    if pins.crc32c(raw) != CRC or HEADER.unpack_from(raw)[10:] != COUNTS:
        raise ValueError("Wrong pavement release")
    terrain = None
    if ground:
        city, mask = ground
        sky = [pins.read(city / name, (size, sha)) for name, size, sha in homes.SKY]
        terrain = pins.read(mask, homes.MASK), sky
    grid = inspect(raw, pins.read(sites, SITES) if sites else None, terrain)
    if blocks:
        clear_houses(grid, pins.read(blocks, homes.EDITION))
    print("Verified VPM1", *EDITION, f"{CRC:08x}")
    print("Sections, masks, assigned, dark, medium, pale", *COUNTS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--sites", type=Path)
    parser.add_argument("--ground", type=Path, nargs=2, metavar=("CITY", "MASK"))
    parser.add_argument("--blocks", type=Path)
    check(**vars(parser.parse_args()))
