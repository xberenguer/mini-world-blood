"""Pack measured ground attributes around Hemenway and Callville, offline.

    python -B tools/terrain/meadground.py H CACHE ridge.bin v1.bin H.bin
    python -B tools/terrain/meadground.py C CACHE ridge.bin v1.bin C.bin --ridge-grid

The private cache holds registered USGS derivatives and robust, light-
corrected neighbourhood statistics from 2024 USDA NAIP and December 2026
Sentinel-2. Contains modified Copernicus Sentinel data (2026). Keep data,
intermediates and packs out of Git. No sensor image is accepted here.

MGD1 little-endian header, 256 four-byte (R,G,B,0) Q7 multiplier entries,
then row-major six-byte records (tone, class, weight, spread*4, E, N).
Class and weight zero mean keep the existing material. For a populated
entry, unlit channel = (tone * multiplier + 64) >> 7. Weight is out of
255. Spread reports local variation in unlit tone, never a lighting term.
Nonzero E,N store dz/de and dz/dn. Both zero means use the original slope.
Do not change heights, water, docks or the live lighting and shadow paths.
"""
import argparse
import hashlib
import os
from pathlib import Path
import struct

import numpy as np
from scipy.ndimage import maximum_filter

import mead
from registration import LEFT, TOP, RIGHT, RELIEF, regular, require, staged, verify

# Inclusive strip_xy coordinates. The fine lattice has twice the native
# ridge frequency along each axis. H abuts the east side of the world.
BOUNDS = {"H": (11264, -5120, 13824, -3072), "C": (11008, -8448, 12544, -7168)}
MEASURED = {
    "H-planes.npz": (25523528, "1a560e3d9039bb3736641e7e03ca17465f4c0ce0afbb228cfa6edc35172454b3"),
    "H-dem.npz": (23961700, "815d439d9ddf8643f43219f9e339f965fdcd4408a7dd212d35ace32a3fb3e6eb"),
    "C-planes.npz": (10084640, "e96ecdb3d01c18d01196fd8a543b26dd34ef27e07b8cacc5e36537b6a2104ba1"),
    "C-dem.npz": (9029305, "fff363b81e92472650bbc5e1ce85c53a646cd72b96d1d07c9eeeab89b33e6795"),
}
# Pin the nearest registered knots too. H extends south of the shore crop.
KNOTS = {"H": "cd5f37f14ae9a1a2932399c03f72a21ff94abf8ae8d5e1b5948adabec955e379",
         "C": "7f686d33adb62b1a86c619ad9ddfb5e1dc19980b229738ee50be7dc0d6990819"}
HEADER = struct.Struct("<4siiIIHHII")
START = HEADER.size + 256 * 4
RIDGE_CRC, SHORE_CRC = 0xc44aa639, 0x6cc13521


def grid(key):
    a, b, c, d = BOUNDS[key]
    return np.arange(a, c + 1, 2)[None, :], np.arange(b, d + 1)[:, None]


def ground(key, ridge, shore):
    regular(shore, 461204)
    payload = shore.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == mead.MASK_SHA, "Different LMD1 edition")
    codes = mead.decode(mead.survey(ridge), payload)
    keep = mead.protected(codes.shape)
    x, y = grid(key)
    row, col = (y - TOP + 1) // 2 + 1, (x - LEFT + 2) // 4 + 1
    raw = np.memmap(ridge, mode="r", dtype="<u4", shape=RELIEF)[row, col]
    require(hashlib.sha256(raw).hexdigest() == KNOTS[key], "Different ground survey")
    i, j = row - mead.ROW, col - mead.COL
    require(j.min() >= 0 and j.max() < codes.shape[1] and i.min() >= 0, "Beyond shore grid")
    inside = i < len(codes)
    i = np.minimum(i, len(codes) - 1)
    kind = np.where(inside & (codes[i, j] != 0), 5, (raw >> 16) & 15)
    return np.isin(kind, (1, 2, 5, 10)) & ~(inside & keep[i, j])


def feather(key):
    """Blend over roughly 105 m at internal seams. No fade at the map edge."""
    a, b, c, d = BOUNDS[key]
    x, y = grid(key)
    dx = x - a if c == RIGHT else np.minimum(x - a, c - x)
    t = np.minimum(1, np.minimum(dx / 40., np.minimum(y - b, d - y) / 28.))
    return t * t * (3 - 2 * t)


def grades(slope):
    """Signed Q6 up to 1.5, Q3 beyond it. Offset 128 reserves zero."""
    a = np.abs(slope)
    q = np.minimum(127, np.rint(np.minimum(96, a * 64) + 8 * np.maximum(0, a - 1.5)))
    return (128 + np.copysign(q, slope)).astype("u1")


def decode_grade(code):
    d = np.asarray(code, dtype="i2") - 128
    a = np.abs(d)
    return np.where(d == -128, np.nan, np.sign(d) * (
        np.minimum(96, a) / 64. + np.maximum(0, a - 96) / 8.))


def supported(z, origin):
    # Older B18 water is level at 329.55 m. B22 covers some lower dry
    # ground, but has a separate flat minimum near 317.71 m. Reject the
    # transition cell on either side as well, including active water.
    bad = (origin == 0) | ((origin == 3) & (z < 329.85)) | ((origin == 4) & (z < 317.95))
    return ~maximum_filter(bad, 3)


