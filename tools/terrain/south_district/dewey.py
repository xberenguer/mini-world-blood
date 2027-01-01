"""West aviation campus, opened after both the 2022 and 2024 surveys.

Rounded *filed* elevations in feet above grade. Positions are UTM 11N
metres minus (664000, 3995000), reconciled with the September 2025
construction view. These are massing envelopes, not as-built dimensions.
See SOUTH-DISTRICT.md for dates and cases. No structures from proposals
elsewhere or temporary construction equipment belong in this list.
"""

import numpy as np
from shapely import Polygon
from shapely.affinity import translate

from .grounds import APRON
from .roofs import HANGAR, TERMINAL, normal

# Entries in ascending order of relief so that a higher step owns a join.
# 15 pale membrane, 16 blue-grey metal, 17 blue-grey stepped masonry,
# 18 glazed arrival. Omit the small uncertain entrance cover and poles.
PARTS = (
    # Signature / CBP. FAA 2024-AWP-5055 through 5073-NRA.
    (TERMINAL, 17, 17, [(705, 58), (713, 58), (713, 66), (705, 66)]),
    (TERMINAL, 17, 17, [(708, 90), (716, 90), (716, 95), (708, 95)]),
    (
        TERMINAL,
        22,
        17,
        [
            (701, 66),
            (710, 66),
            (710, 59),
            (724, 60),
            (724, 66),
            (729, 66),
            (729, 83),
            (724, 83),
            (724, 92),
            (704, 92),
            (704, 83),
            (701, 83),
        ],
    ),
    (TERMINAL, 28, 17, [(703, 66), (724, 66), (730, 76), (703, 76)]),
    # EJM hangar, with a low strip on the west. FAA 5025 through 5032.
    (HANGAR, 21, 15, [(707, 7), (716, 7), (716, 43), (707, 43)]),
    (HANGAR, 44, 15, [(715, 0), (765, 1), (764, 52), (758, 52), (758, 44), (715, 43)]),
    # NetJets. The terminal spans the north end of the high bay. FAA
    # 5043 through 5053. The 8 ft outlier does not represent a roof.
    (TERMINAL, 20, 18, [(742, -43), (751, -55), (769, -54), (769, -28), (748, -30)]),
    (TERMINAL, 33, 18, [(764, -55), (785, -54), (784, -22), (769, -22), (764, -28)]),
    (TERMINAL, 38, 18, [(784, -55), (802, -54), (801, -48), (784, -48)]),
    (TERMINAL, 42, 18, [(784, -54), (798, -54), (799, -23), (784, -22)]),
    (HANGAR, 32, 16, [(745, -100), (754, -99), (753, -54), (744, -55)]),
    (HANGAR, 49, 16, [(755, -140), (797, -146), (800, -146), (797, -54), (751, -55)]),
)
# Height of the superseded volumes in the registered SUN1 base.
FORMER = ((172577645, 5), (172577647, 4), (172577648, 8))


def campus(grid, out):
    if grid.name not in ("bay", "corridor"):
        return
    former = []
    for key, rise in FORMER:
        if key not in grid.ways:
            continue
        outline = grid.ways[key][1]
        # Include both the displaced older roof and the area underneath.
        # One grade cell of margin lets the new surface retire the caster.
        top = translate(outline, 1.263 * rise, 1.355 * rise)
        former.append(outline.union(top).convex_hull.buffer(6.1))
    apron = grid.mask(former)
    vacant = (out[..., 1] == 0) & apron
    out[vacant] = [APRON, 0, 1, 255]
    if grid.name != "bay":
        return
    for kind, ft, material, points in PARTS:
        p = translate(Polygon(points), 664000, 3995000)
        hit = grid.mask([p])
        v, u = np.nonzero(hit)
        box = np.s_[v.min() - 4 : v.max() + 5, u.min() - 4 : u.max() + 5]
        region, footprint = out[box], hit[box]
        direction, depth = normal(footprint)
        rise = round(0.55 * ft * 0.3048)
        face = direction | (np.minimum(15, np.rint(depth)).astype("i") << 4)
        region[footprint] = [kind, rise, material, 0]
        region[..., 3][footprint] = face[footprint]
