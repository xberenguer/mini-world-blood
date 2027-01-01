"""Extend the pool review to registered four-band valley rasters.

The local source directories, the geometric inventory and the output contours
stay outside the repository. Reuse the original Overture range checks before
testing roof intersections. No parcel owner, street address or personal data.
"""

import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
import rasterio
import shapely as sh
from pyproj import Transformer

from .. import outer_source
from . import districtsurvey as ds
from .poolplans import ZONE, contours, store, unique

UTM = Transformer.from_crs(3857, 32611, always_xy=True)


def buildings(folder):
    pieces = []
    for t in outer_source.groups(folder):
        valid = np.array([not flag for flag in t["is_underground"].to_pylist()])
        valid &= np.nan_to_num(t["min_height"].to_numpy()) <= 1
        polys = sh.from_wkb(t["geometry"].to_numpy()[valid])
        bounds = sh.bounds(polys)
        keep = (
            (bounds[:, 0] < -114.75)
            & (bounds[:, 2] > -115.65)
            & (bounds[:, 1] < 36.54)
            & (bounds[:, 3] > 35.70)
        )
        if not keep.any():
            continue
        polys = sh.transform(polys[keep], ZONE.transform, interleaved=False)
        invalid = ~sh.is_valid(polys)
        if invalid.any():
            polys[invalid] = sh.buffer(polys[invalid], 0)
        pieces.append(polys[sh.area(polys) >= 12])
    return sh.STRtree(np.concatenate(pieces))


def candidates(dataset, tag):
    if dataset.count != 4 or set(dataset.dtypes) != {"uint8"}:
        raise ValueError("Expected four uint8 survey bands")
    projected = dataset.crs == rasterio.crs.CRS.from_epsg(3857)
    if not projected and dataset.crs != rasterio.crs.CRS.from_epsg(32611):
        raise ValueError("Unregistered survey projection")
    t = dataset.transform
    if t.b or t.d or abs(t.a + t.e) > 0.02 or t.a <= 0:
        raise ValueError("Unexpected survey orientation")
    data = dataset.read()
    step = t.a * (0.808 if projected else 1)
    for k, tone, p in contours(np.moveaxis(data[:3], 0, -1), data[3], step, t):
        if projected:
            p = sh.transform(p, UTM.transform, interleaved=False)
        if p.area >= 8 and p.area <= 500:
            yield tag + "#" + str(k), tone, p


def outside(tree, plans):
    for key, tone, p in plans:
        if not len(tree.query(p, predicate="dwithin", distance=25)):
            continue
        hit = tree.query(p, predicate="intersects")
        if len(hit):
            q = p.difference(sh.union_all(tree.geometries[hit]))
            if q.area < 0.94 * p.area or q.geom_type != "Polygon":
                continue
            p = q
        if not p.is_valid:
            continue
        yield key, tone, p


def registers(aerial, shadow):
    with (shadow / "verified.jsonl").open() as fp:
        for line in fp:
            yield shadow, json.loads(line)
    with (aerial / "hashes.csv").open() as fp:
        sums = {r["key"]: r for r in csv.DictReader(fp)}
    with (aerial / "requests.csv").open() as fp:
        for r in csv.DictReader(fp):
            yield aerial, r | sums[r["key"]]


def archive(aerial, shadow, tree):
    for folder, item in registers(aerial, shadow):
        path = ds.checked(folder / (item["key"] + ".tif"), item["sha256"])
        with rasterio.open(path) as dataset:
            if (
                dataset.width != int(item["width"])
                or dataset.height != int(item["height"])
                or not np.allclose(
                    tuple(dataset.bounds),
                    [float(item[k]) for k in ("left", "bottom", "right", "top")],
                    rtol=0,
                    atol=0.1,
                )
            ):
                raise ValueError(f"Shifted survey {path.name}")
            yield from outside(tree, candidates(dataset, item["key"]))


def data(path):
    with gzip.open(path, "rt") as fp:
        for line in fp:
            key, tone, wkt = json.loads(line)
            yield key, tone, sh.from_wkt(wkt)


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    for item in ("aerial", "shadow", "overture", "out"):
        arg.add_argument(item, type=Path)
    a = arg.parse_args()
    tree = buildings(a.overture)
    print(len(tree.geometries), "registered roofs", flush=True)
    centres = sh.get_coordinates(sh.centroid(tree.geometries))
    x, y = np.floor_divide(centres.T, 2000).astype(int)
    cells, counts = np.unique(np.column_stack((x, y)), axis=0, return_counts=True)
    a.out.with_suffix(".density").write_text(
        json.dumps(
            [
                [int(i) * 2000, int(j) * 2000, int(n)]
                for (i, j), n in zip(cells, counts, strict=True)
            ]
        )
    )
    digest, counts = store(a.out, unique(archive(a.aerial, a.shadow, tree)))
    print(digest, sum(counts.values()))


if __name__ == "__main__":
    main()
