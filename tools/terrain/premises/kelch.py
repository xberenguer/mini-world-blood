"""The two open parcels between Koval Lane and Paradise Road.

All distances in UTM 11N metres from (650000,3990000). © OpenStreetMap
contributors (ODbL), the pinned KLAS extract. Hand-fitted material breaks
from NAIP 126219, 12 Sep 2025 overhead and 25 Dec 2026 Sentinel-2B 11SPV.
No survey photograph, standing water, equipment or cast shadow is baked in.
"""

from pathlib import Path

import numpy as np
import shapely as sh

from ..camino.masks import pavement
from ..south_district import grid
from .apronstudy import _ground
from .aviation import _canopy, _panels, _prior
from .districts import grain
from .layers import paint, project

WEST = 1251379057
EAST = 1251379058
PADS = ((WEST, 186631), (EAST, 178150))
# The lobe west of the Airport Connector leaves a broad indentation on
# the Paradise side. Its scooped perimeter is independent of the APNs.
FAN = sh.Polygon(
    [
        (16096, 7032),
        (16104, 7046),
        (16165, 7045),
        (16220, 7063),
        (16240, 7041),
        (16295, 7020),
        (16360, 6984),
        (16403, 6950),
        (16400, 6900),
        (16414, 6871),
        (16442, 6862),
        (16477, 6874),
        (16487, 6850),
        (16507, 6778),
        (16350, 6760),
        (16228, 6778),
        (16108, 6765),
        (16100, 6790),
    ]
)


def _noise(e, n, scale_e, scale_n):
    # Smooth mineral variation in map metres. The native grain is added
    # separately. The two surfaces must not crawl with a camera pan.
    u, v = e / scale_e, n / scale_n
    i, j = np.floor(u).astype("i4"), np.floor(v).astype("i4")
    s, t = u - i, v - j
    return (1 - t) * ((1 - s) * grain(i, j) + s * grain(i + 1, j)) + t * (
        (1 - s) * grain(i, j + 1) + s * grain(i + 1, j + 1)
    )


def _west(e, n):
    # The pad against Deckow, compacted central expanse, the surviving
    # rectangular hardstand and chalkier east ground are distinct.
    rgb = np.tile([158.0, 149.0, 136.0], (len(e), 1))
    run = e + 0.027 * (n - 6915)
    q = _noise(run, n, 4, 65) + 0.74 * _noise(run, n, 19, 27)
    deckow = run < 15479
    rgb[deckow] = [158, 142, 123]
    yard = deckow & (n >= 6860) & (n < 6990)
    rgb[yard] = [128, 119, 108]
    rgb[deckow & (n < 6860)] = [179, 159, 139]
    rgb[(run >= 15479) & (run < 15505)] = [176, 159, 139]
    # The difference within the central pad is subdued in December.
    pad = (run > 15620) & (run < 15703) & (n > 6805) & (n < 6948)
    rgb[pad] = [142, 140, 137]
    rgb[pad & (n > 6931)] = [142, 137, 128]
    rgb[(run > 15608) & (run < 15625) & (n > 6906) & (n < 6926)] = [191, 176, 153]
    q[pad] *= 0.48
    streaks = (run > 15490) & (run < 15740) & (n >= 6805)
    q[streaks] += 1.25 * _noise(run[streaks], n[streaks], 13, 82)
    q[(run > 15479) & (run < 15620)] *= 1.55
    rgb[(run > 15476) & (run < 15740) & (abs(n - 6799 - 0.029 * (e - 15500)) < 6)] = [
        189,
        172,
        150,
    ]
    rgb[(run >= 15703) & (n < 6885)] = [179, 159, 138]
    rgb[(run > 15777) & (n >= 6885)] = [211, 188, 161]
    rgb[(n < 6790) & (run <= 15703) & ~deckow] = [168, 153, 137]
    return rgb + q[:, None]


