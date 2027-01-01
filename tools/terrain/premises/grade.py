"""Surveyed grading at the Spa site, Aster Point and 121 E Sunset.

Derived from Copernicus Sentinel-2 data 2026, S2B_11SPV_20261225_0_L2A
B04. Only broad mineral surface classifications inside reviewed, cleared
sites are retained. No satellite pixel colours, shadow direction, vehicles
or vegetation are projected. The low class represents compacted darker
material in an open cut. Corners near streets never contribute to the
finished roof geometry.

Regenerate the broad classes from a north-up 10 m B04 window (local
west, south, east, north in EPSG:32611 minus 650000/3990000). Extend
a final odd row by its edge. 2x2 median, Gaussian sigma 0.65, take
non-overlapping 2x2 means. Quantize to six ranks at these thresholds.
Spa    14680 -2600 15120 -2150  rows 1:22 cols 2:21   2550 2900 3230 3550 3800
Aster   8630  4800  8990  5120  rows 4:14 cols 3:14   1330 1830 2320 2980 3410
For Gravel and Southfront, skip the initial median filter. Use the same
sigma, extend the filtered odd row and column by their edges, and take
2x2 means, with the following local 10-metre windows and rank thresholds.
Gravel     14880 3100 15320 3400  full    1610 2090 2550 3050 3440
Southfront 13030  180 13140  430  full    1610 2090 2550 3050 3440
"""

import numpy as np

from ..south_district.grid import utm
from .districts import grain

SPA = (
    "0000000000000000000",
    "0001111100000000000",
    "1233333431232012210",
    "2323222442342122320",
    "2332222343333233320",
    "3444434554444445430",
    "3444555532443555441",
    "3434555410244544451",
    "3434432222235544441",
    "3443223333334323430",
    "3432223333323223540",
    "3432222134222233431",
    "3422332113444443331",
    "3433334321124544442",
    "3532335422212444432",
    "3422334323322454332",
    "2223334212323443242",
    "2233323212324444342",
    "2332223322224445542",
    "1222222222123334432",
    "0000000000000011110",
)

ASTER = (
    "33333333222",
    "21122111001",
    "23233321001",
    "34455442121",
    "34455453232",
    "35455343342",
    "35455233353",
    "34355234342",
    "22354233343",
    "11232111221",
)

GRAVEL = (
    "0000000000000000000101",
    "2222222323333333333331",
    "3333333334444444444431",
    "4333333444555544443331",
    "3333333444555544443331",
    "3333334334555444433431",
    "1333333334444443334431",
    "1343323333333333334431",
    "1454333333333333344431",
    "3555333333333333444431",
    "4554433333333334444431",
    "3432543333343334444321",
    "3321343334443333333221",
    "3321133322222222221111",
    "3332234310124555543444",
)

SOUTHFRONT = (
    "000000",
    "111110",
    "333320",
    "333320",
    "334420",
    "344421",
    "233431",
    "233431",
    "233332",
    "233431",
    "233331",
    "122211",
    "101234",
)


def mineral(x, y, rows, first, north, base, reduction=1.0):
    # Centres of 20 m observations. Interpolate across the boundaries
    # so that the survey resolution cannot create a drawn grid.
    e, n = utm(x, y)
    grid = np.array([list(map(int, r)) for r in rows], dtype="f")
    h, w = grid.shape
    u = np.clip((e - 650000 - first) / 20, 0, w - 1.001)
    v = np.clip((north + 3990000 - n) / 20, 0, h - 1.001)
    i = u.astype(int)
    j = v.astype(int)
    a, b = u - i, v - j
    p = (1 - a) * grid[j, i] + a * grid[j, i + 1]
    q = (1 - a) * grid[j + 1, i] + a * grid[j + 1, i + 1]
    rank = (1 - b) * p + b * q
    # Do not interpret extreme low reflectance as black asphalt or water.
    tint = np.interp(rank, [0, 1, 2, 3, 4, 5], [-35, -27, -12, -3, 6, 13]) * reduction
    texture = grain(np.asarray(x), np.asarray(y))
    return np.array(base) + tint[:, None] * [1.07, 1.0, 0.83] + texture[:, None] * 0.5
