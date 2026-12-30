"""Build or verify MJM1. Read the public numerical inputs outside Git.

See docs/world/MOJAVEMATERIAL.md for source versions and reproduction.
No network requests are made unless --download is given explicitly.
"""
import argparse
from contextlib import ExitStack
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import struct
from urllib.request import Request, urlopen

import numpy as np
from scipy.ndimage import map_coordinates, maximum_filter, uniform_filter

import pack_mojave_extent as extent
import pack_mojave_relief as base

WIDTH, HEIGHT = 7680, 6400
SIZE = WIDTH * HEIGHT * 2 + 64
INPUTS = Path(__file__).with_name("mojave_material_inputs.txt")
S2 = "https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/"
CODES = (10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100)
NODATA = 0xFFFF


def cover_votes(samples):
    """Modal WorldCover index, with ties in code order and no guessed water."""
    height, width = samples.shape
    if height % 3 or width % 3:
        raise ValueError("Expected three cover samples on each axis")
    cells = samples.reshape(height // 3, 3, width // 3, 3)
    best = np.zeros((height // 3, width // 3), "u1")
    result = np.full(best.shape, 15, "u1")
    for k, code in enumerate(CODES):
        count = (cells == code).sum((1, 3), dtype="u1")
        result[count > best] = k
        np.maximum(best, count, out=best)
    result[(cells == 0).sum((1, 3), dtype="u1") > 4] = 15
    return result


def land_cover(paths):
    """Vote at 3 x 3 equally spaced subcell centres within each 50 m cell."""
    import rasterio
    from rasterio.windows import Window

    result = np.empty((HEIGHT, WIDTH), "u1")
    with ExitStack() as stack:
        stack.enter_context(rasterio.Env(GDAL_CACHEMAX=96 << 20, GDAL_NUM_THREADS="1"))
        sheets = [stack.enter_context(rasterio.open(f)) for f in paths]
        for src in sheets:
            if src.crs.to_epsg() != 4326 or src.shape != (36000, 36000):
                raise ValueError("Unexpected WorldCover projection")
        for top in range(0, HEIGHT, 32):
            east = 320000 + (np.arange(WIDTH * 3) + .5) * (50 / 3)
            north = 4032000 - (np.arange(96) + .5) * (50 / 3) - 50 * top
            lon, lat = base.GEO.transform(*np.meshgrid(east, north))
            samples = np.zeros(lon.shape, "u1")
            for src in sheets:
                west, south, right, upper = src.bounds
                use = (lon >= west) & (lon < right) & (lat > south) & (lat <= upper)
                if not use.any():
                    continue
                i = np.floor((lon[use] - west) * 12000).astype("i4")
                j = np.floor((upper - lat[use]) * 12000).astype("i4")
                x, y = i.min(), j.min()
                field = src.read(1, window=Window(x, y, i.max()+1-x, j.max()+1-y))
                samples[use] = field[j-y, i-x]
            result[top:top+32] = cover_votes(samples)
    return result


def survey_inputs(cover_dir, cache, download):
    """Pin exact source byte ranges, including the complete TIFF directories."""
    if cache.resolve().is_relative_to(base.TOOLS.parent):
        raise ValueError("Use an external cache")
    if download:
        cache.mkdir(parents=True, exist_ok=True)
    sheets = []
    parts = {}
    for line in INPUTS.read_text().splitlines():
        if line.startswith("#") or not line:
            continue
        key, first, length, digest = line.split()
        first, length = int(first), int(length)
        if re.fullmatch(r"ESA_WorldCover_10m_2021_v200_N(33|36)W(117|120)_Map\.tif", key):
            path = cover_dir / key
            base.checked(path, length, digest)
            sheets.append(path)
            continue
        match = re.fullmatch(r"N(3[3-6])W(1[12]\d)", key)
        if not match or not 0 < length < 9 << 20 or first < 0:
            raise ValueError("Unexpected Sentinel-2 source")
        path = cache / f"{key}-{first}-{length}.bin"
        if not path.exists() and download:
            url = f"{S2}{key[:3]}/ESA_WorldCover_10m_2021_v200_{key}_S2RGBNIR.tif"
            target = f"{first}-{first+length-1}"
            request = Request(url, headers={"Range": f"bytes={target}", "User-Agent": "MiniWorldTerrain/1.0"})
            with urlopen(request, timeout=60) as response:
                if response.status != 206 or not response.headers["Content-Range"].startswith(f"bytes {target}/"):
                    raise ValueError("Server refused a partial response")
                raw = response.read(length+1)
            if len(raw) != length or sha256(raw).hexdigest() != digest:
                raise ValueError("Changed Sentinel-2 source")
            with path.open("xb") as out:
                out.write(raw)
        base.checked(path, length, digest)
        tile = -int(match[2]), int(match[1])
        parts.setdefault(tile, {})[first] = path
    if len(sheets) != 4 or len(parts) != 21 or sum(map(len, parts.values())) != 153:
        raise ValueError("Incomplete material source list")
    return sheets, parts


def optical_grid(parts):
    """Read the registered 4x RGBNIR overview blocks. No RGB display product."""
    import tifffile

    offsets = {}
    for tile, files in parts.items():
        with tifffile.TiffFile(BytesIO(files[0].read_bytes())) as src:
            page = src.pages[2]
            if (page.shape != (3000, 3000, 4) or page.tilewidth != 1024 or
                    page.tilelength != 1024 or page.dtype != np.dtype("<u2")):
                raise ValueError("Unexpected RGBNIR overview")
            offsets[tile] = page.dataoffsets

    @lru_cache(maxsize=32)
    def decode(tile, i, j):
        files = parts[tile]
        with tifffile.TiffFile(BytesIO(files[0].read_bytes())) as src:
            page = src.pages[2]
            index = 3*j+i
            raw = files[page.dataoffsets[index]].read_bytes()
            if len(raw) != page.databytecounts[index]:
                raise ValueError("Unexpected RGBNIR strip size")
            return page.decode(raw, index)[0].reshape(1024, 1024, 4)

    def sample(rows):
        lon, lat = base.GEO.transform(*np.meshgrid(320025+50*np.arange(WIDTH), 4031975-50*rows))
        u, v = (lon+120)*3000-.5, (37-lat)*3000-.5
        x0, y0 = int(u.min()), int(v.min())
        x1, y1 = int(u.max())+2, int(v.max())+2
        band = np.zeros((y1-y0, x1-x0, 4), "<u2")
        available = np.zeros(band.shape[:2], bool)
        for (west, south) in parts:
            x = (120+west)*3000
            y = (36-south)*3000
            if x >= x1 or x+3000 <= x0 or y >= y1 or y+3000 <= y0:
                continue
            for j in range(3):
                for i in range(3):
                    xbase, ybase = x+1024*i, y+1024*j
                    l, t = max(x0, xbase), max(y0, ybase)
                    r, b = min(x1, xbase+1024, x+3000), min(y1, ybase+1024, y+3000)
                    if l >= r or t >= b:
                        continue
                    # The rectangular staging area can contain blocks outside
                    # the curved UTM footprint. Missing taps must be rejected.
                    if offsets[west, south][3*j+i] not in parts[west, south]:
                        continue
                    src = decode((west, south), i, j)
                    band[t-y0:b-y0, l-x0:r-x0] = src[t-ybase:b-ybase, l-xbase:r-xbase]
                    available[t-y0:b-y0, l-x0:r-x0] = True
        coords = np.array([v-y0, u-x0])
        if not np.all(map_coordinates(available, coords, order=1, output="f4") >= 1.0):
            raise ValueError("Missing RGBNIR blocks in the sample footprint")
        keep = np.all((band > 0) & (band <= 10000), axis=2)
        valid = map_coordinates(keep, coords, order=1, output="f4") >= 1.0
        values = np.array([map_coordinates(c, coords, order=1, output="f4")
                           for c in band.transpose(2, 0, 1)])
        return values, valid

    return sample


def relief_grid(data, ground):
    """Reconstruct the same heights as Blood, including signed wide values."""
    n, count, _ = extent.verify(data)
    ids = np.frombuffer(data, "<u2", extent.AREA, 64).reshape(extent.SHAPE)
    z = np.zeros((n+1, 32, 32), "i2")
    z[1:] = np.frombuffer(data, "i1", 1024*n, base.BASE).reshape(n, 32, 32)
    tail = np.frombuffer(data, "<i4", 2*count, base.BASE+1024*n).reshape(-1, 2)
    z[1:].reshape(-1)[tail[:, 0]] = tail[:, 1]

    def sample(rows):
        y, x = rows[:, None], np.arange(WIDTH)[None, :]
        coarse = map_coordinates(ground, np.meshgrid((rows-1.5)/4, (x[0]-1.5)/4, indexing="ij"),
                                 order=1, mode="nearest", output="f4")
        return coarse + z[ids[y//32, x//32], y%32, x%32]

    return sample


def measurements(cover, heights, rgbnir, valid):
    """Keep measured spectral differences, never a fixed relief or a light map."""
    r, g, b, nir = rgbnir
    valid = valid & (cover != 15)
    dry = valid & (cover != 4) & (cover != 6) & (cover != 7)

    # The 550 m reference window crosses file and processing boundaries.
    support = uniform_filter(dry.astype("f8"), 11, mode="nearest")

    def local(value):
        total = uniform_filter(np.where(dry, value, 0), 11, mode="nearest", output="f8")
        return np.where(support > 0.25, total/np.maximum(.25, support), value)

    # Illumination in the annual median also depends on mountain aspect.
    # Taper brightness to zero by 22% grade, including neighboring slopes.
    # Band ratios still carry vegetation and soil differences in the hills.
    dy, dx = np.gradient(heights, 50.)
    slope = maximum_filter(np.hypot(dx, dy), 3)
    flat = np.clip((.22-slope)/.16, 0., 1.)
    light = (2*r+3*g+b)/6
    average = local(light)
    contrast = flat * (light-average)/(average+500.)
    ndvi = (nir-r)/np.maximum(1., nir+r)
    chroma = (r-b)/np.maximum(1., r+b)

    def quantize(value, bias):
        return np.clip(np.rint(value)+bias, 0, 2*bias-1).astype("<u2")

    brightness = quantize(64*contrast, 16)
    green = quantize(32*(ndvi-local(ndvi)), 8)
    tone = quantize(20*(chroma-.20), 4)
    out = cover.astype("<u2") | (tone << 4) | (green << 7) | (brightness << 11)
    out[~valid] = NODATA
    return out


HEADER = base.HEADER.pack(b"MJM1", SIZE, 32611, 320000, 4032000, WIDTH, HEIGHT, 50, 2,
                          2021, 4, 0xa52ceee4, 0xb49e037c, 31, 15, 7)


def material_rows(cover, elevation, optics):
    """Pass the 5-cell reference margin through each band unchanged."""
    for start in range(0, HEIGHT, 96):
        end = min(HEIGHT, start+96)
        lo, hi = max(0, start-5), min(HEIGHT, end+5)
        rows = np.arange(lo, hi)
        fields, valid = optics(rows)
        words = measurements(cover[lo:hi], elevation(rows), fields, valid)
        yield words[start-lo:end-lo]


def build(atlas, detail, cover, parts):
    base.checked(detail, extent.WIDE_SIZE, extent.RELEASE)
    elevation = relief_grid(detail.read_bytes(), base.coarse(atlas))
    optics = optical_grid(parts)
    raw = bytearray(HEADER)
    for words in material_rows(cover, elevation, optics):
        raw.extend(words.tobytes())
    return raw


RELEASE = "6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9"


def verify(raw, expected=RELEASE):
    if len(raw) != SIZE or raw[:64] != HEADER:
        raise ValueError("Invalid MJM1 header or length")
    digest = sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError("Changed MJM1 survey revision")
    words = np.frombuffer(raw, "<u2", offset=64)
    missing = int(np.count_nonzero(words == NODATA))
    return digest, missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", nargs=4, type=Path, metavar=("MJV1", "MJR2", "COVER", "S2"))
    parser.add_argument("--download", action="store_true", help="Fetch missing S2 ranges into the external cache")
    args = parser.parse_args()
    if args.build:
        if args.output.is_symlink() or args.output.exists() or args.output.resolve().is_relative_to(base.TOOLS.parent):
            raise ValueError("Choose a new survey file outside Git")
        atlas, detail, cover_dir, cache = args.build
        sheets, parts = survey_inputs(cover_dir, cache, args.download)
        data = build(atlas, detail, land_cover(sheets), parts)
        digest, missing = verify(data)
        with args.output.open("xb") as out:
            out.write(data)
    else:
        if args.download:
            parser.error("--download needs --build")
        if args.output.is_symlink() or not args.output.is_file() or args.output.stat().st_size != SIZE:
            raise ValueError("Expected a complete MJM1 survey")
        digest, missing = verify(args.output.read_bytes())
    print(SIZE, "bytes,", WIDTH * HEIGHT - missing, "supported,", missing, "unavailable,", digest)


if __name__ == "__main__":
    main()
