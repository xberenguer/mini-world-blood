"""Only the missing south office at Airport Center. See LAS-PARADISE.md."""

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import recent, roofs

# UTM 11N offsets from (664000, 3995000). Three staggered bays with an
# open court. The tree in the court has higher returns than the roof.
OFFICE_C = sh.Polygon(
    [
        (2649, 1430.9),
        (2688.4, 1432),
        (2688.7, 1418.4),
        (2690.8, 1418.5),
        (2691, 1409),
        (2695.5, 1409.1),
        (2695.8, 1399),
        (2655, 1398.1),
        (2654.7, 1412.2),
        (2652.1, 1412.1),
        (2651.8, 1420.5),
        (2649.2, 1420.4),
    ],
    [[(2666, 1419.3), (2678.8, 1419.6), (2679, 1411.1), (2666.2, 1410.8)]],
)


def extend(grid, out, field, roads):
    """Add a complete, unoccupied roof before sheet emission and the LAS fit."""
    if grid.name != "forecourt":
        return
    # A and B already have registered valley roofs. The later LAS fit
    # also owns mapped buildings, even while their district taps are empty.
    site = translate(OFFICE_C, 664000, 3995000)
    if any("building" in tags and site.intersects(p) for tags, p in grid.ways.values()):
        return
    at, face, _, _ = recent.local(grid, OFFICE_C)
    if not grid.inside[at].all() or roads[at].any() or out[at].any():
        return

    # One level membrane. Small B22 variations straddle a rise rounding
    # threshold and would create false steps across the otherwise flat deck.
    z = field.height[at]
    valid = (z >= 5.8) & (z <= 8.3)
    if np.count_nonzero(valid) < 0.95 * z.size:
        return
    deck = np.median(z[valid])
    edge = (face >> 4) == 1
    skin = np.where(edge, 1, 0)
    skin[~edge & valid & (z >= deck + 0.9)] = 2
    recent.insert(out, at, face, roofs.RETAIL, deck, skin)
