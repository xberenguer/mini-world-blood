"""Lake Mead, December 2026. A sparse correction to the registered ridge grid.

Contains modified Copernicus Sentinel data (2026). See docs/TERRAIN-BUILD.md
and docs/HARBORS.md for projection, source attribution and mooring limits.
Only 'fetch' uses the network. Keep measurements and output outside Git.

    python -B tools/terrain/mead.py fetch CACHE
    python -B tools/terrain/mead.py build CACHE /path/to/ridge.bin mead.bin

LMD1, little endian. Header <4sIII> magic, spans, changed knots, fills.
A span is one u32, low 27 bits = absolute ridge *record* index (guards
included), high 5 bits = count minus one. Visit spans and knots in order.
Only class 7 may change, to class 5. Keep the original elevation and
12-bit spectral code. If the code was zero take the next u16 code from
the tail after the spans. No other layer, time or light is encoded here.
"""
import argparse
import hashlib
from pathlib import Path
import re
import struct

import numpy as np
import rasterio as rio
from scipy.ndimage import label, maximum_filter, minimum_filter

import sentinel
from registration import (LEFT, RELIEF, TOP, UTM, cache_array, folder, lon_lat,
                          read_array, regular, require, staged)

# EPSG:32611. PV crosses E=700000 so both Hemenway fields use one granule.
# SCL and SWIR are 20 m measurements, repeated at 10 m by nearest neighbour.
WINDOWS = {"PV": (696000, 3988000, 706000, 3995000),
           "QA": (700000, 3995000, 714800, 4004200),
           "PA": (688000, 3995000, 700000, 4002000)}
DATES = {25: ("S2B", "20261225T183133"), 22: ("S2A", "20261222T182757"),
         15: ("S2B", "20261215T183020"), 10: ("S2C", "20261210T182952")}
# SHA-256 of the signed band stacks, excluding npy headers.
STACKS = {
    ("PV", 25): "da78a08f6169cf7c034b1541f7176a2c7cb024b95817d802627bda9e64dce6ae",
    ("PV", 22): "eae90ffc8eda76de7367ee1d77b62c2612a4204c4765210678aae8b85576f43c",
    ("PV", 15): "79de76e18faeb85f719051f1d783dbceb98944efb28df7441c2ee727ee7ad6c1",
    ("PV", 10): "c04c10f94df73f8015615f68951b14354a95a8957c4628a12bb423e8b831cbc1",
    ("QA", 25): "9c044aa1a21c2d87894cbe9ad3c04551e8f33e7b62f0cedd188a804db2046748",
    ("QA", 22): "6547c5189beb1780abc187295bea6a90d56b14e440be7c96191fff9d065f2158",
    ("QA", 15): "00e02da4c8292eae456eca2b0f9542444b24e08d4f0459e6c1d08c55284be747",
    ("QA", 10): "51f5079a4a363b70bd286b1cf0144a86c8527be1a1d08cf917fb3ff878a10a83",
    ("PA", 25): "6fd8975a37281054d2d713d8e8c0e77ea829c67650e4aeb2a3fa2adcf70ef726",
    ("PA", 22): "e1b06c1cddbf00a600b0485a9fd4d3b8d1bd770a2a39ac4edce400fb293efcf1",
    ("PA", 15): "b628d233a7c2fe8d7e5d175ec535f9d83f21414ffd0ebbfae51d4c12170bf65c",
    ("PA", 10): "2d7b588e2ef607025504a2951d2d027812ae517244d82865f5c5b975eaed3323",
}

# Signed map x >= 8192 through the east guard, -9728 <= y < -3840.
# Check just the 16.6 MB under study, including all water and dock sites.
ROW, STOP, COL = 513, 3457, 6785
CROP_SHA = "04bb13dfa1105b202e690cd92a4053296c6ed50ca0d6334351506701fc001242"
MASK_SHA = "393fac41fc05cbfced596f9bd535c022be172f9650e788ef68366fa284f0b9de"
HEADER = struct.Struct("<4sIII")


def measurements(root, fetch=False):
    folder(root, create=fetch)
    data = {}
    for (code, day), digest in STACKS.items():
        box = WINDOWS[code]
        bands = ["SCL", "B08", "B03", "B04"]
        if day in (15, 22):
            bands.append("B11")
        shape = (len(bands), *sentinel.dimensions(box))
        path = root / f"{code}-{day}.npy"
        if fetch:
            cache_array(path, shape, "<i2", digest, lambda: collect(code, day, bands, box))
        else:
            data[code, day] = read_array(path, shape, "<i2", digest)
    return data


