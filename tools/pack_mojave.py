"""Build the pinned, numerical 200 m Mojave survey from offline NumPy arrays."""
import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager
from datetime import date, timedelta
import hashlib
import math
import os
from pathlib import Path
import re
import struct
import tempfile
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
import zlib

import numpy as np
from pack_sphere import crc32c

WIDTH, HEIGHT, TILE, STRIDE = 1920, 1600, 64, 24
YEARS = tuple(range(2020, 2026))
COUNTS = (23, 23, 23, 22, 21, 15)
RED = ("2020-06-25", "2020-07-27", "2022-06-26", "2022-08-29", "2024-06-25", "2024-07-27")
NODATA, SNOW = -3000, -3001
MANIFEST = Path(__file__).with_name("mojave_inputs.txt")


def manifest():
    # Only this edition is MJV1. No directory glob, live revision selection
    # or optional year list can silently change the observations it uses.
    pins, dates = {}, {}
    for row in MANIFEST.read_text(encoding="ascii").splitlines():
        if not row.strip() or row.startswith("#"):
            continue
        key, *hashes = row.split()
        if not all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes):
            raise ValueError("Bad SHA-256 in the input manifest")
        if len(hashes) == 1 and key not in pins:
            pins[key] = hashes[0]
            continue
        match = re.fullmatch(r"MOD13Q1\.A([0-9]{4})([0-9]{3})\.h08v05\.061\.[0-9]{13}", key)
        if not match or len(hashes) != 2:
            raise ValueError("Bad or duplicate input in the manifest")
        year, doy = map(int, match.groups())
        if year not in YEARS or doy < 1 or doy > 365 or (doy - 1) % 16:
            raise ValueError("Unexpected MOD13Q1 start date")
        day = date(year, 1, 1) + timedelta(days=doy - 1)
        if day in dates:
            raise ValueError("Duplicate acquisition date")
        dates[day] = (key, *hashes)
    required = {"height", "cover", "radiance", "MJV1"} | {"red-" + d for d in RED}
    counts = Counter(day.year for day in dates)
    if (pins.keys() != required or tuple(counts[y] for y in YEARS) != COUNTS
            or any(date.fromisoformat(d) not in dates for d in RED)):
        raise ValueError("Incomplete MJV1 manifest")
    return pins, dict(sorted(dates.items()))


@contextmanager
def array(stream, shape, dtype, expected, label):
    """Read a fixed NPY 1.0 array in bands. Never allocate based on file dimensions."""
    fmt = np.lib.format
    if fmt.read_magic(stream) != (1, 0):
        raise ValueError(f"Expected NPY 1.0 in {label}")
    dims, fortran, kind = fmt.read_array_header_1_0(stream)
    if dims != shape or fortran or kind != np.dtype(dtype):
        raise ValueError(f"Unexpected grid shape, order or dtype in {label}")
    digest = hashlib.sha256()

    def read(size):
        n = math.prod(size) * kind.itemsize
        raw = stream.read(n)
        if len(raw) != n:
            raise ValueError(f"Truncated array in {label}")
        digest.update(raw)
        return np.frombuffer(raw, dtype=kind).reshape(size)

    yield read
    if stream.read(1):
        raise ValueError(f"Extra array bytes in {label}")
    if expected is not None and digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch in {label}")


