"""Compile a BCR1 regional grid from public numeric measurements.

See docs/BARCELONA-REGION.md for source credits, limits and the record format.
HTTP is used only with --fetch. Keep the input cache and binary outside Git.
"""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
import time
from urllib.parse import urlencode
import urllib.request
import zlib

import numpy as np
from PIL import Image

import bcn_terrain as city


SIZE, STEP, HALF = 1025, 128, 65536
HEIGHT_UNITS, SLOPE_UNITS = 8, 96
LAT, LON = 41.387, 2.170
KX, KN = 83641, 111061
RECORD = np.dtype([("z", "<u2"), ("kind", "u1"), ("cues", "u1"),
                   ("east", "i1"), ("north", "i1")])
LENGTH = 64 + SIZE * SIZE * RECORD.itemsize
HEADER = struct.pack("<4s4I2i4I20x", b"BCR1", LENGTH, SIZE, SIZE, STEP, -HALF, HALF,
                     RECORD.itemsize, HEIGHT_UNITS, SLOPE_UNITS, 1)
HZ_SHA = "a405e70063484f4b091bb22303e20e990ce18f8cba2547c06119345c26c0dc4a"
COVER_SHA = "833a2a96ecea3d88a58f9b44554d9e625c7dd66f2d0ca1e2e7b63d2c616269c8"
NIGHT_SHA = "1d2c9218fcb2e1f342e04c0342bd34eea35c6f4242c84f32063ed241209f50cf"
DEM_SHA = {
    1: "da2bb4db5cbe10e0bd60d35fa0ac809cf3de9aa590d2d7897634e7ab343e71f8",
    2: "1e32cf23530c6d820dc1e0dafbb15bdf7ae7058271f7a39f0fe375842a5609c3",
}
VIIRS = "https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer"
WEST, NORTH = 1.35, 42.016666666667
SAMPLES = 5
PITCH = STEP / SAMPLES
SURVEY = SIZE * SAMPLES
REGION_SHA = "1c8ddd95b46cf96662a85039241dad17c98a3c5d2cb9636e47981ad6ad86ee4a"


def _read(path, limit, digest=None, fetch=None):
    if path.is_symlink():
        raise ValueError(f"survey input must be a regular file: {path.name}")
    if not path.exists() and fetch:
        req = urllib.request.Request(fetch, headers={
            "User-Agent": "MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)"})
        with urllib.request.urlopen(req, timeout=75) as response:
            raw = response.read(limit + 1)
        if len(raw) > limit or not raw.startswith((b"II*\0", b"MM\0*", b"\x89PNG")):
            raise ValueError(f"unexpected numeric survey download: {path.name}")
        if digest and hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"unexpected download revision: {path.name}")
        with path.open("xb") as sink:
            sink.write(raw)
        time.sleep(0.65)
    if not path.is_file() or not 0 < path.stat().st_size <= limit:
        raise ValueError(f"missing or oversized source {path.name}")
    raw = path.read_bytes()
    if digest and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"unexpected survey revision: {path.name}")
    return raw


def _cover_url(i, j):
    # Four quadrants meet on edges, never on sample centres. The odd last
    # row and column are intentional. The centre sub-site matches a BCR1 node.
    west = -HALF - STEP / 2 + i * 512 * STEP
    southward = -HALF - STEP / 2 + j * 512 * STEP
    w, h = (512+i)*SAMPLES, (512+j)*SAMPLES
    bounds = (LAT-(southward+h*PITCH)/KN, LON+west/KX, LAT-southward/KN, LON+(west+w*PITCH)/KX)
    box = ",".join(f"{v:.12f}" for v in bounds)
    return (city.COVER_URL.split("&BBOX=")[0] + f"&BBOX={box}&WIDTH={w}&HEIGHT={h}"
            "&FORMAT=image/png&TRANSPARENT=TRUE")


