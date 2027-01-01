"""Surveyed drives and courts, local metres on the 2024 NAIP mosaic.

The general parking material takes the footprint of a bay, not vehicle
positions from a single overflight. Leave through streets and unverified
parts of the campus unpainted. Coordinates increase east and north.
"""

import itertools

from .southwest import CHALK, CONCRETE, box, campus, ellipse, ink, stripe

LOT = ink("7b7977")
DRIVE = ink("56565a")
CURB = ink("969391")
TREE = ink("626944")
TURF = ink("647f59")
COURT = ink("839874")
COURT_LINE = ink("cdd1b7")
COURT_EDGE = ink("4e6046")


def route(p, pts, width, color):
    for a, b in itertools.pairwise(pts):
        p.band(a, b, width, 0, color)
    for x, y in pts[1:-1]:
        p.roof(ellipse(x, y, width / 2, width / 2, 12), 0, color)


def bank(p, a, b, depth, bays):
    p.band(a, b, depth, 0, LOT)
    if depth > 8:
        p.band(a, b, 1.25, 0, CURB)
    if abs(a[0] - b[0]) < abs(a[1] - b[1]):
        side = (depth / 2, 0)
    else:
        side = (0, depth / 2)
    stripe(p, a, b, side, bays)
    if depth > 8:
        stripe(p, a, b, (-side[0], -side[1]), bays)


def school():
    p = campus(8570, 12524, 243, 176)
    # Main drop-off on the west side and the narrow planted separator.
    route(p, [(8459, 12604), (8458, 12588), (8420, 12587), (8425, 12466)], 8, CURB)
    route(p, [(8422, 12587), (8426, 12468)], 27, DRIVE)
    for x in [8420, 8436]:
        bank(p, (x, 12580), (x + 4, 12470), 5.6, 39)
    route(p, [(8446, 12584), (8450, 12466)], 10, TREE)
    for y in [12542, 12515, 12483]:
        p.band((8440, y), (8463, y), 3, 0, CONCRETE)
    p.roof(box(8461, 12587, 8534, 12615), 0, DRIVE)
    for n in [12594, 12610]:
        bank(p, (8464, n), (8530, n), 6, 23)
    # East loop widens by the gym. Preserve the entrance court in between.
    route(
        p,
        [
            (8706, 12623),
            (8699, 12510),
            (8711, 12471),
            (8677, 12463),
            (8667, 12446),
            (8555, 12436),
        ],
        8.2,
        LOT,
    )
    route(p, [(8720, 12622), (8722, 12547), (8732, 12530), (8733, 12472)], 29, DRIVE)
    bank(p, (8726, 12605), (8728, 12545), 10, 21)
    bank(p, (8735, 12523), (8737, 12479), 10, 16)
    for y in [12563, 12523, 12496]:
        p.roof(ellipse(8707, y, 4.8, 8.5), 0, TREE)
    bank(p, (8559, 12438), (8666, 12448), 6, 38)

    # Eight separate north/south tennis courts on a slightly rotated slab.
    def court(x, y):
        return 8609.8 + x - 0.055 * y, 12360.3 + y + 0.055 * x

    def rect(x, y, w, h):
        return [court(a, b) for a, b in box(x, y, x + w, y + h)]

    field = rect(0, 0, 68, 72)
    p.roof(field, 0, TURF)
    p.rim(field, 1.3, 0, COURT_EDGE)
    for row in (0, 36):
        for col in (0, 17, 34, 51):
            edge = rect(col + 3, row + 6, 11, 24)
            p.roof(edge, 0, COURT)
            p.rim(edge, 0.38, 0, COURT_LINE)
            p.band(
                court(col + 1, row + 18), court(col + 16, row + 18), 0.49, 0, COURT_EDGE
            )
            for h in (11.6, 24.4):
                p.band(
                    court(col + 4, row + h),
                    court(col + 13, row + h),
                    0.31,
                    0,
                    COURT_LINE,
                )
    return p


def hospital():
    p = campus(8385, 5360, 250, 187)
    # West visitor lot has short banks that end at the curved entrance.
    p.roof(
        [(8219, 5537), (8319, 5537), (8323, 5400), (8290, 5350), (8221, 5351)], 0, DRIVE
    )
    for y, end in [
        (5524, 8314),
        (5503, 8315),
        (5485, 8315),
        (5467, 8315),
        (5450, 8315),
        (5431, 8315),
        (5412, 8314),
        (5394, 8305),
        (5376, 8296),
        (5359, 8286),
    ]:
        for x0, x1 in [(8226, 8249), (8256, end)]:
            bank(p, (x0, y), (x1, y + 1.6), 10, round((x1 - x0) / 2.75))
    route(
        p,
        [(8211, 5337), (8276, 5337), (8299, 5347), (8327, 5395), (8324, 5461)],
        9,
        DRIVE,
    )
    route(
        p,
        [(8210, 5322), (8255, 5322), (8262, 5300), (8297, 5277), (8301, 5237)],
        7,
        DRIVE,
    )
    for x, y, a, b in [
        (8232, 5341, 15, 3.4),
        (8270, 5341, 11, 3.4),
        (8317, 5355, 5, 4),
    ]:
        p.roof(ellipse(x, y, a, b), 0, TREE)
    # Access runs up the east edge. Do not paint the intervening sheds.
    route(p, [(8538, 5242), (8535, 5377), (8531, 5504), (8463, 5504)], 8, DRIVE)
    p.roof(box(8541, 5250, 8565, 5493), 0, DRIVE)
    for y0, y1 in [(5262, 5341), (5349, 5375), (5384, 5490)]:
        bank(p, (8554, y0), (8551, y1), 10, round((y1 - y0) / 2.8))
    p.roof(box(8472, 5252, 8530, 5319), 0, DRIVE)
    for x in [8477, 8493, 8512, 8527]:
        bank(p, (x, 5265), (x - 2, 5314), 9, 17)
    route(
        p,
        [(8460, 5497), (8506, 5499), (8530, 5497), (8532, 5447), (8480, 5445)],
        5,
        DRIVE,
    )
    # Only the at-grade turf and concrete helipad. No static aircraft.
    p.roof(box(8480, 5449, 8525, 5498), 0, ink("696942"))
    pad = box(8496, 5470, 8515, 5489)
    p.roof(pad, 0, CONCRETE)
    p.rim(pad, 0.84, 0, CHALK)
    p.roof(ellipse(8505.5, 5479.5, 5.5, 5.5), 0, ink("a89983"))
    for a, b in [((8502, 5479.5), (8509, 5479.5)), ((8505.5, 5476), (8505.5, 5483))]:
        p.band(a, b, 2.6, 0, ink("e1e1d7"))
    return p
