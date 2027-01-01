"""Prepare the georeferenced inputs outside the checkout. No display code.

Offline by default. --fetch optionally fills missing USDA and USGS cache
objects. The matched Nevada ODbL extract is always supplied locally.
"""

import argparse
import io
import json
import os
import tempfile
import time
from hashlib import file_digest, sha256
from pathlib import Path
from urllib.request import Request, urlopen

import laspy
import numpy as np
import osmium as osm
import shapely as sh
import shapely.ops
from pyproj import Transformer
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator

from ..east_naip import url as naip_url
from .grid import AREAS, DETAIL, PBF, PINS, SPACING, XY, verified, window

BASE = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/"
LAS_DIGEST = "89c42e87e3759c37a9f0622ad3272ea57f302640b8efe48b6b8f3e2c014621c4"
TO_WEB = Transformer.from_crs(32611, 3857, always_xy=True).transform
TO_GEO = Transformer.from_crs(3857, 4326, always_xy=True).transform
ROOT = Path(__file__).resolve().parents[3]


def publish(path, content):
    if path.name in PINS and sha256(content).hexdigest() != PINS[path.name]:
        raise ValueError(f"Check the source edition before using {path.name}")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(content)
    try:
        os.link(f.name, path)
    finally:
        Path(f.name).unlink()


def obtain(path, address, fetch=False, limit=8 << 20):
    if path.is_symlink():
        raise ValueError("Expected a regular survey file")
    if not path.exists() and fetch:
        request = Request(
            address, headers={"User-Agent": "MiniWorldTerrain/1.0 (roof measurements)"}
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=60) as source:
                    content = source.read(limit + 1)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
        if not content or len(content) > limit:
            raise ValueError(f"Unexpected size for {path.name}")
        publish(path, content)
        if path.suffix == ".png":
            time.sleep(1)
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or oversized {path.name}")
    if path.name in PINS:
        verified(path)
    return path.read_bytes()


def roads(pbf, output):
    with pbf.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PBF:
            raise ValueError("Expected the December 26, 2026 Nevada extract")
    if output.exists():
        verified(output)
        return
    stream = osm.FileProcessor(
        str(pbf), osm.osm.NODE | osm.osm.WAY, thread_pool=osm.io.ThreadPool(1)
    )
    stream.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    keys = [
        "building",
        "building:part",
        "landuse",
        "amenity",
        "highway",
        "natural",
        "leisure",
        "water",
        "tourism",
        "aeroway",
        "power",
        "barrier",
        "parking",
        "railway",
        "man_made",
        "route",
        "shop",
        "area:highway",
        "boundary",
    ]
    stream.with_filter(osm.filter.KeyFilter(*keys))
    tags = set(
        keys
        + [
            "name",
            "building:levels",
            "building:material",
            "building:colour",
            "height",
            "min_height",
            "roof:height",
            "roof:material",
            "roof:shape",
            "roof:colour",
            "layer",
            "tower:type",
            "maxspeed",
            "service",
            "width",
            "lanes",
            "oneway",
            "bridge",
            "tunnel",
            "covered",
            "surface",
            "brand",
            "operator",
            "sport",
            "construction",
        ]
    )
    ways = {}
    north = sh.box(663200, 3993280, 669600, 3997200)
    south = sh.box(662880, 3989240, 664450, 3990830)
    for w in stream:
        if len(w.nodes) < 2:
            continue
        p = w.nodes[0]
        if not p.location.valid() or not (
            -115.21 < p.lon < -115.094 and (36.062 < p.lat < 36.125 or 36.025 < p.lat < 36.060)
        ):
            continue
        a = np.column_stack(XY([q.lon for q in w.nodes], [q.lat for q in w.nodes]))
        geom = sh.LineString(a)
        if geom.intersects(north) or geom.intersects(south):
            ways[w.id] = [
                {k: v for k, v in w.tags if k in tags},
                np.round(a, 3).tolist(),
                w.version,
            ]
    publish(output, json.dumps(ways).encode())


