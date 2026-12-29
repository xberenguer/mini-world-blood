"""Estimate simple measured roofs along I-15 and independently check county heights."""
from collections import Counter, defaultdict
from functools import lru_cache
import io
import math

import laspy
import numpy as np
import pyproj
from scipy.spatial import cKDTree
import shapely as sh

if __package__:
    from . import trip_building_sources as source
else:
    import trip_building_sources as source

# Survey EPT origin and span per observation tile, in Web Mercator metres.
GRID = {"clark": (-12916983, 4178559, 184300/256),
        "pass": (-12920531, 4137625, 166158/256),
        "baker": (-13048707, 4025135, 215296/512),
        "qa": (-13082003, 3945385, 347410/512)}
FORWARD = pyproj.Transformer.from_crs(32611, 3857, always_xy=True)
BACK = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)


def groups(shapes, project):
    x, y, side = GRID[project]
    bounds = sh.bounds(shapes)
    mid = (bounds[:, :2] + bounds[:, 2:])/2
    mx, my = FORWARD.transform(*mid.T)
    positions = np.column_stack(((mx-x)/side, (my-y)/side))
    ids = defaultdict(list)
    for k, cell in enumerate(np.floor(positions).astype(int)):
        ids[tuple(cell)].append(k)
    return ids


@lru_cache(maxsize=48)
def points(folder, name, spec):
    raw = source.source(folder, name, spec)
    LAS = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
    c = np.asarray(LAS.classification)
    keep = (np.isin(c, [1, 2, 6]) & ~np.asarray(LAS.withheld, dtype=bool))
    e, n = BACK.transform(np.asarray(LAS.x)[keep], np.asarray(LAS.y)[keep])
    return np.column_stack((np.round(e, 3), np.round(n, 3),
                            np.round(np.asarray(LAS.z)[keep], 2), c[keep]))


def neighborhood(project, owner, files, folder):
    i, j = owner
    x, y, side = GRID[project]
    west, south, east, north = BACK.transform_bounds(
        x+i*side, y+j*side, x+(i+1)*side, y+(j+1)*side)
    blocks = []
    for u in range(i-1, i+2):
        for v in range(j-1, j+2):
            for name, spec in files.get((u, v), []):
                data = points(folder, name, spec)
                if (u, v) != owner:
                    a, b = data[:, :2].T
                    data = data[(a > west-190) & (a < east+190) &
                                (b > south-190) & (b < north+190)]
                blocks.append(data)
    observations = np.concatenate(blocks)
    return observations, cKDTree(observations[:, :2])


def plane(xy, z):
    """Classified exterior ground surrounding the footprint on at least three sides."""
    if len(z) < 12:
        return None
    design = np.column_stack((xy, np.ones(len(z))))
    model = np.linalg.lstsq(design, z, rcond=None)[0]
    good = np.round(abs(z-design@model), 4) < .52
    if good.sum() < 10 or good.mean() < .68:
        return None
    model = np.linalg.lstsq(design[good], z[good], rcond=None)[0]
    if round(float(np.linalg.norm(model[:2])), 5) > .18:
        return None
    offsets = xy[good]
    q = (offsets[:, 0] > 0).astype(int) + 2*(offsets[:, 1] > 0)
    if (np.bincount(q, minlength=4) >= 2).sum() < 3:
        return None
    return float(model[2])


def estimate(shape, cloud, tree):
    """Use a high roof percentile only on stable, well-supported outlines."""
    box = np.array(shape.bounds)
    center = (box[2:]+box[:2])*.5
    span = box[2:]-box[:2]
    radius = .5*math.hypot(*span)
    if radius > 160:
        return "large or complex"
    ids = tree.query_ball_point(center, max(32, radius+24), return_sorted=True)
    obs = cloud[ids]
    x, y, z, kind = obs.T
    ground = (kind == 2) & ~sh.contains_xy(shape, x, y)
    base = plane(obs[ground, :2]-center, z[ground])
    if base is None:
        return "unreliable ground"
    inside = sh.contains_xy(sh.buffer(shape, -.8), x, y)
    if inside.sum() < 8 or (kind[inside] == 2).mean() > .1:
        return "few roof observations"
    on = inside & (kind != 2)
    squares = np.floor(obs[on, :2]).astype("i8")
    _, unique = np.unique((squares[:, 0] << 32) | squares[:, 1], return_index=True)
    if len(unique) < 8 or np.min(np.ptp(obs[on, :2][unique], axis=0)/span) < .38:
        return "insufficient coverage"
    heights = np.round(z[on][unique]-base, 4)
    squares = squares[unique]
    split = (squares[:, 0]*97 ^ squares[:, 1]*173) % 7 < 3
    if min(split.sum(), (~split).sum()) < 3:
        return "small validation split"
    p10, med, p90 = np.quantile(heights, [.1, .5, .9])
    if (med < 2.3 or p10 < 1.9 or p90 > 80 or round(p90-p10, 4) > 3.4
            or round(p90-med, 4) > 1.9 or p90 > 22 and
            (len(unique) < 40 or round(p90-p10, 4) > 1.8)):
        return "complex or low roof"
    a, b = (np.quantile(heights[mask], [.5, .9]) for mask in (split, ~split))
    if round(abs(a[0]-b[0]), 4) > 1.1 or round(abs(a[1]-b[1]), 4) > 1.6:
        return "inconsistent roof halves"
    return round(round(float(p90), 5)*10), base, len(unique), abs(a[1]-b[1])


