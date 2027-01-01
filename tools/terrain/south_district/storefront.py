"""Bass Pro's south porch and east return. See docs/BASSFORECOURT.md."""

import numpy as np
from scipy import ndimage as nd

from . import grounds, roofs
from .grid import world

# STORE subtypes. The measured rises bypass the older gable minimum in
# both projections. The last five are flat and keep the night field.
AWNING, PEAK, CAP, RETURN, STRIP = range(20, 25)
WATER, STONE, DECK, RAIL, LANDING = range(25, 30)


def _roofs(out, e, n, z, free):
    kind, rise, skin, detail = np.moveaxis(out, -1, 0)
    store = free & (kind == roofs.STORE)
    # The low projecting roof steps down in front of all three sign
    # gables. Its middle pitch continues just beyond the mapped eave.
    middle = np.abs(e + 254.7) < 6.4
    nose = middle & (n >= -65.9) & (n < -64.5) & (z >= 3.6) & (z < 6.1)
    lip = store & (n >= -65) & (n < -59.2) & (e > -282.5) & (e < -231)
    nose &= free & ((kind == 0) | (kind == grounds.PROMENADE))
    lip |= nose
    kind[lip] = roofs.STORE
    skin[lip] = AWNING
    skin[lip & middle] = PEAK
    # Exclude tall palm returns along the two outside corners.
    rise[lip] = 2
    rise[lip & middle & (z >= 4.55) & (z <= 6.1)] = 3
    detail[nose] = 16

    # Two compact, high masonry returns inside the old stone trim.
    stacks = (np.abs(e + 266.6) < 1.5) | (np.abs(e + 242.6) < 1.5)
    caps = store & stacks & (np.abs(n + 52.2) < 1.9) & (z >= 15.6) & (z < 17.2)
    skin[caps] = CAP
    rise[caps] = np.rint(z[caps] * 0.55)

    # A small cross pitch at the east service drive. Its high near-IR
    # signal also occurs on the metal roof inside the OSM footprint.
    gable = (e > -226) & (e < -216) & (n > 21) & (n < 31) & (z >= 6) & (z < 10.4)
    gable &= free & (store | (kind == 0) | (kind == grounds.PLANT))
    if gable.any():
        normal, edge = roofs.normal(gable)
        face = normal[gable] | (np.rint(edge[gable]).astype(int) << 4)
        kind[gable] = roofs.STORE
        rise[gable] = np.rint(z[gable] * 0.55)
        skin[gable] = RETURN
        detail[gable] = face

    # Narrow dark relief between the two vents. No lettering inferred.
    strip = store & (np.abs(e + 188.9) < 0.85) & (n > -34) & (n < -15)
    skin[strip] = STRIP
    rise[strip] = 6


def _walk(out, e, n, z, green, nir, free):
    kind, rise, _, _ = np.moveaxis(out, -1, 0)
    bare = (kind == 0) | (kind == grounds.PROMENADE) | (kind == grounds.PAVED)
    clear = free & bare & (rise == 0)
    # The pale crescent under the east roof is dry stone. Follow its
    # bowed outer boundary and keep the palms and pink walk outside it.
    south = np.interp(e, [-224, -216, -205, -197, -188], [-56, -61, -65, -66, -61])
    dry = clear & (e > -224) & (e < -188) & (n > south) & (n < -52.7)
    out[dry & (green > 186) & (z < 1.2)] = (roofs.STORE, 0, STONE, 1)

    # Restrict the two rock pools to low, near-IR-dark samples in the
    # surveyed depressions. Keep mapped foliage and the open path intact.
    west = (e > -281) & (e < -258.5) & (n > -72.4) & (n < -66.2)
    east = (e > -250.7) & (e < -237.5) & (n > -73) & (n < -67)
    pool = clear & (west | east) & (z < -0.1) & (nir < 122)
    rim = nd.binary_dilation(pool) & clear & ~pool & (z < 1.2) & (n < -65)
    out[rim] = (roofs.STORE, 0, STONE, 0)
    out[pool] = (roofs.STORE, 0, WATER, 0)

    # Deck and transition to the walk are too low for one whole rise.
    # A narrow edge tone carries the rail without blocking the shopper.
    across = np.abs(e + 254.7)
    bridge = clear & (across < 4.1) & (n > -76.1) & (n < -66) & (z < 1.7)
    out[bridge] = (roofs.STORE, 0, DECK, 0)
    out[bridge & (across >= 3.1)] = (roofs.STORE, 0, RAIL, 0)
    out[bridge & (n < -74.1)] = (roofs.STORE, 0, LANDING, 0)


def finish(grid, out, field, roads):
    """Apply once after the silver base, pavilion and RV pass."""
    if grid.name != "silver" or 196508094 not in grid.ways:
        return
    # Keep temporary arrays local. The SilverSite lodge ends at world
    # half-column 5521. Its receiver and visitor masks stay independent.
    x, y = world([663715, 663715, 663816, 663816], [3989920, 3990034, 3989920, 3990034])
    left = max(0, 5522 - grid.left * 2, int(2 * (x.min() - grid.left)) - 2)
    top = max(0, int(2 * (y.min() - grid.top)) - 2)
    right = int(2 * (x.max() - grid.left)) + 4
    bottom = int(2 * (y.max() - grid.top)) + 4
    if right <= left or bottom <= top:
        return
    box = np.s_[top:bottom, left:right]
    e, n = grid.coords(box)
    free = grid.inside[box] & ~roads[box]
    z = field.height[box]
    _roofs(out[box], e, n, z, free)
    _walk(out[box], e, n, z, field.green[box], field.nir[box], free)
