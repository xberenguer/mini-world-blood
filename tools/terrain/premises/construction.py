"""January 2027 Spring Valley construction. Local UTM zone 11N metres.

Use the 16326415 plat with Clark County's May 2025 plan, Dec 2026
assessments and December 25 grading. A road surface is not proof that an
entrance is open to traffic. Paint no unverified lights, open shops, parked
cars, permanent planting or unconfirmed rows of townhouses. Geometry and
tile shades are plan approximations, not a survey of the finished roofs.
"""

import numpy as np
import shapely as sh

from . import grade
from .campusgrounds import route
from .citygaps import CEMENT, PALE, STUCCO, deck
from .layers import paint
from .southranch import _ground
from .southwest import campus, ellipse, ink

STREET = ink("767473")
RIM = ink("afa592")
TILE = ink("9b7c69", "25222d")
PITCH = ink("aa8f7b", "292634")
CAP = ink("b39a83", "292530")
DRIVE = ink("c2b5a1")
PATRICK = ((8076.1, 4233.6), (8073.4, 4313.4), (8089.1, 4314.0), (8091.8, 4234.2))

# Parcel banks. Origin at left rear when looking towards the street.
# Along vector, vector to front, number of units, depth, drive setback.
ROWS = (
    ((8820.0, 5007.5), (1.0, -47.5), (1.0, 0.024), 6, 21.0, 6.1),
    ((8860.0, 4972.0), (30.0, 1.0), (0.0, 1.0), 4, 16.0, 1.52),
    ((8889.5, 5014.0), (-30.0, -0.5), (0.03, -1.0), 4, 16.0, 1.52),
)


def terraces(p):
    plans = []
    for start, v, d, n, depth, gap in ROWS:
        length = np.hypot(*v)
        front = depth - gap

        def point(s, t, start=start, v=v, length=length, d=d):
            return (
                start[0] + s * v[0] / length + t * d[0],
                start[1] + s * v[1] / length + t * d[1],
            )

        def rectangle(a, b, x, y):
            return [point(a, x), point(b, x), point(b, y), point(a, y)]

        for i in range(n):
            a = i * length / n + (1.52 if i == 0 else 0)
            b = (i + 1) * length / n - (1.52 if i == n - 1 else 0)
            m = (a + b) * 0.5
            pad = rectangle(m - 2.45, m + 2.45, front, depth + 0.5)
            p.roof(pad, 0, DRIVE)
            base = rectangle(a, b, 1.22, front)
            plans.append(sh.Polygon(base))
            p.solid(base, 3.65, TILE, STUCCO)
            p.roof(rectangle(m, b, 1.22, front), 3.65, PITCH)
            # Gable crown kept inside the actual end setbacks.
            p.solid(rectangle(m - 0.7, m + 0.7, 1.22, front), 4.56, CAP, PITCH, 3.65)
    return plans


def subdivision():
    p = campus(8795, 4940, 151, 121)
    # Street axes derived from recorded parcel gaps. The northern
    # footpath, dry wash and older homes to the east remain separate.
    streets = [
        ([(8791, 4852), (8789, 5017)], 11.6),
        ([(8731, 5016), (8850, 5019)], 11.3),
        ([(8731, 5016), (8734, 4876)], 11.6),
        ([(8850, 5019), (8852, 4877)], 11.6),
        ([(8851, 4992.7), (8893, 4993.4)], 9.1),
        ([(8851, 4955.5), (8893, 4956)], 9.1),
        ([(8852, 4897.5), (8893, 4898)], 9.1),
    ]
    for inset, c in [(0, RIM), (2.8, STREET)]:
        for (a, b), width in streets:
            route(p, [a, b], width - inset, c)
        p.roof(ellipse(8734, 4876, 11 - inset / 2, 11 - inset / 2), 0, c)
    terraces(p)
    return p


def patrick():
    p = campus(8083, 4273, 80, 67)
    # 13,538 square feet / 49 feet, permit BD24-35767. The 2023
    # drawing supports the volume, not a final facade or rooftop plant.
    deck(p, sh.Polygon(PATRICK), 8.2, CEMENT, STUCCO, edge=1.05)
    for a, b in zip(PATRICK, PATRICK[1:] + PATRICK[:1]):
        p.wall(a, b, 7.48, 8.2, PALE)
    return p