def inventory(project):
    files = defaultdict(list)
    for name, spec in source.index().items():
        if name.startswith(project+"-"):
            _, depth, i, j, _ = name.split("-")
            finer = int(depth) - (9 if project in ("qa", "baker") else 8)
            if finer not in (0, 1):
                raise ValueError("Unexpected EPT depth")
            files[int(i) >> finer, int(j) >> finer].append((name, spec))
    return files


def measure(shapes, folder, project):
    result = np.zeros((len(shapes), 4))
    files = inventory(project)
    stats = Counter()
    for owner, indices in sorted(groups(shapes, project).items()):
        if owner not in files:
            stats["outside sample"] += len(indices)
            continue
        cloud, tree = neighborhood(project, owner, files, folder)
        for k in indices:
            value = estimate(shapes[k], cloud, tree)
            if isinstance(value, str):
                stats[value] += 1
            else:
                result[k] = value
                stats["measured"] += 1
    print(project, stats)
    return result


def local_ground(xy, z):
    """Permit road and curb breaks only with a locally consistent grade."""
    if len(z) < 24:
        return None
    design = np.column_stack((xy, np.ones(len(z))))
    model = np.array([0., 0., np.median(z)])
    for step in (4., 2., 1., .65):
        ok = np.round(abs(z-design@model), 4) < step
        if ok.sum() < 18 or ok.mean() < .50:
            return None
        model = np.linalg.lstsq(design[ok], z[ok], rcond=None)[0]
    return plane(xy[ok], z[ok])


def dominant(z, cells):
    """A stable median can survive isolated low porch and tree returns."""
    if len(z) < 14:
        return None
    split = ((cells[:, 0]*97 ^ cells[:, 1]*173) % 7) < 3
    if min(split.sum(), (~split).sum()) < 4:
        return None
    center = np.median(z)
    if not 2.6 <= center <= 18 or np.mean(abs(z-center) <= 1.25) < .57:
        return None
    if (np.mean(z < 1.8) > .16 or np.mean(z > center+4) > .10
            or abs(np.median(z[split])-np.median(z[~split])) > .9):
        return None
    return round(round(float(center), 5)*10)


def profile(shape, observations, center, ground, inside):
    """Fit stepped terraces to the tallest surveyed resorts and arenas."""
    if __package__:
        from . import la_profiles
    else:
        import la_profiles
    if shape.geom_type != "Polygon":
        return None
    base = local_ground(observations[ground, :2]-center, observations[ground, 2])
    if base is None or inside.sum() < 14:
        return None
    points = observations[inside]
    above = points[:, 3] != 2
    if above.mean() < .86:
        return None
    observed = points[above]
    squares = np.floor(observed[:, :2]).astype("i8")
    keys = (squares[:, 0] << 32) | squares[:, 1]
    order = np.lexsort((observed[:, 2], keys))
    _, at, size = np.unique(keys[order], return_index=True, return_counts=True)
    unique = order[at + size//2]
    z = np.round(observed[unique, 2]-base, 4)
    span = np.asarray(shape.bounds)[2:]-np.asarray(shape.bounds)[:2]
    if len(z) < 14 or np.min(np.ptp(observed[unique, :2], axis=0)/span) < .39:
        return None
    flat = dominant(z, squares[unique])
    if flat:
        return [(flat, shape)]
    if len(z) < 120 or shape.area < 350 or np.mean(z < 2.) > .14:
        return None
    rows = np.rint(observed[unique]*[1000, 1000, 100, 1]).astype("i8")
    hold = la_profiles.withheld(rows)
    if hold.sum() < 15 or (~hold).sum() < 80:
        return None
    hint = float(np.quantile(z[~hold], .98))
    if not 17 <= hint <= 245:
        return None
    result = la_profiles.fit(shape, hint, base, rows)
    if result.status != "terraced" or result.levels[0][0] < 25:
        return None
    x, y = observed[unique[hold], :2].T
    measured = z[hold]
    predicted = np.zeros(len(measured))
    for dm, mask in result.levels:
        valid = sh.covers(mask, sh.points(x, y))
        predicted[valid] = dm*.1
    error = abs(predicted-measured)
    if np.median(error) > 1.6 or (error < 3.).mean() < .6:
        return None
    # A poorly supported spire cannot establish an entire higher tier.
    levels = [result.levels[0]]
    for dm, mask in result.levels[1:]:
        test = sh.covers(mask, sh.points(x, y))
        if test.sum() < 5 or (measured[test] >= dm*.1-3.).mean() < .62:
            break
        levels.append((dm, mask))
    return levels if len(levels) > 1 else None


def measure_levels(shapes, folder, project):
    """Measure the best supported simple or terraced representation."""
    files = inventory(project)
    result = {}
    stats = Counter()
    for owner, indices in sorted(groups(shapes, project).items()):
        if owner not in files:
            continue
        cloud, tree = neighborhood(project, owner, files, folder)
        for i in indices:
            shape = shapes[i]
            primary = estimate(shape, cloud, tree)
            if not isinstance(primary, str):
                levels = [(primary[0], shape)]
                kind = "consistent"
            else:
                box = np.asarray(shape.bounds)
                center = (box[:2]+box[2:])*.5
                rad = .5*math.hypot(*(box[2:]-box[:2]))
                if rad > 375:
                    continue
                ids = tree.query_ball_point(center, max(37, rad+29), return_sorted=True)
                q = cloud[ids]
                x, y, z, k = q.T
                ground = (k == 2) & ~sh.contains_xy(shape, x, y)
                inside = sh.contains_xy(sh.buffer(shape, -.8), x, y)
                levels = profile(shape, q, center, ground, inside)
                if not levels:
                    continue
                kind = "median" if len(levels) == 1 else "terraced"
            result[i] = levels
            stats[kind] += 1
    print(project, stats)
    return result
