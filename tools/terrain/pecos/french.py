"""Doris French Elementary and five individual courts west of Pecos."""

import numpy as np
import shapely as sh
from shapely.affinity import translate

from ..south_district.roofs import normal
from .grid import EAST, NORTH

YARD, BLACKTOP, SHADE, ANNEX, APRON, COURT = range(94, 100)
SCHOOL = 27854283
# Half-width and half-length of the outer paving, measured separately
# from the OSM playing lines. Only the north half of the last pad is clear.
PADS = {
    1087966191: (7.6, 16.3),
    1443262612: (7.5, 16.1),
    1443262614: (8.4, 16.5),
    1442425538: (6.0, 11.6),
    1443262613: (7.6, 15.6),
}


def _ink(distance, amount):
    # Integrate thin lines across a half-sample. Keep the stronger of
    # crossing strokes so a painted corner cannot turn into a bright dot.
    return np.rint(amount * np.maximum(0, 1 - abs(distance) / 1.15))


def _basketball(cells, paved, e, n):
    # Two independent pairs, each slightly rotated from UTM north.
    for east, north in (
        (-427.4, 803.3),
        (-408.7, 803.9),
        (-302.6, 925.4),
        (-284.5, 925.9),
    ):
        x = abs(e - east + 0.03 * (n - north))
        y = abs(n - north - 0.03 * (e - east))
        hit = paved & (x < 8.6) & (y < 12.1)
        x, y = x[hit], y[hit]
        rim = abs(np.maximum(x - 7.65, y - 11.15))
        mid = np.minimum(y, abs(np.hypot(x, y) - 1.85))
        key = np.minimum(
            abs(np.hypot(x, y - 5.65) - 1.75), np.where(y > 5.65, abs(x - 1.75), 100)
        )
        cells[hit, 2] = 1
        cells[hit, 3] = _ink(np.minimum(rim, np.minimum(mid, key)), 20)


def _tennis(cells, free, e, n, key, geom):
    # The tilted blue court runs almost east-west. Get both axes and
    # the marked dimensions from each individual pitch.
    points = np.asarray(geom.exterior.coords)
    axes = np.diff(points, axis=0)
    lengths = np.linalg.norm(axes, axis=1)
    ux, uy = axes[lengths.argmax()] / lengths.max()
    if uy < 0:
        ux, uy = -ux, -uy
    de, dn = e - (geom.centroid.x - EAST), n - (geom.centroid.y - NORTH)
    x = abs(uy * de - ux * dn)
    along = ux * de + uy * dn
    y = abs(along)
    w, h = lengths.min() / 2, lengths.max() / 2
    a, b = PADS[key]
    pad = free & (x < a) & (y < b)
    if key == 1443262613:
        pad &= along > 0.8
    if key == 1443262612:
        pad &= x + along < 21  # clipped north corners
    inside = pad & (x <= w) & (y <= h)
    blue = key in (1087966191, 1443262613)
    cells[pad] = (APRON, 0, int(key == 1087966191), 0)
    cells[inside] = (COURT, 0, 2 if key == 1442425538 else int(blue), 0)
    # Service boxes are too indistinct to resolve on the short pad.
    dist = abs(np.maximum(x - w, y - h))
    if key not in (1442425538, 1443262612):
        service = np.where(x <= 4.1, abs(y - 6.4), 100)
        centre = np.where(y <= 6.4, x, 100)
        dist = np.minimum(dist, np.minimum(service, centre))
    if key == 1443262612:
        overlay = inside & (x < 3.1) & (y < 6.65)
        cells[overlay, 2] = np.where(y[overlay] < 2.1, 4, 3)
        dist = np.minimum(dist, abs(np.maximum(x - 3.1, y - 6.65)))
        dist[overlay] = np.minimum(dist[overlay], abs(y[overlay] - 2.1))
    if key == 1443262614:
        cells[pad & (abs(along - 9.1) < 1.85) & (x > 3.0)] = (COURT, 0, 3, 0)
    cells[pad, 3] = _ink(dist[pad], 11 if key == 1442425538 else 19)