def collect(code, day, bands, box):
    result = []
    with rio.Env(GDAL_NUM_THREADS="1", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                 CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_MAX_RETRY="1",
                 GDAL_HTTP_RETRY_DELAY="1", GDAL_HTTP_CONNECTTIMEOUT="5",
                 GDAL_HTTP_TIMEOUT="20", VSI_CACHE="FALSE", GDAL_CACHEMAX=12 << 20):
        for band in bands:
            step = 20 if band in ("SCL", "B11") else 10
            url = sentinel.asset(code, *DATES[day], band)
            with rio.open("/vsicurl/" + url) as src:
                require(src.count == 1 and src.crs.to_epsg() == 32611 and src.res == (step, step)
                        and src.nodata == 0, "Different Sentinel registration")
                if band != "SCL":
                    require(src.offsets == (-0.1,) and src.scales == (0.0001,), "Unexpected scale")
                # band_data removes DN 1000 only on 10 m data. The 20 m
                # branch repeats raw values. A missing DN becomes -1000.
                values = sentinel.band_data(src, box).astype("<i2")
                if band == "B11":
                    values -= 1000
                result.append(values)
    return np.stack(result)


def survey(path):
    size = 4 * RELIEF[0] * RELIEF[1]
    regular(path, size)
    require(path.stat().st_size == size, "Wrong ridge length")
    raw = np.memmap(path, dtype="<u4", mode="r", shape=RELIEF)
    cut = np.ascontiguousarray(raw[ROW:STOP, COL:])
    require(hashlib.sha256(cut).hexdigest() == CROP_SHA, "Different Lake Mead survey")
    return cut


def dry_codes(old, samples):
    """Zero means abstain. Positive results include the retained or measured soil code."""
    z, existing = old & 65535, old >> 20
    bright = np.zeros(old.shape, "u1")
    earth, shade = bright.copy(), bright.copy()
    wet = np.zeros(old.shape, bool)
    swir = {}
    first = second = tuple(np.zeros_like(bright, "i2") for _ in range(4))
    for day in DATES:  # newest usable pair at each site
        scl, nir, green, red, *extra = samples[day].astype("i4")
        valid = (green > 0) & (green < 10000) & (nir > -1000) & (nir < 10000)
        clear = valid & (scl >= 4) & (scl <= 6)
        # All four SCLs can call dry desert water. Require reflectance
        # agreement, and veto a plausible wet visit even if others are dry.
        wet |= clear & (nir < 500) & ((green > nir) | (nir <= 150))
        valid &= (red > -1000) & (red < 10000)
        clear &= valid
        high = clear & (nir > 1200) & (nir > green)
        contrast = (nir > 500) & (10 * nir > 11 * green)
        bright += high
        earth += clear & contrast
        shade += valid & (scl == 2) & contrast
        if extra:
            usable = (clear | (valid & (scl == 2))) & (extra[0] < 10000)
            swir[day] = np.where(usable, extra[0], -1000)

        # Reuse the ridge quantizer on optically supported land only.
        # Never derive a material from SCL 2, a cloud, shadow or no-data.
        good = high | (clear & contrast)
        obs = sentinel.indices(np.where(good, 5, 0), red, green, nir)
        take = (obs[3] != 0) & (first[3] != 0) & (second[3] == 0)
        second = tuple(np.where(take, v, prev) for v, prev in zip(obs, second))
        first = tuple(np.where(first[3] == 0, v, prev) for v, prev in zip(obs, first))

    # Conservative local tests, reflectances in 1e-4. B11 at 20 m
    # corroborates dimmer returns. SCL 2 can only rescue previously
    # measured high land with strong SWIR in both clearer passes.
    both = np.minimum(swir[15], swir[22])
    dry = (bright >= 2) & (np.maximum(swir[15], swir[22]) > 500)
    dry |= (earth >= 2) & (both > 500)
    dry |= ((shade > 0) & (earth + shade >= 2) & (both > 1200)
            & (z > 3400) & (existing != 0))
    soil = np.where(existing != 0, existing, sentinel.paired(first, second))
    eligible = (((old >> 16) & 15) == 7) & (z < 4100)
    eligible &= (existing != 0) | (second[3] != 0)
    return np.where(eligible & dry & ~wet, soil, 0).astype("<u2")


def protected(shape):
    """Conservative bounds of every mead_line pass and retired wet deck."""
    keep = np.zeros(shape, bool)

    def box(x0, y0, x1, y1):
        # Same nearest knot and guard ring as mead_origin, including ties.
        a, b = (x0 - LEFT + 2) // 4 + 1 - COL, (x1 - LEFT + 2) // 4 + 1 - COL
        c, d = (y0 - TOP + 1) // 2 + 1 - ROW, (y1 - TOP + 1) // 2 + 1 - ROW
        require(0 <= a <= b < shape[1] and 0 <= c <= d < shape[0], "Dock moved outside survey")
        keep[c:d + 1, a:b + 1] = True

    # Use the actual signed axes, never infer a pier from a bright pixel.
    path = Path(__file__).resolve().parents[2] / "src" / "valleyharbors.blood"
    sweep = path.read_text().split("priv fn mead_sweep(")[-1].split("priv fn mead_windows(")[0]
    rows = re.findall(r"\[(\d+)(?:i32)?,(-\d+),(\d+),(-\d+),[012]\]", sweep)
    require(len(rows) == 59, "Review changed harbor geometry")
    for row in rows:
        a, b, c, d = map(int, row)
        box(min(a, c) - 7, min(b, d) - 6, max(a, c) + 7, max(b, d) + 6)
    # old_harbor_deck in valleybasin.blood. Keep all six displaced
    # building footprints and their stale heights suppressed together.
    box(13282, -4533, 13304, -4425)
    box(13312, -4528, 13427, -4440)
    return keep


