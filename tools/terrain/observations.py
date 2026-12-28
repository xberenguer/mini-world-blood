"""Public MOD13Q1 reliability, vegetation and red bands, plus numeric VIIRS radiance."""
import json
import logging
import time
from urllib.parse import urlsplit

import numpy as np
import rasterio as rio
from rasterio.io import MemoryFile
from rasterio.windows import Window
from pyproj import Transformer
from scipy.ndimage import map_coordinates

from climate import NODATA, RED, SNOW, observation, selection
from pins import ASSET_NAMES, NIGHT
from registration import CLIMATE, cache_array, folder, nodes, require, staged

VIIRS = "https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer"
MONTHS = {1: 132, 6: 137, 8: 139, 10: 141, 12: 142}
BOUNDS = (-115.90, 35.625, -114.55, 36.725)
MODIS = "https://modiseuwest.blob.core.windows.net/modis-061-cogs/MOD13Q1/08/05"
SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"


def monthly(src):
    require(src.count == 1 and src.dtypes == ("float32",) and src.shape == (264, 324)
            and src.crs.to_epsg() == 4326 and np.allclose(src.bounds, BOUNDS, atol=1e-6, rtol=0),
            "Expected an aligned floating-point radiance grid")
    a = src.read(1)
    if src.nodata is not None:
        a[a == src.nodata] = np.nan
    return a


def radiance(stack):
    med = np.nanmedian(np.stack(stack), axis=0)
    require(np.isfinite(med).all(), "Missing radiance")
    lon, lat = nodes()
    col = (lon - BOUNDS[0]) * 240 - .5
    row = (BOUNDS[3] - lat) * 240 - .5
    require(col.min() >= 0 and row.min() >= 0 and col.max() <= 323 and row.max() <= 263,
            "Outside VIIRS bounds")
    return map_coordinates(np.clip(med, 0, None), [row, col], order=1,
                           mode="nearest", prefilter=False).astype("<f4")


def fetch_night(root, session):
    def collect():
        stack = []
        for month, oid in MONTHS.items():
            rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": [oid]}
            raw = {"rasterFunction": "Average Monthly Radiance (Raw Values)"}
            params = dict(f="image", format="tiff", size="324,264", bbox=",".join(map(str, BOUNDS)),
                          bboxSR=4326, imageSR=4326, adjustAspectRatio="false",
                          interpolation="RSP_NearestNeighbor", compression="LZ77", pixelType="F32",
                          mosaicRule=json.dumps(rule, separators=(",", ":")),
                          renderingRule=json.dumps(raw, separators=(",", ":")))
            with session.get(VIIRS + "/exportImage", params=params, timeout=45,
                             stream=True, allow_redirects=False) as res:
                require(res.status_code == 200, f"VIIRS 2025-{month:02} HTTP {res.status_code}")
                body = res.raw.read(1048577, decode_content=True)
            require(8192 <= len(body) <= 1048576 and body[:4] in (b"II*\x00", b"MM\x00*"),
                    "No numeric VIIRS raster")
            with MemoryFile(body) as mem, mem.open() as src:
                stack.append(monthly(src))
            time.sleep(.6)
        return radiance(stack)

    cache_array(root / "night.npy", CLIMATE, "<f4", NIGHT, collect)


def modis_url(item, band):
    name = ASSET_NAMES.get(item, item)
    return f"{MODIS}/{item[9:16]}/{name}_250m_16_days_{band}.tif"


def lookup(src):
    lon, lat = nodes()
    x, y = Transformer.from_crs(4326, src.crs, always_xy=True).transform(lon, lat)
    s = src.transform
    col = np.floor((x - s.c) / s.a).astype("i4")
    row = np.floor((y - s.f) / s.e).astype("i4")
    require((row.min(), row.max(), col.min(), col.max()) == (1582, 2083, 3073, 3642),
            "Unexpected MODIS registration")
    return Window(3073, 1582, 570, 502), row - 1582, col - 3073


def read_band(session, item, band, model):
    """Limit temporary public access URLs to this read. Never cache or report them."""
    url = modis_url(item, band)
    prior = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        with session.get(SIGN, params={"href": url}, timeout=15, allow_redirects=False) as res:
            require(res.status_code == 200, "MODIS public access unavailable")
            href = res.json()["href"]
        require(urlsplit(href)._replace(query="").geturl() == url, "Unexpected MODIS host or path")
        with rio.open("/vsicurl/" + href) as src:
            require(src.width == src.height == 4800 and src.count == 1, "Wrong MODIS dimensions")
            geometry = (tuple(src.transform), str(src.crs))
            if model is None:
                model = geometry, lookup(src)
            require(geometry == model[0], "MODIS geometry changed")
            window, row, col = model[1]
            a = src.read(1, window=window)
            if band == "pixel_reliability":
                require(np.issubdtype(a.dtype, np.integer) and np.isin(a, [-1, 0, 1, 2, 3, 255]).all(),
                        "Unexpected reliability code")
                a = a.astype("u1")
            else:
                require(a.dtype == np.dtype("i2"), "Expected signed MODIS samples")
            return a[row, col], model
    except Exception:
        raise ValueError(f"Could not read public {item} {band}") from None
    finally:
        logging.disable(prior)


def reduce_fields(v, q, red=None):
    good = (q == 0) & (v >= -2000) & (v <= 10000)
    values = np.where(good, v, np.where(q == 2, SNOW, NODATA)).astype("<i2")
    fields = {"values": values}
    if red is not None:
        fields["red"] = np.where(good & (red >= 0) & (red <= 10000), red, NODATA).astype("<i2")
    return fields


def fetch_modis(root, session):
    cache = folder(root / "modis", create=True)
    model = None
    with rio.Env(CPL_VSIL_CURL_USE_HEAD="NO", CPL_VSIL_CURL_CHUNK_SIZE="65536"):
        for day, item in selection().items():
            path = cache / f"{day}.npz"
            if path.exists():
                observation(path, day, item)
                continue
            for attempt in range(3):
                try:
                    v, model = read_band(session, item, "NDVI", model)
                    q, model = read_band(session, item, "pixel_reliability", model)
                    red = None
                    if day.isoformat() in RED:
                        red, model = read_band(session, item, "red_reflectance", model)
                    break
                except ValueError:
                    if attempt == 2:
                        raise
                    time.sleep(2 ** (attempt + 1))
            with staged(path) as tmp:
                with tmp.open("wb") as out:
                    np.savez_compressed(out, id=item, **reduce_fields(v, q, red))
                observation(tmp, day, item)
            print("Checked", item, flush=True)
            time.sleep(.35)
