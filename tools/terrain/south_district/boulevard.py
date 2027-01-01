"""South Boulevard roofs completed or framed after Clark B22.

All shapes use the approach grid's (664000, 3995000) UTM 11N origin.
See BOULEVARD-ROOFS.md for the separate height and material estimates.
"""

from copy import copy

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate

from . import grounds, recent

ELEMENT, LMG, GARAGE, ROBINDALE = range(63, 67)
BRIGHTLINE = 1458193576
ROB_WAYS = range(1466052756, 1466052762)
EXCLUDE = frozenset((BRIGHTLINE, *ROB_WAYS))


def _free(out, at, roads):
    # Replace earlier bare lots and vegetation only. Keep every road,
    # protected ground feature and already occupied upper floor.
    kind, rise = out[..., 0][at], out[..., 1][at]
    vacant = (kind == 0) | (kind == grounds.LOT) | (kind == grounds.PLANT)
    return vacant & (rise == 0) & ~roads[at]


def _roof(grid, out, roads, footprint, kind, height):
    at, face, e, n = recent.local(grid, footprint)
    accept = _free(out, at, roads)
    if not accept.any():
        return at, accept
    skin = ((face >> 4) == 1).astype("u1")
    if kind == LMG:
        # Two small material patches stand for the dark plant visible
        # above the tilt-up walls. No independently measured plant rise.
        plant = ((abs(e - 164) < 3) & (abs(n + 2941) < 2)) | (
            (abs(e - 139) < 3) & (abs(n + 2959) < 2)
        )
        skin[plant] = 2
    elif kind == GARAGE:
        # Work in the axes of the single construction outline. Two slab
        # levels, an interior incline and exposed stems above the upper lip.
        x, y = e - 4.25, n + 3765.45
        along, across = x + 0.0073 * y, y - 0.0073 * x
        ramp = (abs(along) < 20) & (abs(across) < 3.6)
        end = abs(across) > 25.1
        posts = end & (abs(along - 9.7 * np.rint(along / 9.7)) < 1.0)
        skin[ramp] = 2
        skin[posts] = 3
        height = np.where(ramp, 5.4 + 0.09 * along, height)
        height[posts] = 9.1
    recent.insert(out, at, face, kind, height, skin, accept)
    return at, accept


def _element(grid, out, roads):
    # Reconcile the 2024 base and 2025 roof. The court opens to the NE.
    hotel = sh.Polygon(
        [(16, -1845), (70, -1845), (70, -1830), (31, -1830), (31, -1788), (16, -1788)]
    )
    _roof(grid, out, roads, hotel, ELEMENT, 20.4)
    # Only the observed pool and a narrow coping replace the old lot.
    at, _, e, n = recent.local(grid, sh.box(55.5, -1817.5, 64.5, -1802.5))
    free = _free(out, at, roads)
    water = (abs(e - 60) < 3) & (abs(n + 1810) < 6)
    cells = out[at]
    cells[free & ~water] = [grounds.SLAB, 0, 2, 0]
    cells[free & water] = [grounds.POOL, 0, 0, 0]
    out[at] = cells


def _way(grid, key):
    return translate(grid.ways[key][1], -664000, -3995000)


def _robindale(grid, out, roads):
    # Martin's photo ends at N1140 (local -3860). Its projected lattice
    # covers all six newer buildings. Two northern ways are wholly outside
    # the photo filter. Their fitted rectangles match the full OSM masks.
    north = {1466052756: (-545.73, -3838.13), 1466052757: (-640.27, -3837.60)}
    view = copy(grid)
    collar = (grid.n >= -3860) & (grid.n < -3821) & (grid.e > -721) & (grid.e < -513)
    view.mask_valid = grid.mask_valid | collar
    for key in ROB_WAYS:
        if key in north and key not in grid.ways:
            x, y = north[key]
            roof = rotate(sh.box(x - 31.82, y - 15.165, x + 31.82, y + 15.165), -0.37)
        else:
            roof = _way(grid, key)
        at, accept = _roof(view, out, roads, roof, ROBINDALE, 8.2)
        # Admit only accepted roof taps to emit. The enlarged view never
        # supplies off-sheet terrain, image samples or neighbouring ground.
        grid.mask_valid[at] |= accept


def extend(grid, out, field, roads):
    """Apply once after painted roofs and before approach.emit on each sheet."""
    # B22 predates these buildings. None of their heights come from field.
    if grid.name == "town":
        _element(grid, out, roads)
    elif grid.name == "outlet":
        # Keep the 31 x 19 m NW loading recess open.
        warehouse = sh.Polygon(
            [(119, -2977), (183, -2977), (183, -2924), (150, -2924), (150, -2943), (119, -2943)]
        )
        _roof(grid, out, roads, warehouse, LMG, 13.1)
        _roof(grid, out, roads, _way(grid, BRIGHTLINE), GARAGE, 7.2)
    elif grid.name == "martin":
        _robindale(grid, out, roads)
