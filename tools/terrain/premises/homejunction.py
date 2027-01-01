"""Spring Mountain at I-15. Refine only registered, flat VPR1 sand.

Run after interchanges.add with the same gridyards root. All geometry and
2024 NAIP observations come from its pinned OSM/Overture and imagery sheets.
The seed coordinates are UTM 11N interior controls, never paint boundaries.
"""

from pathlib import Path

import numpy as np
import rasterio
import shapely as sh
from scipy.ndimage import gaussian_filter

from tools.terrain.premises import districts, layers
from tools.terrain.premises import gridyards as gy

if __package__:
    from . import interchanges as roads
else:
    import interchanges as roads


GRID = "Grid662000_3998000"
SEEDS = (
    (663783, 3999237),
    (663668, 3999705),
    (663690, 3999739),
    (663761, 3999768),
    (663696, 3999319),
    (663876, 3999598),
    (663826, 3999547),
    (663762, 3999659),
    (663794, 3999420),
    (663829, 3999394),
    (663851, 3999516),
)


def _receivers(root, tiles):
    # Node complete ways from both sides of both seams. Use a single grid
    # for the guards since its halo covers the entire clipped survey.
    local = {
        name: spec
        for name, spec in tiles.items()
        if spec[1] in (662000, 664000) and spec[2] in (3998000, 4000000)
    }
    folder = root / "gridvectors"
    faces = roads._islands(*roads._lines(folder, local))
    area = sh.box(663585, 3999165, 663995, 3999900)
    sites = sh.points(SEEDS)
    inside = [p.intersection(area) for p in faces if sh.contains(p, sites).any()]
    if len(inside) != len(SEEDS):
        raise ValueError("Changed Spring Mountain ramp topology")
    spec, a, b = local[GRID]
    guards = roads._guards(folder, GRID, spec, area.buffer(55))
    return roads._receivers(inside, a, b, guards)


def _sand(layer, x, y):
    # Last record wins, even in unsorted increments. Decode the actual
    # previous RGB, alpha, rise and night. Never replace a generic soil,
    # painted road, custom site, tint, lamp, or unclaimed cell.
    key = (layers.tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("u4")
    expected = 0xDEC9B193 + districts.grain(x, y).astype("i8") * 65793
    matched = np.zeros(len(x), bool)
    seen = np.zeros(len(x), bool)
    lo, hi = key.min(), key.max()
    for part in reversed(layer.parts[0]):
        for end in range(len(part), 0, -262144):
            chunk = part[max(0, end - 262144) : end]
            keys = chunk["key"]
            subset = chunk[(keys >= lo) & (keys <= hi)]
            if not len(subset):
                continue
            subset = subset[np.argsort(subset["key"], kind="stable")]
            idx = np.searchsorted(subset["key"], key, side="right") - 1
            hit = (subset["key"][idx] == key) & ~seen
            prev = subset[idx[hit]]
            matched[hit] = (prev["night"] == 0) & (prev["day"] == expected[hit])
            seen |= hit
            if seen.all():
                return matched
    return matched


def _finish(x, y, samples):
    # Normalized mineral chroma, never absolute aerial light or a cast.
    # Average over nearby supported sand only, without expanding the mask.
    r, g, b = samples[:3].astype(float)
    u, v = x - x.min(), y - y.min()
    patch = np.zeros((v.max() + 1, u.max() + 1))
    patch[v, u] = 1
    weight = gaussian_filter(patch, 1.15, mode="constant", radius=3)[v, u]

    def smooth(z):
        patch[v, u] = z
        return gaussian_filter(patch, 1.15, mode="constant", radius=3)[v, u] / weight

    # Interquartile spread across the home ramps is 0.179 to 0.208.
    warm = np.clip((smooth((r - b) / r) - 0.171) / 0.049, 0, 1)
    red = np.clip((smooth((r - g) / (r - b)) - 0.41) / 0.075, -1, 1)
    rgb = np.array([207, 186, 159]) - warm[:, None] * [30, 45, 53]
    rgb += red[:, None] * [4, -3, 1]
    return layers.paint(rgb + districts.grain(x, y)[:, None])


def add(layer, survey, root):
    root = Path(root)
    tiles, frame, old = roads._catalog(root)
    result = _receivers(root, tiles)
    if result is None or not len(result[0]):
        return {}
    x, y, e, n = result
    ok = _sand(layer, x, y)
    ok &= roads._available(survey, np.zeros(len(x), "u1"), x, y)
    if not ok.any():
        return {}
    x, y, e, n = (p[ok] for p in result)
    with rasterio.Env(GDAL_CACHEMAX=4 * 1024**2, GDAL_NUM_THREADS="1"):
        samples = roads._samples(root, frame, old, x, y, e, n)
    take = roads._material(samples, x, y) == 3
    if not take.any():
        return {}
    x, y = x[take], y[take]
    if not layers.city(x, y).all() or sum(map(len, layer.parts[0])) + len(x) > gy.LIMIT:
        raise ValueError("Spring Mountain city plate limit")
    layer.add(x, y, _finish(x, y, samples[:, take]), 0, 224, 0)
    return {
        GRID: {"city": len(x), "rim": 0, "total": len(x), "refined": len(x), "new": 0}
    }