def supported(dry, water, keep):
    # Retain measured shore and island contours. Avoid promoting a few
    # isolated bright returns (boats) or floating rows to new islands.
    candidates = dry & ~keep
    labels, count = label(candidates, np.ones((3, 3), "u1"))
    accepted = np.zeros(count + 1, bool)
    # Detached patches need a 3x3 interior and separation from the docks.
    # A component touching existing land can retain even a narrow bank.
    accepted[labels[minimum_filter(candidates, size=3)]] = True
    accepted[labels[maximum_filter(keep, size=3)]] = False
    accepted[labels[maximum_filter(~water, size=3)]] = True
    accepted[0] = False
    return accepted[labels]


def classify(cut, data):
    water = ((cut >> 16) & 15) == 7
    keep = protected(cut.shape)
    result = np.zeros(cut.shape, "<u2")
    for offset in range(0, len(cut), 64):
        sl = slice(offset, offset + 64)
        i, j = np.nonzero(water[sl] & ((cut[sl] & 65535) < 4100) & ~keep[sl])
        if not i.size:
            continue
        i += offset
        e, n = UTM.transform(*lon_lat(LEFT + 4 * (j + COL - 1), TOP + 2 * (i + ROW - 1)))
        hits = np.zeros(i.shape, "u1")
        for code, (west, south, east, north) in WINDOWS.items():
            inside = (e >= west) & (e < east) & (n > south) & (n <= north)
            if not inside.any():
                continue
            hits += inside
            row = ((north - n[inside]) // 10).astype("i4")
            col = ((e[inside] - west) // 10).astype("i4")
            samples = {day: data[code, day][:, row, col] for day in DATES}
            at = i[inside], j[inside]
            result[at] = dry_codes(cut[at], samples)
        require(np.all(hits == 1), "Missing or overlapping Sentinel coverage")
    result[~supported(result != 0, water, keep)] = 0
    return result


def encode(cut, result):
    i, j = np.nonzero(result)
    require(len(i) > 0, "Empty shoreline correction")
    indices = (i + ROW) * RELIEF[1] + j + COL
    starts = np.flatnonzero(np.diff(indices, prepend=-2) != 1)
    lengths = np.diff(np.append(starts, len(indices)))
    spans = [(int(indices[a]) + k) | ((min(32, length - k) - 1) << 27)
             for a, length in zip(starts, lengths) for k in range(0, length, 32)]
    fills = result[(result != 0) & (cut >> 20 == 0)]
    return (HEADER.pack(b"LMD1", len(spans), len(i), len(fills))
            + np.asarray(spans, "<u4").tobytes() + fills.astype("<u2").tobytes())


def decode(cut, payload):
    """Check and reconstruct only the nonzero replacement codes. Never patch the input."""
    require(len(payload) >= HEADER.size, "Short header")
    magic, size, changes, fills = HEADER.unpack_from(payload)
    tail = HEADER.size + 4 * size
    require(magic == b"LMD1" and 0 < size <= changes <= cut.size and fills <= changes
            and len(payload) == tail + 2 * fills, "Invalid LMD1 length")
    result = np.zeros(cut.shape, "<u2")
    end = 0
    for (word,) in struct.iter_unpack("<I", payload[HEADER.size:tail]):
        index, length = word & 0x7ffffff, (word >> 27) + 1
        y, x = divmod(index, RELIEF[1])
        y, x = y - ROW, x - COL
        require(index >= end and 0 <= y < len(cut) and x >= 0 and x + length <= cut.shape[1],
                "Out-of-order or out-of-range run")
        end = index + length
        result[y, x:x + length] = 1
    changed = result != 0
    old = cut[changed]
    require(len(old) == changes and np.all(((old >> 16) & 15) == 7)
            and np.all((old & 65535) < 4100), "Change outside low survey water")
    missing = changed & (cut >> 20 == 0)
    require(missing.sum() == fills, "Missing material count")
    result[changed] = old >> 20
    result[missing] = np.frombuffer(payload, "<u2", fills, tail)
    require(np.all(result[changed] & 31) and result.max() <= 4095, "Bad spectral code")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch").add_argument("cache", type=Path)
    build = commands.add_parser("build")
    for key in ("cache", "ridge", "output"):
        build.add_argument(key, type=Path)
    args = parser.parse_args()
    if args.command == "fetch":
        measurements(args.cache, fetch=True)
        return
    cut = survey(args.ridge)
    result = classify(cut, measurements(args.cache))
    payload = encode(cut, result)
    require(np.array_equal(decode(cut, payload), result), "Shoreline round trip")
    digest = hashlib.sha256(payload).hexdigest()
    require(digest == MASK_SHA, "Different edition of the shoreline mask")
    with staged(args.output) as tmp:
        tmp.write_bytes(payload)
    print(HEADER.unpack_from(payload), len(payload), digest)


if __name__ == "__main__":
    main()
