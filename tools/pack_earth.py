"""Pack monthly NASA land cover, night light intensity and GMT relief offline."""

from argparse import ArgumentParser
import hashlib
import os
from pathlib import Path
import struct
import tempfile

import numpy as np
from PIL import Image

from pack_sphere import crc32c


WIDTH, HEIGHT, RECORD = 2700, 1350, 16
MANIFEST = Path(__file__).with_name("earth_inputs.txt")


def verify(root):
    pins = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        digest, source = line.split()
        path = root / source.rsplit("/", 1)[1]
        if path.name in pins or not path.is_file() or path.is_symlink():
            raise ValueError(f"Missing, repeated or linked source {path.name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected source {path.name}")
        pins[path.name] = path
    if len(pins) != 15:
        raise ValueError("Need twelve months, two hemispheres and the night survey")
    return pins


def four(block):
    """Mean the four equal angular children, rounding to the nearest integer."""
    return (block[0::2, 0::2] + block[1::2, 0::2] +
            block[0::2, 1::2] + block[1::2, 1::2] + 2) // 4


def reflectance(path):
    with Image.open(path) as src:
        if src.size != (2 * WIDTH, 2 * HEIGHT) or src.mode != "RGB":
            raise ValueError("Wrong monthly grid")
        values = four(np.asarray(src, dtype=np.uint16)) >> 3
    return (values[:, :, 0] << 10) | (values[:, :, 1] << 5) | values[:, :, 2]


def table(counts):
    """Split a 5-bit RGB histogram on its largest weighted variation."""
    occupied = np.flatnonzero(counts)
    if len(occupied) < 256:
        raise ValueError("Insufficient distinct measurements")
    rgb = np.column_stack([(np.arange(32768) >> i) & 31 for i in (10, 5, 0)])
    weights = counts.astype(np.int64)

    def group(ids):
        w = weights[ids]
        n = w.sum()
        centers = (rgb[ids] * w[:, None]).sum(axis=0)
        var = (rgb[ids] ** 2 * w[:, None]).sum(axis=0) - (centers ** 2 // n)
        axis = int(np.argmax(var))
        return int(var[axis]), axis, ids

    pools = [group(occupied)]
    while len(pools) < 256:
        i = max(range(len(pools)), key=lambda j: pools[j][0])
        _, axis, ids = pools.pop(i)
        ordered = ids[np.argsort(rgb[ids, axis], kind="stable")]
        acc = np.cumsum(weights[ordered])
        half = np.searchsorted(acc, (acc[-1] + 1) // 2) + 1
        split = min(int(half), len(ordered) - 1)
        pools.extend((group(ordered[:split]), group(ordered[split:])))
    lookup = np.zeros(32768, dtype=np.uint8)
    colors = np.zeros(256, dtype="<u4")
    for i, (_, _, ids) in enumerate(pools):
        lookup[ids] = i
        w = weights[ids]
        n = w.sum()
        r, g, b = ((rgb[ids] * 8 + 4) * w[:, None]).sum(axis=0) // n
        colors[i] = r * 65536 + g * 256 + b
    return lookup, colors


def overlap(a, axis):
    """Four inputs to three outputs with exact area weights, numerator only."""
    p = np.moveaxis(a, axis, 0)
    blocks = p.reshape(len(p) // 4, 4, *p.shape[1:])
    reduced = np.stack((3 * blocks[:, 0] + blocks[:, 1],
                        2 * (blocks[:, 1] + blocks[:, 2]),
                        blocks[:, 2] + 3 * blocks[:, 3]), axis=1)
    return np.moveaxis(reduced.reshape(-1, *p.shape[1:]), 0, axis)


def lights(path):
    with Image.open(path) as src:
        if src.size != (3600, 1800) or src.mode != "RGB":
            raise ValueError("Wrong night grid")
        red, green, blue = np.moveaxis(np.asarray(src, dtype=np.int32), 2, 0)
    # The published composite includes blue land and ice. Suppress that
    # background, retaining the warmer city and settlement signal.
    strength = np.clip((3 * red + green - blue - 85) * 2 // 5, 0, 255)
    return ((overlap(overlap(strength, 0), 1) + 8) // 16).astype(np.uint8)


def elevation(paths):
    halves = []
    for hemisphere in ("W180", "E000"):
        key = f"S90{hemisphere}.earth_relief_04m_p.jp2"
        with Image.open(paths[key]) as src:
            a = np.asarray(src)
            if a.shape != (2700, 2700) or a.dtype != np.uint16:
                raise ValueError("Wrong relief encoding")
            # GMT signed 16 bit, half metres. Pillow exposes offset binary.
            halves.append(four(a.astype(np.int32) - 32768))
    heights = (np.hstack(halves) + 1) // 2
    if not (-7000 < heights[675, 300] < -2000 and 300 < heights[404, 486] < 1600):
        raise ValueError("Relief orientation or scale mismatch")
    return heights


def build(root, target):
    paths = verify(root)
    cells = np.zeros((HEIGHT, WIDTH, RECORD), dtype=np.uint8)
    counts = np.zeros(32768, dtype=np.int64)
    months = []
    water = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    for m in range(12):
        month = reflectance(paths[f"world.2004{m+1:02d}.3x5400x2700.jpg"])
        counts += np.bincount(month.ravel(), minlength=len(counts))
        water += ((month & 31) > (month >> 10) + 1) & ((month >> 10) < 6)
        months.append(month)
    lookup, colors = table(counts)
    for m, month in enumerate(months):
        cells[:, :, m] = lookup[month]
    cells[:, :, 12] = lights(paths["BlackMarble_2016_01deg.jpg"])
    height = elevation(paths) + 16384
    cells[:, :, 13] = height & 255
    cells[:, :, 14] = height >> 8
    cells[:, :, 15] = water
    header = struct.pack("<4s15I", b"EAR1", 1, 64, WIDTH, HEIGHT, RECORD,
                         256, 2004, 2016, 4, 8, 16384, 0, 0, 0, 0)
    raw = header + colors.tobytes() + cells.tobytes()
    payload = raw + struct.pack("<I", crc32c(raw))
    with tempfile.NamedTemporaryFile(dir=target.parent) as out:
        out.write(payload)
        out.flush()
        os.link(out.name, target)
    print(len(payload), hashlib.sha256(payload).hexdigest(), target.name)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.input, args.output)
