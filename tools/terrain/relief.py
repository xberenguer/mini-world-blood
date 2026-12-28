"""Register USGS 3DEP, ESA WorldCover and the paired Sentinel measurements."""
import hashlib

import numpy as np
import rasterio as rio
from rasterio.windows import Window, from_bounds
from scipy.ndimage import label, map_coordinates, maximum_filter

import sentinel
from pins import COVER, DEM, GROUND, OUTPUTS
from registration import RELIEF, UTM, cache_array, folder, read_array, require, sites, staged, verify

USGS = "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current"
ESA = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map"
PITCH = 10800  # samples per degree


def quadrants():
    for lat, y0, y1 in ((37, -7776, 0), (36, 0, 3888)):
        for lon, x0, x1 in ((116, -9720, 0), (115, 0, 4752)):
            yield f"n{lat}w{lon}", x0, y0, (y1 - y0, x1 - x0)


def elevation(code, x0, y0, shape):
    url = f"{USGS}/{code}/USGS_13_{code}.tif"
    with rio.open("/vsicurl/" + url) as src:
        require(src.crs.to_epsg() == 4269 and all(abs(r * PITCH - 1) < 1e-6 for r in src.res),
                "Expected a NAD83 one-third arc-second DEM")
        col, row = ~src.transform * (-115 + x0 / PITCH, 36 - y0 / PITCH)
        require(abs(col - round(col)) < .001 and abs(row - round(row)) < .001, "Misaligned DEM")
        col, row = round(col), round(row)
        height, width = shape
        require(col >= 0 and row >= 0 and col + width <= src.width and row + height <= src.height,
                "Incomplete DEM")
        values = np.empty(shape, "<u2")
        for offset in range(0, height, 1024):
            window = Window(col, row + offset, width, min(1024, height - offset))
            band = src.read(1, window=window)
            require(np.isfinite(band).all() and 0 < band.min() <= band.max() < 4050,
                    "Out-of-range elevation")
            values[offset:offset + len(band)] = np.rint(band * 10).astype("<u2")
    return values


def fetch(root, session):
    data = folder(root / "data", create=True)
    for name, spec in COVER.items():
        dest = data / name
        if dest.exists():
            verify(dest, spec)
            continue
        with staged(dest) as tmp:
            with session.get(f"{ESA}/{name}", stream=True, timeout=(15, 60), allow_redirects=False) as res:
                require(res.status_code == 200, f"WorldCover HTTP {res.status_code}")
                with tmp.open("wb") as out:
                    for block in res.iter_content(1 << 20):
                        require(out.tell() + len(block) <= spec[0], "Oversized WorldCover")
                        out.write(block)
            verify(tmp, spec, label=name)
    for code, x, y, shape in quadrants():
        cache_array(root / (code + ".npy"), shape, "<u2", DEM[code],
                    lambda: elevation(code, x, y, shape))


def load_ground(root):
    dem = np.empty((11664, 14472), "<u2")
    for code, x, y, shape in quadrants():
        tile = read_array(root / (code + ".npy"), shape, "<u2", DEM[code])
        i, j = y + 7776, x + 9720
        dem[i:i + shape[0], j:j + shape[1]] = tile
    cover = np.empty((12960, 16080), "u1")
    data = folder(root / "data")
    for lat, bottom, top in ((36, 36., 36.72), (33, 35.64, 36.)):
        path = data / f"ESA_WorldCover_10m_2021_v200_N{lat}W117_Map.tif"
        verify(path, COVER[path.name])
        with rio.open(path) as src:
            window = from_bounds(-115.9, bottom, -114.56, top, transform=src.transform)
            require(src.crs.to_epsg() == 4326 and all(abs(v - round(v)) < 1e-4 for v in window.flatten()),
                    "Misregistered WorldCover")
            first, last = (round((36.72 - y) * 12000) for y in (top, bottom))
            cover[first:last] = src.read(1, window=window)
    palette = np.full(256, 255, "u1")
    palette[[10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]] = np.arange(11)

    def sample(lon, lat):
        x = (lon + 115.9) * PITCH - .5
        y = (36.72 - lat) * PITCH - .5
        require(x.min() > 1 and y.min() > 1 and x.max() < dem.shape[1] - 2 and y.max() < len(dem) - 2,
                "Relief site beyond DEM")
        z = map_coordinates(dem, [y, x], prefilter=False, order=1)
        col = ((lon + 115.9) * 12000).astype("i4")
        row = ((36.72 - lat) * 12000).astype("i4")
        kind = palette[cover[row, col]]
        require(kind.max() < 11 and z.min() > 0 and z.max() <= 40000, "Missing or invalid ground")
        return z, kind

    return sample


def shoreline(recent):
    labels, count = label(recent == 1, np.ones((3, 3), "u1"))
    require(count > 0, "No water classified")
    lake = labels == np.argmax(np.bincount(labels.ravel())[1:]) + 1
    require(lake.sum() >= 150000, "Missing reservoir")
    possible = maximum_filter(lake, size=41)
    return np.where((recent == 1) & possible, 1, np.where(recent == 2, 2, 0)).astype("u1")


def lake_update(kind, z, lon, lat, water, west, north):
    mask = (lon > -114.94) & (lat > 35.995) & (lat < 36.29)
    if not mask.any():
        return
    east, n = UTM.transform(lon[mask], lat[mask])
    col = np.floor((east - west) / 10).astype("i4")
    row = np.floor((north - n) / 10).astype("i4")
    inside = (col >= 0) & (row >= 0) & (col < water.shape[1]) & (row < len(water))
    status = np.zeros(lon.shape, "u1")
    status[mask] = np.where(inside, water[row.clip(0, len(water) - 1), col.clip(0, water.shape[1] - 1)], 0)
    kind[(status == 2) & (kind == 7) & (z < 4100)] = 5
    kind[(status == 1) & (z < 4100)] = 7


def surface_codes(spectral, west, north, lon, lat):
    east, n = UTM.transform(lon, lat)
    col = np.floor((east - west) / 10).astype("i4")
    row = np.floor((north - n) / 10).astype("i4")
    require(col.min() >= 0 and row.min() >= 0 and col.max() < spectral.shape[1] and row.max() < len(spectral),
            "Outside Sentinel coverage")
    code = spectral[row, col].astype("<u4")
    require(code.max() <= 4095 and np.all((code == 0) | ((code & 31) > 0)), "Missing surface block")
    return code


def build(root):
    target = root / "ridge.bin"
    with staged(target) as tmp:
        recent, west, north = sentinel.mosaic(root, "shore")
        water = shoreline(recent)
        del recent
        sample = load_ground(root)
        spectrum = sentinel.mosaic(root, "survey")
        ground = hashlib.sha256()
        with tmp.open("wb") as out:
            for row in range(0, RELIEF[0], 48):
                lon, lat = sites(np.arange(row, min(row + 48, RELIEF[0])))
                z, kind = sample(lon, lat)
                lake_update(kind, z, lon, lat, water, west, north)
                words = (z.astype("u4") | (kind.astype("u4") << 16)).astype("<u4")
                ground.update(words)
                code = surface_codes(*spectrum, lon, lat)
                (words | (code << 20)).astype("<u4").tofile(out)
        require(ground.hexdigest() == GROUND, "Ground registration failed")
        verify(tmp, OUTPUTS[target.name], label=target.name)
