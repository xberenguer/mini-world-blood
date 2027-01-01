"""Davis Memorial Park ground cover on the independent eastern survey."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd

from . import grounds

LAWN, CANOPY = 58, 59


def _reserve(grid):
    # Extra clearances measured in UTM 11N. The road buffers miss the
    # turning head on 441991827, the circular walk and three short paths.
    # Leave the northwest funeral home and parking, south outbuildings
    # and service court untouched even where there is no building ring.
    circle = sh.Point(669465.2, 3994135.9)
    return grid.mask(
        [
            sh.box(669429, 3994250, 669540, 3994346),
            sh.box(669425, 3993936, 669472, 3993954),
            sh.box(669536, 3993936, 669555, 3993960),
            sh.box(669562, 3993936, 669688, 3993969),
            sh.Point(669641, 3994059).buffer(13.5),
            circle.buffer(5.8).difference(circle.buffer(2.3)),
            sh.LineString([(669465, 3994140), (669465, 3994158)]).buffer(1.8),
            sh.LineString([(669515, 3994095), (669549, 3994096)]).buffer(1.6),
            sh.LineString([(669428, 3994056), (669459, 3994057)]).buffer(1.6),
        ]
    )


def finish(grid, out, field, blocked, buildings):
    """Add measured ground taps only. Leave all other layers in place."""
    if grid.name != "davis":
        return
    tags, park = grid.ways.get(27750945, ({}, None))
    if tags.get("landuse") != "cemetery" or park is None or not park.area:
        return

    e, n = grid.e, grid.n
    h = field.height
    r, g, b, ir = field.red, field.green, field.blue, field.nir
    free = grid.inside & ~blocked & ~buildings & ~out.any(axis=-1)
    garden = free & grid.mask([park]) & ~_reserve(grid)

    def fraction(mask, size=3):
        return nd.uniform_filter(mask.astype("f"), size, mode="constant")

    # Only an elevated cluster coincident with vegetation can form a
    # crown. A dark patch beside a tree has no height evidence of its own.
    leaf = (ir > 1.18 * r) & (ir > r + 20)
    tall = (h >= 2.5) & (h <= 18)
    foliage = fraction(leaf & (ir > 1.4 * r)) > 0.3
    crowns = garden & tall & (ir > r) & (fraction(tall) > 0.28) & foliage
    out[crowns] = [CANOPY, 0, 0, 0]
    out[..., 2][crowns] = np.floor(h[crowns] + 0.5).astype("u1")

    # Bridge small gaps between adjacent grass observations. Vote on
    # vigour over a wider patch of exposed low turf to suppress shadows.
    low = (h > -1) & (h < 2.5)
    grass = leaf & (g > b + 6)
    support = fraction(grass)
    lawn = garden & low & (ir > r) & ((grass & (support > 0.3)) | (support > 0.65))
    exposed = lawn & grass & (ir > 160) & (r > 45)
    samples = np.rint(81 * fraction(exposed, 9))
    green = np.rint(81 * fraction(exposed & (ir > 2 * r), 9))
    out[lawn] = [LAWN, 0, 0, 0]
    out[..., 2][lawn & (samples >= 10) & (2 * green > samples)] = 1

    # Only the open southeast strip between the garden and service way
    # 816382367. Keep clear of the newer work front on Patrick Lane.
    strip = (e > 5687) & (e < 5780) & (n > -1026) & (n < -810)
    soil = (r > 185) & (r > b + 23) & (ir < 1.08 * r)
    bare = free & strip & ~grid.mask([park.buffer(2)]) & (np.abs(h) < 1.4)
    out[bare & (fraction(soil, 5) > 0.75)] = [grounds.SAND, 0, 2, 0]
