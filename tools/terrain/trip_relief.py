"""Build TRH1, the 8 m 3DEP ground samples registered to the TRL1 grid."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import struct
import tempfile
import time
from urllib.request import Request, urlopen

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.windows import Window

if __package__:
    from . import trip_grid as grid
else:
    import trip_grid as grid


EDITION = (35942464, "f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7", 0x7009e2ea)
MANIFEST = Path(__file__).with_name("trip_relief_inputs.txt")
INVENTORY = "f98cc0c42f64bd84f0d84b9c01e58e234aa09dcf8ab4916ed079cbe8cf2b35d3"
INDEX = "525ca2e1e779b6beb818b86d1f6c3fdc979b6817f157d176702b4fd644be37ed"
ARCHIVE = "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/"
HEADER = struct.pack("<4s15I", b"TRH1", EDITION[0], 32611, grid.WEST, grid.SOUTH,
                     grid.WIDTH, grid.HEIGHT, grid.STEP, 7020, 64, 5120, 8, 4, 2, 4, 0xa7743ed1)
TO_LL = Transformer.from_crs(32611, 4326, always_xy=True)


@dataclass(frozen=True)
class Part:
    name: str
    date: str
    total: int
    start: int
    size: int
    sha: str


def pins():
    grid.check(MANIFEST, INVENTORY)
    result = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        name, date, total, start, size, sha = line.split()
        part = Part(name, date, int(total), int(start), int(size), sha)
        if (not re.fullmatch(r"n3[5-7]w11[6-9](?:\.head|-\d+-\d+\.lzw)", name)
                or not re.fullmatch(r"\d{8}", date) or not re.fullmatch("[0-9a-f]{64}", sha)
                or not 0 < part.size <= 8 << 20
                or not 0 <= part.start < part.start+part.size <= part.total < 500000000):
            raise ValueError("Unexpected elevation input")
        rows = result.setdefault(name[:7], [])
        if not rows:
            if not name.endswith(".head") or part.start != 0 or part.size != 16384:
                raise ValueError("Missing TIFF header")
        elif (rows[0].total != part.total or rows[0].date != part.date
              or rows[-1].start+rows[-1].size > part.start
              or any(r.name == name for r in rows)):
            raise ValueError("Overlapping or inconsistent source ranges")
        rows.append(part)
    if len(result) != 6 or sum(map(len, result.values())) != 67:
        raise ValueError("Incomplete 3DEP corridor")
    return result


def retrieve(part):
    key = part.name[:7]
    url = f"{ARCHIVE}{key}/USGS_13_{key}_{part.date}.tif"
    span = f"{part.start}-{part.start+part.size-1}"
    req = Request(url, headers={"Range": "bytes="+span, "Accept-Encoding": "identity",
                                "User-Agent": "Mini World 3DEP terrain sampler/1.0"})
    with urlopen(req, timeout=40) as response:
        if (response.status != 206 or response.headers.get("Content-Range")
                != f"bytes {span}/{part.total}"):
            raise ValueError("Unexpected National Map byte range")
        data = response.read(part.size+1)
    if len(data) != part.size or hashlib.sha256(data).hexdigest() != part.sha:
        raise ValueError(f"Unexpected contents of {part.name}")
    return data


def outside(path):
    if path.is_symlink() or path.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep survey data outside the checkout")


def download(folder, part):
    path = folder / part.name
    if path.exists() or path.is_symlink():
        grid.check(path, part.sha, part.size)
        return
    for attempt in range(3):
        try:
            data = retrieve(part)
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(1+attempt)
    with tempfile.NamedTemporaryFile(dir=folder) as temp:
        temp.write(data)
        temp.flush()
        os.link(temp.name, path)


@contextmanager
def raster(folder, parts):
    """Supply GDAL only the original full-resolution blocks this corridor touches."""
    outside(folder)
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        path = Path(scratch) / "surface.tif"
        with path.open("xb") as out:
            for part in parts:
                file = folder / part.name
                grid.check(file, part.sha, part.size)
                out.seek(part.start)
                out.write(file.read_bytes())
            out.truncate(parts[0].total)
        with rasterio.Env(GDAL_CACHEMAX=12 << 20, GDAL_NUM_THREADS="1"), rasterio.open(path) as ds:
            if (ds.crs.to_epsg() != 4269 or ds.width != 10812 or ds.height != 10812
                    or ds.block_shapes != [(512, 512)] or ds.dtypes != ("float32",)
                    or ds.transform.b or ds.transform.d or ds.transform.a <= 0
                    or ds.transform.e >= 0 or ds.nodata != -999999):
                raise ValueError("Unregistered 3DEP grid")
            yield ds


def interpolate(ds, lon, lat):
    """Use the buffered 1-degree raster's native pixel centres, including its rim."""
    t = ds.transform
    u, v = (lon-t.c)/t.a-.5, (lat-t.f)/t.e-.5
    ix, iy = np.floor(u).astype(int), np.floor(v).astype(int)
    x, y = ix.min(), iy.min()
    right, bottom = ix.max()+2, iy.max()+2
    if min(x, y) < 0 or right > ds.width or bottom > ds.height:
        raise ValueError("Uncovered elevation taps")
    a = ds.read(1, window=Window(x, y, right-x, bottom-y))
    if not np.isfinite(a).all() or a.min() <= 0 or a.max() >= 3000:
        raise ValueError("Missing or implausible corridor heights")
    dx, dy = u-ix, v-iy
    ix -= x
    iy -= y
    top = a[iy, ix]*(1-dx) + a[iy, ix+1]*dx
    base = a[iy+1, ix]*(1-dx) + a[iy+1, ix+1]*dx
    return np.rint(4*(top*(1-dy) + base*dy)).astype(np.int16)


