"""Reproduce MJF2 aligned sheets from signed-off USGS 1/3 arcsecond ranges.

Use --download only with storage outside the checkout. Files in the input
manifest are dated public elevation measurements. No imagery is required.
"""
import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import struct
import time
from urllib.request import Request, urlopen

import numpy as np
from pyproj import Transformer
from scipy.ndimage import map_coordinates
import tifffile

from pack_mojave_fine import external, write_new

NORTH, WEST, W, H = 4032800, 319200, 15424, 12864
MANIFEST = Path(__file__).with_name("mojave_25m_inputs.txt")
SOURCE = "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/"


def sources():
    """The manifest names editions, metadata, exact HTTP ranges and output digests."""
    result = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        key, *args = line.split()
        if key == "sheet":
            tile, date, n, header, xml, digest = args
            if (not re.fullmatch(r"n3[4-7]w1(?:1[5-9]|20)", tile) or tile in result
                    or not re.fullmatch(r"20\d{6}", date) or int(n) > 800_000_000):
                raise ValueError("Unexpected survey sheet")
            current = dict(name=tile, date=date, size=int(n), header=header, xml=xml,
                           digest=digest, ranges=[])
            result[tile] = current
        elif key == "range":
            start, n, digest = args
            lo, length = int(start), int(n)
            prior = current["ranges"]
            end = sum(prior[-1][:2]) if prior else 32768
            if lo < end or length < 1 or length > 8388608 or lo+length > current["size"]:
                raise ValueError("Invalid, overlapping or excessive source range")
            prior.append((lo, length, digest))
        else:
            raise ValueError("Unexpected manifest entry")
    if len(result) != 22 or not all(r["ranges"] for r in result.values()):
        raise ValueError("Incomplete survey")
    return result


