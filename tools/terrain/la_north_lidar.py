"""Check registered 3DEP ground and interior roof observations for LAP1."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import io
import math
from pathlib import Path

import laspy
import numpy as np
import pyproj
from scipy.spatial import cKDTree
import shapely as sh

if __package__:
    from . import la_basin_county as county
else:
    import la_basin_county as county

PIN = "a2e5cf99439a9f041b30682fc6827b369d102c9c64f193c0c451a2cfe8938d4b"
# EPT bounds begin at this Web Mercator corner, 254592 m / 512 per D9 node.
CORNER = np.array([-13350801., 3910051.])
SIDE = 497.25
MERCATOR = pyproj.Transformer.from_crs(32611, 3857, always_xy=True)
UTM = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)


def inventory():
    files = {}
    for key, size, digest in county.inventory("la_north_lidar.txt", PIN):
        d, x, y, z = map(int, key.split("-"))
        if (d != 9 or min(x, y, z) < 0 or max(x, y, z) >= 512 or
                key in files or not 100 < int(size) <= 1100000):
            raise ValueError("Unexpected or repeated elevation node")
        files[key] = (int(size), digest)
    if len(files) != 608 or set(files) & county.peak_inventory()[0].keys():
        raise ValueError("Unexpected or redundant lidar pages")
    return files


def nodes(original, northern, download=False):
    """Read the original skyline checks and the additional northern sites."""
    files = defaultdict(list)
    for folder, pages in ((original, county.peak_inventory()[0]), (northern, inventory())):
        for key, (size, digest) in sorted(pages.items()):
            path = folder / "b23" / (key + ".laz")
            county.source(path, size, digest, download=download)
            _, i, j, _ = map(int, key.split("-"))
            files[i, j].append((path, size, digest))
    return files


def groups(shapes):
    bounds = sh.bounds(shapes)
    center = (bounds[:, 2:]+bounds[:, :2])*.5
    xy = np.column_stack(MERCATOR.transform(*center.T))
    grid = np.floor((xy-CORNER)/SIDE).astype(int)
    bins = defaultdict(list)
    for k, (i, j) in enumerate(grid):
        bins[int(i), int(j)].append(k)
    return bins


@lru_cache(maxsize=8)
def tile(path, size, digest):
    data = county.source(path, size, digest)
    la = laspy.read(io.BytesIO(data), laz_backend=laspy.LazBackend.Lazrs)
    c = np.asarray(la.classification)
    use = np.isin(c, [1, 2, 6]) & ~np.asarray(la.withheld, dtype=bool)
    e, n = UTM.transform(np.asarray(la.x)[use], np.asarray(la.y)[use])
    return np.column_stack((np.round(e, 3), np.round(n, 3),
                            np.round(np.asarray(la.z)[use], 2), c[use]))


def cloud(ij, files):
    """Include neighbouring returns for outlines and roads across tile edges."""
    i, j = ij
    xy = CORNER + np.array(ij)*SIDE
    west, south, east, north = UTM.transform_bounds(*xy, *(xy+SIDE))
    pieces = []
    for a in range(i-1, i+2):
        for b in range(j-1, j+2):
            for entry in files.get((a, b), []):
                data = tile(*entry)
                if a != i or b != j:
                    x, y = data[:, :2].T
                    data = data[(x >= west-54) & (x <= east+54) &
                                (y >= south-54) & (y <= north+54)]
                pieces.append(data)
    points = np.concatenate(pieces)
    return points, cKDTree(points[:, :2])


def ground_plane(offset, z):
    """Fit classified ground only. Require support on several sides."""
    design = np.column_stack((offset, np.ones(len(z))))
    plane = np.linalg.lstsq(design, z, rcond=None)[0]
    good = np.round(abs(z-design@plane), 4) < .46
    if good.sum() < 12 or good.mean() < .72:
        return "rough ground"
    plane = np.linalg.lstsq(design[good], z[good], rcond=None)[0]
    if round(float(np.linalg.norm(plane[:2])), 5) > .18:
        return "steep ground"
    sample = offset[good]
    quadrants = (sample[:, 0] > 0).astype(int)+2*(sample[:, 1] > 0)
    if np.sum(np.bincount(quadrants, minlength=4) >= 2) < 3:
        return "ground on too few sides"
    return plane


def estimate(shape, points, tree):
    """Return a measured decimetre height and sample diagnostics, else a refusal."""
    box = np.asarray(shape.bounds)
    x, y = (box[:2]+box[2:])*.5
    radius = math.hypot(*(box[2:]-box[:2]))*.5
    if radius > 75:
        return "oversized"
    take = tree.query_ball_point([x, y], max(27, radius+14), return_sorted=True)
    if len(take) < 25:
        return "few nearby observations"
    q = points[take]
    dx = q[:, :2]-[x, y]
    inside = sh.contains_xy(shape, q[:, 0], q[:, 1])
    ground = (q[:, 3] == 2) & ~inside
    if np.sum(ground) < 14:
        return "few ground returns"
    inside &= sh.contains_xy(sh.buffer(shape, -.85), q[:, 0], q[:, 1])
    if inside.sum() < 10:
        return "few interior returns"
    if np.mean(q[inside, 3] == 2) > .10:
        return "open ground"
    plane = ground_plane(dx[ground], q[ground, 2])
    if isinstance(plane, str):
        return plane

    # Count at most one observation in a square metre. Hold together
    # returns from the same square when comparing two position groups.
    roof = inside & (q[:, 3] != 2)
    cells = np.floor(q[roof, :2]).astype("i4")
    keys = (cells[:, 0].astype("i8") << 32) | cells[:, 1].astype("u4")
    _, u = np.unique(keys, return_index=True)
    if len(u) < 10:
        return "few distinct cells"
    if np.min(np.ptp(dx[roof][u], axis=0)/(box[2:]-box[:2])) < .40:
        return "limited coverage"
    z = np.round(q[roof, 2][u]-plane[2], 4)
    if np.mean(z < 2) > .12:
        return "low returns"
    first = ((cells[u, 0]*97 ^ cells[u, 1]*173) % 7) < 3
    if min(np.sum(first), len(u)-np.sum(first)) < 3:
        return "small split"
    p10, p25, p50, p75, p90 = np.quantile(z, [.1, .25, .5, .75, .9])
    if p50 < 2.3 or p90 > 65:
        return "implausible range"
    if round(p90-p10, 4) > 3.2 or round(p75-p25, 4) > 1.7:
        return "irregular surface"
    a, b = np.median(z[first]), np.median(z[~first])
    if round(abs(a-b), 4) > 1.0:
        return "uneven halves"
    gap = abs(np.quantile(z[first], .9)-np.quantile(z[~first], .9))
    if round(gap, 4) > 1.35 or round(p90-p50, 4) > 1.8:
        return "unstable peak"
    if p90 > 24 and (len(u) < 40 or p90-p10 > 1.6):
        return "sparse high roof"
    return round(round(float(p90), 5)*10), len(u), abs(a-b), gap


def measure(shapes, files):
    groups_by_node = groups(shapes)
    results = np.zeros((len(shapes), 4))
    stats = Counter()
    for ij, indices in sorted(groups_by_node.items()):
        if ij not in files:
            stats["outside lidar"] += len(indices)
            continue
        points, tree = cloud(ij, files)
        for k in indices:
            result = estimate(shapes[k], points, tree)
            if isinstance(result, str):
                stats[result] += 1
            else:
                results[k] = result
                stats["measured"] += 1
    print("Elevation observations", stats, flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("county", type=Path)
    parser.add_argument("north", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    files = nodes(args.county, args.north, args.download)
    print(sum(map(len, files.values())), "verified 3DEP nodes")


if __name__ == "__main__":
    main()
