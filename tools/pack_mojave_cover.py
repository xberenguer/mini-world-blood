"""Build the MJL1 subcell response from ESA land cover and annual optical measurements.

See docs/world/MOJAVECOVER.md for the sources, units and limits.
The resulting file is a contrast index. No input image is distributed.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import struct
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

import numpy as np
from pyproj import Transformer
from scipy.ndimage import map_coordinates, maximum_filter

import pack_mojave_extent as extent
import pack_mojave_material as parent
import pack_mojave_relief as base

WIDTH, HEIGHT, STEP, STRIP, CHUNK = 15360, 12800, 25, 128, 512
FOOTER = struct.pack("<3I4s", 704000, 3712000, WIDTH*HEIGHT, b"MJL1")
SIZE = 64+WIDTH*HEIGHT//2+len(FOOTER)
HEADER = base.HEADER.pack(b"MJL1", SIZE, 32611, 320000, 4032000, WIDTH, HEIGHT, STEP, 4,
                          2021, 2, 0xa52ceee4, 0xb49e037c, 0xad363234, 3, 4)
UTM = Transformer.from_crs(4326, 32611, always_xy=True)
PINS = Path(__file__).with_name("mojave_cover_inputs.txt")
RELEASE = "94ef34b94bcae3c81578042150a353f9f01a57cbd8d8cec25e4955167f8bac8a"


def tile_rows(key, index):
    """UTM north/south envelope of a 1024-edge block with a 200 m guard.

    The guard includes the one-parent material halo, interpolation taps,
    and curvature between the four corners at this scale. A missing
    tap is always an error, never a projected material.
    """
    west, north = -int(key[4:]), int(key[1:3])+1
    i, j = index % 6, index//6
    u = [west+i*1024/6000, west+min(6000, (i+1)*1024)/6000]
    v = [north-j*1024/6000, north-min(6000, (j+1)*1024)/6000]
    _, n = UTM.transform(*np.meshgrid(u, v))
    return float(n.min())-200, float(n.max())+200


def canopy(sheets, x0, x1, y0, y1):
    """Count all native 10 m class centres once inside each 25 m square."""
    from rasterio.windows import Window

    west, north = 320000+x0*STEP, 4032000-y0*STEP
    width, height = x1-x0, y1-y0
    east, south = west+width*STEP, north-height*STEP
    lon, lat = base.GEO.transform([west, east, east, west], [north, north, south, south])
    totals = np.zeros(width*height, "u1")
    protected = np.zeros_like(totals)
    plants = np.zeros_like(totals)
    for src in sheets:
        left, _, _, upper = src.bounds
        i = max(0, int((min(lon)-left)*12000)-3)
        j = max(0, int((upper-max(lat))*12000)-3)
        w = min(36000, int((max(lon)-left)*12000)+4)-i
        h = min(36000, int((upper-min(lat))*12000)+4)-j
        if w <= 0 or h <= 0:
            continue
        cls = src.read(1, window=Window(i, j, w, h))
        xy = np.meshgrid(left+(i+np.arange(w)+.5)/12000, upper-(j+np.arange(h)+.5)/12000)
        e, n = UTM.transform(*xy)
        x = np.floor((e-west)/STEP).astype("i4")
        y = np.floor((north-n)/STEP).astype("i4")
        keep = (x >= 0) & (x < width) & (y >= 0) & (y < height)
        bins = x[keep]+y[keep]*width
        codes = cls[keep]
        live = np.isin(codes, [10, 20, 30, 40, 90, 95, 100])
        totals += np.bincount(bins, minlength=width*height).astype("u1")
        protected += np.bincount(bins[~(live | (codes == 60))], minlength=width*height).astype("u1")
        plants += np.bincount(bins[live], minlength=width*height).astype("u1")
    if totals.min() < 5 or totals.max() > 14:
        raise ValueError("Unexpected native pixel support in the 25 m grid")
    return ((plants.astype("f4")/totals).reshape(height, width),
            (protected == 0).reshape(height, width), totals.reshape(height, width))


def optics(block, x0, x1, y0, y1):
    """Interpolate the four 2x overview bands across every degree seam."""
    e = 320012.5+np.arange(x0, x1)*STEP
    n = 4031987.5-np.arange(y0, y1)*STEP
    lon, lat = base.GEO.transform(*np.meshgrid(e, n))
    u, v = (lon+120)*6000-.5, (37-lat)*6000-.5
    x, y = int(u.min()), int(v.min())
    right, bottom = int(u.max())+2, int(v.max())+2
    field = np.zeros((bottom-y, right-x, 4), "<u2")
    available = np.zeros((bottom-y, right-x), bool)
    for tile_y in range(y//6000, (bottom-1)//6000+1):
        for tile_x in range(x//6000, (right-1)//6000+1):
            key = f"N{36-tile_y}W{120-tile_x:03}"
            for j in range(6):
                ty = tile_y*6000+j*1024
                top = max(y, ty)
                stop = min(bottom, ty+1024, (tile_y+1)*6000)
                if top >= stop:
                    continue
                for i in range(6):
                    tx = tile_x*6000+i*1024
                    l = max(x, tx)
                    r = min(right, tx+1024, (tile_x+1)*6000)
                    if l >= r:
                        continue
                    raw = block(key, 6*j+i)
                    if raw is None:
                        continue
                    field[top-y:stop-y, l-x:r-x] = raw[top-ty:stop-ty, l-tx:r-tx]
                    available[top-y:stop-y, l-x:r-x] = True
    coords = np.array([v-y, u-x])
    if not np.all(map_coordinates(available, coords, order=1, output="f4") >= 1.0):
        raise ValueError("Missing source block at a projected tap")
    valid = np.all((field > 0) & (field <= 10000), axis=2)
    supported = map_coordinates(valid, coords, order=1, output="f4") >= 1.0
    bands = [map_coordinates(c, coords, order=1, output="f4") for c in field.transpose(2, 0, 1)]
    return bands, supported


def residual(values, masks, coords):
    """Remove the part already explained by an interpolated parent grid."""
    h, w = masks.shape
    mean = values.reshape(h//2, 2, w//2, 2).mean((1, 3))
    valid = masks.reshape(h//2, 2, w//2, 2).all((1, 3))
    support = map_coordinates(valid, coords, order=1, mode="nearest", output="f4")
    smooth = map_coordinates(mean, coords, order=1, mode="nearest")
    own = mean.repeat(2, 0).repeat(2, 1)
    return values-np.where(support == 1, smooth, own)


def balanced(light, leaf, valid):
    """Fit a zero-sum quantized correction to each pair of siblings.

    Compare the three possible pairings in each 2x2. Both measurements
    have to support opposite signs. A pair can express brightness OR
    vegetation. Its component gains cancel at every time of year.
    """
    h, w = valid.shape
    if h % 2 or w % 2 or light.shape != valid.shape or leaf.shape != valid.shape:
        raise ValueError("Expected matching full parent cells")
    out = np.zeros(valid.shape, "u1")
    order = np.s_[::2, ::2], np.s_[::2, 1::2], np.s_[1::2, ::2], np.s_[1::2, 1::2]

    def fit(a, b):
        def match(field, peak, start):
            lo, hi = field[order[a]], field[order[b]]
            # A weak opposite observation cannot inherit a strong correction.
            size = np.minimum(peak, np.rint(np.minimum(abs(lo), abs(hi))))
            size = np.where((lo*hi < 0) & valid[order[a]] & valid[order[b]], size, 0)
            sign = np.where(lo > hi, 0, peak).astype("u1")
            first = np.where(size, start+size+sign, 0).astype("u1")
            last = np.where(size, start+size+peak-sign, 0).astype("u1")
            return size*(abs(lo-hi)-size), first, last

        l = match(light, 3, 0)
        v = match(leaf, 4, 6)
        return tuple(np.where(v[0] > l[0], b, a) for a, b in zip(l, v))

    best = np.zeros((h//2, w//2), "f4")
    for a, b, c in ((1, 2, 3), (2, 1, 3), (3, 1, 2)):
        s0, p, q = fit(0, a)
        s1, u, v = fit(b, c)
        take = s0+s1 > best
        for idx, value in zip((0, a, b, c), (p, q, u, v)):
            np.copyto(out[order[idx]], value, where=take)
        np.maximum(best, s0+s1, out=best)
    out[~valid] = 15
    return out


def measurements(cover, valid, bands, gradient):
    r, g, b, nir = bands
    h, w = cover.shape
    coords = np.array(np.meshgrid((np.arange(h)-.5)/2, (np.arange(w)-.5)/2, indexing="ij"))
    valid = valid.reshape(h//2, 2, w//2, 2).all((1, 3)).repeat(2, 0).repeat(2, 1)
    light = (2*r+3*g+b)/6
    ndvi = (nir-r)/np.maximum(1.0, nir+r)
    # A local reflectance residual, not a second application of MJM1.
    # Suppress inherited optical shade near steep 50 m surface gradients.
    flat = np.clip((.22-gradient)/.16, 0., 1.)
    lux = 40*residual(light, valid, coords)/(light+500)*flat
    green = 6*residual(cover, valid, coords)+32*residual(ndvi, valid, coords)
    # Do not infer plants from bare-rock spectra alone.
    green[maximum_filter(np.where(valid, cover, 0), 3) == 0] = 0
    return balanced(lux, green, valid)


def survey(maps):
    detail = maps/"mojave-relief.bin"
    base.checked(detail, extent.WIDE_SIZE, extent.RELEASE)
    elevation = parent.relief_grid(detail.read_bytes(), base.coarse(maps/"mojave.bin"))
    path = maps/"mojave-material.bin"
    base.checked(path, parent.SIZE, parent.RELEASE)
    words = np.memmap(path, mode="r", dtype="<u2", offset=64, shape=(HEIGHT//2, WIDTH//2))
    return elevation, words


def strip(sheets, elevation, words, block, y, end):
    """Use one whole 50 m reference margin across all processing cuts."""
    if y % 2 or end % 2 or not 0 <= y < end <= HEIGHT:
        raise ValueError("Incomplete output row pair")
    y0, y1 = max(0, y-2), min(HEIGHT, end+2)
    lo, hi = max(0, y0//2-2), min(HEIGHT//2, y1//2+2)
    heights = elevation(np.arange(lo, hi))
    grade = maximum_filter(np.hypot(*np.gradient(heights, 50.)), 3)
    slope = grade[y0//2-lo:y1//2-lo]
    dry = ~np.isin(words[y0//2:y1//2] & 15, [4, 6, 7, 15])
    result = np.empty((end-y, WIDTH), "u1")
    count = 0
    for x in range(0, WIDTH, CHUNK):
        right = min(WIDTH, x+CHUNK)
        x0, x1 = max(0, x-2), min(WIDTH, right+2)
        box = (x0, x1, y0, y1)
        cover, supported, pixels = canopy(sheets, *box)
        bands, valid = optics(block, *box)
        valid &= supported & dry[:, x0//2:x1//2].repeat(2, 0).repeat(2, 1)
        gradient = slope[:, x0//2:x1//2].repeat(2, 0).repeat(2, 1)
        codes = measurements(cover, valid, bands, gradient)
        result[:, x:right] = codes[y-y0:end-y0, x-x0:right-x0]
        count += int(pixels[y-y0:end-y0, x-x0:right-x0].sum())
    return (result[:, ::2] | (result[:, 1::2] << 4)).tobytes(), count


def open_cover(stack, directory):
    import rasterio
    stack.enter_context(rasterio.Env(GDAL_CACHEMAX=80 << 20, GDAL_NUM_THREADS="1"))
    sheets = []
    for line in parent.INPUTS.read_text().splitlines():
        if line.startswith("ESA_WorldCover"):
            key, _, size, digest = line.split()
            path = directory/key
            base.checked(path, int(size), digest)
            layer = stack.enter_context(rasterio.open(path))
            if layer.crs.to_epsg() != 4326 or layer.shape != (36000, 36000):
                raise ValueError("Unexpected WorldCover grid")
            sheets.append(layer)
    if len(sheets) != 4:
        raise ValueError("Incomplete WorldCover grid")
    return sheets


def decoder(headers, load):
    import tifffile

    @lru_cache(maxsize=8)
    def read(key, index):
        if key not in headers:
            return None
        with tifffile.TiffFile(BytesIO(headers[key])) as src:
            page = src.pages[1]
            if (page.shape != (6000, 6000, 4) or page.tilewidth != 1024 or
                    page.tilelength != 1024 or page.dtype != np.dtype("<u2")):
                raise ValueError("Unexpected 2x overview")
            n = page.databytecounts[index]
            raw = load(key, index, page.dataoffsets[index], n)
            if raw is None:
                return None
            if len(raw) != n:
                raise ValueError("Truncated 2x block")
            return page.decode(raw, index)[0].reshape(1024, 1024, 4)
    return read


def inventory():
    """Reuse the 21 headers already pinned for MJM1. Only data pages differ."""
    headers, pages = {}, {}
    for line in parent.INPUTS.read_text().splitlines():
        if line.startswith("N") and line.split()[1] == "0":
            key, _, size, digest = line.split()
            if (not re.fullmatch(r"N3[3-6]W1[12][0-9]", key) or int(size) != 16384
                    or not re.fullmatch(r"[0-9a-f]{64}", digest) or key in headers):
                raise ValueError("Malformed composite header pin")
            headers[key] = (0, int(size), digest)
    for line in PINS.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, j, off, size, digest = line.split()
        index, start, n = int(j), int(off), int(size)
        if (key not in headers or not 0 <= index < 36 or (key, index) in pages
                or start < 16384 or not 0 < n < 9*1024*1024
                or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("Malformed composite block pin")
        pages[key, index] = start, n, digest
    if len(headers) != 21 or len(pages) != 471:
        raise ValueError("Incomplete composite inventory")
    return headers, pages


def checked_range(key, spec, cache, session, download):
    start, n, digest = spec
    name = f"{key}-{start}-{n}.bin"
    for path in (cache/name, session/name):
        if path.is_symlink() or path.exists():
            base.checked(path, n, digest)
            return path
    if not download:
        raise ValueError(f"Missing local input {name}")
    url = f"{parent.S2}{key[:3]}/ESA_WorldCover_10m_2021_v200_{key}_S2RGBNIR.tif"
    interval = f"{start}-{start+n-1}"
    req = Request(url, headers={"Range": "bytes="+interval, "User-Agent": "MiniWorldTerrain/1.0"})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=50) as response:
                if response.status != 206 or not response.headers.get("Content-Range", "").startswith(
                        f"bytes {interval}/"):
                    raise ValueError("Composite server did not supply the requested range")
                data = response.read(n+1)
            break
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 3:
                raise
            time.sleep(2+attempt*3)
    if len(data) != n or sha256(data).hexdigest() != digest:
        raise ValueError(f"Changed source {name}")
    with (session/name).open("xb") as f:
        f.write(data)
    return session/name


def build(maps, land, cache, download=False):
    """Keep only the active latitude strip in the temporary range cache."""
    if cache.is_symlink() or cache.resolve().is_relative_to(base.TOOLS.parent):
        raise ValueError("Use a cache directory outside Git")
    headers, pages = inventory()
    cache.mkdir(parents=True, exist_ok=True)
    spans = {item: tile_rows(*item) for item in pages}
    elevation, words = survey(maps)
    raw = bytearray(HEADER)
    with ExitStack() as stack:
        sheets = open_cover(stack, land)
        session = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="mjl-", dir=cache)))
        pool = stack.enter_context(ThreadPoolExecutor(3))

        def fetch(item):
            key, _ = item
            return checked_range(key, pages[item], cache, session, download)

        def header(key):
            return checked_range(key, headers[key], cache, session, download).read_bytes()

        live = {}

        def load(key, index, off, n):
            item = key, index
            if item not in pages:
                return None
            if pages[item][:2] != (off, n) or item not in live:
                raise ValueError("Unregistered composite offset or page")
            return live[item].read_bytes()

        block = decoder(dict(zip(headers, pool.map(header, headers))), load)
        for y in range(0, HEIGHT, STRIP):
            end = min(y+STRIP, HEIGHT)
            need = {item for item, (south, north) in spans.items()
                    if north >= 4032000-end*STEP and south <= 4032000-y*STEP}
            for item in live.keys()-need:
                path = live.pop(item)
                if path.parent == session:
                    path.unlink()
            new = sorted(need-live.keys())
            live.update(zip(new, pool.map(fetch, new)))
            result, _ = strip(sheets, elevation, words, block, y, end)
            raw.extend(result)
            print(f"Packed rows {end}/{HEIGHT}", flush=True)
    raw.extend(FOOTER)
    return raw


def counts(codes):
    """Check conservation even at no-data neighbours and processing cuts."""
    if codes.ndim != 2 or any(n % 2 for n in codes.shape):
        raise ValueError("Expected a complete grid of sibling groups")
    groups = codes.reshape(codes.shape[0]//2, 2, codes.shape[1]//2, 2)
    missing = (groups == 15).sum((1, 3))
    if np.any((missing != 4) & (missing != 0)):
        raise ValueError("Partial support in a 50 m group")
    for lut in ([0, 1, 2, 3, -1, -2, -3]+[0]*9, [0]*7+[1, 2, 3, 4, -1, -2, -3, -4, 0]):
        if np.any(np.array(lut, "i1")[groups].sum((1, 3))):
            raise ValueError("Unbalanced 25 m correction")
    return np.bincount(codes.ravel(), minlength=16)


def unpack(packed):
    codes = np.empty((len(packed), 2*packed.shape[1]), "u1")
    codes[:, ::2] = packed & 15
    codes[:, 1::2] = packed >> 4
    return codes


def verify(raw, expected=RELEASE):
    if len(raw) != SIZE or raw[:64] != HEADER or raw[-16:] != FOOTER:
        raise ValueError("Invalid MJL1 layout")
    digest = sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError("Changed MJL1 survey revision")
    packed = np.frombuffer(raw, "u1", offset=64, count=WIDTH*HEIGHT//2).reshape(HEIGHT, WIDTH//2)
    total = np.zeros(16, "i8")
    for y in range(0, HEIGHT, STRIP):
        total += counts(unpack(packed[y:y+STRIP]))
    return digest, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", nargs=3, type=Path, metavar=("MAPS", "WORLDCOVER", "CACHE"))
    parser.add_argument("--download", action="store_true", help="Fetch missing ranges into a temporary cache")
    args = parser.parse_args()
    if args.build:
        if (args.output.is_symlink() or args.output.exists()
                or args.output.resolve().is_relative_to(base.TOOLS.parent)):
            raise ValueError("Choose a new survey file outside Git")
        data = build(*args.build, download=args.download)
        digest, total = verify(data)
        with args.output.open("xb") as f:
            f.write(data)
    else:
        if args.download:
            parser.error("--download needs --build")
        if args.output.is_symlink() or not args.output.is_file() or args.output.stat().st_size != SIZE:
            raise ValueError("Expected a complete MJL1 survey")
        digest, total = verify(args.output.read_bytes())
    print(SIZE, "bytes,", total[1:7].sum(), "brightness,", total[7:15].sum(), "vegetation,",
          total[0], "neutral,", total[15], "unavailable,", digest)


if __name__ == "__main__":
    main()
