"""Oasis RV Resort. Permanent ground and buildings only, see docs/OASISRV.md."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd

from .grounds import CLEARANCE, PLANT
from .roofs import normal

RESORT = 196512273
CLUBHOUSE = 370207420
GROUND, CLUB, BATH_NS, BATH_EW = 50, 51, 52, 53
# Plan codes within kind 50. The last byte describes material coverage,
# never the brightness of an aerial pixel or the occupancy of a space.
PITCH, TANDEM, GREY, BUFF, DECK, FAMILY, ADULT, SPA, GREEN, COMMONS, COURT, LANES, WALK = range(
    1, 14
)
WATER = {428984768: FAMILY, 428984770: ADULT, 1451840359: SPA}

# UTM 11N metres east and north of (664000, 3990000). The western yard
# is already inside the resort way. Only the buff court beyond its wall
# needs an additional outline. Stay inside the curve above Windmill.
EAST_YARD = (
    (97.5, 260.5),
    (133, 258.2),
    (179, 253.7),
    (225, 246.6),
    (230, 244.5),
    (233, 239),
    (234, 231),
    (234, 213),
    (232, 208),
    (227, 205.4),
    (119, 206.1),
    (114, 213.1),
    (109, 215.4),
    (97.5, 216),
)


def _parcel(grid):
    yard = sh.Polygon(np.array(EAST_YARD) + (664000, 3990000))
    inside = grid.mask([grid.ways[RESORT][1], yard]) & grid.inside
    # Include all the private aisles, even the check-in diagonals normally
    # classified as parking. Never use the surface to imply a new route.
    vicinity = sh.box(663910, 3989580, 664270, 3990290)
    # Windmill's mapped centreline ends inside a wider circular turnaround.
    keep = [sh.Point(664102, 3990201).buffer(14)]
    for key, (tags, geom) in grid.ways.items():
        if not geom.intersects(vicinity):
            continue
        road = tags.get("highway")
        if road:
            radius = 12 if road in ("motorway_link", "trunk_link") else CLEARANCE.get(road, 6)
            # Allow for chord error at the rounded ends of a GEOS buffer.
            keep.append(geom.buffer(radius + 0.03, quad_segs=16))
        if tags.get("railway") in ("rail", "tram", "light_rail", "monorail"):
            keep.append(geom.buffer(4))
        if "building" in tags and key != CLUBHOUSE:
            keep.append(geom.buffer(1.3))
        if key not in WATER and (
            tags.get("leisure") in ("swimming_pool", "hot_tub")
            or tags.get("natural") == "water"
            or tags.get("water") == "pool"
        ):
            keep.append(geom.buffer(0.8))
    return inside & ~grid.mask(keep)


def _axis(grid, key, station, across=False):
    """Interpolate the original bends along a monotone run of a mapped road."""
    xy = sh.get_coordinates(grid.ways[key][1]) - (664000, 3990000)
    a, b = xy.T if across else xy.T[::-1]
    if a[0] > a[-1]:
        a, b = a[::-1], b[::-1]
    return np.interp(station, a, b)


def _pads(grid, e, n, plan, detail):
    # Spacing, cross slope and a reference centre measured over whole
    # runs of the repeating pink gravel / pale concrete boundary. Feather
    # each edge over about one half sample before the four-tap reduction.
    def row(mask, along, across, centre, pitch, slope, material=PITCH):
        d = along[mask] - centre - slope * across[mask]
        edge = np.abs(d - pitch * np.rint(d / pitch))
        plan[mask] = material
        detail[mask] = np.rint(255 * np.clip((3.1 - edge) / 1.7, 0, 1)).astype("u1")

    # Caravan, Tangier, Medina, Marrakech and Morocco. The first four
    # fan out north of the service road, below Palmyra.
    west_keys = (428984789, 428984823, 428984817, 428984812, 428984815)
    west = [_axis(grid, k, n) for k in west_keys]
    for i, (x, y, pitch, slope) in enumerate(
        (
            (-48.5, -113.0, 8.75, 0.69),
            (-28.5, -106.5, 8.75, 0.42),
            (-5.5, -115.7, 8.80, -0.59),
            (17.0, -106.6, 8.75, 0.42),
            (40.5, -67.4, 8.85, -0.59),
        )
    ):
        bank = (e < west[i]) & (e >= (west[i - 1] if i else -55))
        row(bank & (n > (-251 if i < 4 else -180)) & (n < 30), n, e - x, y, pitch, slope)
        if i < 4:
            bend = west[i] - _axis(grid, west_keys[i], 95)
            anchor, gap, tilt = (
                (96.3, 8.65, 0.40),
                (91.4, 9.10, 0.44),
                (92.7, 9.20, -0.68),
                (99.5, 9.00, 0.41),
            )[i]
            row(bank & (n >= 30) & (n < 176), n, e - x - bend, anchor, gap, tilt)
    row((n < -251) & (e < west[0]) & (e > -55), n, e + 50.5, -325.5, 8.95, 0.64)
    row((n > 182) & (n < 198) & (e < 46), e, n - 191, 5.4, 8.55, -0.55)

    # Artesian to Palm, including the two outside back-in rows.
    east = [_axis(grid, k, n) for k in (428984779, 428984793, 428984791, 1546451376)]
    for i, (x, y, pitch, slope) in enumerate(
        (
            (130.5, 98.0, 9.05, 0.44),
            (156.0, 7.0, 8.90, -0.59),
            (178.5, -2.7, 9.05, 0.62),
            (201.0, 6.2, 8.75, -0.60),
            (224.5, -5.3, 9.00, 0.62),
        )
    ):
        bank = (e > (east[i - 1] if i else 118)) & (e < (east[i] if i < 4 else 232))
        row(bank & (n > (-179 if i else 43)) & (n < 169), n, e - x, y, pitch, slope)
    row((n > 170) & (n < 186) & (e > 136) & (e < 215), e, n - 179.5, 178.7, 8.75, -0.21)

    # Cross rows behind the garden. Leave both sides of Dune clear.
    for y, x, pitch, slope in (
        (-100, 97.7, 8.95, 0.70),
        (-123.5, 98.35, 8.80, -0.48),
        (-146.5, 98.1, 8.65, 0.55),
        (-168.5, 99.2, 8.65, -0.51),
    ):
        row((e > 54) & (e < 146) & (abs(n - y) < 10), e, n - y, x, pitch, slope)
    row((e > 32) & (e < 229) & (n < -181) & (n > -199), e, n + 190, 134.6, 8.85, -0.26)

    # Southern tandem banks end along Haboob. Jerboa divides the two
    # smaller irregular runs in the southeast return.
    haboob = _axis(grid, 428984813, e, True)
    jerboa = _axis(grid, 428984809, e, True)
    south = (e > -39) & (e < 219) & (n < -252) & (n > -377)
    for y, x, pitch, slope in (
        (-267.5, 43.1, 8.80, -0.54),
        (-299.5, 44.8, 8.70, 0.57),
        (-330.5, 37.9, 8.75, 0.60),
        (-362, 47.2, 8.75, 0.56),
    ):
        row(south & (n > haboob) & (abs(n - y) < 15), e, n - y, x, pitch, slope, TANDEM)
    row(south & (n < haboob) & (n > jerboa), n, e - 174.5, -335.6, 8.1, -0.26, TANDEM)
    row(south & (n < jerboa), e, n + 348, 202, 8.35, -0.35, TANDEM)
    row((e > 219) & (e < 234) & (n < -252) & (n > -377), n, e - 228.5, -311.8, 8.45, 0.28)
    row((n < -378) & (n > -392) & (e > -36) & (e < 228), e, n + 386.5, 44.8, 8.75, -0.54)


def _grounds(grid, at, e, n, plan, detail):
    def cover(mask, material):
        plan[mask] = material
        detail[mask] = 0

    plan[:] = PITCH
    _pads(grid, e, n, plan, detail)
    # Two open storage surfaces north of the entry, one beyond the commons.
    cover((n >= 198) & (e < 97.5), GREY)
    cover((n >= 205) & (e >= 97.5), BUFF)
    cover((n > -247) & (n < -203) & (e >= 128) & (e < 231), BUFF)
    cover((n > -247) & (n < -203) & (e > 30) & (e < 128), COMMONS)
    # Two neighbouring courts and the two short groups of parallel lanes.
    # The markings are fractional, as a full tap is far wider than a line.
    for centre in (95.1, 107.2):
        x, y = abs(e - centre), abs(n + 234.3)
        court = (x < 4.6) & (y < 8.8)
        cover(court, COURT)
        line = np.minimum(abs(x[court] - 3.5), abs(y[court] - 7))
        line = np.minimum(line, np.where(y[court] < 7, x[court], 9))
        detail[court] = np.rint(255 * np.maximum(0, 1 - line / 1.1)).astype("u1")
    for centre in (91, 106.6):
        x = e - centre
        lane = (abs(x) < 5.2) & (n > -223) & (n < -205.7)
        cover(lane, LANES)
        offset = abs(x[lane] - 3.4 * np.rint(x[lane] / 3.4))
        detail[lane] = np.rint(255 * np.maximum(0, 1 - offset / 1.6)).astype("u1")
        if centre > 100:
            inset = (abs(n[lane] + 214) < 3.2) & (offset < 0.65)
            patches = np.flatnonzero(lane)[inset]
            cover(patches, GREEN)

    # Putting strip, arrival islands and the loop around the clubhouse.
    green = sh.Polygon(
        [
            (33, 36),
            (33, 109),
            (38, 134),
            (54, 166),
            (48, 178),
            (44, 192),
            (62, 196),
            (86, 194),
            (91, 179),
            (96, 154),
            (80, 132),
            (62, 112),
            (62, 55),
            (57, 43),
        ]
    )
    cover((e > 59) & (e < 119) & (n > 34) & (n < 158), COMMONS)
    cover(sh.contains_xy(green, e, n), GREEN)
    cover((e > 62) & (e < 72) & (n > 54) & (n < 115), WALK)
    cover((e > 57) & (e < 143) & (n > -94) & (n < 41 - abs(e - 101) * 0.32), WALK)
    garden = sh.Polygon(
        [
            (63, 5),
            (81, 20),
            (95, 29),
            (109, 29),
            (128, 13),
            (134, -13),
            (132, -41),
            (126, -60),
            (131, -73),
            (124, -87),
            (113, -90),
            (74, -88),
            (62, -78),
            (63, -35),
            (86, -34),
            (88, -18),
            (63, -15),
        ]
    )
    cover(sh.contains_xy(garden, e, n), GREEN)
    cover((e > 62) & (e < 85) & (n > -36) & (n < -21), COMMONS)
    cover((e > 91) & (e < 116) & (n > -35) & (n < -4), DECK)
    cover((e > 113) & (e < 122) & (n > -53) & (n < -16), DECK)
    cover((e > 105) & (e < 118) & (n > -54) & (n < -44), DECK)
    pools = [(grid.ways[key][1], code) for key, code in WATER.items()]
    cover(grid.mask(p.buffer(4.9) for p, _ in pools)[at], DECK)
    wet = grid.draw(pools)[at]
    water = wet != 0
    cover(water, wet[water])
    # Only the western entrance of the family basin grades into sand.
    entry = (wet == FAMILY) & (n < -35)
    detail[entry] = np.rint(255 * np.clip((104 - e[entry]) / 5, 0, 1)).astype("u1")


def _plants(field, at, out):
    # Match the common NIR foliage vote, on just the occupied subwindow.
    rows, cols = at
    top, left = max(0, rows.min() - 1), max(0, cols.min() - 1)
    box = np.s_[top : rows.max() + 2, left : cols.max() + 2]
    r, g, b, ir, h = (a[box] for a in (field.red, field.green, field.blue, field.nir, field.height))
    green = (ir > r * 1.33) & (ir >= r + 27) & (g > b + 5) & (r < 160) & (h < 15) & (g >= r - 14)
    vote = nd.uniform_filter(green.astype("f"), 3)[rows - top, cols - left]
    plan = out[:, 2]
    growth = (vote > 0.44) & ~np.isin(plan, (FAMILY, ADULT, SPA, COURT, LANES))
    # Keep the low green carpet distinct from the trees above it.
    height = field.height[at]
    growth &= (plan != GREEN) | (height >= 1.5)
    out[growth, 0] = PLANT
    out[growth, 2] = np.clip(np.rint(height[growth]), 0, 14).astype("u1")
    out[growth, 3] = 0


def _clubhouse(grid, base, inside):
    # The shared building solver owns the footprint, rise and wall normals.
    footprint = grid.mask([grid.ways[CLUBHOUSE][1]])
    take = footprint & inside & (base[..., 0] == CLUB) & (base[..., 1] > 0)
    e, n = grid.coords(take)
    surface = np.zeros(e.shape, "u1")
    for west, south, east, north in (
        (67, -12, 79, 1),
        (75, -3, 88, 1),
        (85.5, -3, 88, 6),
        (85.5, 2.5, 114.5, 8.8),
        (74.7, -25, 85.8, -18.7),
    ):
        surface[(e > west) & (e < east) & (n > south) & (n < north)] = 1
    for x, y in (
        (69.8, -8.9),
        (75, -8.2),
        (86.4, -0.2),
        (90.8, 5.7),
        (96.2, 6.5),
        (108, 4.4),
        (112.2, 6.3),
    ):
        surface[(surface == 1) & ((e - x) ** 2 + (n - y) ** 2 < 1.45**2)] = 2
    surface[(e > 96) & (e < 102) & (n > 18) & (n < 24)] = 3
    base[..., 2][take] = surface
    return footprint


def _baths(field, at, e, n, out):
    for x, y, kind in (
        (-30, 99, BATH_NS),
        (-5, -182, BATH_NS),
        (156, -122, BATH_NS),
        (197, 109, BATH_NS),
        (22, -326, BATH_EW),
    ):
        across, along = e - x, n - y
        if kind == BATH_EW:
            across, along = along, across
        hit = (abs(across) < 2.5) & (abs(along) < 8.5)
        rows, cols = at[0][hit], at[1][hit]
        z = field.height[rows, cols]
        good = z[(z >= 2.5) & (z <= 4.6)]
        if good.size < max(8, z.size * 0.5):
            continue
        # Compact local footprint for the same edge normals as the main roof.
        rows, cols = rows - rows.min() + 6, cols - cols.min() + 6
        box = np.zeros((rows.max() + 7, cols.max() + 7), bool)
        box[rows, cols] = True
        axis, edge = normal(box)
        depth = np.minimum(15, np.rint(edge[rows, cols])).astype("i")
        cross = abs(across[hit])
        out[hit, 0] = kind
        out[hit, 1] = round(float(np.median(good)) * 0.55)
        out[hit, 2] = np.where(cross < 0.85, 1, np.where(cross > 1.8, 2, 0))
        out[hit, 3] = axis[rows, cols] | (depth << 4)


def apply(grid, base, field):
    """Add the Silver supplement in place after raised surfaces and Dewey."""
    if grid.name != "silver" or RESORT not in grid.ways:
        return
    inside = _parcel(grid)
    club = _clubhouse(grid, base, inside)
    at = np.nonzero(inside & ~club & (base[..., 0] == 0))
    if not at[0].size:
        return
    e, n = grid.coords(at)
    out = np.zeros((e.size, 4), "u1")
    out[:, 0] = GROUND
    _grounds(grid, at, e, n, out[:, 2], out[:, 3])
    _plants(field, at, out)
    _baths(field, at, e, n, out)
    base[at] = out
