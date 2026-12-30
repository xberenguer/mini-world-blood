"""Classify subcell brightness and vegetation in the 40 pinned LA windows.

LAF1 stores a four-bit correction to LAG1, never source pixels. Values are
in UTM zone 11N, 8 m north-first, two samples per byte, west sample low.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import os
import struct
import tempfile

from la_basin_sources import AIR, load_naip, verify, verify_naip
from pack_sphere import crc32c

DIGEST = "0c2bf3176d70371446db98b6cd1fdb240862cc61b6be22896c67264f556d430f"
W, H = 16000, 12000
WEST, NORTH = 320000, 3808000
SIZE = 64 + W * H // 2 + 4
BASE = 58372868, "6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa", ()
HEADER = struct.pack("<4s15I", b"LAF1", SIZE, 32611, WEST, NORTH, W, H, 8, 4,
                     2024, 0x85436709, 40, 0, 0, 0, 0)


def linear(v, axis):
    """4:1 sample centres give exact one-eighth interpolation weights."""
    import numpy as np
    a = np.moveaxis(v, axis, 0)
    out = np.empty((4 * (len(a) - 2), *a.shape[1:]), dtype=np.int32)
    for j, (i, w) in enumerate(((0, 5), (0, 7), (1, 1), (1, 3))):
        end = i + len(a) - 2
        out[j::4] = a[i:end] * (8 - w) + a[i+1:end+1] * w
    return np.moveaxis(out, 0, axis)


def classify(a, locations, color):
    """Return one bounded material code per source site."""
    import numpy as np
    if locations.shape != color.shape or a.shape != (4*(len(color)-2), 4*(color.shape[1]-2), 3):
        raise ValueError("Mismatched basin halo")
    # Match the renderer's bit replication. Keep a halo from the full
    # basin, including where two separate 16 km source windows touch.
    rgb = color.astype(np.int32)
    r = rgb >> 11
    g = (rgb >> 5) & 63
    b = rgb & 31
    r, g, b = 8*r + r//4, 4*g + g//16, 8*b + b//4
    low = 2*r + 5*g + b
    low = (linear(linear(low, 1), 0) + 32) // 64
    surface = (locations[1:-1, 1:-1] >> 12).repeat(4, axis=0).repeat(4, axis=1)
    r, g, b = np.moveaxis(a.astype(np.int16), 2, 0)
    valid = (surface != 8) & ~((r == 253) & (g == 253) & (b == 253))
    # Express differences relative to the surrounding surface, and
    # limit both deep photographic shadows and high-reflectance roofs.
    d = (2*r + 5*g + b - low + 4) // 8
    q = np.searchsorted([-74, -46, -26, -11, 10, 25, 45, 73], d).astype(np.uint8)
    # 0 means untouched, 1..4 darker, 5..8 lighter.
    q = np.where(q <= 4, 4-q, q).astype(np.uint8)
    plant = (2*g-r-b >= 17) & (g-r >= -3) & (g-b >= 9) & (g >= 35)
    earth = ~plant & (r-g >= 11) & (g-b >= 11) & (b >= 32)
    q[plant] = 9 + np.searchsorted([-43, -17, 9], d[plant]).astype(np.uint8)
    q[earth] = 13 + np.searchsorted([-22, 22], d[earth]).astype(np.uint8)
    q[~valid] = 0
    return q, int(valid.sum()), int(((surface != 8) & ~valid).sum())


def make(folder, basin, output):
    import numpy as np
    from PIL import Image
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Use a new path outside the checkout")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    verify(basin, BASE)
    verify_naip(folder)
    def field(offset):
        raw = np.memmap(basin, dtype="<u2", shape=(H//4, W//4), mode="r", offset=offset)
        return np.pad(raw, 1, mode="edge")
    locations, colors = field(64), field(24000064)
    counts = np.zeros(16, np.int64)
    valid = gaps = 0
    with tempfile.NamedTemporaryFile(dir=output.parent) as scratch:
        scratch.write(HEADER)
        scratch.truncate(SIZE)
        scratch.flush()
        grid = np.memmap(scratch.name, dtype="u1", shape=(H, W//2), offset=64, mode="r+")
        for window in load_naip(folder):
            e, n = map(int, AIR.fullmatch(window.name).groups())
            x, y = (e-WEST)//8, (NORTH-n)//8-2000
            with Image.open(window) as im:
                if im.size != (2000, 2000) or im.mode != "RGB":
                    raise ValueError("Unexpected window")
                for row in range(0, 2000, 200):
                    sy, sx = (y+row)//4, x//4
                    region = np.s_[sy:sy+52, sx:sx+502]
                    q, ok, missing = classify(np.asarray(im.crop((0,row,2000,row+200))),
                                               locations[region], colors[region])
                    grid[y+row:y+row+200, x//2:x//2+1000] = q[:,::2] | (q[:,1::2] << 4)
                    counts += np.bincount(q.ravel(), minlength=16)
                    valid += ok
                    gaps += missing
            print(window.name, valid, gaps, flush=True)
        if (valid, gaps) != (135735876, 556):
            raise ValueError("Check missing data or sea classification")
        grid.flush()
        del grid
        scratch.seek(0)
        body = scratch.read(SIZE-4)
        crc = crc32c(body)
        scratch.write(struct.pack("<I", crc))
        scratch.flush()
        if crc != 0x09fe2c4c or sha256(body + struct.pack("<I", crc)).hexdigest() != DIGEST:
            raise ValueError("Unexpected material edition")
        os.link(scratch.name, output)
    print("Valid, missing, codes", valid, gaps, counts.tolist())
    print(SIZE, f"{crc:08x}", sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "basin", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    make(args.folder, args.basin, args.output)
