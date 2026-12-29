"""Numerical checks against the May 2024 USDA NAIP observation.

Only the *check* follows the photo offset. Output coordinates always
come from the original registered Overture ring.
"""
import numpy as np
import shapely as sh

from . import lots


STEP = .9  # metres per analysis sample, source resolution 0.6 m
CONTROL = ((7, 5), (-7, -5), (5, -7), (-5, 7))


def metric(shapes):
    from pyproj import Transformer
    utm = Transformer.from_crs(4326, 32611, always_xy=True)

    def transform(coords):
        delta = lots.ground(coords + [lots.LEFT - 830.8245, lots.TOP - 513.8031])
        lon, lat = (delta / [90000, 111000] + [-115.1728, 36.1142]).T
        return np.round(np.column_stack(utm.transform(lon, lat)), 3)

    return sh.transform(shapes, transform)


def local(shapes, left, top):
    def transform(coords):
        pixels = (coords - [left, top]) / [STEP, -STEP] - .5
        return np.rint(pixels * 256) / 256
    return sh.transform(shapes, transform)


def perimeter(shapes):
    # Near one test per 90 cm along a wall. Skip very short corner details.
    coords, owners = sh.get_coordinates(shapes, return_index=True)
    d = np.diff(coords, axis=0)
    length = np.hypot(*d.T)
    n = np.where((np.diff(owners) == 0) & (length >= 2), length, 0).astype(int)
    segment = np.repeat(np.arange(len(n)), n)
    step = np.arange(len(segment)) - (np.cumsum(n) - n)[segment]
    center = coords[segment] + d[segment] * ((step + .5) / n[segment])[:, None]
    normal = d[segment][:, ::-1] * [-1, 1] / length[segment, None]
    return center, normal, segment, owners[:-1]


def registration(image, anchors):
    """Find a common edge offset from other outlines, never the test set."""
    if len(anchors) < 12:
        return None
    x, y = np.rint(perimeter(anchors)[0]).astype(int).T
    ok = (x >= 8) & (y >= 8) & (x < image.shape[1] - 8) & (y < image.shape[0] - 8)
    x, y = x[ok], y[ok]
    if len(x) < 240:
        return None
    r, g, b = image[:, :, :3].transpose(2, 0, 1).astype("i2")
    gray = r + 2 * g + b
    edges = (np.abs(gray[1:-1, 2:] - gray[1:-1, :-2]) +
             np.abs(gray[2:, 1:-1] - gray[:-2, 1:-1]))
    scores = np.array([[edges[y + j - 1, x + i - 1].sum() for i in range(-7, 8)]
                       for j in range(-7, 8)])
    j, i = np.unravel_index(scores.argmax(), scores.shape)
    if scores.max() * 5 <= np.median(scores) * 6 or min(i, j, 14 - i, 14 - j) == 0:
        return None
    return int(i) - 7, int(j) - 7


def interiors(image, shapes, offset):
    """Reject vegetation, water, no-data and heavily occluded cores."""
    clean = np.zeros(len(shapes), dtype=bool)
    for i, p in enumerate(shapes):
        x, y, u, v = sh.bounds(p).astype(int)
        rows, cols = np.mgrid[y:v + 1, x:u + 1]
        core = sh.contains_xy(p.buffer(-1.25), cols, rows)
        n = int(core.sum())
        if n < 10:
            continue
        r, g, b, ir = image[rows[core] + offset[1], cols[core] + offset[0]].astype("i4").T
        green = ((ir - r) * 100 > 24 * (ir + r + 1)) & (ir > 80) & (g * 100 > r * 86)
        wet = (b > r + 19) & (g > r + 13) & (ir * 100 < g * 55)
        dark = r + 2 * g + b < 260
        clean[i] = (100 * int(green.sum()) < 12 * n and 100 * int(wet.sum()) < 8 * n and
                    100 * int(dark.sum()) < 34 * n and np.all((r + g + b + ir) > 0))
    return clean


def edge_scores(image, n, lines, offset):
    """Look for sustained changes in intensity on multiple sides."""
    center, normal, segment, owners = lines
    rows = owners[segment]

    def total(weight=None):
        return np.bincount(rows, weights=weight, minlength=n)

    taps = np.arange(-4, 5)[None, :, None]
    xy = np.rint(center[:, None] + normal[:, None] * taps).astype("i4")
    x, y = xy.transpose(2, 0, 1)
    samples = image[y + offset[1], x + offset[0], :3].astype("i2")
    diff = samples[:, 2:] - samples[:, :-2]
    edge = np.abs(diff).sum(axis=2)
    peak = edge.argmax(axis=1)
    best = edge.max(axis=1)
    contrast = diff.sum(axis=2)[np.arange(len(rows)), peak]
    on = (peak >= 2) & (peak <= 4) & (best >= 3 * 21) & (np.abs(contrast) >= 3 * 18)
    # A single tree or vehicle can produce sharp edges. Require three
    # neighbouring tests in a row, with a consistent direction of change.
    same = ((np.diff(segment) == 0) & (np.abs(np.diff(peak)) <= 1) &
            (np.sign(contrast[:-1]) == np.sign(contrast[1:])))
    trio = same[1:] & same[:-1] & on[:-2] & on[1:-1] & on[2:]
    chain = np.zeros(len(rows), dtype=bool)
    for j in range(3):
        chain[j:j + len(trio)] |= trio
    usable = np.maximum(1, total())
    count = total(chain)
    sides = np.bincount(segment, weights=chain, minlength=len(owners))
    support = np.bincount(owners, weights=sides >= 3, minlength=n)
    dx, dy = normal.T
    # The first moment rejects a single face. The second rejects a single
    # orientation, including a pair of long parallel curb edges.
    face = np.hypot(total(chain * dx), total(chain * dy))
    axis = np.hypot(total(chain * (dx*dx - dy*dy)), total(chain * 2*dx*dy))
    balance = np.maximum(face, axis) / np.maximum(1, count)
    centered = total(edge[:, 2:5].max(axis=1)) / (3 * usable)
    return count / usable, total(on) / usable, support, balance, centered


def verify(image, shapes, offset):
    if not len(shapes):
        return np.zeros(0, dtype=bool), np.empty((0, 5, 5))
    x, y, u, v = sh.bounds(shapes).T
    if (np.any(x < 20) or np.any(y < 20) or np.any(u >= image.shape[1] - 20) or
            np.any(v >= image.shape[0] - 20)):
        raise ValueError("Expected complete image neighbourhoods")
    clean = interiors(image, shapes, offset)
    lines = perimeter(shapes)
    scores = [edge_scores(image, len(shapes), lines, np.asarray(offset) + delta)
              for delta in ((0, 0), *CONTROL)]
    return clean, np.round(np.asarray(scores).transpose(2, 0, 1), 4)
