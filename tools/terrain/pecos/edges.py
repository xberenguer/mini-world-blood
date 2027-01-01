"""Braewood channel and Russell yard. Metres from UTM 11N 671000,3995000."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd
from shapely.affinity import translate

from .grid import EAST, NORTH

GRADE = 13
BED, SHOULDER, LIGHT, DARK, FENCE = range(5)
RUSSELL = 27786664

# Easting, bed centre northing and half width in p11. The dark invert
# widens at both mouths. The Pearl Street reservation spans the gap.
CHANNEL = (
    (65, 710.3, 1.35),
    (200, 703.9, 1.35),
    (350, 697.0, 1.35),
    (366, 696.2, 3.0),
    (390, 695.3, 3.3),
    (402, 695.0, 2.1),
    (410, 694.6, 1.45),
    (564, 687.6, 1.45),
)


def _open(grid, data, roads, at):
    kind, rise, _, detail = data[at].T
    # Keep roofs, explicit clearances, turn heads, lots, walls and pools.
    return (
        grid.valid[at]
        & ~roads[at]
        & (rise == 0)
        & (detail == 0)
        & np.isin(kind, (0, 2, 3, 4, 5))
    )


def _paint(data, at, *groups):
    for subtype, hit in groups:
        data[at[0][hit], at[1][hit]] = (GRADE, 0, subtype, 0)
    return tuple(int(hit.sum()) for _, hit in groups)


def _channel(grid, data, roads):
    x, centre, half = np.asarray(CHANNEL).T
    at = np.nonzero(
        (grid.e >= x[0]) & (grid.e <= x[-1]) & (grid.n >= 683) & (grid.n <= 717)
    )
    e = grid.e[at]
    offset = grid.n[at] - np.interp(e, x, centre)
    # The north bank is wider. Stop inside the lines of rear fences.
    keep = (
        _open(grid, data, roads, at)
        & (grid.height[at] < 1.3)
        & (offset >= -4.5)
        & (offset <= 6.5)
    )
    bed = np.abs(offset) <= np.interp(e, x, half)
    return _paint(data, at, (BED, keep & bed), (SHOULDER, keep & ~bed))


def _yard(grid, data, roads):
    if RUSSELL not in grid.ways:
        return 0, 0, 0
    tags, site = grid.ways[RUSSELL]
    if tags.get("power") != "substation":
        return 0, 0, 0
    at = np.nonzero(grid.mask([site]))
    if not at[0].size:
        return 0, 0, 0
    e, n = grid.e[at], grid.n[at]
    yard = translate(site, -EAST, -NORTH)
    inside = sh.contains_xy(yard, e, n)
    rim = ~sh.contains_xy(yard.buffer(-1.4, join_style="mitre"), e, n)
    entrance = (e < 1282) & (n >= 46) & (n <= 55)
    shed = (e >= 1293) & (e <= 1301) & (n <= 44)
    free = _open(grid, data, roads, at) & inside & ~entrance & ~shed
    fence = free & rim & (grid.height[at] < 3.2)
    stone = free & ~rim & (grid.height[at] < 1.3)

    # Separate pale aggregate from warmer weathered gravel using the
    # neighbourhood's red/blue ratio. Only low gravel returns vote.
    # No exposure, equipment silhouette or fixed cast enters the palette.
    r = grid.bands[0][at].astype("i2")
    b = grid.bands[2][at].astype("i2")
    pale = 10 * (r - b) <= r + b
    i, j = (a - a.min() for a in at)
    votes = np.zeros((i.max() + 1, j.max() + 1), "f")
    votes[i[stone], j[stone]] = np.where(pale[stone], 1, -1)
    light = nd.gaussian_filter(votes, 2, mode="constant")[i, j] > 0
    return _paint(
        data, at, (LIGHT, stone & light), (DARK, stone & ~light), (FENCE, fence)
    )


def finish(grid, data, roads):
    """After grade.join, return bed, shoulder, light gravel, dark gravel, fence counts."""
    return (*_channel(grid, data, roads), *_yard(grid, data, roads))
