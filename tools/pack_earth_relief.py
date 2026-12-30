"""Combine the pinned two-minute GMT tiles and measured coast coverage offline."""
from argparse import ArgumentParser
import hashlib
import os
from pathlib import Path
import struct
import tempfile

import numpy as np
from PIL import Image

from pack_sphere import crc32c

WIDTH, HEIGHT = 10800, 5400
TILE = 1800
MANIFEST = Path(__file__).with_name("earth_relief_inputs.txt")
SHORE = "ce5bbad7c145bce3ccf2a22c191b87182a093cb0300f1d2c19ee0b24a51b9011"


def quantize(z, cover):
    # 0 ocean/lake, 1..15 fractional shore. Sixteen depression codes
    # distinguish dry depressions from water. Spend more bits in lowlands.
    positive = np.sqrt(6 * np.maximum(z, 0))
    full = np.where(z < -15, 32 + np.rint(z / 30), 32 + np.rint(positive))
    coast = np.clip((cover.astype(np.int32) * 16 + 127) // 255, 1, 15)
    return np.where(cover == 0, 0,
                    np.where(cover < 255, coast, np.clip(full, 16, 255))).astype('u1')


def build(root, mask, output):
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Write numeric data outside the checkout")
    if mask.is_symlink() or mask.stat().st_size != WIDTH * HEIGHT:
        raise ValueError("Expected a two-minute north-first shore grid")
    shore = np.memmap(mask, mode='r', dtype='u1', shape=(HEIGHT, WIDTH))
    if hashlib.sha256(shore).hexdigest() != SHORE:
        raise ValueError("Unregistered shore grid")
    names = [lat + lon + '.earth_relief_02m_p.jp2'
             for lat in ('N30', 'S30', 'S90')
             for lon in ('W180', 'W120', 'W060', 'E000', 'E060', 'E120')]
    pins = [line.split() for line in MANIFEST.read_text(encoding='ascii').splitlines()]
    if [url.split('/')[-1] for _, url in pins] != names:
        raise ValueError("Expected 18 non-overlapping GMT tiles, north first")
    grid = np.empty((HEIGHT, WIDTH), dtype='u1')
    for i, (name, (digest, _)) in enumerate(zip(names, pins)):
        tile = root / name
        if tile.is_symlink() or hashlib.sha256(tile.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected grid {name}")
        with Image.open(tile) as image:
            words = np.asarray(image)
            if words.shape != (TILE, TILE) or words.dtype != np.uint16:
                raise ValueError(f"Wrong relief encoding {name}")
            # Signed GMT half-metres read through Pillow as offset binary.
            height = words.astype(np.float32) * 0.5 - 16384
        y, x = divmod(i, 6)
        rect = np.s_[y*TILE:(y+1)*TILE, x*TILE:(x+1)*TILE]
        grid[rect] = quantize(height, shore[rect])
    if not (222 < grid[1860, 8007] and 70 < grid[1616, 1944] < 115
            and grid[2700, 1200] == 0 and grid[0].max() == 0 and grid[-1].min() >= 16):
        raise ValueError("Unexpected orientation, scale or poles")
    header = struct.pack("<4s15I", b"EGR1", 1, 64, WIDTH, HEIGHT, 2, 16, 32, 30, 6,
                         0, 0, 0, 0, 0, 0)
    raw = header + grid.tobytes()
    trailer = struct.pack("<I", crc32c(raw))
    if hashlib.sha256(raw + trailer).hexdigest() != (
            '4b1cfc66afb3cf18c9f75534afe2228c091891b48ae6457a591941a7d7b21ae0'):
        raise ValueError("Unregistered global relief edition")
    with tempfile.NamedTemporaryFile(dir=output.parent) as tmp:
        tmp.write(raw)
        tmp.write(trailer)
        tmp.flush()
        os.link(tmp.name, output)
    print(len(raw) + 4, hashlib.sha256(raw + trailer).hexdigest(), trailer[::-1].hex())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('grids', type=Path)
    parser.add_argument('shore', type=Path)
    parser.add_argument('output', type=Path)
    opts = parser.parse_args()
    build(opts.grids, opts.shore, opts.output)
