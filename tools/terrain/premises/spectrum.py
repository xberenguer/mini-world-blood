"""Exact batched medians and material classes for the four-band surveys."""

import numpy as np
from PIL import Image


def _middle(a, b, c):
    return np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c))


def _ordered(a, b, c):
    low, high = np.minimum(a, b), np.maximum(a, b)
    return np.minimum(low, c), np.maximum(low, np.minimum(high, c)), np.maximum(high, c)


def _median9(values):
    """Exact fifth value, independently for each lane of nine contiguous rows."""
    a, b, c = _ordered(*values[:3])
    d, e, f = _ordered(*values[3:6])
    g, h, i = _ordered(*values[6:])
    # Sorting columns of the row-sorted 3x3 preserves row order. Only the
    # anti-diagonal can contain rank five (three below and three above).
    return _middle(
        np.maximum(np.maximum(a, d), g),
        _middle(b, e, h),
        np.minimum(np.minimum(c, f), i),
    )


def _pixels(coord, delta, origin, step, size, flip=False):
    # Keep the original floating point operation order at pixel boundaries.
    t = coord[None, :] + delta[:, None]
    t -= origin
    if step != 1:
        t /= step
    if flip:
        np.subtract(size, t, out=t)
    np.floor(t, out=t)
    ix = t.astype("i4")
    return np.clip(ix, 0, size - 1, out=ix)


def sample(rgb, nir, east, north, dx, dy, x0, y0, step, *, batch=16384):
    """Sample registered receiver vectors with nine projected offsets in metres."""
    if (
        rgb.dtype != np.uint8
        or nir.dtype != np.uint8
        or nir.ndim != 2
        or rgb.shape != nir.shape + (3,)
        or not nir.size
    ):
        raise ValueError("Expected matching RGB and NIR byte rasters")
    if (
        east.ndim != 1
        or east.shape != north.shape
        or dx.shape != (9,)
        or dy.shape != (9,)
        or step <= 0
        or batch <= 0
    ):
        raise ValueError("Invalid receiver vectors, offsets or sample spacing")
    h, w = nir.shape
    colors = np.ascontiguousarray(rgb).reshape(-1, 3)
    infrared = np.ascontiguousarray(nir).reshape(-1)
    out = np.empty((len(east), 9), "i2")
    for start in range(0, len(east), batch):
        q = slice(start, start + batch)
        i = _pixels(east[q], dx, x0, step, w)
        j = _pixels(north[q], dy, y0, step, h, flip=True)
        index = j.astype(np.intp)
        index *= w
        index += i
        # Tap-major layout makes all comparisons and count reductions operate
        # on long contiguous rows. Both coordinate axes were clipped above.
        visible = colors.take(index, axis=0, mode="clip")
        ir = infrared.take(index, mode="clip")
        out[q, :3] = _median9(visible)
        out[q, 3] = _median9(ir)
        r, g, b = np.ascontiguousarray(visible.transpose(2, 0, 1), dtype="i2")
        f = ir.astype("i2")
        clear = (f > 21) & (r + g + b > 151)
        green = (f - r) * 100 > 24 * (f + r)
        pool = (b > r + 25) & (g > r + 19) & (f < g - 11) & (b > 80)
        solid = clear & ~green & ~pool
        neutral = (abs(r - g) < 18) & (abs(g - b) < 19) & (abs(r - b) < 22)
        for column, mask in enumerate(
            (
                green & clear,
                pool,
                solid & neutral,
                solid & (r > b + 24) & (r > g + 4),
                clear,
            ),
            4,
        ):
            out[q, column] = mask.sum(axis=0, dtype="i2")
    return out.T


def spectrum(geo, root, *, sampler=sample):
    """Drop-in method body with the original digest, mode and dimension checks."""
    from tools.terrain.premises.districtsurvey import checked, utm

    x0, y0, w, h, step = geo.spec["region"]

    def load(band, mode):
        path = checked(root / (geo.name + "-" + band + ".png"), geo.spec[band])
        with Image.open(path) as image:
            if image.mode != mode or image.size != (w, h):
                raise ValueError(f"Unexpected district dimensions {path.name}")
            return np.asarray(image)

    rgb, nir = load("rgb", "RGB"), load("nir", "L")
    cx, cy = np.mean(geo.x), np.mean(geo.y)
    v, u = np.mgrid[-1:2, -1:2].reshape(2, 9) / 3
    e, n = utm(cx, cy)
    du, dv = utm(cx + u, cy + v)
    return sampler(rgb, nir, geo.e, geo.n, du - e, dv - n, x0, y0, step)
