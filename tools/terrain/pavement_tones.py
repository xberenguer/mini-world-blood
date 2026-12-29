"""Measure broad pavement appearance only at confirmed ground-road samples."""
import numpy as np

from . import east_naip, inner_mask as m, inner_source, lots, roof_tones

# This differently sampled window tests alignment and class stability. It
# uses the same 2024 imagery and must never contribute a release measurement.
WITHHELD = (126218, 668739, 3989784, 1620, 1620)
DISPLACEMENTS = ((7, 5), (-7, 5), (7, -5), (-7, -5))


def coordinates(index):
    """World samples to millimetres in the observation CRS. No camera shift."""
    from pyproj import Transformer
    transform = Transformer.from_crs(4326, 32611, always_xy=True)
    points = np.empty((len(index), 2), "i8")
    for start in range(0, len(index), 100000):
        p = index[start:start + 100000]
        scene = np.column_stack((p % m.WIDTH + m.LEFT - 830.8245,
                                 p // m.WIDTH + m.TOP - 513.8031))
        lon, lat = (lots.ground(scene) / [90000, 111000] + [-115.1728, 36.1142]).T
        points[start:start + len(p)] = np.rint(np.column_stack(transform.transform(lon, lat)) * 1000)
    return points


def window(points, key, order, easting):
    """Keep the full search and displaced controls inside one pinned raster."""
    _, a, b, w, h = key
    left, top = 1000 * a, 1000 * b + 900 * h
    first, end = np.searchsorted(easting, [left + 900 * 14, left + 900 * (w - 14)])
    selected = order[first:end]
    y = top - points[selected, 1]
    ids = np.sort(selected[(y >= 900 * 14) & (y < 900 * (h - 14))])
    return ids, (points[ids, 0] - left) // 900, (top - points[ids, 1]) // 900


def neutral(image):
    visible = roof_tones.unobstructed(image)
    r, g, b = image[:, :, :3].astype("i2").transpose(2, 0, 1)
    light = (r + 2 * g + b + 2) // 4
    gray = (np.abs(r - g) <= 19) & (np.abs(g - b) <= 17) & (np.abs(r - b) <= 32)
    return (light <= 191) & visible & gray, light


def alignment(hard, x, y):
    """Require a distinct local maximum compared with the wider search."""
    if len(x) < 100:
        return None
    if x.min() < 9 or y.min() < 9 or x.max() + 9 >= hard.shape[1] or y.max() + 9 >= hard.shape[0]:
        raise ValueError("Partial registration neighborhood")
    grid = range(-9, 10)
    hit = np.array([[hard[y + b, x + a].sum() for a in grid] for b in grid])
    xx, yy = np.mgrid[-4:5, -4:5]
    score = hit[5:14, 5:14] * 100 - xx * xx - yy * yy
    j, i = np.unravel_index(score.argmax(), (9, 9))
    if i in (0, 8) or j in (0, 8):
        return None
    n = hit[5 + j, 5 + i]
    if 100 * n < 60 * len(x) or 100 * (n - np.median(hit)) < 12 * len(x):
        return None
    return int(i) - 4, int(j) - 4


def offsets(hard, x, y, group):
    estimates = []
    for side in (1, 0):
        select = group == side
        estimates.append(alignment(hard, x[select], y[select]))
    if None in estimates or np.max(np.abs(np.subtract(*estimates))) > 1:
        return None
    # For each point use only the other half's estimate.
    return np.asarray(estimates, "i4")[group].T


def sample(hard, light, x, y, image=None):
    if len(x) and (x.min() < 1 or y.min() < 1 or x.max() + 1 >= hard.shape[1] or
                   y.max() + 1 >= hard.shape[0]):
        raise ValueError("Partial pavement observation")
    dx, dy = np.meshgrid([-1, 0, 1], [-1, 0, 1])
    u = x[:, None] + dx.ravel()
    v = y[:, None] + dy.ravel()
    valid = hard[v, u]
    values = light[v, u]
    ordered = np.sort(values, axis=1)
    median = ordered[:, 4]
    inside = valid[:, 4] & (valid.sum(axis=1) >= 7) & (median >= 72) & (median <= 180)
    clean = inside & (ordered[:, 6] - ordered[:, 2] <= 18) & (np.abs(values[:, 4] - median) <= 18)
    rgb = None if image is None else np.sort(image[v, u, :3], axis=1)[:, 4]
    return inside, clean, median, rgb


def stable(hard, light, x, y, image=None):
    inside, clean, median, rgb = sample(hard, light, x, y, image)
    support = np.zeros(len(x), "u1")
    for i, j in ((1, 0), (-1, 0), (0, -1), (0, 1)):
        _, ok, other, _ = sample(hard, light, x + i, y + j)
        support += ok & (np.abs(other - median) <= 10)
    return inside, clean, clean & (support >= 3), median, rgb


def classes(light):
    """Dark, intermediate or pale. Zero leaves the original day color."""
    code = 1 + (light >= 105).astype("u1") + (light >= 135).astype("u1")
    return np.where((light >= 72) & (light <= 180), code, 0)


def adjacent(index, values, shape):
    """Compare only physical neighbors. No row wrap and no invented votes."""
    h, w = shape
    grid = np.zeros(h * w, "i2")
    grid[index] = values
    x = index % w
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx or dy:
                p = index + dx + dy * w
                ok = (p >= 0) & (p < len(grid)) & (x + dx >= 0) & (x + dx < w)
                yield np.where(ok, grid[np.clip(p, 0, len(grid) - 1)], 0)


def coherent(index, light, shape):
    """Reject sharp conflicts first. Each survivor must retain a companion."""
    ids = np.flatnonzero(light)
    y = light[ids].astype("i2")
    veto = np.zeros(len(ids), bool)
    for other in adjacent(index[ids], y, shape):
        veto |= (other != 0) & (np.abs(y - other) >= 36)
    ids = ids[~veto]
    y = y[~veto]
    code = classes(y)
    paired = np.zeros(len(ids), bool)
    for other in adjacent(index[ids], y, shape):
        paired |= (classes(other) == code) & (np.abs(y - other) <= 14)
    result = np.zeros(len(index), "u1")
    result[ids[paired]] = code[paired]
    return result, int(veto.sum()), int((~paired).sum())


class Study:
    def __init__(self, index):
        self.index = index
        self.windows = self.aligned = 0
        self.visits = np.zeros((len(index), 4), bool)
        self.median = np.zeros(len(index), "u1")
        self.rgb = np.zeros((len(index), 3), "u1")
        self.repeat = np.zeros(len(index), "u1")
        self.low = np.full(len(index), 255, "u1")
        self.high = np.zeros(len(index), "u1")
        self.held = np.zeros(len(index), "u1")
        self.tests = np.zeros(2 + len(DISPLACEMENTS), "i8")

    def observe(self, ids, values, rgb):
        first = self.median[ids] == 0
        self.rgb[ids[first]] = rgb[first]
        self.median[ids[first]] = values[first]
        self.repeat[ids[~first]] = values[~first]
        self.low[ids] = np.minimum(self.low[ids], values)
        self.high[ids] = np.maximum(self.high[ids], values)

    def consensus(self):
        close = self.high.astype("i2") - self.low <= 12
        agree = classes(self.low) == classes(self.high)
        return np.where(close & agree, self.median, 0)

    def controls(self, ids, hard, light, x, y, accepted):
        probe = np.flatnonzero(ids % 6 == 0)
        self.tests[0] += len(probe)
        self.tests[1] += accepted[probe].sum()
        for i, (dx, dy) in enumerate(DISPLACEMENTS):
            self.tests[2 + i] += stable(hard, light, x[probe] + dx, y[probe] + dy)[2].sum()


def survey(index, photos):
    study = Study(index)
    points = coordinates(index)
    order = np.argsort(points[:, 0]).astype("i4")
    easting = points[order, 0]
    group = (index % m.WIDTH // 12 + index // m.WIDTH // 12) % 2
    for folder, key, pins in inner_source.survey(photos):
        ids, x, y = window(points, key, order, easting)
        image = east_naip.observation(folder, key, pins)
        hard, light = neutral(image)
        if key != WITHHELD:
            study.windows += 1
            study.visits[ids, 0] = True
        shift = offsets(hard, x, y, group[ids])
        if shift is None:
            continue
        x, y = x + shift[0], y + shift[1]
        inside, clean, passed, med, rgb = stable(hard, light, x, y, image)
        if key == WITHHELD:
            study.held[ids[clean]] = med[clean]
            continue
        study.aligned += 1
        study.visits[ids, 1] = True
        study.visits[ids[inside], 2] = True
        study.visits[ids[clean], 3] = True
        study.observe(ids[passed], med[passed], rgb[passed])
        study.controls(ids, hard, light, x, y, passed)
    if not np.any(study.held):
        raise ValueError("Missing held-out control")
    return study