def _roofs(cells, at, free, e, n, z, blue):
    # Centre, half-axes and kind. The three pale strips are separate
    # from both mapped buildings and from one another.
    for east, north, w, h, kind in (
        (-382.2, 810.0, 9.7, 6.9, SHADE),
        (-262.5, 921.4, 8.75, 6.2, SHADE),
        (-320.0, 941.4, 5.1, 6.95, SHADE),
        (-358.8, 840.1, 4.1, 18.1, ANNEX),
        (-356.3, 805.2, 4.0, 9.1, ANNEX),
        (-376.7, 793.8, 9.25, 3.85, ANNEX),
    ):
        x = abs(e - east + 0.03 * (n - north))
        y = abs(n - north - 0.03 * (e - east))
        depth = np.minimum(w - x, h - y)
        footprint = depth > 0
        hit = footprint & free
        if not hit.any():
            continue
        good = footprint & (z > 3.0) & (z < 7.5)
        if good.sum() < 0.55 * footprint.sum():
            continue
        skin = 0
        if kind == SHADE:
            if blue[footprint].mean() < 0.65:
                continue
            # Blue fabric climbs from all four sides to a short ridge.
            # Quantize the profile once, without copying speckled returns.
            low, high = np.percentile(z[good], [12, 80])
            fraction = np.minimum(1, depth[hit] / min(w, h))
            metres = low + (high - low) * fraction
            skin = (fraction > 0.78).astype("u1")
        else:
            metres = np.median(z[good])
        i, j = (axis[footprint] for axis in at)
        i, j = i - i.min() + 6, j - j.min() + 6
        mask = np.zeros((i.max() + 7, j.max() + 7), bool)
        mask[i, j] = True
        face, edge = normal(mask)
        packed = face[i, j] | (np.rint(edge[i, j]).clip(1, 15).astype(int) << 4)
        cells[hit, 0] = kind
        cells[hit, 1] = np.rint(metres * 0.55)
        cells[hit, 2] = skin
        cells[hit, 3] = packed[free[footprint]]


def _school(grid, cells, at, free, e, n, z):
    def inside(points):
        return sh.contains_xy(sh.Polygon(points), e, n)

    # Retain the registered school and south hall even on an empty plan.
    for key in (495186887, 495186888):
        if key in grid.ways:
            free &= ~sh.contains_xy(translate(grid.ways[key][1], -EAST, -NORTH), e, n)
    r, g, b, ir = grid.bands[:, at[0], at[1]].astype("i2")
    grade = free & (z < 1.5)
    field = grade & inside(
        [
            (-353, 793),
            (-353, 842),
            (-333, 843),
            (-331, 868),
            (-313, 891),
            (-297, 900),
            (-279, 904),
            (-251, 911),
            (-251, 800),
            (-283, 793),
        ]
    )
    # Estimate wear from vegetation response only. Neither the dark
    # patches under the trees nor the exposure become material values.
    worn = 100 * (ir - r) < 22 * (ir + r)
    bare = 100 * (ir - r) < 13 * (ir + r)
    cells[field, 0] = YARD
    cells[field, 2] = np.where(bare[field], 2, worn[field])
    south = inside(
        [(-439, 787), (-439, 818), (-392, 820), (-390, 821), (-365, 821), (-364, 790)]
    )
    north = inside([(-313, 913), (-314, 943), (-254, 945), (-253, 915)])
    paved = grade & (south | north) & ~field
    cells[paved] = (BLACKTOP, 0, 0, 0)
    _basketball(cells, paved, e, n)
    _roofs(cells, at, free, e, n, z, (b - r > 25) & (b - g > 14))


def finish(grid, data, roads):
    """Fill open plan samples before generic grade. Return the count written."""
    sites = [grid.ways[key][1].buffer(6) for key in PADS if key in grid.ways]
    if SCHOOL in grid.ways:
        sites.append(grid.ways[SCHOOL][1])
    if not sites:
        return 0
    at = np.nonzero(grid.mask(sites))
    cells = data[at]
    free = ~cells.any(axis=1) & grid.valid[at] & ~roads[at]
    if not free.any():
        return 0
    e, n, z = grid.e[at], grid.n[at], grid.height[at]
    if SCHOOL in grid.ways:
        _school(grid, cells, at, free, e, n, z)
    for key in PADS:
        if key in grid.ways:
            _tennis(cells, free & (z < 1.5), e, n, key, grid.ways[key][1])
    hit = free & (cells[:, 0] != 0)
    data[at[0][hit], at[1][hit]] = cells[hit]
    return int(hit.sum())
