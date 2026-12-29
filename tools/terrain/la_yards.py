"""Compile the LAV1 material and crown observations. Never write source imagery."""
import argparse
import hashlib
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image
import rasterio

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import la_basin_sources as basin
if __package__:
    from .check_la_buildings import crc32c
else:
    from check_la_buildings import crc32c


WEST, NORTH = 352000, 3776000
WIDTH, HEIGHT = 6000, 3000
STEP = 8
SIZE = 64 + WIDTH * HEIGHT
EXPECTED = "26f74dd5744110580168d9c6232a39bdf109ed67348107037d216078dd7eb2d9"
CHECKSUM = 0x56d77174
HEADER = struct.pack("<4s15I", b"LAV1", SIZE, 32611, WEST, NORTH, WIDTH, HEIGHT,
                     STEP, 4, 1, 4, 2024, 2023, 2024, 1, 0)


def surface(rgb, nir):
    """Classes describe the ground material. Dark observations keep neutral pavement."""
    if rgb.dtype != np.uint8 or nir.dtype != np.uint8 or rgb.shape != nir.shape + (3,):
        raise ValueError("Expected registered RGB and infrared grids")
    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    n = nir.astype(np.int16)
    ndvi = 100 * (n - r) // np.maximum(1, n + r)
    light = (r + g * 2 + b) // 4
    # Avoid treating the dark sides of towers and their permanent aerial
    # shadows as water or black pavement. Keep only *exposed* hardscape.
    out = np.ones(nir.shape, np.uint8)
    hard = (light >= 104) & (n >= 90)
    out[hard & (light < 125)] = 2
    out[hard & (light >= 146)] = 3
    out[hard & (light >= 177)] = 4
    warm = hard & (r >= g + 6) & (r >= b + 16)
    out[warm] = 5
    out[warm & (r >= g + 21) & (r >= b + 26)] = 6
    dry = (ndvi >= 7) & (n >= 122) & (g >= r - 8) & (g > b + 3)
    out[dry] = 7
    green = (ndvi >= 16) & (n >= 90) & (g >= r - 6) & (g > b - 7)
    out[green] = 8
    out[green & (ndvi >= 26)] = 9
    out[green & (ndvi >= 39)] = 10
    # The 32-m coastal survey owns open water. Never infer a body of water
    # or a swimming pool from one blue sample or from a missing photograph.
    out[(n < 38) | ((r == 253) & (g == 253) & (b == 253))] = 0
    return out


def crowns(data):
    """Each bit covers a separate 4-m quadrant with at least four canopy returns."""
    if data.dtype != np.uint8 or data.ndim != 2 or min(data.shape) < 8 or any(
            n % 8 for n in data.shape) or data.max() > 1:
        raise ValueError("Expected a binary one-metre classification")
    h, w = data.shape
    votes = data.reshape(h//4, 4, w//4, 4).sum(axis=(1, 3), dtype=np.uint16)
    occupied = (votes >= 4).astype(np.uint8)
    return (occupied[::2, ::2] | occupied[::2, 1::2] << 1
            | occupied[1::2, ::2] << 2 | occupied[1::2, 1::2] << 3)


def read_canopy(path, x, y):
    with rasterio.open(path) as src:
        if ((src.count, src.width, src.height) != (1, 4000, 4000)
                or src.crs is None or src.crs.to_epsg() != 32611
                or not np.allclose(tuple(src.transform)[:6], (1, 0, x, 0, -1, y+4000),
                                   rtol=0.0, atol=0.001)):
            raise ValueError(f"Canopy registration drift in {path.name}")
        return crowns(src.read(1))


def read_window(path, mode):
    with Image.open(path) as image:
        if image.size != (2000, 2000) or image.mode != mode:
            raise ValueError(f"Expected 2000x2000 {mode} NAIP in {path.name}")
        return np.asarray(image)


def aerial(destination, samples, files):
    pins = basin.pins()
    for x in range(WEST, WEST + 48000, 16000):
        left = (x - WEST)//8
        for y in (3744000, 3760000):
            name = f"T-{x}-{y}-16000-8.png"
            basin.verify(samples / name, pins[name])
            rgb = read_window(samples / name, "RGB")
            nir = read_window(files / ("nir-" + name), "L")
            # North to south. Only the upper half of the southern photos
            # belongs to the 24-km study area.
            top = (NORTH-y-16000)//8
            height = min(2000, HEIGHT-top)
            destination[top:top+height, left:left+2000] = surface(rgb[:height], nir[:height])


def coverage(destination, files):
    for x in range(WEST, WEST+48000, 4000):
        for y in range(NORTH-24000, NORTH, 4000):
            top, left = (NORTH-y-4000)//8, (x-WEST)//8
            path = files / f"PW-{x}-{y}-4000-4000.tif"
            destination[top:top+500, left:left+500] |= read_canopy(path, x, y) << 4


def encode(data):
    if data.shape != (HEIGHT, WIDTH) or data.dtype != np.uint8 or np.any((data & 15) > 10):
        raise ValueError("Invalid material plane")
    # The two planes store even x in the low nibble. Grouping similar
    # measurements keeps gzip effective on both the browser and desktop.
    a, b = data[:, ::2], data[:, 1::2]
    return (HEADER + ((a & 15) | (b << 4)).tobytes()
            + ((a >> 4) | (b & 240)).tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if __package__:
        from .la_yard_sources import verify
    else:
        from la_yard_sources import verify
    verify(args.observations)
    cells = np.zeros((HEIGHT, WIDTH), np.uint8)
    aerial(cells, args.samples, args.observations)
    coverage(cells, args.observations)
    payload = encode(cells)
    digest = hashlib.sha256(payload).hexdigest()
    checksum = crc32c(payload)
    if len(payload) != SIZE or digest != EXPECTED or checksum != CHECKSUM:
        raise ValueError(f"Unregistered LAV1 {digest} {checksum:08x}")
    with args.output.open("xb") as out:
        out.write(payload)
    print(args.output.name, len(payload), digest, f"{checksum:08x}")


if __name__ == "__main__":
    main()
