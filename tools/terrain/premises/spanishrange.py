"""Spanish Trail practice field after the turf conversion.

Clark County 59438-0, 1 Oct 2025. Five target areas measured on 12 Sep
2025 imagery. Confirmed tee / dry-landing split with Sentinel-2 11SPV,
22 Dec 2026. The contours have aerial registration uncertainty of ~8 m.
"""

import numpy as np
import shapely as sh

from ..camino.sources import verified
from .districts import grain
from .layers import paint

# Same local metres as spanish_origin in the Blood simulation.
LANDING = [
    (750, 286),
    (859, 278),
    (923, 258),
    (967, 216),
    (967, 179),
    (895, 163),
    (751, 152),
    (743, 222),
]
TARGETS = (
    (799, 243, 10),
    (805, 193, 10),
    (844, 214, 9.5),
    (889, 234, 10.5),
    (921, 194, 9),
)


def add(layer, survey, root):
    v = np.memmap(
        verified(root / "valley.bin"),
        "u1",
        "r",
        offset=32 + 3 * 1536 * 3200,
        shape=(1664, 5760, 3),
    )
    y, x = np.mgrid[2136:2300, -730:-560].reshape((2, -1))
    b, g, r = v[y - 1536, x + 867].T.astype("i2")
    # The existing west mesh carries many different inlays. Accept only
    # native grass. Reject the clubhouse, bunkers, paths, cart and tee.
    grass = (g - r == 13) & ((g - b == 33) | (g - b == 34))
    allowed = grass & (survey.rise(x, y) == 0) & ~survey.faces(x, y).any(axis=1)
    s, t = np.mgrid[-1.5:2, -1.5:2].reshape(2, 16) / 4
    u = x[:, None] + s + 823.9107853112
    v = y[:, None] + t - 2415.6879021932
    east = 1.87768864 * u - 2.57400046 * v
    north = -1.79164220 * u - 2.66357488 * v
    m = sh.contains_xy(sh.Polygon(LANDING), east, north) & allowed[:, None]
    take = m.any(axis=1)
    x, y = x[take], y[take]
    east, north, m = east[take], north[take], m[take]
    soil = grain(x, y) + grain(x // 5, y // 5) + grain(x // 11, y // 11)
    rgb = np.broadcast_to((176, 145, 102), (*m.shape, 3)).copy()
    rgb += soil[:, None, None]
    counts = []
    for e, n, radius in TARGETS:
        d = np.hypot(east - e, north - n)
        rgb[d < radius + 1.7] = [123, 128, 77]
        rgb[d < radius] = [72, 102, 58]
        counts.append(round(np.sum((d < radius) & m) / 16, 2))
    if min(counts) < 16 or not 2250 <= len(x) <= 3500 or np.min(east[m]) <= 740:
        raise ValueError(f"Spanish Trail receiver drift {len(x)} {counts}")
    finish = (m[..., None] * rgb).sum(1) / m.sum(1)[:, None]
    count = layer.add(x, y, paint(finish), 0, np.rint(240 * m.mean(1)), 0)
    return {"taps": count, "targets": counts}
