"""Reduce public Sentinel-2 C1 L2A windows to paired land and shoreline measurements."""
from contextlib import ExitStack

import numpy as np
import rasterio as rio
from rasterio.windows import from_bounds

from pins import SENTINEL
from registration import cache_array, folder, read_array, require

BASE = "https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/11/S"
OBSERVATIONS = {
    "shore": (("S2C", "20261210T182952"), ("S2B", "20261215T183020")),
    "survey": (("S2A", "20240703T183016"), ("S2B", "20240827T183027")),
}
# EPSG:32611 west, south, east, north. Follow the original 11S PA/PV/QA/QV cuts.
BOUNDS = {"shore": (678000, 3980000, 718400, 4028000),
          "survey": (600000, 3947000, 718400, 4064000)}


def windows(group):
    west, south, east, north = BOUNDS[group]
    for col, x0, x1 in (("P", west, 700000), ("Q", 700000, east)):
        for row, y0, y1 in (("A", 3996000, north), ("V", south, 3996000)):
            for top in range(y1, y0, -10240):
                for left in range(x0, x1, 20480):
                    key = f"{group}/{left}-{top}"
                    if key in SENTINEL:  # Only the registered blocks touching the oblique map.
                        yield key, col + row, (left, max(y0, top - 10240), min(x1, left + 20480), top)


def dimensions(box):
    left, bottom, right, top = box
    return (top - bottom) // 10, (right - left) // 10


def asset(code, spacecraft, stamp, band):
    item = f"{spacecraft}_T11S{code}_{stamp}_L2A"
    return f"{BASE}/{code}/{stamp[:4]}/{int(stamp[4:6])}/{item}/{band}.tif"


def band_data(src, box):
    window = from_bounds(*box, transform=src.transform)
    require(all(abs(t - round(t)) < 1e-5 for t in window.flatten())
            and window.row_off >= 0 and window.col_off >= 0
            and window.row_off + window.height <= src.height
            and window.col_off + window.width <= src.width, "Misregistered Sentinel window")
    values = src.read(1, window=window)
    if src.res[0] == 20:
        return values.repeat(2, 0).repeat(2, 1)
    return values.astype("i4") - 1000  # 0.0001 scale with -0.1 offset


def water(a, b):
    clear = ((a == 5) | (a == 4)) & ((b == 5) | (b == 4))
    return np.where((a == 6) & (b == 6), 1, np.where(clear, 2, 0)).astype("u1")


def indices(scl, red, green, nir):
    good = (scl == 4) | (scl == 5)
    for values in (red, green, nir):
        good &= (values > 100) & (values < 10000)

    def ratio(a, b):
        return np.where(good, np.rint((a - b) * 10000 / np.maximum(a + b, 1)), 0).astype("i2")

    return (ratio(red, green), ratio(nir, red),
            np.where(good, red + green, 0).astype("i2"), good.astype("u1"))


def paired(a, b):
    count = a[3] + b[3]

    def mean(k):
        return (a[k].astype("i4") + b[k].astype("i4")) // np.maximum(count, 1)

    rock = np.clip((mean(0) + 50) // 100, 0, 30) + 1
    green = np.clip((mean(1) + 180) // 380, 0, 15)
    light = np.clip((mean(2) - 500) // 1000, 0, 7)
    return np.where(count, rock | (green << 5) | (light << 9), 0).astype("<u2")


def fetch(root):
    for group, dates in OBSERVATIONS.items():
        folder(root / group, create=True)
        shore = group == "shore"
        with ExitStack() as stack:
            sources = {}

            def collect():
                def read(satellite, stamp, band):
                    url = asset(code, satellite, stamp, band)
                    if url not in sources:
                        src = stack.enter_context(rio.open("/vsicurl/" + url))
                        step = 20 if band == "SCL" else 10
                        require(src.crs.to_epsg() == 32611 and src.res == (step, step)
                                and src.count == 1, "Unexpected Sentinel raster")
                        sources[url] = src
                    return band_data(sources[url], box)

                if shore:
                    return water(*(read(*obs, "SCL") for obs in dates))
                bands = ("SCL", "B04", "B03", "B08")
                return paired(*(indices(*(read(*obs, band) for band in bands)) for obs in dates))

            for key, code, box in windows(group):
                cache_array(root / (key + ".npy"), dimensions(box), "u1" if shore else "<u2",
                            SENTINEL[key], collect)


def mosaic(root, group):
    folder(root / group)
    west, south, east, north = BOUNDS[group]
    dtype = "u1" if group == "shore" else "<u2"
    data = np.full(dimensions(BOUNDS[group]), np.iinfo(dtype).max, dtype)
    for key, _, box in windows(group):
        block = read_array(root / (key + ".npy"), dimensions(box), dtype, SENTINEL[key])
        row, col = (north - box[3]) // 10, (box[0] - west) // 10
        data[row:row + len(block), col:col + block.shape[1]] = block
    return data, west, north
