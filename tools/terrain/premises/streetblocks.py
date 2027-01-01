"""Local QA of panels by street enclosure, not by aerial tile or parcel.

Deduplicate ways before noding the ground-level network. These are inferred
enclosures, not census blocks. Exclude edge cuts, medians, tiny slivers and
very large undeveloped or disconnected tracts. Never count road-only changes
as new building or garden detail. Input geometry © OpenStreetMap contributors.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
import shapely as sh
from rasterio.features import rasterize
from rasterio.transform import Affine

from .blocks import SHEETS, unpack
from .districts import SOUTHWEST
from .districtsurvey import panels, read
from .layers import LEFT, TOP, project
from .westblocks import GUARD, sheets

STREETS = {
    "primary",
    "primary_link",
    "secondary",
    "secondary_link",
    "tertiary",
    "tertiary_link",
    "unclassified",
    "residential",
    "living_street",
    "trunk",
    "trunk_link",
}


def street(tags):
    return (
        tags.get("highway") in STREETS
        and tags.get("bridge", "no") == "no"
        and tags.get("tunnel", "no") == "no"
        and tags.get("layer", "0") == "0"
    )


def enclosures(ways, mask):
    sh.prepare(mask)
    segments = sh.get_parts(sh.union_all(list(ways.values())))
    polygons = sh.get_parts(sh.polygonize(segments))
    kept = [
        p
        for p in polygons
        if 2500 <= p.area <= 1e6 and p.area > 12 * p.length and sh.covers(mask, p)
    ]
    return sorted(kept, key=lambda p: (-p.centroid.y, p.centroid.x))


def districts(root):
    regions = {}
    ways = {}
    west, _ = sheets()
    old = panels(root / "parishlots")
    for key in list(west) + list(SOUTHWEST):
        path = root / ("westblocks" if key in west else "parishlots")
        spec = west.get(key) or old[key]
        e, n, w, h, s = spec["region"]
        inset = GUARD if key in west else 0
        regions[key] = sh.box(
            e + inset, n + inset, e + w * s - inset, n + h * s - inset
        )
        for uid, _, tags, points in read(path, key + "-osm", spec.get("osm")):
            if uid not in ways and street(tags):
                ways[uid] = sh.LineString(points)
    return regions, enclosures(ways, sh.union_all(list(regions.values())))


def changed(previous, current):
    # Verify monotone address coverage and track overwrites independently.
    hit = np.searchsorted(current["key"], previous["key"])
    if np.any(hit >= len(current)) or not np.array_equal(
        current["key"][hit], previous["key"]
    ):
        raise ValueError("Lost an existing material address")
    new = np.ones(len(current), bool)
    new[hit] = False
    return new, hit[current[hit] != previous]


def statistics(source, destination, blocks):
    n = len(blocks) + 1
    shapes = [project(p) for p in blocks]
    a, b = np.floor(sh.total_bounds(shapes)[:2]).astype(int)
    c, d = np.ceil(sh.total_bounds(shapes)[2:]).astype(int)
    labels = rasterize(
        [(shape, j + 1) for j, shape in enumerate(shapes)],
        (d - b + 1, c - a + 1),
        transform=Affine.translation(a - 0.5, b - 0.5),
        dtype="i4",
    )
    count = np.zeros((6, n), dtype="i8")
    count[0] = np.bincount(labels.ravel(), minlength=n)
    for i, sheet in enumerate(SHEETS):
        file = "premises-" + sheet + ".bin"
        prev = unpack(source / file, i)
        table = unpack(destination / file, i)
        add, replaced = changed(prev, table)
        print(sheet, "added", int(add.sum()), "revised", len(replaced))
        del prev
        edits = np.zeros(len(table), bool)
        edits[replaced] = True
        for start in range(0, len(table), 65536):
            page = slice(start, start + 65536)
            k = table["key"][page]
            h = table["night"][page] >> 24
            x = LEFT + ((k >> 16) % 128 * 256 + k % 256).astype("i4") - a
            y = TOP + ((k >> 23) * 256 + (k >> 8) % 256).astype("i4") - b
            y += ((h % 128 + 1) // 2).astype("i4")
            inside = (x >= 0) & (y >= 0) & (x <= c - a) & (y <= d - b)
            if not inside.any():
                continue
            ids = labels[y[inside], x[inside]]
            new, rev, height = add[page][inside], edits[page][inside], h[inside]
            for j, sel in enumerate(
                (
                    ~new,
                    new & (height == 0),
                    new & (height > 0) & (height < 128),
                    new & (height >= 128),
                    rev,
                ),
                1,
            ):
                count[j] += np.bincount(ids[sel], minlength=n)
    return count[:, 1:].T


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "inputs", "destination", "report"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    regions, blocks = districts(args.inputs)
    stats = statistics(args.source, args.destination, blocks)
    with args.report.open("w") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow(
            [
                "survey",
                "easting",
                "northing",
                "square_meters",
                "cells",
                "previous",
                "new_ground",
                "new_raised",
                "new_road",
                "revised",
            ]
        )
        for area, values in zip(blocks, stats):
            pos = area.representative_point()
            sheet = next(k for k, v in regions.items() if v.covers(pos))
            out.writerow([sheet, round(pos.x), round(pos.y), round(area.area), *values])
    land = stats[:, 2] + stats[:, 3]
    print(
        "complete street enclosures",
        len(blocks),
        "with added non-road materials",
        int((land > 0).sum()),
        "at least 5% new off-road coverage",
        int((land >= 0.05 * stats[:, 0]).sum()),
        "with raised additions",
        int((stats[:, 3] > 0).sum()),
    )


if __name__ == "__main__":
    main()