def materials(rg, gb, used):
    """Local measured classes in 128*(R-G)/Y and 128*(G-B)/Y space.

    Pool hue separately from tone. Use only well supported classes. Snap
    rare combinations to the nearest measured centre, without boosting the
    iron axis or mapping a single return to a swatch.
    """
    u = np.clip(np.rint((rg[used] - 2) / 2), 0, 19).astype("i4")
    v = np.clip(np.rint((gb[used] - 4) / 2), 0, 11).astype("i4")
    slot = 1 + u + 20 * v
    count = np.bincount(slot, minlength=256)
    dense = np.flatnonzero(count >= 64)
    require(len(dense) > 0, "Too little material support")

    def mean(values):
        return np.bincount(slot, weights=values[used], minlength=256) / np.maximum(count, 1)

    a, b = mean(rg), mean(gb)
    lookup = np.arange(256, dtype="u1")
    for k in np.flatnonzero((count > 0) & (count < 64)):
        lookup[k] = dense[np.argmin((a[k] - a[dense]) ** 2 + (b[k] - b[dense]) ** 2)]
    labels = np.zeros(used.shape, "u1")
    labels[used] = lookup[slot]
    palette = np.zeros((256, 4), "u1")
    green = 128 - .2126 * a + .0722 * b
    rgb = np.rint(np.column_stack((green + a, green, green - b))[dense])
    require(rgb.min() > 0 and rgb.max() < 256, "Invalid measured multiplier")
    palette[dense, :3] = rgb.astype("u1")
    return labels, palette


def describe(key, cache, dry):
    for tag in ("planes", "dem"):
        name = f"{key}-{tag}.npz"
        verify(cache / name, MEASURED[name])
    with np.load(cache / f"{key}-planes.npz", allow_pickle=False) as data:
        tone, rg, gb, spread, weight = [data[k] for k in ("tone", "red", "green", "spread", "weight")]
    with np.load(cache / f"{key}-dem.npz", allow_pickle=False) as data:
        z, east, north, origin = [data[k] for k in ("height", "east", "north", "origin")]
    for field in (tone, rg, gb, spread, weight, z, east, north, origin):
        require(field.shape == dry.shape and np.isfinite(field).all(), "Unregistered measurements")
    require((weight >= 0).all() and (weight <= 1).all() and not weight[~dry].any(),
            "Support outside eligible ground")
    require(spread.min() >= 0 and spread.max() < 64, "Invalid dispersion")
    out = np.zeros((*dry.shape, 6), "u1")
    out[:, :, 2] = np.rint(255 * weight * feather(key)).astype("u1")
    used = out[:, :, 2] > 0
    labels, palette = materials(rg, gb, used)
    out[:, :, 1] = labels
    limit = (255 * 128 + 63) // np.maximum(1, palette.max(axis=1).astype("i4"))
    require(tone[used].min() >= 1 and tone.max() < 256, "Invalid tone")
    out[used, 0] = np.minimum(np.rint(tone[used]), limit[labels[used]]).astype("u1")
    out[used, 3] = np.rint(4 * spread[used]).astype("u1")
    valid = used & supported(z, origin)
    out[valid, 4] = grades(east[valid])
    out[valid, 5] = grades(north[valid])
    return palette, out


def header(key, step):
    a, b, c, d = BOUNDS[key]
    require(step in (1, 2), "Unknown sample spacing")
    return HEADER.pack(b"MGD1", a, b, (c - a) // (2 * step) + 1, (d - b) // step + 1,
                       2 * step, step, RIDGE_CRC, SHORE_CRC)


def read(path, key, step):
    expected = header(key, step)
    _, _, _, w, h, *_ = HEADER.unpack(expected)
    size = START + 6 * w * h
    regular(path, size)
    with path.open("rb") as f:
        require(path.stat().st_size == size and f.read(HEADER.size) == expected, "Wrong MGD1 grid")
    palette = np.memmap(path, mode="r", dtype="u1", shape=(256, 4), offset=HEADER.size)
    data = np.memmap(path, mode="r", dtype="u1", shape=(h, w, 6), offset=START)
    used = data[:, :, 2] != 0
    require(used.any() and not palette[0].any() and not palette[:, 3].any() and not data[~used].any()
            and data[used, 0].all() and palette[data[used, 1], :3].all()
            and np.array_equal(data[:, :, 4] == 0, data[:, :, 5] == 0), "Bad MGD1 records")
    return palette, data


def write(path, key, palette, data, step):
    with staged(path) as temp:
        with temp.open("wb") as f:
            f.write(header(key, step))
            f.write(palette.tobytes())
            f.write(data[::step, ::step].tobytes())
        table, records = read(temp, key, step)
        require(np.array_equal(table, palette) and np.array_equal(records, data[::step, ::step]),
                "Inconsistent MGD1 output")
        with temp.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
    print(path.name, path.stat().st_size, digest)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("area", choices=BOUNDS)
    for name in ("cache", "ridge", "shore", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--ridge-grid", action="store_true", help="Use only the native 4 by 2 knots")
    args = p.parse_args()
    try:
        dry = ground(args.area, args.ridge, args.shore)
        table, data = describe(args.area, args.cache, dry)
        write(args.output, args.area, table, data, 2 if args.ridge_grid else 1)
    except (OSError, ValueError) as exc:
        p.exit(1, f"Ground preparation stopped. {exc}\n")


if __name__ == "__main__":
    main()
