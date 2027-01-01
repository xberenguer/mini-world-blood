"""Silverton frontage from Valley View to the freeway, in local metres."""

import numpy as np
from scipy import ndimage as nd
from shapely import LineString, Polygon, box
from shapely.affinity import translate

from .grounds import ISLAND, LOT, PAVED, PLANT, RETAIN, SAND, SERVICE, SLAB, WORK


def finish(grid, out, field, roads, buildings):
    e, n = grid.e, grid.n
    k, rise, row, facet = np.moveaxis(out, -1, 0)
    # Re-open only the reviewed grading within the broader redevelopment
    # exclusion. Use the original road, pool and rail guards throughout.
    free = ~roads & ~buildings & (rise == 0) & (k != RETAIN)
    shrub = k == PLANT

    def shape(geom):
        return grid.mask([translate(geom, 664000, 3990000)])

    def stamp(geom, kind, plan=0):
        at = shape(geom) & free & ~shrub
        out[at] = [kind, 0, plan, 0]

    # Existing curved Dean Martin bends and separate Camero elbow. These
    # outlines sit inside the road margins, preserving the native lanes.
    west = Polygon(
        [
            (-935, -216),
            (-796, -214),
            (-790, -258),
            (-779, -299),
            (-751, -338),
            (-733, -354),
            (-774, -388),
            (-939, -388),
        ]
    )
    east = Polygon(
        [
            (-740, -221),
            (-673, -235),
            (-478, -233),
            (-390, -217),
            (-370, -228),
            (-368, -370),
            (-390, -408),
            (-447, -380),
            (-490, -372),
            (-624, -370),
            (-664, -356),
            (-697, -335),
            (-723, -303),
            (-738, -266),
        ]
    )
    stamp(west, SAND, 1)
    stamp(east, SAND, 2)
    stamp(
        Polygon(
            [
                (-461, -248),
                (-425, -235),
                (-404, -245),
                (-403, -323),
                (-431, -308),
                (-446, -277),
            ]
        ),
        ISLAND,
        0,
    )
    stamp(LineString([(-490, -236), (-504, -256), (-506, -293)]).buffer(5.0), WORK, 0)
    stamp(box(-355, -482, -157, -398), SAND, 1)
    # East of Hyatt, the vacant ground ends at the tree strip. The short
    # double bank shares the aisle with the hotel and stops above the bend.
    stamp(box(-241, -388, -169, -338), ISLAND, 1)
    stamp(box(-273, -382, -244, -338), LOT, 10)
    divider = shape(box(-244, -387, -240, -338)) & free
    out[divider] = [PLANT, 0, 3, 0]
    stamp(box(-962, 207, -881, 404), SAND, 2)

    # The northeast contractor yard, open slab and gravel shoulders on
    # the ramp. Diagonal strips are changes of aggregate, not trailers.
    yard = Polygon(
        [
            (-500, 279),
            (-478, 315),
            (-462, 394),
            (-427, 425),
            (-391, 464),
            (-369, 520),
            (-366, 549),
            (-244, 549),
            (-257, 473),
            (-281, 399),
            (-312, 353),
            (-368, 306),
            (-414, 285),
            (-480, 251),
        ]
    )
    stamp(yard, WORK, 5)
    for a, b in [
        ((-412, 400), (-338, 461)),
        ((-408, 375), (-345, 428)),
        ((-398, 355), (-335, 405)),
        ((-376, 341), (-325, 381)),
    ]:
        stamp(LineString([a, b]).buffer(4, cap_style="flat"), SERVICE, 1)
    # Preserve the parcel edge west of I-15. Omit the sloped bridge deck.
    wedge = Polygon(
        [
            (-347, 234),
            (-263, 271),
            (-220, 276),
            (-170, 281),
            (-165, 251),
            (-227, 254),
            (-284, 248),
        ]
    )
    stamp(wedge, ISLAND, 1)
    stamp(
        Polygon(
            [
                (-337, 190),
                (-271, 219),
                (-226, 223),
                (-157, 213),
                (-160, 188),
                (-233, 207),
                (-279, 204),
            ]
        ),
        SAND,
        2,
    )

    # The formerly occupied square has a 3-tap registered extrusion in
    # SUN1. Replace its precise grade and projected outline with slab.
    # Keep the exception local to this former footprint and its extrusion.
    old = grid.mask([grid.ways[1266403165][1].buffer(1.45)])
    projected = old.copy()
    for i in range(1, 4):
        projected[:-i] |= old[i:]
    out[projected & ~roads & (rise == 0)] = [SLAB, 0, 2, 255]

    # The two blocks to the south retain worn stall paint. Shorter gravel
    # strips, islands and curved end caps register independently of cars.
    lane = free & (k == LOT) & ((row == 2) | (row == 3))
    facet[lane & (facet == 0)] = 2
    strip = free & (e > -585) & (e < -375) & (n < -181.8) & (n > -189.2) & ~shrub
    out[strip] = [ISLAND, 0, 0, 0]
    stamp(
        Polygon(
            [
                (-683, -76),
                (-638, -76),
                (-629, -85),
                (-632, -137),
                (-639, -170),
                (-666, -148),
                (-681, -117),
            ]
        ),
        PAVED,
    )
    # The small curved pad beside Chevron remains unbuilt. No extra
    # shop on the empty pad or tenant claim for the low L near the deck.
    stamp(
        Polygon(
            [
                (-839, -189),
                (-839, -167),
                (-832, -146),
                (-822, -137),
                (-796, -136),
                (-793, -181),
                (-802, -186),
            ]
        ),
        SAND,
        2,
    )
    # Let clustered NIR detections retain the trees around the margins.
    r, g, b, ir = field.red, field.green, field.blue, field.nir
    leaf = (r < 163) & (g > b + 5) & (g >= r - 14) & (ir > r * 1.33) & (ir > r + 27)
    margin = (
        free
        & ((k == SAND) | (k == ISLAND) | (k == LOT) | (k == PAVED))
        & (field.height < 15)
    )
    plant = margin & (nd.uniform_filter(leaf.astype("f"), 3) > 0.43)
    out[plant] = [PLANT, 0, 0, 0]
    row[plant] = np.clip(np.rint(field.height[plant]), 0, 14).astype("u1")