def fetch(url, digest, lo=0, n=None, size=None):
    headers = {"Accept-Encoding": "identity", "User-Agent": "MiniWorld-terrain/1"}
    if n:
        headers["Range"] = f"bytes={lo}-{lo+n-1}"
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=60) as res:
                if n and (res.status != 206 or
                          res.headers.get("Content-Range") != f"bytes {lo}-{lo+n-1}/{size}"):
                    raise ValueError("Unexpected elevation response")
                raw = res.read((n or 1048576)+1)
            if (n and len(raw) != n) or sha256(raw).hexdigest() != digest:
                raise ValueError("USGS range differs from the pinned edition")
            return raw
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def surface(item, workers):
    """Read only intersecting native-resolution blocks, grouping adjacent ranges."""
    name = item["name"]
    url = SOURCE + name + "/USGS_13_" + name + "_" + item["date"]
    fetch(url + ".xml", item["xml"])
    from io import BytesIO
    head = fetch(url + ".tif", item["header"], 0, 32768, item["size"])
    with tifffile.TiffFile(BytesIO(head)) as tif:
        page = tif.pages[0]
        west, north = page.tags[33922].value[3:5]
        dx, dy = page.tags[33550].value[:2]
        if (page.shape != (10812, 10812) or (page.tilewidth, page.tilelength) != (512, 512)
                or page.tags[42113].value != "-999999"
                or tif.geotiff_metadata["GeographicTypeGeoKey"] != 4269
                or abs(dx*10800-1) > 1e-7 or abs(dy*10800-1) > 1e-7):
            raise ValueError("Unexpected USGS GeoTIFF")
        requests = []
        indices = []
        for lo, n, digest in item["ranges"]:
            tiles = [(i, pos-lo, length)
                     for i, (pos, length) in enumerate(zip(page.dataoffsets, page.databytecounts))
                     if lo <= pos and pos + length <= lo + n]
            if not tiles:
                raise ValueError("No full-resolution tile in range")
            indices.extend(i for i, _, _ in tiles)
            requests.append((lo, n, digest, tiles))
        x0 = 512*min(i % 22 for i in indices)
        x1 = 512*(1+max(i % 22 for i in indices))
        y0 = 512*(min(indices)//22)
        y1 = 512*(1+max(indices)//22)
        z = np.full((y1-y0, x1-x0), np.nan, "f4")
        with ThreadPoolExecutor(workers) as pool:
            todo = deque()
            for k in range(len(requests)+workers):
                if k < len(requests):
                    lo, length, digest, tiles = requests[k]
                    job = pool.submit(fetch, url+".tif", digest, lo, length, item["size"])
                    todo.append((job, tiles))
                if k < workers:
                    continue
                job, tiles = todo.popleft()
                raw = job.result()
                for i, off, count in tiles:
                    x, y = i%22*512-x0, i//22*512-y0
                    samples = page.decode(raw[off:off+count], i)[0].reshape(512, 512)
                    z[y:y+512, x:x+512] = samples
        z[z < -10000] = np.nan
    return align(name, z, west, north, dx, dy, x0, y0)


def align(name, z, west, north, dx, dy, x0, y0):
    # The sheet owning the centre supplies all four bilinear taps. Its
    # native six-site collar crosses the nominal degree boundary. No
    # filtering or rounding changes at a 16 km reporting boundary.
    lon0, lat1 = -int(name[-3:]), int(name[1:3])
    back = Transformer.from_crs(4269, 32611, always_xy=True)
    inverse = Transformer.from_crs(32611, 4269, always_xy=True)
    l, b, r, t = back.transform_bounds(lon0, lat1-1, lon0+1, lat1, densify_pts=81)
    i0, i1 = max(0, int((l-WEST)//25)-3), min(W, int((r-WEST)//25)+4)
    j0, j1 = max(0, int((NORTH-t)//25)-3), min(H, int((NORTH-b)//25)+4)
    east = WEST + 6.25 + 12.5*np.arange(i0*2, i1*2)
    out = np.full((j1-j0, i1-i0), -32768, "<i2")
    valid = np.zeros_like(out, dtype=bool)
    for j in range(j0, j1, 48):
        stop = min(j+48, j1)
        northing = NORTH-6.25-12.5*np.arange(j*2, stop*2)
        lon, lat = inverse.transform(*np.meshgrid(east, northing))
        xc = (lon[::2, ::2]+lon[1::2, 1::2])*0.5
        yc = (lat[::2, ::2]+lat[1::2, 1::2])*0.5
        inside = (xc >= lon0) & (xc < lon0+1) & (yc < lat1) & (yc >= lat1-1)
        y = (north-lat)/dy - 0.5 - y0
        x = (lon-west)/dx - 0.5 - x0
        samples = map_coordinates(z, [y, x], order=1, cval=np.nan)
        q = np.rint(samples.reshape(stop-j, 2, i1-i0, 2).mean(axis=(1, 3))*4.0)
        if np.any((q < -32767) | (q > 32767)):
            raise ValueError("Unexpected elevation")
        out[j-j0:stop-j0] = np.where(np.isfinite(q), q, -32768).astype("<i2")
        valid[j-j0:stop-j0] = inside
    n = int(valid.sum())
    holes = int(((out == -32768) & valid).sum())
    return (struct.pack("<6i", i0, i1, j0, j1, n, holes) + out.tobytes()
            + np.packbits(valid).tobytes())


def sheet(raw):
    x, right, y, bottom, total, holes = struct.unpack_from("<6i", raw)
    if not 0 <= x < right <= W or not 0 <= y < bottom <= H:
        raise ValueError("Invalid sheet bounds")
    count = (right-x)*(bottom-y)
    if len(raw) != 24+2*count+(count+7)//8:
        raise ValueError("Invalid aligned sheet size")
    z = np.frombuffer(raw, "<i2", count, 24).reshape(bottom-y, right-x)
    owners = np.unpackbits(np.frombuffer(raw, "u1", offset=24+2*count),
                           count=count).reshape(z.shape).astype(bool)
    if int(owners.sum()) != total or int(((z == -32768) & owners).sum()) != holes:
        raise ValueError("Invalid sheet coverage")
    return (slice(y, bottom), slice(x, right)), z, owners


def transitions(owners):
    """Indices within two samples of any internal degree boundary."""
    from scipy.ndimage import maximum_filter, minimum_filter
    h, w = owners.shape
    rows, cols = [], []
    for top in range(0, h, 128):
        bottom = min(top+128, h)
        begin = max(0, top-2)
        view = owners[begin:bottom+2]
        edge = minimum_filter(view, size=5) != maximum_filter(view, size=5)
        y, x = np.nonzero(edge[top-begin:bottom-begin])
        rows.append(y + top)
        cols.append(x)
    return np.concatenate(rows), np.concatenate(cols)


def collar(source, catalog, owners, grid):
    """Interpolate co-located measurements inside the six-sample source collars.

    Different source years disagree along some seams. Blend within 0.00030
    degrees on either side. Both bilinear footprints stay inside real data
    even after the 6.25 m subcentre and one native tap. Preserve missing
    samples and renormalize when a coast has only one supported side.
    """
    y, x = transitions(owners)
    inverse = Transformer.from_crs(32611, 4269, always_xy=True)
    lon, lat = inverse.transform(WEST + 25*x + 12.5, NORTH - 25*y - 12.5)
    total, weight = np.zeros_like(lon), np.zeros_like(lon)
    radius = 0.00030
    for name, item in catalog.items():
        west, north = -int(name[-3:]), int(name[1:3])
        wx = np.minimum(lon-west, west+1-lon)
        wy = np.minimum(north-lat, lat+1-north)
        ix = np.flatnonzero((wx > -radius) & (wy > -radius))
        if not len(ix):
            continue
        window, z, _ = sheet(checked(source, item))
        j = y[ix]-window[0].start
        i = x[ix]-window[1].start
        if j.min() < 0 or i.min() < 0 or j.max() >= len(z) or i.max() >= z.shape[1]:
            raise ValueError("Missing overlap for " + name)
        sample = z[j, i]
        gain = np.minimum(1, 0.5 + wx[ix]/(2*radius)) * np.minimum(1, 0.5 + wy[ix]/(2*radius))
        gain[sample == -32768] = 0
        total[ix] += gain*sample
        weight[ix] += gain
    original = grid[y, x]
    ok = (weight > 0) & (original != -32768)
    candidate = np.memmap(grid.filename, mode="c", dtype="<i2", shape=grid.shape)
    candidate[y[ok], x[ok]] = np.rint(total[ok]/weight[ok]).astype("<i2")
    # Test an overlap against both slopes immediately flanking the join.
    # Keep the central-owner values when mixing editions would sharpen
    # a discontinuity. Never extrapolate over a missing ocean sample.
    for dy, dx in [(0, 1), (1, 0)]:
        inside = ((y > 0) & (x > 0) & (y < len(grid)-2) & (x < grid.shape[1]-2))
        j, i = y[inside], x[inside]
        edge = owners[j, i] != owners[j+dy, i+dx]
        j, i = j[edge], i[edge]
        u, v = j+dy, i+dx
        left = np.array([grid[j-dy, i-dx], grid[j, i], grid[u, v], grid[u+dy, v+dx]], dtype=np.int32)
        right = np.array([candidate[j-dy, i-dx], candidate[j, i], candidate[u, v],
                          candidate[u+dy, v+dx]], dtype=np.int32)
        def error(a):
            return np.abs(3*(a[2]-a[1]) - (a[3]-a[0]))
        reject = (np.min(left, axis=0) == -32768) | (error(right) > error(left))
        for k in (-1, 0, 1, 2):
            jj, ii = j[reject]+k*dy, i[reject]+k*dx
            candidate[jj, ii] = grid[jj, ii]
    grid[y, x] = candidate[y, x]


def checked(source, item):
    path = external(source/item["name"]/"aligned")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != item["digest"]:
        raise ValueError(f"Sheet {item['name']} does not match the pinned source")
    return raw


def combine(source, directory):
    """Write each sample exactly once. Gaps in USGS ocean coverage stay explicit."""
    grid = np.memmap(directory/"surface", mode="w+", dtype="<i2", shape=(H, W))
    used = np.memmap(directory/"owners", mode="w+", dtype="u1", shape=(H, W))
    catalog = sources()
    for code, (name, item) in enumerate(catalog.items(), start=1):
        window, heights, valid = sheet(checked(source, item))
        if np.any(used[window][valid]):
            raise ValueError(f"Overlapping ownership near {name}")
        grid[window][valid] = heights[valid]
        used[window][valid] = code
    if not np.all(used):
        raise ValueError("Incomplete sheet coverage")
    collar(source, catalog, used, grid)
    grid.flush()
    return grid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--sheet", action="append", default=[])
    parser.add_argument("--workers", type=int, choices=(1, 2, 3, 4), default=3)
    args = parser.parse_args()
    base = external(args.cache)
    catalog = sources()
    if set(args.sheet) - catalog.keys():
        parser.error("Requested sheet outside regional coverage")
    for name, item in catalog.items():
        if args.sheet and name not in args.sheet:
            continue
        path = external(base/name/"aligned")
        if not path.exists() and args.download:
            data = surface(item, args.workers)
            if sha256(data).hexdigest() != item["digest"]:
                raise ValueError(f"Aligned sheet differs for {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            write_new(path, data)
        if sha256(path.read_bytes()).hexdigest() != item["digest"]:
            raise ValueError(f"Bad sheet {name}")
        print("Verified", name, item["date"], flush=True)


if __name__ == "__main__":
    main()
