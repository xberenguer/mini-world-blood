"""Check two rooftop profiles against pinned B23 returns, with a split check.

Requires laspy with lazrs, NumPy, Shapely and pyproj. See WATERFRONT.md.
Use the OSM file made by shore_food.osmql and an external cache of LAZ nodes.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import Request, urlopen

import laspy
import numpy as np
from pyproj import Transformer
import shapely as sh
from shapely.affinity import scale

if __package__:
    from . import shore_food as food
else:
    import shore_food as food

URL = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept-data/"
METRES = Transformer.from_crs(3857, 32611, always_xy=True)
PINS = Path(__file__).with_name("shore_heights.txt")
# (frontage coordinates in local metres, median height above nearby ground).
SAMPLES = {
    0: [(-10, -6, -5.7, -0.6, 4.14), (-5.5, 11.5, -5.7, -3.4, 8.03)],
    7: [(-10, -2.5, -5, -0.4, 3.21), (-1.2, 7.8, -6.5, -0.65, 6.0)],
}


def read_cloud(cache, site, bounds, fetch):
    found = []
    for row in PINS.read_text().splitlines():
        if row.startswith("#"):
            continue
        target, node, count, digest = row.split()
        if int(target) != site:
            continue
        p = cache / (node + ".laz")
        if p.is_symlink():
            raise ValueError("Unexpected symlink")
        if not p.exists() and fetch:
            request = Request(URL + p.name, headers={"User-Agent": "MiniWorldBlood/0.1"})
            with urlopen(request, timeout=60) as response:
                data = response.read(4000000)
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Unrecognized return set {p.name}")
            with p.open("xb") as out:
                out.write(data)
        raw = p.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Changed EPT node {p.name}")
        cloud = laspy.read(BytesIO(raw))
        if len(cloud.points) != int(count):
            raise ValueError("Wrong point count")
        x, y = METRES.transform(np.asarray(cloud.x), np.asarray(cloud.y))
        x -= 385288
        y -= 3768814
        z = np.asarray(cloud.z)
        l, b, r, t = bounds
        keep = ((x >= l-12) & (x <= r+12) & (y >= b-12) & (y <= t+12)
                & (z >= -4) & (z <= 49))
        found.append(np.asarray((x[keep], y[keep], z[keep], np.asarray(cloud.classification)[keep])))
    return np.hstack(found)


def profile(survey, cache, site, fetch=False):
    key, left, right, _, name = food.SITES[site]
    source = next(e for e in survey["elements"] if e["type"] == "way" and e["id"] == key)
    nodes = dict(zip(source["nodes"], map(food.xy, source["geometry"])))
    polygon = scale(sh.Polygon(list(nodes.values())), xfact=.01, yfact=.01, origin=(0, 0))
    x, y, z, cls = read_cloud(cache, site, polygon.bounds, fetch)
    ground = (sh.contains_xy(polygon.buffer(9), x, y) & ~sh.contains_xy(polygon, x, y)
              & (cls == 2))
    if ground.sum() < 500:
        raise ValueError(f"{name} lacks a usable ground reference")
    inner = sh.contains_xy(polygon.buffer(-.2), x, y)
    h = z[inner] - np.median(z[ground])
    a, b = np.asarray(nodes[left]) / 100, np.asarray(nodes[right]) / 100
    dx, dy = (b - a) / np.linalg.norm(b-a)
    e, n = (x[inner] - (a[0]+b[0])*.5, y[inner] - (a[1]+b[1])*.5)
    u, v = e*dx + n*dy, n*dx - e*dy
    for l, r, back, front, expected in SAMPLES[site]:
        sample = h[(u > l) & (u < r) & (v > back) & (v < front)]
        if len(sample) < 150:
            raise ValueError(f"{name} undersampled")
        halves = [np.median(sample[i::2]) for i in range(2)]
        if max(abs(value-expected) for value in halves) > 0.08:
            raise ValueError(f"{name} needs a new split check")
        print(name, len(sample), f"median {np.median(sample):.2f}", f"halves {halves[0]:.2f}, {halves[1]:.2f}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.cache.is_symlink() or args.cache.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep the survey outside Git")
    args.cache.mkdir(parents=True, exist_ok=True)
    for site in SAMPLES:
        profile(json.loads(args.survey.read_bytes()), args.cache, site, args.fetch)