def _east(e, n):
    rgb = np.tile([192.0, 168.0, 143.0], (len(e), 1))
    q = _noise(e, n, 13, 17) + 0.62 * _noise(e, n, 6, 6)
    # Pads and light apron on either side of the cross drive. Reserve
    # all the actual road and junction samples in _sites below.
    rgb[(n >= 7122) & (e >= 16162) & (e < 16197)] = [199, 171, 140]
    rgb[(n >= 7125) & (e >= 16198) & (e <= 16272)] = [154, 147, 138]
    rgb[(n >= 7143) & (e >= 16276)] = [128, 118, 110]
    rgb[(n >= 7067) & (n < 7122)] = [188, 173, 153]
    rgb[(e < 16101) & (n < 7050)] = [167, 153, 138]
    hit = sh.contains_xy(FAN, e, n)
    rgb[hit] = [145, 132, 119]
    rgb[hit & (n > 7016) & (e < 16279)] = [125, 115, 105]
    # The sweep changes direction at two cut edges. On the west it
    # runs roughly parallel to Kelch. Across the centre it bends NE.
    # East of the join the narrow lines splay south. The contrast of
    # these graded surfaces is an estimate, with no baked slope shade.
    u = e[hit] - 16100
    v = n[hit] - 6770
    upper = (v > 170) & (u < 183)
    west = (u < 91 - 0.22 * v) & ~upper
    east = (u > 300 - 0.24 * np.maximum(0, 120 - v)) & ~upper
    phase = u - v * 1.33 + 0.0022 * v * v
    s = _noise(phase + 780, v, 12, 84) * 2.65 + _noise(phase + 780, v, 5, 57)
    s += 11 * np.exp(-(((phase - 35) / 15) ** 2))
    s[west] = _noise((u + 0.19 * v)[west], v[west], 7, 72) * 2.6 + 1.8
    r = 200 + np.arctan2(u[east] - 284, np.maximum(1, 197 - v[east])) * 129
    s[east] = _noise(r, v[east], 6, 66) * 3.2 + 5
    s[upper] = 1.36 * _noise(u[upper], v[upper], 55, 12) - 8
    q[hit] += s * 1.35
    # A pale diagonal crosses the fan towards its narrower NE neck.
    # Approximate the broad sweep in the May overhead. Leave the edge
    # feathered rather than drawing an extra service road.
    trace = sh.LineString([(16110, 6777), (16178, 6810), (16266, 6875), (16343, 6945)])
    dist = sh.distance(trace, sh.points(e[hit], n[hit]))
    q[hit] += 19 * np.clip(1 - dist / 13, 0, 1)
    core = (n > 6860) & (n < 7024) & (e > 16177) & (e < 16362)
    q[hit & core] -= 9
    rgb[(~hit) & (e > 16392) & (n < 6965) & (n > 6845)] = [209, 188, 163]
    rgb[(~hit) & (e > 16100) & (e < 16380) & (n < 6777)] = [204, 183, 160]
    return rgb + q[:, None]


def _sites(root):
    ways = grid.read_ways(root)
    sites = []
    for key, area in PADS:
        tags, g = ways[key]
        if tags.get("landuse") != "brownfield" or round(g.area) != area:
            raise ValueError("Recheck Tropicana earthworks registration")
        sites.append(g)
    extent = sh.union_all(sites).buffer(38)
    sh.prepare(extent)
    guards = []
    for tags, g in ways.values():
        if not sh.intersects(extent, g):
            continue
        if "highway" in tags or "railway" in tags:
            guards.append(project(g).buffer(pavement(tags) + 0.71))
        if "building" in tags or "parking" in tags or "water" in tags:
            guards.append(project(g).buffer(0.71))
    if not guards:
        raise ValueError("Missing Tropicana street guards")
    fence = sh.union_all(guards)
    sh.prepare(fence)
    return sites, fence


def add(layer, survey, root):
    base = Path(survey.sun.filename).parent
    bay, _ = _panels(base)
    sites, fence = _sites(root)
    report = {}
    for site, key, fn in zip(sites, (WEST, EAST), (_west, _east), strict=True):
        x, y = _ground(bay, site, (0, 0, 0, 0))
        day, night = _prior(layer, x, y)
        index = (y + 1664) // 2 * 2880 + (x + 867) // 2
        flag = 1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2))
        free = (
            (day == 0)
            & (night == 0)
            & (survey.rise(x, y) == 0)
            & ((survey.sun[33 + 2 * index] & flag) != 0)
            & ~survey.faces(x, y).any(axis=1)
            & ~_canopy(base, x, y)
            & ~sh.intersects_xy(fence, x, y)
        )
        x, y = x[free], y[free]
        e, n = grid.utm(x, y)
        colors = fn(e - 650000, n - 3990000) + grain(x, y)[:, None] * 0.79
        report[key] = layer.add(x, y, paint(colors), 0, 226, 0)
    return report