def add(layer, survey, root):
    bounds = sh.box(8705, 4860, 8894, 5016)
    x, y, _e, _n, c = _ground(layer, survey, bounds, sh.Polygon())
    day = grade.mineral(x, y, grade.ASTER, 8700, 5030, (191, 168, 145), 0.9)
    return {
        "graded": layer.add(x, y, paint(day), 0, c * 54, 0),
        "Aster": subdivision().emit(layer, 232)["total"],
        "Patrick": patrick().emit(layer, 232)["total"],
        "Lura": harmon().emit(layer, 231)["total"],
        "Arville": arville().emit(layer, 231)["total"],
    }


def harmon():
    """Seven-storey Lura. The west substation and The Martin stay outside."""
    p = campus(13465, 7527, 83, 68)
    # The upper deck is open to the sky. An approximate two-storey base
    # under the courtyard stands in for the unmeasured parking podium.
    plan = sh.Polygon(
        [
            (13427, 7564),
            (13429, 7565),
            (13430, 7566),
            (13501, 7566),
            (13501, 7559),
            (13503, 7559),
            (13503, 7520),
            (13499, 7520),
            (13499, 7491),
            (13494, 7491),
            (13494, 7490),
            (13432, 7490),
            (13432, 7494),
            (13428, 7494),
        ]
    )
    opening = sh.box(13447, 7511, 13482, 7545)
    deck(p, plan, 3.55, ink("b7a694", "292432"), STUCCO)
    # West side pool is inset, invisible on the south and west walls.
    p.roof(
        [(13453, 7526), (13453, 7539), (13463, 7539), (13463, 7526)],
        3.55,
        ink("528e9a", "192630"),
    )
    p.band((13451, 7517), (13479, 7517), 4, 3.55, ink("677446", "1d2327"))
    p.solid(
        [(13470, 7524), (13481, 7524), (13481, 7539), (13470, 7539)],
        4.65,
        CEMENT,
        STUCCO,
        3.55,
    )
    upper = plan.difference(opening)
    deck(p, upper, 12.15, ink("e5e1d6", "333240"), PALE, 3.55)
    # The grouped condenser strips on both sides of the ring are softer
    # than the open deck and the roofline. No inferred window lighting.
    for x in (13434, 13441, 13488, 13495):
        for n in range(7498, 7560, 7):
            pad = sh.box(x - 1.5, n - 1.7, x + 1.5, n + 1.7)
            if upper.contains(pad):
                p.roof(pad.exterior.coords, 12.15, ink("b4aea4", "282833"))
    for n in (7497, 7505, 7551, 7559):
        for x in range(13450, 13484, 7):
            p.band((x - 2, n), (x + 2, n), 2.8, 12.15, ink("b9b4a9", "2b2a36"))
    for a, b in zip(plan.exterior.coords, list(plan.exterior.coords)[1:]):
        if sh.distance(sh.Point(a), sh.Point(b)) < 10:
            continue
        p.wall(a, b, 0.32, 2.8, ink("90887c", "222531"))
        for h in (4.25, 5.92, 7.59, 9.26, 10.93):
            p.wall(a, b, h, h + 0.64, ink("737c7e", "252533"))
        count = round(sh.distance(sh.Point(a), sh.Point(b)) / 10.0)
        u = np.array(a)
        dv = (np.array(b) - u) / count
        for j in range(count):
            p.wall(u + dv * j, u + dv * (j + 0.16), 3.55, 12.13, PALE)
    return p


def arville():
    """Tapered industrial slab between Arville and the track."""
    p = campus(12180, 4670, 66, 56)
    slab = sh.Polygon(
        [
            (12165, 4642),
            (12164, 4682),
            (12174, 4682),
            (12174, 4700),
            (12196, 4700),
            (12186, 4642),
        ]
    )
    for pad in (sh.box(12161, 4624, 12184, 4639), sh.box(12161, 4685, 12172, 4704)):
        p.roof(pad.exterior.coords, 0, ink("a7a199"))
    # Approximate parapet constrained by the two-storey office and
    # 14-foot clearance, no claim to measured eave height.
    deck(p, slab, 4.3, ink("dcded6", "333441"), STUCCO)
    p.band((12175, 4644), (12182, 4698), 1.8, 4.3, CEMENT)
    return p