class Cloud:
    def __init__(self, folder, fetch):
        self.cache = folder
        self.fetch = fetch
        ept = json.loads(obtain(folder / "ept.json", BASE + "ept.json", fetch))
        self.base = np.asarray(ept["bounds"][:3])
        self.side = ept["bounds"][3] - self.base[0]

    def intersects(self, region, key):
        depth, x, y, z = map(int, key.split("-"))
        step = self.side / (1 << depth)
        a, b, c = self.base + np.array([x, y, z]) * step
        return c <= 960 and c + step >= 570 and region.intersects(sh.box(a, b, a + step, b + step))

    def collect(self, sheets, max_depth):
        region = sh.union_all([window(spec) for spec in sheets.values()])
        region = shapely.ops.transform(TO_WEB, region)
        pending, seen, tiles = ["0-0-0-0"], set(), set()
        while pending:
            key = pending.pop()
            if key in seen:
                continue
            seen.add(key)
            if len(seen) > 128:
                raise ValueError("Unexpected subdivision")
            header = self.cache / ("h0.json" if key == "0-0-0-0" else f"h{key}.json")
            data = json.loads(obtain(header, BASE + "ept-hierarchy/" + key + ".json", self.fetch))
            for name, count in data.items():
                if int(name.split("-")[0]) > max_depth or not self.intersects(region, name):
                    continue
                if count == -1 and name != key:
                    pending.append(name)
                elif count > 0:
                    tiles.add(name)
        return tiles

    def verify(self):
        required = sorted(self.collect(AREAS, 10) | self.collect(DETAIL, 11))
        if len(required) != 1800:
            raise ValueError("Unexpected point-cloud coverage")
        (self.cache / "laz").mkdir(exist_ok=True)
        digest = sha256()
        for filename in sorted(key + ".laz" for key in required):
            data = obtain(self.cache / "laz" / filename, BASE + "ept-data/" + filename, self.fetch)
            digest.update(filename.encode("ascii"))
            digest.update(sha256(data).digest())
        if digest.hexdigest() != LAS_DIGEST:
            raise ValueError("3DEP return set has changed")
        self.tiles = sorted(self.cache / "laz" / (key + ".laz") for key in required)

    def points(self, spec):
        area = window(spec)
        region = shapely.ops.transform(TO_WEB, area)
        x0, y0, x1, y1 = area.bounds
        for tile in self.tiles:
            if not self.intersects(region, tile.stem):
                continue
            las = laspy.read(tile, laz_backend=laspy.LazBackend.Lazrs)
            x, y = XY(*TO_GEO(np.asarray(las.x), np.asarray(las.y)))
            z = np.asarray(las.z)
            ok = (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (z > 570) & (z < 960)
            if ok.any():
                yield x[ok], y[ok], z[ok], np.asarray(las.classification)[ok]


def relief(cloud, name, destination):
    if destination.exists():
        verified(destination)
        return
    _, x0, y0, nx, ny = AREAS[name]
    gx, gy = (nx + 9) // 10, (ny + 9) // 10
    total, count = np.zeros(gx * gy), np.zeros(gx * gy)
    roof = np.zeros((ny, nx), np.float32)
    for x, y, z, c in cloud.points(AREAS[name]):
        i = np.clip(((x - x0) / SPACING).astype("i"), 0, nx - 1)
        j = np.clip(((y - y0) / SPACING).astype("i"), 0, ny - 1)
        bare = c == 2
        idx = (j[bare] // 10) * gx + i[bare] // 10
        total += np.bincount(idx, weights=z[bare], minlength=gx * gy)
        count += np.bincount(idx, minlength=gx * gy)
        keep = (c != 7) & (c != 18) & (c != 9)
        np.maximum.at(roof, (j[keep], i[keep]), z[keep])
    # Fit bare earth at 6 m, interpolate across structures, fill the
    # outside of the convex hull from the nearest measured ground.
    mask = (count >= 3).reshape(gy, gx)
    grade = (total / np.maximum(1, count)).reshape(gy, gx)
    yy, xx = np.indices((gy, gx))
    z = LinearNDInterpolator(np.column_stack([yy[mask], xx[mask]]), grade[mask])(yy, xx)
    nearest = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    floor = nd.gaussian_filter(
        nd.median_filter(np.where(np.isnan(z), grade[tuple(nearest)], z), 3), 1.0
    )
    ys, xs = np.indices((ny, nx), dtype="f")
    base = nd.map_coordinates(floor, [ys / 10 - 0.45, xs / 10 - 0.45], order=1, mode="nearest")
    valid = roof > 0
    roof[valid] -= base[valid]
    roof[~valid] = -100
    data = io.BytesIO()
    np.save(data, np.rint(roof * 10).astype("<i2"), allow_pickle=False)
    publish(destination, data.getvalue())


def prepare(folder, pbf, fetch=False):
    if folder.resolve().is_relative_to(ROOT) or folder.is_symlink():
        raise ValueError("Keep the local survey outside Git")
    folder.mkdir(exist_ok=True, parents=True)
    roads(pbf, folder / "ways.json")
    cloud = Cloud(folder, fetch)
    cloud.verify()
    for name, spec in AREAS.items():
        for key in ("rgb", "nir"):
            url = naip_url(spec, key == "rgb", step=SPACING)
            obtain(folder / f"{name}-{key}.png", url, fetch, 11 << 20)
        relief(cloud, name, folder / f"{name}-z.npy")
        print(name, "verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("nevada", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    prepare(args.directory, args.nevada, args.fetch)