def _cover(folder, fetch):
    palette = np.array([0] + [(int(c, 16) << 8) + 255 for c in city.PALETTE[1:]], dtype=">u4")
    order = np.argsort(palette)
    labels = np.empty((SURVEY, SURVEY), np.uint8)
    for j in (0, 1):
        for i in (0, 1):
            name = folder / f"c5-{i}{j}.png"
            raw = _read(name, 4_000_000, fetch=_cover_url(i, j) if fetch else None)
            with Image.open(BytesIO(raw), formats=["PNG"]) as image:
                if image.size != ((512+i)*SAMPLES, (512+j)*SAMPLES) or image.mode != "RGBA":
                    raise ValueError("unexpected land-cover layout")
                keys = np.asarray(image).view(">u4")[:, :, 0]
            for start in range(0, len(keys), 128):
                block = keys[start:start+128]
                ix = np.searchsorted(palette[order], block)
                if ix.max() >= len(order) or not np.array_equal(block, palette[order[ix]]):
                    raise ValueError("unclassified ICGC code")
                x, y = 512*SAMPLES*i, 512*SAMPLES*j+start
                labels[y:y+len(block), x:x+block.shape[1]] = order[ix]
    if hashlib.sha256(labels).hexdigest() != COVER_SHA:
        raise ValueError("unexpected 2024 ICGC categories")
    return labels


def _sample(grid, x, y):
    """Bilinear point samples on an already registered, non-wrapping mosaic."""
    if x.min() < 0 or x.max() >= grid.shape[1]-1 or y.min() < 0 or y.max() >= grid.shape[0]-1:
        raise ValueError("sample outside registered grid")
    i, j = x.astype(np.int32), y.astype(np.int32)[:, None]
    dx, dy = x-i, y[:, None]-j
    a = grid[j, i]*(1-dx) + grid[j, i+1]*dx
    b = grid[j+1, i]*(1-dx) + grid[j+1, i+1]*dx
    return a*(1-dy) + b*dy


def _dem(folder, fetch):
    """Join both Copernicus GLO-30 point grids before any resampling."""
    out = np.empty((3600, 7200), dtype=np.float32)
    for lon, sha in DEM_SHA.items():
        key = f"Copernicus_DSM_COG_10_N41_00_E{lon:03d}_00_DEM"
        url = f"https://copernicus-dem-30m.s3.amazonaws.com/{key}/{key}.tif"
        raw = _read(folder / (key+".tif"), 40_000_000, sha, url if fetch else None)
        with Image.open(BytesIO(raw), formats=["TIFF"]) as im:
            if (im.mode != "F" or im.size != (3600, 3600)
                    or im.tag_v2[33550] != (1/3600, 1/3600, 0)
                    or im.tag_v2[33922] != (0, 0, 0, lon, 42, 0)):
                raise ValueError("misregistered Copernicus sheet")
            out[:, (lon-1)*3600:lon*3600] = np.asarray(im)
    if not np.isfinite(out).all() or out.min() < -200 or out.max() > 3000:
        raise ValueError("invalid Copernicus elevations")
    return out


