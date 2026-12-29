"""Conservative daytime roof classes from registered USDA observations.

These are broad appearance categories. The observation can include a
solar panel or a pale vent. It cannot establish the construction material.
"""
import numpy as np
import shapely as sh

from . import east_edges


# Zero is transparent. Broad cool grays and whites, muted browns and
# creams, then redder clay tones. This table describes unshaded daylight.
RGB = np.array([
    (0, 0, 0),
    (100, 106, 108), (132, 139, 140), (161, 169, 169), (188, 194, 189),
    (213, 215, 207), (239, 239, 230),
    (133, 115, 97), (164, 144, 125), (191, 170, 150), (213, 193, 172),
    (235, 218, 196),
    (151, 94, 70), (184, 121, 91), (209, 149, 112), (229, 176, 139)
], dtype="i4")


def closest(colors):
    """Quantize by squared RGB distance, preferring the lower code on ties."""
    delta = colors[:, None].astype("i4") - RGB[None, 1:]
    cost = (delta * delta).sum(axis=2)
    code = cost.argmin(axis=1) + 1
    return code, np.max(np.abs(colors - RGB[code]), axis=1)


def position(rings, key, step):
    """Convert projected metres to centers of the registered observation."""
    _, x, y, _, h = key

    def transform(coords):
        local = (coords - [x, y + h * step]) / [step, -step] - .5
        return np.rint(local * 256) / 256

    return sh.transform(rings, transform)


def alignment(image, rings, step):
    """Each half uses control outlines from the other half of the window."""
    area = sh.area(rings) * step**2
    small = (area >= 50) & (area < 1700)
    group = np.arange(len(rings)) % 2
    result = []
    for side in (1, 0):
        controls = rings[small & (group == side)]
        offset = east_edges.registration(image, controls)
        if offset is None or max(map(abs, offset)) * step > 5.5:
            return None
        result.append(offset)
    if np.max(np.abs(np.subtract(*result))) > 1:
        return None
    return np.asarray(result, dtype="i4")[group]


def unobstructed(image):
    """Drop green foliage, water, deep shade, no-data and clipped channels."""
    r, g, b, ir = image.transpose(2, 0, 1).astype("i4")
    green = ((ir - r) * 100 > 24 * (ir + r + 1)) & (ir > 80) & (g * 100 > r * 86)
    wet = (b > r + 19) & (g > r + 13) & (ir * 100 < g * 55)
    dark = r + 2 * g + b < 260
    clipped = (r == 255) | (g == 255) | (b == 255)
    return ~(green | wet | dark | clipped)


def interiors(image, mask, rings, step, offsets):
    """Compare the interior median to one-pixel shifts along both axes."""
    cores = sh.buffer(rings, -2.1 / step, quad_segs=1)
    n = len(rings)
    median = np.zeros((n, 5, 3), "i4")
    valid = np.zeros((n, 5), "i4")
    scatter = np.zeros(n, "i4")
    counts = np.zeros(n, "i4")
    dx, dy = np.array(((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))).T
    for i, ring in enumerate(cores):
        if sh.is_empty(ring):
            continue
        a, b, c, d = sh.bounds(ring).astype(int)
        stride = max(1, int(np.ceil(np.sqrt((c - a + 1) * (d - b + 1) / 4096))))
        v, u = np.mgrid[b:d + 1:stride, a:c + 1:stride]
        inside = sh.contains_xy(ring, u, v)
        counts[i] = inside.sum()
        if counts[i] < 6:
            continue
        x = u[inside][:, None] + offsets[i, 0] + dx
        y = v[inside][:, None] + offsets[i, 1] + dy
        good = mask[y, x]
        size = good.sum(axis=0)
        valid[i] = size * 100 // len(x)
        if valid[i, 0] < 75 or valid[i].min() < 55:
            continue
        colors = image[y, x, :3].astype("i4")
        colors[~good] = 256
        ordered = np.sort(colors, axis=0)
        upper = ordered[size // 2, np.arange(5)]
        lower = ordered[(size - 1) // 2, np.arange(5)]
        median[i] = (upper + lower + 1) // 2
        scatter[i] = np.max(ordered[size[0] * 3 // 4, 0] - ordered[size[0] // 4, 0])
    shift = np.abs(median[:, 1:] - median[:, :1]).max(axis=(1, 2))
    return median[:, 0], counts, valid, scatter, shift


def boundaries(image, rings, step, offsets, colors):
    """Check color support inside and contrast outside on multiple sides.

    A homogeneous empty lot can have a very stable median. Require that
    the color also stops along a substantial part of the mapped perimeter.
    """
    xy, owners = sh.get_coordinates(rings, return_index=True)
    delta = np.diff(xy, axis=0)
    length = np.hypot(*delta.T)
    use = (np.diff(owners) == 0) & (length * step >= 2)
    count = np.where(use, np.ceil(length * step / 1.2), 0).astype("i4")
    part = np.repeat(np.arange(len(count), dtype="i4"), count)
    fraction = (np.arange(len(part)) - (np.cumsum(count) - count)[part] + .5) / count[part]
    owner = owners[part]
    at = xy[part] + delta[part] * fraction[:, None] + offsets[owner]
    sign = np.where(sh.is_ccw(sh.get_exterior_ring(rings)), 1., -1.)
    normal = delta[part][:, ::-1] * [-1, 1] * sign[owner, None] / length[part, None]

    def error(points):
        x, y = np.rint(points).astype("i4").T
        return np.abs(image[y, x, :3] - colors[owner]).max(axis=1)

    near = error(at + normal * (2.5 / step))
    far = error(at - normal * (2.5 / step))
    strong = (near <= 24) & (far >= 30) & (far - near >= 18)

    def total(values):
        return np.bincount(owner, weights=values, minlength=len(rings))

    hits = total(strong)
    fraction = (100 * hits // np.maximum(1, total(None))).astype("i4")
    dx, dy = (total(strong * axis) for axis in normal.T)
    imbalance = np.rint(100 * np.hypot(dx, dy) / np.maximum(1, hits)).astype("i4")
    return fraction, imbalance


def classify(image, clear, shapes, step, offsets):
    """Report the first failure for each candidate in this aligned window."""
    if step not in (.9, 1.8) or offsets.shape != (len(shapes), 2) or offsets.dtype.kind != "i":
        raise ValueError("Unregistered class sampling")
    left, top, right, bottom = sh.bounds(shapes).T
    x, y = offsets.T
    margin = 2.5 / step + 1
    if (np.any(left + x < margin) or np.any(right + x >= image.shape[1] - margin) or
            np.any(top + y < margin) or np.any(bottom + y >= image.shape[0] - margin)):
        raise ValueError("Incomplete color neighborhood")
    rgb, n, valid, scatter, shift = interiors(image, clear, shapes, step, offsets)
    code, error = closest(rgb)
    strength, imbalance = boundaries(image, shapes, step, offsets, rgb)
    reason = np.select(((n < 6) | (n * step * step < 18),
                        (valid[:, 0] < 75) | (valid.min(1) < 55),
                        (scatter > 44) | (shift > 15),
                        (strength < 25) | (imbalance > 80),
                        error > 27),
                       (2, 3, 4, 5, 6), default=7)
    return reason, rgb, np.where(reason == 7, code, 0).astype("u1")
