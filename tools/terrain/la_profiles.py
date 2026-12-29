"""LA profile fitting from unclassified 3DEP returns on County outlines."""
from dataclasses import dataclass
import numpy as np
from scipy import ndimage
import shapely as sh


@dataclass
class Block:
    footprint: object
    levels: list
    status: str = "county"
    clearance: int = 0


def withheld(xy):
    # Hold out entire metre squares, including repeated laser returns.
    x, y = (xy[:, :2] // 1000).T
    return (((x * 97) ^ (y * 173)) % 7) == 0


def axes(shape):
    # Local metres along and across the longest edge. Avoid forced north-up
    # steps on the skewed blocks of downtown Los Angeles.
    edge = np.diff(sh.get_coordinates(shape.exterior), axis=0)
    u, v = edge[np.argmax((edge ** 2).sum(axis=1))]
    return np.array([[u, -v], [v, u]]) / np.hypot(u, v)


def sheet(shape, xy, z):
    matrix = axes(shape)
    local = sh.get_coordinates(shape.exterior) @ matrix
    pitch = next(p for p in (1., 1.5, 2., 3., 4., 5.)
                 if p == 5 or len(z) * p * p >= 4 * shape.area)
    origin = local.min(axis=0) - pitch
    size = np.ceil((local.max(axis=0) - origin) / pitch).astype(int) + 1
    uv = np.floor((xy @ matrix - origin) / pitch).astype(int)
    grid = np.zeros(size)
    key = uv[:, 0] * size[1] + uv[:, 1]
    sort = np.lexsort((z, key))
    ids, start, count = np.unique(key[sort], return_index=True, return_counts=True)
    grid.flat[ids] = z[sort[start + count // 2]]
    distance, nearest = ndimage.distance_transform_edt(
        grid == 0, return_distances=True, return_indices=True)
    smooth = ndimage.median_filter(grid[tuple(nearest)], size=3, mode="nearest")
    return pitch, matrix, origin, grid, smooth, distance


def bands(values, height, pitch):
    # Split the height histogram only at well-separated, supported modes.
    z = np.sort(values)
    prefix = np.r_[0., z.cumsum()]
    minimum = max(6, int(np.ceil(16 / pitch**2)), int(np.ceil(len(z) * .006)))
    groups = [(0, len(z))]
    gap = max(4.5, .026 * height)
    while len(groups) < 8:
        best = None
        for first, end in groups:
            if end - first < 2 * minimum:
                continue
            t = np.arange(first + minimum, end - minimum + 1)
            delta = ((prefix[end] - prefix[t]) / (end - t)
                     - (prefix[t] - prefix[first]) / (t - first))
            gain = (t - first) * (end - t) / (end - first) * delta**2
            j = int(t[np.argmax(gain)])
            a, b = z[(first + j) // 2], z[(j + end) // 2]
            if b - a < gap:
                continue
            item = (float(gain.max()), first, j, end)
            if best is None or item > best:
                best = item
        if best is None:
            break
        _, first, j, end = best
        groups.remove((first, end))
        groups.extend([(first, j), (j, end)])
    modes = [float(np.median(z[a:b])) for a, b in sorted(groups)]
    if height * .93 <= modes[-1] < height and z[-1] >= height * .96:
        modes[-1] = height
    return modes


def overlay(mask, pitch, matrix, origin, parent):
    # Dissolve runs into outlines. Clip each new terrace to its immediate
    # lower one so no upper polygons float outside or close a courtyard.
    step = np.diff(np.pad(mask.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    ii, start = np.where(step == 1)
    _, end = np.where(step == -1)
    if not len(ii):
        return None
    pieces = sh.union_all(sh.box(ii, start, ii + 1, end))
    pieces = sh.simplify(pieces, max(.8, 1.15 / pitch), preserve_topology=True)

    def world(coords):
        return np.rint(((origin + coords * pitch) @ matrix.T) * 256) / 256

    raw = sh.transform(pieces, world)
    if not raw.is_valid:
        raw = sh.make_valid(raw)
    clipped = sh.intersection(raw, parent, grid_size=1 / 256)
    shapes = [p for p in sh.get_parts(clipped)
              if p.geom_type == "Polygon" and p.area >= max(12., 3.5 * pitch**2)]
    return sh.union_all(shapes) if shapes else None


def fit(shape, h, base, rows):
    default = Block(shape, [(round(h * 10), shape)])
    if len(rows) < 24 or h < 9:
        return default
    train = rows[~withheld(rows)]
    bridge = deck(shape, train, base)
    if bridge is not None:
        return Block(shape, [(bridge, shape)], "elevated", min(60, bridge // 2))
    all_xy = train[:, :2] / 1000.
    all_z = train[:, 2] / 100. - base
    keep = (train[:, 3] != 2) & (all_z >= 2.3)
    xy, z = all_xy[keep], all_z[keep]
    if h >= 20 and len(train) >= 70 and len(z) * 15 < len(train):
        return Block(shape, [], "unsustained")
    if len(z) < 40:
        return default
    pitch, matrix, origin, raw, smooth, dist = sheet(shape, xy, z)
    if (raw > 0).sum() * pitch**2 < shape.area * .38:
        return default
    samples = smooth[raw > 0]
    centre = np.median(samples)
    n = len(samples)
    if n < 8:
        return default
    if np.percentile(samples, 99) < h * .62:
        if n >= 12:
            return Block(shape, [(round(centre * 10), shape)], "low-return")
        return default
    if n < 40 or h < 17 or (np.percentile(samples, 12) > .84 * h):
        return default
    modes = bands(samples, h, pitch)
    if len(modes) < 2:
        return default
    result = [(round(modes[0] * 10), shape)]
    parent = shape
    for bottom, top in zip(modes, modes[1:]):
        m = (smooth >= (bottom + top) / 2) & (dist <= 1.6)
        # Repair single-cell gaps in the return grid. True courtyard
        # voids are punched back out by the measured outline afterward.
        m = ndimage.binary_closing(np.pad(m, 1))[1:-1, 1:-1]
        polygon = overlay(m, pitch, matrix, origin, parent)
        if polygon is None:
            break
        result.append((round(top * 10), polygon))
        parent = polygon
    if len(result) < 2:
        return default
    return Block(shape, result, "terraced")


def deck(shape, rows, base):
    """Detect a narrow elevated roof from two directly measured strata.

    Require deep interior ground returns in multiple cells below the high
    cluster. The underside is illustrative and conveys no access rights.
    """
    if not 25 <= shape.area < 450 or len(rows) < 24:
        return None
    sizes = np.ptp(sh.get_coordinates(shape.exterior) @ axes(shape), axis=0)
    if sizes.min() > 10 or sizes.max() < 1.4 * sizes.min():
        return None
    z = rows[:, 2] / 100.
    ground = rows[:, 3] == 2
    if ground.sum() < 4 or abs(np.median(z[ground]) - base) > 2:
        return None
    z = z - base
    low = ground & (abs(z) < 2.)
    high = (~ground) & (z > 5)
    if low.sum() < 4 or high.sum() < 15:
        return None
    ceiling = np.median(z[high])
    interior = sh.buffer(shape, -.65, join_style="mitre")
    low &= sh.contains_xy(interior, *(rows[:, :2] / 1000.).T)
    cells = rows[:, :2] // 2500
    under = {tuple(p) for p in cells[low]}
    above = {tuple(p) for p in cells[high]}
    if len(under & above) < max(3, .15 * len(above)):
        return None
    if (abs(z[high] - ceiling) < 2.5).mean() < .59:
        return None
    return round(ceiling * 10)
