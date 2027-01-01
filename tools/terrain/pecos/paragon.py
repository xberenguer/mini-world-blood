"""Paragon Crest Court, UTM 11N metres from (671000, 3995000).

Clark County plat 171/057, assessor exterior sketches for lots 1 and 2,
and the completed subdivision in the 2025-09-12 overhead. The May 2024
survey records the curb but predates the roofs. Never sample its lot heights.
"""

import numpy as np

from ..south_district.roofs import normal

PITCH = 72
LOT, WALK, YARD, SOIL = 1, 2, 3, 4
FT = 0.3048

# Rear wall midpoint, side of projecting front wing (-1 west, +1 east)
# and PCS1 tile colour. Ordered by plat lot, starting at the NE corner.
# North row faces south, then the south row faces north from the bulb.
HOMES = (
    (1654.5, 238.0, 1, 2),
    (1634.9, 234.6, 1, 7),
    (1613.6, 234.9, -1, 4),
    (1592.3, 236.7, 1, 5),
    (1570.6, 236.4, -1, 2),
    (1549.1, 238.2, -1, 7),
    (1549.6, 165.7, -1, 2),
    (1567.3, 166.4, 1, 2),
    (1584.9, 167.1, 1, 5),
    (1602.1, 172.5, 1, 2),
    (1619.9, 172.0, 1, 7),
    (1637.3, 172.8, 1, 2),
    (1654.6, 168.5, 1, 5),
)
SINGLE = (1, 4, 9, 13)


def _plan(e, n, lot):
    """Surveyed axes and assessor dimensions. Depth increases towards the court."""
    x, y, side, _ = HOMES[lot - 1]
    # Lot sides run 0.019 m west per metre north. Work in plan feet
    # from the back corner on the projecting side of the house.
    u = 23.5 - side * ((e - x) + 0.019 * (n - y)) / FT
    v = ((n - y) - 0.019 * (e - x)) / FT
    if lot <= 6:
        v = -v

    # A 0.35 m eave fits the photographed widths and preserves the
    # gaps between the seven houses on narrower southern lots.
    def hip(left, right, rear, front):
        width = np.minimum(u - left, right - u)
        depth = np.minimum(v - rear, front - v)
        return np.minimum(width, depth) * FT + 0.35

    if lot in SINGLE:
        main = np.maximum(hip(0, 47, 0, 52.5), hip(2, 47, 0, 65))
        wing = hip(2, 22.5, 0, 80)
        upper = None
        front = 65
    else:
        main = hip(0, 47, 0, 50)
        wing = hip(0, 19.5, 0, 65)
        # The upper storey covers only the rear, with two unequal returns.
        upper = np.maximum.reduce(
            (hip(0, 47, 0, 17.5), hip(0, 19, 0, 29.5), hip(27, 47, 0, 23))
        )
        front = 50
    # Short concrete apron on the recessed side. Stop at the sidewalk.
    apron = (u > 27.5) & (u < 47) & (v > front)
    return np.maximum(main, wing), upper, apron


def finish(grid, data, roads):
    """Add the thirteen pitched roofs and dated paving. Count changed taps."""
    i, j = np.nonzero(
        (grid.e > 1530) & (grid.e < 1672) & (grid.n > 153) & (grid.n < 252)
    )
    if not i.size:
        return 0
    box = np.s_[i.min() : i.max() + 1, j.min() : j.max() + 1]
    e, n = grid.e[box], grid.n[box]
    cells = data[box]
    kind = cells[..., 0]
    # Retain protected carriageways, other measured finishes, turn heads,
    # existing heights and receiver exclusions. Only replace bare grade.
    free = grid.valid[box] & ~roads[box] & (cells[..., 1] == 0) & (cells[..., 3] == 0)
    free &= ((kind == 0) & (cells[..., 2] == 0)) | (kind == YARD) | (kind == SOIL)
    if not free.any():
        return 0

    # The west head has a surveyed curb even where the older relief
    # has no returns. Leave the OSM approach and all existing turn taps.
    x, y = e - 1557.8, n - 204.0
    radius = np.hypot(x, y)
    offset = y - 0.015 * x
    across = np.abs(offset)
    curb = np.minimum(radius - 11.4, np.where(x >= 0, across - 5.1, np.inf))
    walk = (curb >= 0) & (curb < 2.0) & (e < 1665)
    head = (radius < 11.4) & ((x < 0) | (across >= 5.1))
    count = 0
    for lot, (_, _, _, tone) in enumerate(HOMES, 1):
        lower, upper, apron = _plan(e, n, lot)
        facing = offset > 0 if lot <= 6 else offset < 0
        walk |= apron & facing & (curb >= 0) & (curb < 12)
        roof = lower >= 0
        hit = roof & free
        if not hit.any():
            continue
        # Compute slopes on the complete plan before applying road guards.
        # Estimated eave and ridge range from nearby tiled one/two-storey
        # roofs. Only the regular PCS1 lift goes to the common SUN1 path.
        axis, edge = normal(roof)
        slope = axis
        height = 3.25 + 0.31 * lower
        if upper is not None:
            high = upper >= 0
            up_axis, _ = normal(high)
            slope = np.where(high, up_axis, axis)
            height[high] = 6.30 + 0.40 * upper[high]
        cells[..., 0][hit] = PITCH
        cells[..., 1][hit] = np.rint(0.55 * height[hit]).astype("u1")
        cells[..., 2][hit] = tone + 12 * (slope[hit] + 1)
        depth = np.rint(edge[hit]).clip(1, 15).astype("u1")
        cells[..., 3][hit] = axis[hit] | (depth << 4)
        count += int(hit.sum())
        free[hit] = False

    walk &= free
    head &= free
    cells[walk] = (WALK, 0, 0, 0)
    cells[head] = (LOT, 0, 0, 0)
    return count + int(walk.sum()) + int(head.sum())
