#!/usr/bin/env python3
"""Measure the detached Marina del Rey breakwater. Only the fitted sections ship.

Use --fetch once with an external cache directory. See docs/la/COAST-ROCKS.md
for the optional, independent May 2024 cross-check and vertical datum.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d, map_coordinates

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "src" / "lamarinarockdata.blood"
DEM = ("https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/"
       "USACE_California_Topobathy_DEM_2014_5189/2014_NCMP_CA_47_BareEarth_1mGrid.tif")
DIGEST = "9f0f4bfcddf1b1c30151893bffe0fb125c5d96b77890c56aa402756f144c544d"
PHOTO = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
NIR = "60998c254539686f8b2736cc8209e2727288824f387e91072c9636ec9f47d7d2"
RGB = "349559c733a7cd85007e0cdcaaa00c68d56ae2e47f8ba0d4fbda83574d79761c"
# Use a fixed survey window, no VRT, no general-purpose remote data path.
ORIGIN = np.array([364828., 3758784.])  # LA e -20460, n -10030 m
AXES = np.array([[.277079, -.267761], [.186376, .195327]]) / np.array([.385, .270])[:, None]
NW = np.array([-118.46489830824399, 33.964358351275])
STEP = np.array([.00000899928, -.00000899928])
SHAPE = (728, 565)
STATIONS = np.arange(-320, 385, 4)


def grid(cache, fetch):
    path = cache / "rock-47.f32"
    if path.exists():
        if path.is_symlink() or path.stat().st_size != np.prod(SHAPE)*4:
            raise ValueError("Unexpected lidar window")
        raw = path.read_bytes()
    elif fetch:
        import rasterio
        from rasterio.windows import Window
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                          CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_TIMEOUT="30"):
            with rasterio.open("/vsicurl/"+DEM) as src:
                win = Window(1886, 3182, SHAPE[1], SHAPE[0])
                tr = src.window_transform(win)
                expected = [STEP[0], 0, NW[0], 0, STEP[1], NW[1]]
                if src.crs.to_epsg() != 6349 or not np.allclose(
                        tuple(tr)[:6], expected, atol=1e-12, rtol=0):
                    raise ValueError("Unexpected lidar datum or transform")
                raw = src.read(1, window=win, masked=True).filled(-999).astype("<f4").tobytes()
    else:
        raise ValueError("Missing lidar window, use --fetch")
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected lidar edition")
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    return np.frombuffer(raw, dtype="<f4").reshape(SHAPE)


def position(u, w):
    # Sections perpendicular to the projected horizontal axis. The small
    # basis skew and the vertical height term are retained in Blood.
    xy = np.stack(np.broadcast_arrays(u, w), axis=-1)
    return np.moveaxis(xy @ np.linalg.inv(AXES).T + ORIGIN, -1, 0)


def profiles(data, stations):
    w = np.arange(-110., 180., .25)
    e, n = position(stations[:, None], w)
    lon, lat = Transformer.from_crs(32611, 4326, always_xy=True).transform(e, n)
    col = (lon-NW[0])/STEP[0]-.5
    row = (lat-NW[1])/STEP[1]-.5
    h = map_coordinates(data, [row, col], order=1, cval=-999.)
    # The search band excludes the shore-connected jetties. Cap water
    # and missing offshore soundings before smoothing within each strip.
    centre = np.interp(stations, [-320, -135, 190, 388], [135, 40, -60, -50])
    h[(abs(w-centre[:, None]) > 29) | (h < -2)] = -2
    return w, gaussian_filter1d(h, 1.8, axis=1)


def section(w, h):
    # Ignore isolated high returns. End rows below the credible exposed
    # crest collapse to a point. They cannot become floating fragments.
    peak = np.median(np.partition(h, -10)[-10:])
    if peak < .6:
        return [w[h.argmax()]]*6+[0.]
    sides = []
    for cutoff in (.25*peak, .54*peak, .83*peak):
        lo, hi = np.flatnonzero(h > cutoff)[[0, -1]]
        if lo == 0 or hi == len(w)-1:
            raise ValueError("Truncated section")
        a = w[lo] - (w[lo]-w[lo-1])*(h[lo]-cutoff)/(h[lo]-h[lo-1])
        b = w[hi] + (w[hi+1]-w[hi])*(h[hi]-cutoff)/(h[hi]-h[hi+1])
        sides.append((a, b))
    return [a for a, b in sides]+[b for a, b in reversed(sides)]+[peak]


def measure(data):
    def sample(stations):
        w, rows = profiles(data, stations)
        return np.array([section(w, h) for h in rows])
    dm = np.rint(10*sample(STATIONS)).astype(int)
    if (np.any(dm[[0, -1], 6] != 0) or np.any(dm[1:-1, 6] < 8)
            or np.any(dm[:, 6] > 70) or np.any(abs(dm[:, :6]) > 1600)
            or np.any(np.diff(dm[1:-1, :6], axis=1) < 1)):
        raise ValueError("Review section support, ordering or height")
    # Half-step profiles are independent of the fitted sections, but
    # sampled from the same survey. Report interpolation, not survey accuracy.
    check = sample(STATIONS[:-1]+2)
    delta = abs((dm[1:]+dm[:-1])*.05-check)
    q = np.quantile(delta, .9, axis=0)
    if q.max() > 2.5 or q[-1] > .35:
        raise ValueError("Review interpolation residuals")
    print("Sections, half-steps, 90th percentile absolute differences (m)",
          len(dm), len(check), q.round(2))
    return dm


def image(cache, fetch, bands, digest):
    from PIL import Image
    path = cache / f"bands-{bands}.png"
    if path.exists():
        if path.is_symlink() or path.stat().st_size > 5_500_000:
            raise ValueError("Unexpected photo window")
        raw = path.read_bytes()
    elif fetch:
        rule = {"mosaicMethod": "esriMosaicLockRaster",
                "lockRasterIds": [16250, 16251, 16252, 16253, 16254, 16255, 16256, 16257,
                                  17478, 17492, 17493, 17494, 17495]}
        q = dict(bbox="364648,3758444,365128,3759164", bboxSR=32611, imageSR=32611,
                 size="800,1200", format="png24", bandIds=bands,
                 mosaicRule=json.dumps(rule, separators=(",", ":")),
                 interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
        with urlopen(PHOTO+"?"+urlencode(q), timeout=30) as req:
            raw = req.read(5_500_001)
    else:
        raise ValueError("Missing NAIP cross-check, use --fetch")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Unexpected photo edition")
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    return np.asarray(Image.open(io.BytesIO(raw)))


def check_photo(dm, cache, fetch):
    rgb = image(cache, fetch, "0,1,2", RGB)
    nir = image(cache, fetch, "3,0,1", NIR)[:, :, 0]
    centre = (dm[1:-1, 2]+dm[1:-1, 3])*.05
    for offset in (0., -24., 24.):
        e, n = position(STATIONS[1:-1], centre+offset)
        x = np.floor((e-364648)/.6).astype(int)
        y = np.floor((3759164-n)/.6).astype(int)
        if x.min() < 0 or x.max() >= 800 or y.min() < 0 or y.max() >= 1200:
            raise ValueError("Photo window too small")
        count = np.count_nonzero(nir[y, x] >= 80)
        print("Crossing, NIR>=80, median RGB", offset, count, np.median(rgb[y, x], axis=0))
        if (offset == 0 and count < 160) or (offset > 0 and count > 16):
            raise ValueError("Recheck assigned crest and harbor water")


def source(dm):
    lines = ["namespace projector", "",
             "// tools/terrain/la_coast_rocks.py, 2014 USACE NCMP CA 47.",
             "// SW to NE at 25, 54, 83% of local relief, then peak. Decimetres NAVD88.",
             f"const MDR_SECTIONS:[(i16,i16,i16,i16,i16,i16,i16);{len(dm)}]=["]
    records = ["("+",".join(str(x) for x in row)+")" for row in dm]
    for i in range(0, len(records), 3):
        end = "," if i+3 < len(records) else "]"
        lines.append("    "+",".join(records[i:i+3])+end)
    return "\n".join(lines)+"\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--fetch", action="store_true")
    cli.add_argument("--photo", action="store_true")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    cache = args.cache.resolve()
    if cache == ROOT or ROOT in cache.parents:
        cli.error("Use an external survey cache")
    cache.mkdir(exist_ok=True, parents=True)
    rows = measure(grid(cache, args.fetch))
    if args.photo:
        check_photo(rows, cache, args.fetch)
    if args.write:
        OUTPUT.write_text(source(rows))
    elif OUTPUT.read_text() != source(rows):
        raise ValueError("Survey fixture differs")


if __name__ == "__main__":
    main()
