"""Fit the two Lower Flamingo system floors with measured USGS bare earth.
Never use first-return heights for water, or write surveyed data to Git.
"""

import argparse
import concurrent.futures as cf
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from ..south_district import sources as src

SITES = {
    "northbranch": (126220, 662175, 3995720, 780, 900),
    "lower": (126220, 660510, 3996324, 1580, 1220),
}


def prepare(out, cache, reuse, fetch, pbf, terrain_only=False):
    cloud = src.Cloud(cache, fetch)
    keys = sorted(cloud.collect(SITES, 10))
    print(len(keys), "tiles", flush=True)

    def get(key):
        for r in reuse:
            f = r / (key + ".laz")
            if f.is_file() and not f.is_symlink():
                return f
        f = cache / (key + ".laz")
        src.obtain(f, src.BASE + "ept-data/" + f.name, fetch, pins={})
        return f

    with cf.ThreadPoolExecutor(max_workers=2) as pool:
        cloud.tiles = list(pool.map(get, keys))
    stamp = sha256()
    for tile in cloud.tiles:
        stamp.update(tile.name.encode())
        stamp.update(sha256(tile.read_bytes()).digest())
    for name, area in SITES.items():
        _, x0, y0, nx, ny = area
        nx, ny = nx // 2, ny // 2
        zsum = np.zeros(nx * ny)
        count = np.zeros_like(zsum)
        for x, y, z, c in cloud.points(area):
            keep = c == 2
            j = ((y[keep] - y0) / 1.2).astype(int)
            i = ((x[keep] - x0) / 1.2).astype(int)
            index = j * nx + i
            zsum += np.bincount(index, weights=z[keep], minlength=len(count))
            count += np.bincount(index, minlength=len(count))
        z = (zsum / np.maximum(count, 1)).reshape(ny, nx)
        mask = (count == 0).reshape(ny, nx)
        near = nd.distance_transform_edt(
            mask, return_distances=False, return_indices=True
        )
        z = nd.gaussian_filter(nd.median_filter(z[tuple(near)], size=3), sigma=1.35)
        np.save(out / (name + "-ground.npy"), z.astype("<f4"))
        print(name, int(count.sum()), z.min(), z.max(), stamp.hexdigest(), flush=True)
    if terrain_only:
        return
    src.roads(
        pbf,
        out / "northbranch.json",
        zone=src.sh.box(661480, 3994800, 663150, 3996850),
        geo=(-115.212, 36.07, -115.181, 36.112),
        pins={},
    )
    for kind in ("rgb", "nir"):
        src.obtain(
            out / ("northbranch-" + kind + ".png"),
            src.naip_url(SITES["northbranch"], kind == "rgb", step=0.6),
            fetch,
            pins={},
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("cache", type=Path)
    p.add_argument("--pbf", type=Path, required=True)
    p.add_argument("--reuse", type=Path, nargs="*", default=[])
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--terrain-only", action="store_true")
    a = p.parse_args()
    a.cache.mkdir(exist_ok=True)
    prepare(a.folder, a.cache, a.reuse, a.fetch, a.pbf, a.terrain_only)
