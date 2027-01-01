"""Mandalay podium and hall finishes. Local UTM 11N metres, no cast shade."""

import numpy as np


def _axes(e, n, cx, cy, angle):
    """Fold a roof about its local axes. Angles run north from east."""
    t = np.deg2rad(angle)
    c, s = np.cos(t), np.sin(t)
    x, y = e - cx, n - cy
    return abs(x * c + y * s), abs(y * c - x * s)


def _octagon(a, b):
    return np.maximum(np.maximum(a, b), (a + b) * 0.70710678)


def finish(m, e, n):
    # Work in the surveyed 60 cm grid. None of these shapes receives
    # colour from the day the photograph was taken. The long white membrane
    # to the west of the north wing is in deep shadow in the 2024 source.
    x = (e + 520.0) / 0.6
    y = (1156.0 - n) / 0.6
    grey = ((x > 1062) & (y < 584)) | ((x > 1095) & (x < 1165) & (y < 686))
    grey |= ((x < 1138) & (y > 845)) | ((x > 1390) & (y > 1000))
    m[grey] = 12

    # Copper-coloured strip at the east side of the crossing.
    m[(x > 1251) & (x < 1272) & (y > 528) & (y < 584)] = 15

    # The elevated lights project west in the imagery. Register to the
    # measured rims and gaps in the returns from the glazing instead.
    at = (e > 158) & (e < 229) & (n > 607) & (n < 975)
    e, n, roof = e[at], n[at], m[at]
    a, b = _axes(e, n, 186.5, 912.6, 1)
    d = _octagon(a, b)
    # Eight seams run to the vertices, at 22.5 degrees to the axes.
    seam = abs(np.minimum(a, b) - 0.41421356 * np.maximum(a, b))
    roof[d < 11.6] = 16
    roof[d < 9.5] = 17
    roof[(d < 9.5) & (seam < 0.60)] = 18

    a, b = _axes(e, n, 197.1, 815, 1)
    glass = (a < 11) & (b < 6.5)
    # The short ridge ends 6.5 m in from each end, then splits to the hips.
    rib = ((a <= 4.5) & (b < 0.65)) | (abs(a - b - 4.5) < 1.1)
    roof[(a < 13.2) & (b < 8.8)] = 16
    roof[glass] = 17
    roof[glass & rib] = 18

    for cx, cy, angle, radius in (
        (222, 968, 1, 3.2),
        (222.2, 958.6, 1, 3.2),
        (189.6, 867.4, 26, 3.3),
        (194.4, 858.2, 26, 3.3),
    ):
        a, b = _axes(e, n, cx, cy, angle)
        d = np.maximum(a, b)
        roof[d < radius + 1.3] = 16
        roof[d < radius] = 17

    # The round casino cap and the elongated green light by the link
    # are separate from the paired square lights.
    roof[(e - 177.3) ** 2 + (n - 654.3) ** 2 < 4.9**2] = 19
    a, b = _axes(e, n, 168, 617.4, 28)
    roof[(a < 5) & (b < 7)] = 16
    roof[(a < 3.8) & (b < 5.8)] = 20
    m[at] = roof


def finish_halls(m, e, n):
    """Refine kind 19 materials in place, leaving roof heights to the survey."""
    # Both octagonal walk ends belong to the hall footprint. Their centres
    # can look like grey PV to the broad colour classifier.
    for cx, cy in ((171, 363), (243, 382)):
        d = _octagon(abs(e - cx), abs(n - cy))
        m[(m != 1) & (d < 6.5)] = 22
        m[(m != 1) & (d < 3.1)] = 23

    at = (e > 225) & (e < 450) & (n > 120) & (n < 282)
    at &= (m != 1) & (m != 4) & (m != 5)
    # Follow the roughly one-degree hall alignment. The two short returns
    # bound open notches at either end of the tall western parapet.
    u = e[at] + 0.018 * (n[at] - 150)
    v = n[at] - 0.018 * (e[at] - 300)
    roof = m[at]
    trim = (abs(u - 231) < 0.95) & (v > 151) & (v < 267)
    trim |= (u > 230) & (u < 247) & ((abs(v - 152) < 0.8) | (abs(v - 267) < 0.8))
    trim |= (abs(u - 246) < 0.9) & ((v < 152) | ((v > 267) & (v < 279)))
    trim |= (u > 246) & (u < 447) & (abs(v - 278) < 0.9)
    # Leave the membrane exposed between the blue banks and the south row.
    trim |= (u > 284) & (u < 445) & (abs(v - 151.6) < 0.7)
    roof[trim] = 21

    # Six raised housings and the wider step just east of the first.
    # Use the measured spacing, with a narrow rim around each pale top.
    for cx, cy, width, depth in (
        (251, 130.5, 10, 12),
        (271.5, 130, 25, 16),
        (296.5, 130, 10, 12),
        (323.5, 130.5, 10, 12),
        (361, 130.5, 10, 12),
        (398, 130.5, 10, 12),
        (433.5, 130.5, 10, 12),
    ):
        d = np.maximum(abs(u - cx) - width / 2, abs(v - cy) - depth / 2)
        roof[d < 0.5] = 21
        roof[d < -0.8] = 22
    m[at] = roof


def pool_court():
    """Open patio inside way 502624676, without the Veranda roof and terrace."""
    from shapely import Polygon
    from shapely.affinity import translate

    outline = Polygon(
        [
            (269, 591),
            (287, 598),
            (301, 596),
            (310, 599),
            (318, 596),
            (329, 601),
            (341, 607),
            (351, 599),
            (338, 568),
            (315, 565),
            (314, 557),
            (314, 548),
            (305, 548),
            (301, 535),
            (279, 548),
        ]
    )
    return translate(outline, 664000, 3995000)


def courtyard(grid, out, field):
    from .grounds import PLANT, POOL, PROMENADE

    # Avoid exposing dry concrete where the older roof hid the pool.
    court = grid.mask([pool_court().intersection(grid.ways[502624676][1])])
    water = grid.mask([grid.ways[116660352][1]])
    if np.any(water & ~court):
        raise ValueError("Four Seasons pool must be within the open patio")
    free = court & (out[..., 1] == 0)
    garden = (field.nir > field.red * 1.23) & (field.nir > 78)
    out[free] = [PROMENADE, 0, 0, 255]
    out[free & garden] = [PLANT, 0, 3, 255]
    out[free & water] = [POOL, 0, 0, 255]


def beach(m, e, n, hall):
    # The lazy river roof has three narrow hips about a pale inner well.
    # The two long casino hips follow the building below the gold wing.
    if hall:
        a, b = _axes(e, n, 127.8, 478.8, 1)
        outer = (a < 10.8) & (b < 16.8)
        well = (e < 126.1) & (b < 9.3)
        m[outer & ~well] = 24
        m[outer & ~well & ((b > 12.0) | (e > 132.1))] = 25
    else:
        for cx, cy, width, depth in ((277, 617, 16.6, 7.7), (237, 598, 12.7, 5.1)):
            a, b = _axes(e, n, cx, cy, 30)
            hip = (a < width) & (b < depth)
            m[hip] = 24
            m[hip & (a - b > width - depth)] = 25
