"""Sample individual roof interiors from the public USDA NAIP service.

Only coordinates enter the request. Write the source IDs, acquisition dates
and measurements to the private review directory. The displayed roof is
made from its survey geometry. No orthophoto pixels go into the game.
"""

import argparse
import gzip
import hashlib
import json
import math
import os
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import shapely as sh

SERVER = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/getSamples"
PRIORITY = {"home_depot", "walmart", "best_buy", "target", "mcdonalds", "starbucks"}


def read(path):
    with gzip.open(path, "rt") as buf:
        return json.load(buf)


def shape(b):
    return sh.make_valid(
        sh.union_all([sh.Polygon(p[0], p[1:]) for p in b["polygons_utm"] if p])
    )


def probes(g):
    # Fit the grid to this building. Inset it from parapets and skylights
    # at the perimeter. Disjoint wings retain separate spatial positions.
    part = g.buffer(-2.4)
    if part.area < 12:
        part = g.buffer(-0.8)
    if part.is_empty or part.area < 4:
        return []
    m = part.minimum_rotated_rectangle
    if m.is_empty or m.area < 5:
        return []
    base, a, _, b = np.array(m.exterior.coords)[:4]
    u, v = a - base, b - base
    count = 11 if part.area < 500 else 19 if part.area < 2500 else 33
    points = []
    # Two incommensurate intervals avoid rows landing on repeating vents.
    for i in range(1, 4 * count):
        x, y = (
            base
            + ((i * 0.7548776662466927) % 1) * u
            + ((i * 0.5698402909980532) % 1) * v
        )
        if sh.contains_xy(part, x, y):
            points.append([round(float(x), 2), round(float(y), 2)])
            if len(points) == count:
                break
    return points


def sample(points):
    opts = {
        "geometryType": "esriGeometryMultipoint",
        "geometry": json.dumps(
            {"points": points, "spatialReference": {"wkid": 32611}},
            separators=(",", ":"),
        ),
        "returnFirstValueOnly": "true",
        "outFields": "Name,OBJECTID",
        "f": "json",
    }
    for attempt in range(4):
        try:
            with urlopen(
                Request(
                    SERVER,
                    data=urlencode(opts).encode(),
                    headers={"User-Agent": "MiniWorldTerrain/1.0 (roof measurements)"},
                ),
                timeout=65,
            ) as response:
                r = json.load(response)
            if "samples" not in r:
                raise ValueError(str(r)[:180])
            break
        except (OSError, ValueError):
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    rows = [None] * len(points)
    for row in r["samples"]:
        i = int(row["locationId"])
        if not (0 <= i < len(rows)) or rows[i] is not None:
            raise ValueError("Ambiguous measurement")
        xy = row["location"]
        if math.dist([xy["x"], xy["y"]], points[i]) > 0.001:
            raise ValueError("Coordinate mismatch")
        try:
            bands = list(map(int, row["value"].split()))
        except ValueError:
            continue
        if len(bands) != 4 or min(bands) < 0 or max(bands) > 255 or not any(bands):
            continue
        rows[i] = [row["attributes"]["Name"], row["rasterId"], *bands]
    if len(points) > 12 and sum(q is not None for q in rows) < len(points) * 0.84:
        raise ValueError("Incomplete sample")
    return rows


def blocks(root):
    sites = read(root / "sites.json.gz")
    named = {
        s["building_id"]
        for s in sites
        if s["brand_key"] in PRIORITY and s["role"] == "business"
    }
    links = [b for b in read(root / "buildings.json.gz") if b["site_ids"]]
    links.sort(
        key=lambda b: (
            b["building_id"] not in named,
            not bool(b["brand"]),
            b["sheet"],
            round(b["utm_n"] / 2500),
            round(b["utm_e"] / 2500),
            b["building_id"],
        )
    )
    buf = {}
    length = 0
    for b in links:
        g = shape(b)
        if g.is_empty or g.area < 7 or g.area > 240000:
            continue
        pts = probes(g)
        if not pts:
            continue
        if length + len(pts) > 780:
            yield buf
            buf = {}
            length = 0
        buf[b["building_id"]] = pts
        length += len(pts)
    if buf:
        yield buf


def run(root, out, fetch):
    out.mkdir(exist_ok=True)
    count = 0
    for i, grid in enumerate(blocks(root)):
        stamp = hashlib.sha256(
            json.dumps(grid, separators=(",", ":")).encode()
        ).hexdigest()[:16]
        path = out / f"scan-{i:04}-{stamp}.json.gz"
        if not path.exists():
            if not fetch:
                raise FileNotFoundError(path)
            values = sample([xy for pts in grid.values() for xy in pts])
            n = 0
            data = {}
            for key, pts in grid.items():
                data[key] = [pts, values[n : n + len(pts)]]
                n += len(pts)
            temp = path.with_suffix(".building")
            with gzip.open(temp, "wt") as dst:
                json.dump(data, dst, separators=(",", ":"))
            os.replace(temp, path)
            time.sleep(1.05)
        count += len(grid)
        print(i, count, stamp, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fetch", action="store_true")
    a = parser.parse_args()
    run(a.business, a.out, a.fetch)
