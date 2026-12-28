"""Read the fixed MODIS selection and assemble the regional seasonal lattice."""
from collections import Counter
from datetime import date, timedelta
import hashlib
import math
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

import numpy as np

from pins import MODIS, NIGHT, OUTPUTS
from registration import CLIMATE, RELIEF, folder, read_array, regular, require, staged, verify

YEARS = range(2020, 2026)
RED = {"2020-06-25", "2020-07-27", "2022-06-26", "2022-08-29", "2024-06-25", "2024-07-27"}
NODATA, SNOW = -3000, -3001


def selection():
    dates = {}
    for item in MODIS:
        year, doy = int(item[9:13]), int(item[13:16])
        day = date(year, 1, 1) + timedelta(days=doy - 1)
        require(year in YEARS and 1 <= doy <= 365 and (doy - 1) % 16 == 0 and day not in dates,
                "Unexpected MODIS composite")
        dates[day] = item
    counts = Counter(d.year for d in dates)
    require([counts[y] for y in YEARS] == [23, 23, 23, 22, 21, 15]
            and RED.issubset(d.isoformat() for d in dates), "Incomplete MODIS edition")
    return dict(sorted(dates.items()))


def member(archive, name, shape, dtype):
    """Check dimensions before allocating a member of a cached NumPy archive."""
    info = archive.getinfo(name + ".npy")
    size = math.prod(shape) * np.dtype(dtype).itemsize
    require(size < info.file_size <= size + 4096 and info.compress_type in (ZIP_DEFLATED, ZIP_STORED),
            "Invalid observation member")
    with archive.open(info) as source:
        fmt = np.lib.format
        require(fmt.read_magic(source) == (1, 0), "Expected NPY 1.0")
        dims, fortran, kind = fmt.read_array_header_1_0(source)
        require(dims == shape and not fortran and kind == np.dtype(dtype), "Unexpected observation grid")
        body = source.read(size + 1)
        require(len(body) == size, "Truncated or oversized observation")
    return np.frombuffer(body, dtype=kind).reshape(shape)


def observation(path, day, item):
    red = day.isoformat() in RED
    regular(path, 2 * math.prod(CLIMATE) * (1 + int(red)) + 16384)
    with ZipFile(path) as archive:
        fields = ["id.npy", "values.npy"] + (["red.npy"] if red else [])
        require(sorted(archive.namelist()) == sorted(fields), f"Wrong measurements for {day}")
        require(member(archive, "id", (), "<U41").item() == item, f"Wrong granule for {day}")
        v = member(archive, "values", CLIMATE, "<i2")
        require(np.all((v == SNOW) | (v == NODATA) | ((v >= -2000) & (v <= 10000))),
                f"Invalid vegetation on {day}")
        digest = hashlib.sha256(v)
        r = None
        if red:
            r = member(archive, "red", CLIMATE, "<i2")
            require(np.all((r == NODATA) | ((r >= 0) & (r <= 10000) & (v >= -2000))),
                    f"Invalid red reflectance on {day}")
            digest.update(r)
        require(digest.hexdigest() == MODIS[item], f"Different measurements on {day}")
        return v, r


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


def encode(h, kind, levels, samples, reds, dates):
    index = [[[i for i, d in enumerate(dates) if d.year == y and season_window(d, m)]
              for y in YEARS] for m in range(1, 13)]
    green, snow, confidence = phenology(samples, index, h)
    red, count = median_and_count(np.stack(reds))
    reflect = np.where(count >= 3, np.clip((red + 200) // 400, 1, 15), 0).astype("u1")
    out = np.empty(h.shape + (24,), "u1")
    out[..., :2] = np.ascontiguousarray(h + 512, dtype="<u2").view("u1").reshape(h.shape + (2,))
    out[..., 2] = kind | (kind << 4)
    out[..., 3] = 255
    level = np.log1p(levels.astype("f8")).astype("f4")
    out[..., 4] = np.clip(np.rint(level * np.float32(28)), 0, 255).astype("u1")
    out[..., 5] = confidence | (reflect << 4)
    out[..., 6:18] = green.transpose(1, 2, 0)
    out[..., 18:24] = (snow[::2] | (snow[1::2] << 4)).transpose(1, 2, 0)
    return out


def assemble(root):
    verify(root / "ridge.bin")
    core = np.memmap(root / "ridge.bin", mode="r", shape=RELIEF, dtype="<u4")[1:-1:32, 1:-1:16]
    h = np.rint((core & 65535) * 0.1).astype("<i2")
    kind = ((core >> 16) & 15).astype("u1")
    levels = read_array(root / "night.npy", CLIMATE, "<f4", NIGHT)
    require(h.shape == CLIMATE and np.isfinite(levels).all() and 0 <= levels.min() <= levels.max() < 20000,
            "Unexpected climate lattice")
    items = selection()
    records = folder(root / "modis")
    samples = np.empty((len(items),) + CLIMATE, "<i2")
    reds = []
    for i, (day, item) in enumerate(items.items()):
        samples[i], red = observation(records / f"{day}.npz", day, item)
        if red is not None:
            reds.append(red)
    return encode(h, kind, levels, samples, reds, list(items))


def build(root):
    target = root / "season.bin"
    with staged(target) as tmp:
        assemble(root).tofile(tmp)
        verify(tmp, OUTPUTS[target.name], label=target.name)
