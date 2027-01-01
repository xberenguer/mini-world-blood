"""Join the pinned Nevada and Overture releases inside measured windows only."""

import argparse
import gzip
import hashlib
import json
import os
from contextlib import ExitStack
from pathlib import Path

import numpy as np
import osmium as osm
import shapely as sh

from .. import outer_source
from ..south_district.grid import GEO, PBF, XY

KEYS = [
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
    "shop",
    "area:highway",
    "boundary",
    "sport",
]
TAGS = set(
    KEYS
    + [
        "name",
        "building:levels",
        "building:colour",
        "building:material",
        "height",
        "min_height",
        "roof:material",
        "roof:colour",
        "roof:shape",
        "roof:height",
        "layer",
        "width",
        "service",
        "lanes",
        "bridge",
        "tunnel",
        "covered",
        "surface",
        "brand",
        "construction",
        "access",
    ]
)


def records(windows, pbf, out):
    with pbf.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PBF:
            raise ValueError("Wrong Nevada edition")
    stream = osm.FileProcessor(
        str(pbf), osm.osm.NODE | osm.osm.WAY, thread_pool=osm.io.ThreadPool(1)
    )
    stream.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    stream.with_filter(osm.filter.KeyFilter(*KEYS))
    # The enlarged filter admits features whose first registered node is
    # just outside the clip. Keep actual intersections in the final pass.
    cells = set()
    names = list(windows)
    tree = sh.STRtree(list(windows.values()))
    for w in windows.values():
        a, b, c, d = sh.transform(w.buffer(800), GEO, interleaved=False).bounds
        cells.update(
            (i, j)
            for i in range(int(a * 100) - 1, int(c * 100) + 2)
            for j in range(int(b * 100) - 1, int(d * 100) + 2)
        )
    for way in stream:
        if len(way.nodes) < 2:
            continue
        p = way.nodes[0]
        if not p.location.valid() or (int(p.lon * 100), int(p.lat * 100)) not in cells:
            continue
        xy = np.column_stack(XY([p.lon for p in way.nodes], [p.lat for p in way.nodes]))
        match = tree.query(sh.LineString(xy), predicate="intersects")
        if not len(match):
            continue
        row = [
            way.id,
            way.version,
            {k: v for k, v in way.tags if k in TAGS},
            np.round(xy, 3).tolist(),
        ]
        word = json.dumps(row, separators=(",", ":")) + "\n"
        for i in match:
            out[names[i]].write(word)


def outlines(windows, folder, out):
    names = list(windows)
    tree = sh.STRtree(list(windows.values()))
    for k, group in enumerate(outer_source.groups(folder)):
        polys = sh.from_wkb(group["geometry"].to_numpy(zero_copy_only=False))
        centres = sh.centroid(polys)
        points = sh.transform(centres, XY, interleaved=False)
        ii, jj = tree.query(points, predicate="intersects")
        if not len(ii):
            continue
        for i, j in zip(ii, jj):
            i = int(i)
            if (
                group["is_underground"][i].as_py()
                or (group["min_height"][i].as_py() or 0) > 1
            ):
                continue
            p = sh.transform(polys[i], XY, interleaved=False)
            if not p.is_valid:
                p = p.buffer(0)
            if p.area < 12:
                continue
            meta = [group[key][i].as_py() for key in ("class", "height", "num_floors")]
            out[names[j]].write(
                json.dumps([k, i, meta, sh.to_wkb(p, hex=True)], separators=(",", ":"))
                + "\n"
            )


def run(root, pbf, ranges):
    patches = json.loads((root / "regions.json").read_text())
    patches.update(json.loads((root / "camino.json").read_text()))
    boxes = {}
    for name, patch in patches.items():
        x, y, w, h, step = patch["region"]
        boxes[name] = sh.box(x, y, x + w * step, y + h * step)
    boxes.update(
        Harmon=sh.box(664570, 3996384, 667542, 3997896),
        Frias=sh.box(659258, 3995934, 661724, 3998088),
        Cashman=sh.box(667530, 4004730, 668688, 4006056),
        National=sh.box(668400, 3998640, 669414, 4000074),
    )
    for suffix, source, func in [("overture", ranges, outlines), ("osm", pbf, records)]:
        paths = {k: root / (k + "-" + suffix + ".jsonl.gz") for k in boxes}
        keep = {k: b for k, b in boxes.items() if not paths[k].is_file()}
        if not keep:
            continue
        with ExitStack() as files:
            handles = {
                k: files.enter_context(
                    gzip.open(str(paths[k]) + ".tmp", "wt", compresslevel=3)
                )
                for k in keep
            }
            func(keep, source, handles)
        for k in keep:
            os.replace(str(paths[k]) + ".tmp", paths[k])
        print(suffix, len(keep), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "nevada", "ranges"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    run(a.folder, a.nevada, a.ranges)
