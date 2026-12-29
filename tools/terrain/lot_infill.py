"""Verify or build the pinned local VLT1 infill without changing a released pack."""
import argparse
from bisect import bisect_left
import hashlib
import os
from pathlib import Path
import re
import struct
import sys

import numpy as np
import shapely

if __package__:
    from . import lots
    from .export import HOMES, LOT_INFILL as INFILL
else:
    import lots
    from export import HOMES, LOT_INFILL as INFILL


ROOT = Path(__file__).resolve().parents[2]
START = 32 + 4 * 10753
RINGS = (117545, "2826c7b5230857170515764bb7ea5cbaeaaef181a3db15028d6a51ce7c6ae2d4")
HEIGHTS = (1161, "bf5d8c7a03cc04246cdb942e12c0eb13044a1eb2595142219c3b09b6f96ec2a7")
PAVEMENT = "bdf20da3c789d23ed2729ee9651a1ab5c0fb84acb2dfde21cf2a334a3c6f0084"


def additions(folder):
    """Only the reviewed 1,033 projected rings and original height sentinels."""
    lots.checked(folder / "addition.wkb", *RINGS)
    lots.checked(folder / "heights.npy", *HEIGHTS)
    raw = (folder / "addition.wkb").read_bytes()
    heights = np.load(folder / "heights.npy", allow_pickle=False)
    rings = []
    pos = 0
    while pos < len(raw):
        n, = struct.unpack_from("<I", raw, pos)
        pos += 4
        rings.append(raw[pos:pos+n])
        pos += n
    if pos != len(raw) or len(rings) != 1033 or heights.shape != (1033,):
        raise ValueError("Incomplete extension")
    return lots.encode(shapely.from_wkb(rings), heights)


def merge(base, extra):
    """Stable per-section merge in lots.encode order. All old records survive."""
    def section(data, index, tile):
        return data[START + 8*int(index[tile]):START + 8*int(index[tile+1])]

    a, b = (np.frombuffer(data, "<u4", 10753, 32) for data in (base, extra))
    counts = [sum(struct.unpack_from("<I", data, offset)[0] for data in (base, extra))
              for offset in (12, 16, 20)]
    out = bytearray(struct.pack("<4s7I", b"VLT1", 128, 84, *counts, 256, 8))
    out.extend((a+b).astype("<u4").tobytes())
    for tile in range(10752):
        old = section(base, a, tile)
        if b[tile] == b[tile+1]:
            out.extend(old)
            continue
        combined = old + section(extra, b, tile)
        rows = [combined[i:i+8] for i in range(0, len(combined), 8)]
        out.extend(b"".join(sorted(rows, key=lambda row: (row[1], row[0]))))
    return out


def pavement_rows(source):
    """Read all three material modes in the exact reviewed 97a07c8 table."""
    if hashlib.sha256(source).hexdigest() != PAVEMENT:
        raise ValueError("Recheck the outer pavement edition before using this layer")
    groups = re.findall(rb"priv fn outer_pavement_(\d+)\([^\n]+\n    let samples=\[([^\]]+)\]", source)
    points = set()
    for tile, block in groups:
        y, x = divmod(int(tile), 128)
        for word in re.findall(rb"0x[0-9a-f]+", block):
            dy, dx = divmod(int(word, 16) & 65535, 256)
            points.add((y*256 + dy)*lots.WIDTH + x*256 + dx)
    if len(groups) != 19 or len(points) != 5811:
        raise ValueError("Incomplete pavement coverage")
    return sorted(points)


def veto(data, points):
    """Same one-sample halo as lot_cover, in global coordinates across seams."""
    index = np.frombuffer(data, "<u4", 10753, 32)
    receivers = {(p // lots.WIDTH // 256, p % lots.WIDTH // 256) for p in points}
    # A span can originate to the west and its lifted roof can reach north.
    # The halo also allows one sample across the opposite section edges.
    tiles = {y*128+x for row, col in receivers
             for y in range(max(0, row-1), min(84, row+2))
             for x in range(max(0, col-1), min(128, col+2))}
    for tile in sorted(tiles):
        start, stop = index[tile:tile+2]
        for i in range(int(start), int(stop)):
            x, y, width, _, h = struct.unpack_from("<5B", data, START+8*i)
            x += tile % 128 * 256
            y += tile // 128 * 256
            for v in range(y-(h+1)//3-1, y+2):
                left = v*lots.WIDTH + max(0, x-1)
                right = v*lots.WIDTH + min(lots.WIDTH, x+width+1)
                j = bisect_left(points, left)
                if j < len(points) and points[j] < right:
                    raise ValueError(f"Outer pavement conflict at span {i}")


def build(previous, folder, pavement):
    lots.checked(previous, *HOMES[1:])
    points = pavement_rows(pavement)
    extra = additions(folder)
    veto(extra, points)
    result = merge(previous.read_bytes(), extra)
    veto(result, points)
    if (len(result), hashlib.sha256(result).hexdigest()) != INFILL[1:]:
        raise ValueError("Unregistered VLT1 infill")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="Published 214,334-footprint lots.bin")
    parser.add_argument("extension", type=Path, help="Directory with addition.wkb and heights.npy")
    parser.add_argument("target", type=Path, help="Combined lots.bin to verify or create")
    parser.add_argument("--pavement", type=Path, default=ROOT/"src/outerpavement.blood",
                        help="Registered Blood source or - for stdin")
    parser.add_argument("--write", action="store_true", help="Create a new file outside the checkout")
    args = parser.parse_args()
    if args.write and args.target.resolve().is_relative_to(ROOT):
        parser.error("Keep local files outside the checkout")
    if args.pavement == Path("-"):
        source = sys.stdin.buffer.read(80000)
    else:
        lots.checked(args.pavement, 77459, PAVEMENT)
        source = args.pavement.read_bytes()
    data = build(args.previous, args.extension, source)
    if args.write:
        with args.target.open("xb") as dest:
            dest.write(data)
    lots.checked(args.target, *INFILL[1:])
    if args.target.read_bytes() != data:
        raise ValueError("Merged spans differ")
    print("19 pavement sections, 5811 samples, no projected contacts including halo")
    print(*INFILL)


if __name__ == "__main__":
    os.umask(0o077)
    main()