def measure(folder, sources, xy):
    heights = np.zeros((len(xy), 64, 64), dtype=np.int16)
    east, north = xy.T
    lon, lat = TO_LL.transform(east[:, None]+[4, 4, 508, 508], north[:, None]+[4, 508, 4, 508])
    steps = np.arange(4, 512, 8)
    for key, parts in sources.items():
        w, n = -int(key[4:]), int(key[1:3])
        near = ((lon.max(1) >= w) & (lon.min(1) < w+1)
                & (lat.max(1) > n-1) & (lat.min(1) <= n))
        count = 0
        with raster(folder, parts) as ds:
            for j in np.flatnonzero(near):
                x, y = np.meshgrid(east[j]+steps, north[j]+steps)
                u, v = TO_LL.transform(x, y)
                inside = (u >= w) & (u < w+1) & (v > n-1) & (v <= n)
                if not inside.any():
                    continue
                if heights[j][inside].any():
                    raise ValueError("Overlapping source interiors")
                heights[j][inside] = interpolate(ds, u[inside], v[inside])
                count += int(inside.sum())
        print(key, parts[0].date, count, flush=True)
    if heights.min() <= 0:
        raise ValueError("Elevation coverage is incomplete")
    return heights


def encode(heights):
    """One unsigned anchor per 2 columns by 4 rows, then one signed byte per site."""
    if (heights.ndim != 3 or heights.shape[1:] != (64, 64) or heights.dtype.kind not in "iu"
            or heights.min() <= 0 or heights.max() >= 12000):
        raise ValueError("Expected 64 by 64 tiles of quarter-metre samples")
    buf = bytearray(HEADER)
    for start in range(0, len(heights), 128):
        h = heights[start:start+128].astype(np.int16)
        groups = h.reshape(len(h), 16, 4, 32, 2)
        lo = groups.min(axis=(2, 4))
        hi = groups.max(axis=(2, 4))
        if (hi-lo).max() > 255:
            raise ValueError("Height range exceeds TRH1 residual")
        anchor = (lo+hi+1)//2
        delta = h-anchor.repeat(4, axis=1).repeat(2, axis=2)
        blocks = np.empty((len(h), 5120), np.uint8)
        blocks[:, :1024] = anchor.astype("<u2").view("u1").reshape(len(h), -1)
        blocks[:, 1024:] = delta.astype("i1").view("u1").reshape(len(h), -1)
        buf.extend(blocks.tobytes())
    return buf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", type=Path)
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--download", action="store_true", help="Fetch absent pinned ranges")
    args = parser.parse_args()
    outside(args.output)
    outside(args.sources)
    ids, xy = grid.extent(args.route)
    if hashlib.sha256(ids.tobytes()).hexdigest() != INDEX or len(xy) != 7020:
        raise ValueError("Expected TRL1 tile numbering")
    sources = pins()
    if args.download:
        args.sources.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda row: download(args.sources, row),
                          (part for rows in sources.values() for part in rows)))
    heights = measure(args.sources, sources, xy)
    grid.finish(args.output, encode(heights), EDITION)


if __name__ == "__main__":
    main()