def open_inputs(stack, root, pins, dates):
    shape = HEIGHT, WIDTH
    folder = root / "green"
    if root.is_symlink() or folder.is_symlink():
        raise ValueError("Expected ordinary input directories")

    def file(path):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular file for {path.name}")
        return stack.enter_context(path.open("rb"))

    def archive(path, names, size):
        raw = file(path)
        # Bound the ZIP directory as well as decompressed array reads.
        if os.fstat(raw.fileno()).st_size > size + 65536:
            raise ValueError(f"Oversized archive {path.name}")
        z = stack.enter_context(ZipFile(raw))
        if (sorted(z.namelist()) != sorted(n + ".npy" for n in names) or
                any(i.flag_bits & 1 or i.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
                    for i in z.infolist())):
            raise ValueError(f"Unexpected arrays in {path.name}")
        return z

    def reader(stream, dims, dtype, pin, label):
        return stack.enter_context(array(stream, dims, dtype, pin, label))

    def member(z, name):
        return stack.enter_context(z.open(name + ".npy"))

    ground = archive(root / "ground.npz", ("height", "cover"), WIDTH * HEIGHT * 13)
    height = reader(member(ground, "height"), shape, "<i2", pins["height"], "height")
    cover = reader(member(ground, "cover"), shape + (11,), "u1", pins["cover"], "cover")
    lights = reader(file(root / "radiance.npy"), shape, "<f4", pins["radiance"], "radiance")
    composites, reds = [], {}
    for day, (granule, values, snow) in dates.items():
        key = day.isoformat()
        z = archive(folder / (key + ".npz"), ("id", "values", "snow"), WIDTH * HEIGHT * 17 // 8)
        item = reader(member(z, "id"), (), "<U41", None, key)
        if item(()).item() != granule:
            raise ValueError(f"Wrong MOD13Q1 granule for {key}")
        if key in RED:
            label = "red-" + key
            reds[len(composites)] = reader(file(folder / (label + ".npy")), shape,
                                           "<i2", pins[label], label)
        composites.append((reader(member(z, "values"), shape, "<i2", values, key),
                           reader(member(z, "snow"), (WIDTH * HEIGHT // 8,), "u1", snow, key)))
    return height, cover, lights, composites, reds


def season_window(day, month):
    # A MOD13Q1 composite is a selected observation in a 16-day window.
    # Use its midpoint, clipped at the end of each calendar year.
    days = min(16, (date(day.year + 1, 1, 1) - day).days)
    mid = day + timedelta(days=days // 2)
    delta = abs((mid.replace(year=2000) - date(2000, month, 15)).days)
    return min(delta, 366 - delta) <= 24


def median_and_count(values):
    """Median of valid raw measurements. NODATA and SNOW sort below them."""
    count = (values >= -2000).sum(axis=0, dtype=np.int16)
    data = np.sort(values, axis=0)
    left = np.take_along_axis(data, (len(data) - (count + 2) // 2)[None], axis=0)[0]
    right = np.take_along_axis(data, (len(data) - (count + 1) // 2).clip(max=len(data) - 1)[None], axis=0)[0]
    return np.where(count, (left + right + 1) // 2, NODATA).astype(np.int16), count


def fill_circle(curve):
    """Interpolate unsupported anchors only. No borrowed neighbouring land cover."""
    valid = curve >= -2000
    count = valid.sum(axis=0, dtype=np.uint8)
    result = curve.copy()
    for i in range(12):
        missing = ~valid[i]
        if not missing.any():
            continue
        subset = curve[:, missing]
        ok = valid[:, missing]
        before = (i - np.arange(1, 13)) % 12
        after = (i + np.arange(1, 13)) % 12
        l = ok[before].argmax(axis=0)
        r = ok[after].argmax(axis=0)
        col = np.arange(len(l))
        interpolated = ((r + 1) * subset[before[l], col] +
                        (l + 1) * subset[after[r], col] + (l + r + 2) // 2) // (l + r + 2)
        result[i, missing] = np.where(count[missing], interpolated, 0)
    return result, count


def phenology(samples, index, elevation):
    curve = np.empty((12,) + elevation.shape, dtype=np.int16)
    snow = np.zeros(curve.shape, dtype=np.uint8)
    gate = np.clip((elevation.astype(float) - 1200) / 500, 0, 1)
    for month, groups in enumerate(index):
        estimates = []
        snow_dates = np.zeros(elevation.shape, dtype=np.uint8)
        total = 0
        for keys in groups:
            if not keys:
                continue
            v = samples[keys]
            snow_dates += (v == SNOW).sum(axis=0, dtype=np.uint8)
            total += len(v)
            estimates.append(median_and_count(v)[0])
        center, n = median_and_count(np.stack(estimates))
        curve[month] = np.where(n >= 3, center, NODATA)
        # Require two flags, fade out low elevations, and count every
        # composite date (including unknowns) in the denominator.
        snow[month] = np.rint(np.where(snow_dates >= 2, snow_dates, 0) *
                              (15.0 / total) * gate).astype(np.uint8)
    green, confidence = fill_circle(curve)
    return ((green + 2025) // 50).astype(np.uint8), snow, confidence


def reflectance(red, samples):
    # Six red bands have the same reliability gate as their NDVI granules.
    # At least three observations support a nonzero code. Zero means absent.
    bands = []
    for i, read in red.items():
        raw = read(samples[i].shape)
        if np.any((raw != NODATA) & ((raw < 0) | (raw > 10000) | (samples[i] < -2000))):
            raise ValueError("Invalid or unmasked red-band measurement")
        bands.append(raw)
    measured, n = median_and_count(np.stack(bands))
    return np.where(n >= 3, np.clip((measured + 200) // 400, 1, 15), 0).astype(np.uint8)


def pack_band(alt, areas, radiance, green, snow, confidence, reflectance):
    records = np.empty(alt.shape + (STRIDE,), dtype=np.uint8)
    records[..., :2] = np.ascontiguousarray(alt + 512, dtype='<u2').view('u1').reshape(alt.shape + (2,))
    # Stable ties matter on the shore. Keep a single well-defined pair for all months.
    rank = np.argsort(-areas.astype(np.int16), axis=2, kind="stable")[..., :2]
    top = np.take_along_axis(areas, rank, axis=2)
    records[..., 2] = rank[..., 0] | (rank[..., 1] << 4)
    records[..., 3] = np.rint(top[..., 0] * 255.0 / top.sum(axis=2)).astype(np.uint8)
    # Round the logarithm once to float32 before multiplying. Float32
    # vector log implementations can disagree near a half-code tie.
    level = np.log1p(radiance.astype(np.float64)).astype(np.float32)
    records[..., 4] = np.clip(np.rint(level * np.float32(28)), 0, 255).astype(np.uint8)
    records[..., 5] = confidence | (reflectance << 4)
    records[..., 6:18] = green.transpose(1, 2, 0)
    records[..., 18:] = (snow[::2] | (snow[1::2] << 4)).transpose(1, 2, 0)
    return records.reshape(TILE, WIDTH // TILE, TILE, STRIDE).transpose(1, 0, 2, 3).tobytes()


def pack(root):
    pins, dates = manifest()
    index = [[[i for i, d in enumerate(dates) if d.year == year and season_window(d, month)]
              for year in YEARS] for month in range(1, 13)]
    if any(sum(bool(keys) for keys in groups) < 4 for groups in index):
        raise ValueError("Missing measurement years for a monthly window")
    payload = bytearray(struct.pack("<4s15I", b"MJV1", 1, 64, STRIDE, WIDTH, HEIGHT, TILE,
                                    200, 32611, 320000, 4032000, YEARS[0], YEARS[-1], 0, 0, 0))
    # Keep one strip of sites from each observation. No full-size scratch grids.
    rows = TILE, WIDTH
    samples = np.empty((len(dates), *rows), dtype=np.int16)
    with ExitStack() as stack:
        height, cover, lights, composites, reds = open_inputs(stack, root, pins, dates)
        for _ in range(HEIGHT // TILE):
            alt = height(rows)
            areas = cover(rows + (11,))
            night = lights(rows)
            if (alt.min() < -400 or alt.max() > 5000 or np.any(areas.sum(axis=2) != 25)
                    or not np.isfinite(night).all() or night.min() < 0):
                raise ValueError("Invalid elevation, cover or radiance")
            for i, (values, snow) in enumerate(composites):
                v = values(rows)
                flags = np.unpackbits(snow((TILE * WIDTH // 8,))).reshape(rows).astype(bool)
                if np.any((v != NODATA) & ((v < -2000) | (v > 10000) | flags)):
                    raise ValueError("Invalid NDVI or conflicting snow flag")
                samples[i] = v
                samples[i, flags] = SNOW
            red = reflectance(reds, samples)
            green, snow, confidence = phenology(samples, index, alt)
            payload.extend(pack_band(alt, areas, night, green, snow, confidence, red))
    payload.extend(struct.pack("<I", crc32c(payload)))
    if (len(payload) != 64 + WIDTH * HEIGHT * STRIDE + 4
            or hashlib.sha256(payload).hexdigest() != pins["MJV1"]):
        raise ValueError("Packed survey differs from the MJV1 release")
    return payload


def build(root, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError("Choose a fresh output name")
    data = pack(root)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        temp = Path(scratch) / "survey"
        temp.write_bytes(data)
        # A file appearing during preparation must also survive untouched.
        os.link(temp, target)
    print("MJV1", len(data), "bytes", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Directory of prepared public measurements")
    parser.add_argument("output", type=Path, help="New path for mojave.bin")
    args = parser.parse_args()
    try:
        build(args.input, args.output)
    except (OSError, ValueError, EOFError, BadZipFile, zlib.error) as exc:
        parser.error(str(exc))