def _materials(labels, dem):
    # Use 25 co-registered samples per footprint. Water never participates
    # in land elevations. Preserve narrow centre-site shore and rail features.
    kind = np.empty((SIZE, SIZE), dtype=np.uint8)
    z = np.zeros((SIZE, SIZE), dtype=np.float64)
    transport = np.zeros_like(z)
    offset = (np.arange(SURVEY) - SURVEY//2) * PITCH
    col = (LON + offset/KX - 1) * 3600
    row = (42 - LAT + offset/KN) * 3600
    for start in range(0, SIZE, 32):
        sl = slice(start, min(SIZE, start+32))
        rows = slice(sl.start*SAMPLES, sl.stop*SAMPLES)
        code = labels[rows]
        ground = city.TERRAIN[code]
        dry = ground != city.SEA
        # N40 sheets are wholly offshore here. Refuse any future footprint
        # with even one dry sample beyond the last available ground row.
        ok = row[rows] < len(dem)-1
        if np.any(dry[~ok]):
            raise ValueError("insufficient DEM coverage")
        if not np.any(ok):
            kind[sl] = city.SEA
            continue
        heights = np.zeros(ground.shape, np.float64)
        heights[ok] = _sample(dem, col, row[rows][ok])
        def total(a):
            return a.reshape(-1, SAMPLES, SIZE, SAMPLES).sum(axis=(1, 3))
        z[sl] = total(heights*dry) / np.maximum(1, total(dry))
        centre = ground[2::5, 2::5]
        counts = np.stack([total(ground == i) for i in range(1, 11)])
        mode = 1 + counts.argmax(axis=0)
        special = np.isin(centre, [city.SAND, city.SEA, city.POND, city.ROCK, city.RAIL, city.QUAY])
        keep = special | (mode == city.SEA) | (mode == city.POND) | (counts.max(axis=0) < 13)
        kind[sl] = np.where(keep, centre, mode)
        transport[sl] = 15*np.sqrt(total((code == 31) | (code == 34))/12)
    return kind, z, transport


def _steps(raw, count):
    value = shift = 0
    steps = []
    for byte in raw:
        value |= (int(byte) & 127) << shift
        if byte & 128:
            shift += 7
            if shift > 14:
                raise ValueError("overlong transport delta")
        else:
            steps.append((value >> 1) ^ -(value & 1))
            value = shift = 0
    if shift or len(steps) != 2 * count:
        raise ValueError("incomplete transport line")
    return np.asarray(steps, dtype=np.int32).reshape(-1, 2)


def _network(data_dir):
    """Use measured lines only. Ignore horizon hills, boxes and town proxies."""
    source = json.loads(_read(data_dir / "hz-map.json", 1_300_000, HZ_SHA))
    if source["box"] != [-14000, -13000, 12000, 11000]:
        raise ValueError("misplaced transport bounds")
    data = zlib.decompress(base64.b64decode(source["data"], validate=True), wbits=-15)

    def field(key):
        dtype, at, n = source["sections"][key]
        return np.frombuffer(data, dtype={"uint16": "<u2", "uint8": "u1"}[dtype], count=n, offset=at)

    used = np.zeros((SIZE, SIZE), dtype=np.float64)
    for name in ("road", "rail"):
        lengths = field(name+".n").astype(np.int32)
        first = field(name+".first").reshape(2, -1).T
        starts = np.r_[0, lengths.cumsum()[:-1]]
        initial = np.zeros(lengths.sum(), bool)
        initial[starts] = True
        xy = np.empty((len(initial), 2), dtype=np.int32)
        xy[initial] = first
        xy[~initial] = _steps(field(name+".step"), len(xy)-len(starts))
        xy = np.cumsum(xy, axis=0)
        xy -= np.repeat(xy[starts]-first, lengths, axis=0)
        if (xy < 0).any() or (xy > (26000, 24000)).any():
            raise ValueError("transport geometry outside source")
        xy += source["box"][:2]
        # Measure route length per 128 m cell using substeps <= 16 m.
        end = np.flatnonzero(~initial)
        ab = xy[end]-xy[end-1]
        length = np.hypot(ab[:, 0], ab[:, 1])
        n = np.maximum(1, np.ceil(length/16).astype(np.int32))
        line = np.repeat(np.arange(len(n)), n)
        frac = (np.arange(len(line)) - (n.cumsum()-n)[line] + 0.5) / n[line]
        pos = xy[end[line]-1] + ab[line]*frac[:, None]
        bins = np.rint((pos+HALF)/STEP).astype(np.int32)
        # Taper this additional source over the last 1.5 km. ICGC transport
        # support continues throughout the outer survey.
        margin = np.minimum(pos-(-14000, -13000), (12000, 11000)-pos).min(axis=1)
        extra = length[line] / n[line] * np.clip(margin / 1500, 0, 1)
        np.add.at(used, (bins[:, 1], bins[:, 0]), extra)
    return used * (7/STEP)


def _light_url(oid):
    mosaic = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": [oid]}
    raw = {"rasterFunction": "Average Monthly Radiance (Raw Values)"}
    options = dict(f="image", format="tiff", size="400,304",
                   bbox="1.35,40.75,3.016666666667,42.016666666667", bboxSR=4326, imageSR=4326,
                   adjustAspectRatio="false", interpolation="RSP_NearestNeighbor",
                   compression="LZ77", pixelType="F32", mosaicRule=json.dumps(mosaic, separators=(",", ":")),
                   renderingRule=json.dumps(raw, separators=(",", ":")))
    return VIIRS + "/exportImage?" + urlencode(options)


def _radiance(folder, fetch):
    # Jan-Oct and Dec 2025. Retain zeros. Band one is nW cm^-2 sr^-1.
    stack = []
    for oid in range(132, 143):
        raw = _read(folder / f"viirs-{oid}.tif", 900_000, fetch=_light_url(oid) if fetch else None)
        with Image.open(BytesIO(raw), formats=["TIFF"]) as im:
            if (im.mode != "F" or im.size != (400, 304)
                    or not np.allclose(im.tag_v2[33550], (1/240, 1/240, 0), atol=1e-12, rtol=0)
                    or not np.allclose(im.tag_v2[33922], (0, 0, 0, WEST, NORTH, 0), atol=1e-12, rtol=0)):
                raise ValueError("invalid VIIRS geographic tie points")
            a = np.asarray(im, np.float64)
        if not np.isfinite(a).all() or a.min() < -1 or a.max() > 500:
            raise ValueError("invalid VIIRS values")
        stack.append(np.rint(100*a).astype("<i4"))
    values = np.stack(stack)
    if hashlib.sha256(values).hexdigest() != NIGHT_SHA:
        raise ValueError("unexpected monthly observations")
    median = np.median(values, axis=0) * 0.01
    metres = np.arange(SIZE)*STEP-HALF
    x = (LON + metres/KX - WEST) * 240 - 0.5
    y = (NORTH - LAT + metres/KN) * 240 - 0.5
    return _sample(median, x, y)


def _blend(kind, height, local):
    # Use the same 8 m sites in the city. Soften the difference between the
    # graded city and the DSM over 1.5 km inside the fine survey's footprint.
    y0 = (HALF+city.Z0)//STEP
    x0 = (HALF+city.X0)//STEP
    sites = local[::STEP//city.STEP, ::STEP//city.STEP]
    ny, nx = sites.shape
    sl = np.s_[y0:y0+ny, x0:x0+nx]
    y, x = np.indices((ny, nx))
    edge = np.minimum(np.minimum(x, nx-1-x), np.minimum(y, ny-1-y))
    a = np.clip(edge/12, 0, 1)
    a = a*a*(3-2*a)
    height[sl] += a*(sites["z"].astype(float)/64-height[sl])
    kind[sl] = sites["kind"]


def _slopes(z, water, axis):
    h = np.moveaxis(z, axis, 0).astype(np.int32)
    dry = ~np.moveaxis(water, axis, 0)
    valid = dry[:-1] & dry[1:]
    dz = np.diff(h, axis=0)*valid
    h[0], h[-1] = 2*dz[0], 2*dz[-1]
    h[1:-1] = (dz[:-1] + dz[1:]) * (1 + (valid[:-1] ^ valid[1:]))
    return np.moveaxis(h, 0, axis) * (SLOPE_UNITS / (2*HEIGHT_UNITS*STEP))


def region(data_dir, cache_dir, *, fetch=False, local=None):
    data_dir, folder = Path(data_dir), Path(cache_dir)
    if fetch:
        folder.mkdir(parents=True, exist_ok=True)
    if local is None:
        local = city.terrain(data_dir)
    if local.shape != city.SHAPE or local.dtype != city.NODE:
        raise ValueError("invalid city survey")
    kind, z, road = _materials(_cover(folder, fetch), _dem(folder, fetch))
    _blend(kind, z, local)
    water = (kind == city.SEA) | (kind == city.POND)
    z[kind == city.SEA] = 0
    if z.min() < -20 or z.max() >= 2000:
        raise ValueError("unexpected Barcelona height")
    lights = np.clip(np.rint(3 * np.log1p(np.maximum(0, _radiance(folder, fetch))) - 1.5), 0, 15)
    roads = np.maximum(road, _network(data_dir))
    cues = lights.astype(np.uint8)*16 + np.clip(np.rint(roads), 0, 15).astype(np.uint8)
    cues[water] = 0
    out = np.empty(kind.shape, dtype=RECORD)
    out["z"] = np.rint(HEIGHT_UNITS*np.maximum(z, 0)).astype("<u2")
    out["kind"], out["cues"] = kind, cues
    out["east"] = np.rint(_slopes(out["z"], water, 1)).clip(-127, 127)
    out["north"] = np.rint(-_slopes(out["z"], water, 0)).clip(-127, 127)
    raw = HEADER + out.tobytes()
    if len(raw) != LENGTH or hashlib.sha256(raw).hexdigest() != REGION_SHA:
        raise ValueError("unexpected regional output")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing measurements")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if any(path.resolve().is_relative_to(root) for path in (args.cache, args.output)):
        parser.error("keep data outside the checkout")
    raw = region(args.data, args.cache, fetch=args.fetch)
    with args.output.open("xb") as sink:
        sink.write(raw)
    print(args.output.name, len(raw), hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
