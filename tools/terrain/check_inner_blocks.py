"""Verify the registered original-map overlay using only the standard library."""
import argparse
from pathlib import Path
import struct

if __package__:
    from . import check_roof_colors as pins
else:
    import check_roof_colors as pins


EDITION = (1851652, "a1f275092d81eeba4eaebae8394063639a2d0042b56cfaab8c1658aa6d467e84")
CRC = 0x420e687c
COUNTS = (41279, 226076, 947149)
PROJECTED = 1354653
COLORED = 196754
HEADER = struct.Struct("<4s7I")
TILES = 128 * 84
START = 32 + 4 * (TILES + 1)
MASK = (54165504, "bb227020e508a1fccbd27a31f42f5c0dc44b689918eff77fb39171f223e3f09c")
SKY = (
    ("summerlin.bin", 84983844, "ddfe58b15faf50245709c74b61d682bdafbf5581c74bd25979912b56e64c0dd2"),
    ("west.bin", 84983844, "0b57c9ec2fb04d42336bc70f743277a96ddefe65d3aaa2dc0ce4405ae96411bc"),
    ("sun.bin", 21286236, "d1c777b9809fc24ebb6658866bb61b2df0fc88cab52f58324ca83c361e3f1d23"),
)


def spans(data):
    if len(data) < START:
        raise ValueError("Short span directory")
    count = HEADER.unpack_from(data)[4]
    directory = struct.unpack_from("<10753I", data, 32)
    if directory[0] or directory[-1] != count or len(data) != START + 8 * count:
        raise ValueError("Unregistered span count")
    for tile, (first, end) in enumerate(zip(directory, directory[1:])):
        if end < first or end > count:
            raise ValueError("Invalid directory order")
        left, top = -18944 + tile % 128 * 256, -10752 + tile // 128 * 256
        last = -1
        for i in range(first, end):
            at = START + i * 8
            block = data[at:at + 8]
            u, v = block[:2]
            value = v * 256 + u
            if value <= last:
                raise ValueError("Repeated or out-of-order row")
            last = value
            yield i, left + u, top + v, block


def original(blocks, colors):
    raw = pins.read(blocks, pins.VLB)
    paint = pins.read(colors, pins.VRC)
    offset = pins.HEADER.size + (pins.SPANS[0] + 1) // 2
    previous = set()
    for i, x, y, row in spans(raw):
        if 3357 <= x < 4893 and -1664 <= y < 1536:
            ink = (paint[offset + i // 2] >> (4 * (i % 2))) & 15
            colored = row[:5] + bytes((row[5] | (ink << 4),)) + row[6:]
            previous.add((x, y, colored))
    if len(previous) != 47353:
        raise ValueError("Incomplete previous coverage")
    return previous


def bounds(x, y, row):
    _, _, width, _, height, style, offset, rows = row
    top = y - (height + 1) // 3
    if (not 1 <= width <= 200 or not 3 <= height <= 40 or style & 12 or
            not offset < rows <= 160 or x < -6241 or x + width > 4891 or
            y < -1650 or y >= 3198 or top < -1664 or
            (x < 1380 and x + width > -99 and y >= 0 and top < 832)):
        raise ValueError("Reserved position or malformed span")
    return top


def clear_ground(sky, u, v):
    if u < 5376:
        plate, local, width, start = u // 2688, u % 2688, 1344, 33 + 6 * 2688 * 4864
    else:
        plate, local, width, start = 2, u - 5376, 2880, 33
    at = start + 2 * (v // 2 * width + local // 2)
    bit = local % 2 + 2 * (v % 2)
    return sky[plate][at] & (1 << bit)


def inspect(raw, counts, previous=None, terrain=None):
    if len(raw) < START or HEADER.unpack_from(raw) != (b"VIB1", 128, 84, *counts, 256, 8):
        raise ValueError("Unexpected VIB1 header")
    occupied = bytearray(MASK[0])
    feet = projected = colored = 0
    for _, x, y, row in spans(raw):
        top = bounds(x, y, row)
        if previous is not None:
            previous.discard((x, y, row))
        colored += (row[5] >> 4) != 0
        for u in range(x + 6243, x + 6243 + row[2]):
            at = (y + 1664) * 11136 + u
            if occupied[at] & 1:
                raise ValueError("Duplicate ground receiver")
            occupied[at] |= 1
            feet += 1
            for v in range(y + 1664, top + 1663, -1):
                if not occupied[at] & 2:
                    if terrain:
                        mask, sky = terrain
                        if mask[at] & 191 or not clear_ground(sky, u, v):
                            raise ValueError("Blocked foreground or solar tap")
                    occupied[at] |= 2
                    projected += 1
                at -= 11136
    if feet != counts[2] or previous:
        raise ValueError("Missing previous span or inconsistent ground coverage")
    return projected, colored


def check(pack, prior=None, ground=None):
    raw = pins.read(pack, EDITION)
    if pins.crc32c(raw) != CRC:
        raise ValueError("Unexpected CRC32C")
    previous = original(*prior) if prior else None
    terrain = None
    if ground:
        city, mask = ground
        sky = [pins.read(city / name, (size, sha)) for name, size, sha in SKY]
        terrain = pins.read(mask, MASK), sky
    if inspect(raw, COUNTS, previous, terrain) != (PROJECTED, COLORED):
        raise ValueError("Unexpected coverage or class count")
    print("Verified VIB1", *EDITION, f"{CRC:08x}")
    print("Buildings, spans, ground, projected, colored spans", *COUNTS, PROJECTED, COLORED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--prior", type=Path, nargs=2, metavar=("VLB1", "VRC1"))
    parser.add_argument("--ground", type=Path, nargs=2, metavar=("CITY", "MASK"))
    check(**vars(parser.parse_args()))
