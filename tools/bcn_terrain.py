"""Numeric Barcelona terrain input to the shared Blood city renderer.

The public Volta geographic export supplies ICGC-derived grades, wooded
sites and OpenStreetMap-based waterfront and ground polygons.
https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702
Map data (c) OpenStreetMap contributors under ODbL 1.0.
https://www.openstreetmap.org/copyright

Input grades come from the ICGC 5 m terrain model (CC BY 4.0).
Land heights include road, shore and landmark adjustments. They are
neither a bare-earth survey nor roof elevations.

Fill the rest of the grid with 2024 land-cover categories from the Institut
Cartografic i Geologic de Catalunya (ICGC), including the hills outside the city.
https://www.icgc.cat/en/Geoinformation-and-Maps/Maps/Land-cover-map-Catalonia
The WMS encodes one categorical value per pixel. Retain only numeric classes.
No source pictures, models, raw files or locally generated maps belong in Git.

Run "python3 tools/bcn_terrain.py --fetch-cover DIR/terrain/icgc-2024.png"
once alongside DIR/public/data. Rebuilds after that are offline.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import urllib.request
import zlib

import numpy as np
from PIL import Image


X0, Z0, STEP = -10240, -9472, 8
SHAPE = (2209, 1953)
NODE = np.dtype([("z", "<u2"), ("kind", "u1"), ("cover", "u1"),
                 ("east", "i1"), ("north", "i1")])
SOIL, PAVED, GREEN, WOOD, SAND, SEA, POND, ROCK, RAIL, QUAY = range(1, 11)

# Pixel edges, in EPSG:4326 latitude/longitude order, half a sample outside
# the lattice. Centre (0,0) is 41.387 N, 2.17 E, 83641/111061 m per degree.
COVER_URL = (
    "https://geoserveis.icgc.cat/servei/catalunya/cobertes-sol/wms?"
    "SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=cobertes_2024&STYLES="
    "&CRS=EPSG:4326&BBOX=41.313202717426,2.047524180725,41.472322480439,2.234322521252"
    "&WIDTH=1953&HEIGHT=2209&FORMAT=image/png&TRANSPARENT=TRUE"
)
# Hash the recovered labels, independent of transport compression.
LABELS_SHA = "c3bdfd4f379c6729859cd4c0818153b902f5d7db19d7eaec3a84d3927a532112"
CELL_SHA = "db62995680c1800318bdb90fab70aef50f64c626fd4976919af83dfb7244e9b2"
LAND_SHA = "0e4c2a7e1b24154e344ed884c89f638fb41cbd887fb5d1e803f7282b145f2237"
WOODS_SHA = "a42fec43b3f0869aff8db6d3061eaa04e5fdbcd82173929575dc18287d4793c7"
# GetLegendGraphic for cobertes_2024, with transparent sites in slot zero.
PALETTE = """000000 ffff00 ccff33 af5b15 808000 cdcd00 ffffcc 33cc33 66ff33 689018
967d5f 19e61e b4ff9b aaa500 c3c3a0 00ff9b ff9632 282828 79797a f5df78 3296ff
ff007d ff53cd ffa4e2 ffc8e2 ffb4b4 0f3700 730055 6200c4 4a9595 ff00f0 adaaca
ffe6e6 67629a 4a466e 2f2d46 6f6fff 0000dc 000064 185f94 12466d 000080""".split()

# In this pinned rectangle transparent sites are the southeast sea and nine
# marina boundary samples. Do not generalise transparent = ocean to new areas.
TERRAIN = np.array([
    SEA, GREEN, GREEN, GREEN, GREEN, GREEN, GREEN,       # agriculture
    WOOD, WOOD, WOOD, GREEN, WOOD, WOOD, WOOD, GREEN, WOOD,
    SOIL, SOIL, ROCK, SAND, GREEN,                      # wetland stays land
    PAVED, PAVED, PAVED, PAVED, PAVED, GREEN, PAVED, GREEN,
    SOIL, SOIL, PAVED, SOIL, PAVED, RAIL, QUAY,
    POND, POND, POND, POND, POND, SEA
], dtype=np.uint8)


def _labels(raw):
    with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
        if image.size != SHAPE[::-1] or image.mode != "RGBA":
            raise ValueError("unexpected categorical grid geometry")
        keys = np.asarray(image).view(">u4")[:, :, 0]
    palette = np.array([0] + [(int(c, 16) << 8) + 255 for c in PALETTE[1:]], dtype=">u4")
    order = np.argsort(palette)
    labels = np.empty(SHAPE, dtype=np.uint8)
    for row in range(0, SHAPE[0], 128):
        block = keys[row:row+128]
        index = np.searchsorted(palette[order], block)
        if index.max() >= len(order) or not np.array_equal(palette[order[index]], block):
            raise ValueError("unrecognised land-cover category")
        labels[row:row+128] = order[index]
    if hashlib.sha256(labels).hexdigest() != LABELS_SHA:
        raise ValueError("unexpected ICGC 2024 categorical survey")
    return labels


def fetch_cover(path):
    path = Path(path)
    with urllib.request.urlopen(COVER_URL, timeout=45) as reply:
        raw = reply.read(2 * 1024**2)
    _labels(raw)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as output:
        output.write(raw)


def _field(path, sha, key, step, shape, dtype):
    if path.is_symlink() or path.stat().st_size > 8 * 1024**2:
        raise ValueError("invalid survey file")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError(f"unrecognised {path.name}")
    src = json.loads(raw)
    if tuple(src[k] for k in ("x0", "z0", "step", "nz", "nx")) != (X0, Z0, step, *shape[-2:]):
        raise ValueError("misregistered survey")
    data = zlib.decompress(base64.b64decode(src[key], validate=True))
    return np.frombuffer(data, dtype=dtype).reshape(shape)


def _heights(predictor):
    # First column is a north-south difference, remaining sites west-east.
    heights = predictor.astype(np.int32)
    np.cumsum(heights[:, 0], out=heights[:, 0])
    np.cumsum(heights, axis=1, out=heights)
    heights -= 20 * 64
    if heights.min() < 0 or heights.max() > 65535:
        raise ValueError("unrepresentable ground elevation")
    return heights


def _normals(height, wet):
    # A 16 m baseline contracts at shorelines and survey bounds. Use a
    # horizontal water surface, retaining the height of elevated inland water.
    def slope(axis, sign):
        a = np.moveaxis(height, axis, 0).astype(np.int32)
        dry = ~np.moveaxis(wet, axis, 0)
        dz = np.diff(a, axis=0)
        valid = dry[1:] & dry[:-1]
        dz[~valid] = 0
        # Multiply one-sided steps by two for the same nominal 16 m span.
        a[0] = 2 * dz[0]
        a[-1] = 2 * dz[-1]
        a[1:-1] = dz[:-1] + dz[1:]
        a[1:-1] *= 1 + (valid[1:] ^ valid[:-1])
        # The multiplier is an exact binary fraction, even in float32.
        result = a.astype(np.float32)
        result *= sign * 96 / (64 * 2 * STEP)
        np.rint(result, out=result)
        np.clip(result, -127, 127, out=result)
        return np.moveaxis(result.astype(np.int8), 0, axis)
    return slope(1, 1), slope(0, -1)


def _draw(layer, triangles, priority):
    """Rasterize closed triangles at lattice sites, independent of cell order."""
    if not len(triangles):
        return
    if not np.isfinite(triangles).all():
        raise ValueError("nonfinite ground coordinates")
    lo = np.maximum(np.ceil(triangles.min(axis=1)).astype(np.int64), 0)
    hi = np.minimum(np.floor(triangles.max(axis=1)).astype(np.int64),
                    np.array(layer.shape[::-1]) - 1)
    span = np.maximum(hi - lo + 1, 0)
    count = span[:, 0] * span[:, 1]
    total = int(count.sum())
    if not total:
        return
    if total > 140000 and len(triangles) > 1:
        half = len(triangles) // 2
        _draw(layer, triangles[:half], priority)
        _draw(layer, triangles[half:], priority)
        return
    rows = np.repeat(np.arange(len(count)), count)
    local = np.arange(total) - (np.cumsum(count) - count)[rows]
    x = lo[rows, 0] + local % span[rows, 0]
    y = lo[rows, 1] + local // span[rows, 0]
    # Vertex coordinates are in fractional lattice units. Include sites on
    # shared edges, but never paint an edge from a collapsed source triangle.
    a, b, c = triangles.transpose(1, 2, 0)
    area = (b[0]-a[0]) * (c[1]-a[1]) - (b[1]-a[1]) * (c[0]-a[0])
    ok = np.abs(area[rows]) > 1e-12
    sign = np.sign(area)[rows]
    for start, end in ((a, b), (b, c), (c, a)):
        cross = ((end[0]-start[0])[rows] * (y-start[1, rows])
                 - (end[1]-start[1])[rows] * (x-start[0, rows]))
        ok &= sign * cross >= -1e-10
    x, y = x[ok], y[ok]
    layer[y, x] = np.maximum(layer[y, x], priority)


def _triangles(vertices, ix):
    if len(ix) % 3 or (len(ix) and (ix.min() < 0 or ix.max() >= len(vertices))):
        raise ValueError("out-of-range ground polygon")
    return ((vertices - (X0, Z0)) / STEP)[ix].reshape(-1, 3, 2)


def _ground(directory, kind):
    files = sorted(p for p in directory.iterdir() if re.fullmatch(r"-?\d+_-?\d+\.json", p.name))
    if len(files) != 593:
        raise ValueError("expected 593 geographic cells")
    from bcn_pack import read_ldn

    digest = hashlib.sha256()
    rank = np.zeros(SHAPE, np.uint8)
    for path in files:
        head, arrays = read_ldn(path)
        digest.update(path.name.encode("ascii") + b"\0" + hashlib.sha256(path.read_bytes()).digest())
        cell = [int(n) for n in path.stem.split("_")]
        if head["cell"] != cell or head["tile"] != 256:
            raise ValueError("misplaced cell")
        batches = {}
        for tile in head["tiles"]:
            if len(tile) != 26 or [k // 2 for k in tile[:2]] != cell:
                raise ValueError("misplaced tile")
            for offset, priority in ((14, 1), (10, 2), (22, 3), (6, 4), (2, 5)):
                vo, nv, start, size = tile[offset:offset+4]
                if not size:
                    continue
                if (min(vo, nv, start, size) < 0 or 2*(vo+nv) > len(arrays["v"])
                        or start+size > len(arrays["i"])):
                    raise ValueError("truncated ground tile")
                v = arrays["v"][2*vo:2*(vo+nv)].reshape(-1, 2).astype(np.float64)
                v = (v - 2000) / 100 + np.array(tile[:2]) * 256
                batches.setdefault(priority, []).append(_triangles(v, arrays["i"][start:start+size]))
        for priority, triangles in batches.items():
            _draw(rank, np.concatenate(triangles), priority)
        for priority, name in enumerate(("rail", "pond", "river", "bridge"), 6):
            v = arrays[name+".v"].reshape(-1, 2).astype(np.float64)
            _draw(rank, _triangles(v, arrays[name+".i"]), priority)
    if digest.hexdigest() != CELL_SHA:
        raise ValueError("unexpected geographic cell revision")
    # Keep distinct quay and woodland classes where urban paving and grass
    # are only supporting surfaces. A measured crossing spans the water.
    rank[(kind == QUAY) & (rank == 4)] = 0
    rank[(kind == WOOD) & (rank == 2)] = 0
    lookup = np.array([0, SOIL, GREEN, SAND, PAVED, PAVED, RAIL, POND, SEA, PAVED], np.uint8)
    np.copyto(kind, lookup[rank], where=rank != 0)


def _area(grid, size, axis):
    """Integrate five-metre squares over each centred eight-metre interval."""
    a = np.moveaxis(grid, axis, 0)
    left = np.arange(size) * STEP - STEP // 2
    result = np.zeros((size, a.shape[1]), dtype=np.uint8)
    for k in range(3):
        cell = left // 5 + k
        length = np.maximum(0, np.minimum(left + STEP, (cell+1)*5) - np.maximum(left, cell*5))
        use = (cell >= 0) & (cell < len(a)) & (length > 0)
        result[use] += a[cell[use]] * length[use, None].astype(np.uint8)
    return np.moveaxis(result, 0, axis)


def _cover(woods, labels, kind):
    def area(mask):
        return _area(_area(mask, kind.shape[1], 1), kind.shape[0], 0)
    trees = area(woods[0] > 0)
    support = area(woods[2] > 0)
    # Where the finer survey ends, estimate woodland occupancy from supported
    # areas of the same 2024 forest class. Do not extrapolate into streets.
    forest = kind == WOOD
    total = np.bincount(labels[forest], weights=support[forest], minlength=len(TERRAIN))
    occupied = np.bincount(labels[forest], weights=trees[forest], minlength=len(TERRAIN))
    fallback = np.rint(255 * occupied / np.maximum(total, 1)).astype(np.uint16)
    value = 255 * trees.astype(np.uint16)
    value[forest] += (64 - support[forest]) * fallback[labels[forest]]
    value[~(forest | (kind == GREEN) | (kind == SOIL))] = 0
    return ((value + 32) // 64).astype(np.uint8)


def terrain(data_dir, cover_path=None):
    """Southward rows, eastward columns at 8 m, origin E -10240 N +9472.

    Each six-byte record stores height in 1/64 m, material ID, occupied 5 m tree
    area x255, and signed dz/de, dz/dn slopes x96, in that order.
    """
    data_dir = Path(data_dir)
    path = Path(cover_path) if cover_path else data_dir.parent.parent / "terrain/icgc-2024.png"
    if path.is_symlink() or path.stat().st_size > 2 * 1024**2:
        raise ValueError("invalid local cover file")
    labels = _labels(path.read_bytes())
    kind = TERRAIN[labels]
    _ground(data_dir / "cells", kind)
    h = _heights(_field(data_dir / "land.json", LAND_SHA, "h", 8, SHAPE, "<i2"))
    if np.any(h[kind == SEA]):
        raise ValueError("mapped coast disagrees with levelled sea")
    nodes = np.empty(SHAPE, dtype=NODE)
    nodes["z"], nodes["kind"] = h, kind
    nodes["east"], nodes["north"] = _normals(h, (kind == SEA) | (kind == POND))
    woods = _field(data_dir / "woods.json", WOODS_SHA, "data", 5, (4, 2656, 2568), "u1")
    nodes["cover"] = _cover(woods, labels, kind)
    return nodes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch-cover", type=Path, required=True)
    fetch_cover(parser.parse_args().fetch_cover)
