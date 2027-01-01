"""Sunset and the freight blocks west of Valley View.

Use Overture Maps December 2026 footprints and 2024 NAIP roof bank spacing.
Elevations are estimates in metres above fitted USGS NV_ClarkCo_2_B22
ground. Roof joints and the proportions of local material clusters are
approximated at native resolution. No parked truck positions are inferred.
"""

import numpy as np
import shapely as sh

from . import grade
from .citygaps import CEMENT, CLOUD, deck, plans, seams
from .layers import cells, paint
from .southranch import _ground, _world
from .southwest import BRIGHT, GAP, PVC, TILT, TRIM, box, campus, ink, stripe

# Long east-side apron except at 172576338, which faces west.
HEIGHT = {3953: 9.9, 3954: 8.8, 3966: 10.5, 3964: 10.5, 3467: 10.6}
BLOCKS = {"AirportIndustry": {(14, k): k for k in (*HEIGHT, 19231)}}
PVC2 = ink("dad6ca", "33343e")
DRIVE = ink("777573")
JOINT = ink("aaa99d", "282b35")
CAP = ink("eee9db", "393a44")
TARMAC = ink("535961")


def warehouse(layer, key, site):
    east, north = site.centroid.coords[0]
    p = campus(east, north, 168, 144)
    high = HEIGHT[key] * 0.55
    west = key == 3953
    rising = key in (3953, 3954)
    # Use the long edges of this survey, including the slight lean.
    outline = np.array(site.minimum_rotated_rectangle.exterior.coords)[:4]
    w1, w2 = np.array(sorted(outline[outline[:, 0] < east], key=lambda q: q[1]))
    e1, e2 = np.array(sorted(outline[outline[:, 0] > east], key=lambda q: q[1]))

    def point(u, v):
        return (1 - u) * ((1 - v) * w1 + v * w2) + u * ((1 - v) * e1 + v * e2)

    # The concrete apron does not extend into the loop serving the next row.
    a, b = (0, -0.19) if west else (1, 1.20)
    p.roof(
        [point(i, j) for i, j in [(a, 0.01), (a, 0.985), (b, 0.985), (b, 0.01)]],
        0,
        CEMENT[:3] + (0, 0, 0),
    )
    # On the opposite side, narrow paved parking lines stop at the corners.
    side, sign = (1, 1) if west else (0, -1)
    start, end = point(side, 0.035), point(side, 0.96)
    lane = 0.077 * sign * (e1 - w1)
    p.roof([start, end, end + lane * 1.3, start + lane * 1.3], 0, TARMAC)
    stripe(p, start, end, lane, round(np.linalg.norm(end - start) / 2.8))
    color = {3953: CLOUD, 3954: CEMENT, 3966: BRIGHT, 3964: PVC, 3467: PVC2}[key]
    deck(p, site, high, color, TILT, edge=1.55)
    rows = 11 if key == 3953 else 10 if key == 3954 else 14
    # Grouped skylights and dark vents stay below one glyph.
    for v in np.linspace(0.05, 0.95, rows):
        for u in (0.15, 0.31, 0.47, 0.63, 0.79):
            x, y = point(u, v)
            p.roof(
                box(x - 1.1, y - 1.8, x + 1.1, y + 1.8),
                high,
                BRIGHT if rising else JOINT,
            )
        if rising:
            x, y = point(0.41, v)
            p.roof(box(x - 1.4, y - 2.1, x + 1.4, y + 2.1), high, JOINT)
    if key == 3953:
        for u, v, w, h in [
            (0.82, 0.64, 0.25, 0.07),
            (0.41, 0.49, 0.12, 0.036),
            (0.33, 0.35, 0.23, 0.026),
            (0.69, 0.35, 0.095, 0.03),
            (0.17, 0.87, 0.08, 0.023),
        ]:
            p.roof(
                [
                    point(u + i * w / 2, v + j * h / 2)
                    for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))
                ],
                high,
                CAP,
            )
    # Tight loading door banks and pale concrete are legible as groups.
    for lower, upper in zip(np.linspace(0.055, 0.91, 12), np.linspace(0.105, 0.96, 12)):
        p.wall(point(a, lower), point(a, upper), 0.45, 2.3, GAP)
        p.band(point(a, lower), point(b, lower), 0.85, 0, DRIVE)
    return p.emit(layer, 224)["total"]


def add(layer, survey, root):
    result = {}
    survey_sites = plans(root, BLOCKS)
    for key in HEIGHT:
        result[str(key)] = warehouse(layer, key, survey_sites[key])
    # 3505 W Martin, parcel 17705202002. Only the observed pale bar, no
    # inference about loading doors or the unobserved remainder of the lot.
    p = campus(13265, 2959, 68, 60)
    w = sh.Polygon([(13255, 2931), (13254, 2987), (13286, 2988), (13287, 2932)])
    deck(p, w, 3.6, PVC, TILT)
    seams(p, w, 13271, 2931, 13270, 2988, 3.6, 1.3, TRIM)
    result["Martin"] = p.emit(layer, 219)["total"]
    # All American Sports Park. The outline persists in source vectors.
    # Original caster and receivers are already clear on this edition.
    x, y, _f = cells(_world(survey_sites[19231]))
    if survey.rise(x, y).any() or survey.faces(x, y).any():
        raise ValueError("Recheck Sunset clearance against the solar edition")
    result.update(clearings(layer, survey))
    return result


def clearings(layer, survey):
    # Clark Aviation 177-04-101-014 after removal. 2025 reference
    # and 25 December 2026 verification. Keep the south notch, entrance,
    # west car park, curving perimeter and RTC transit centre separate.
    parcel = sh.Polygon(
        [
            (14888.5, 3376.7),
            (15304.4, 3393),
            (15312, 3128),
            (15020.4, 3119.4),
            (14909.3, 3310.1),
            (14891.1, 3309.4),
        ]
    )
    gravel = sh.Polygon(
        [
            (15075, 3379),
            (15294, 3388),
            (15297, 3224),
            (15280, 3187),
            (15237, 3146),
            (15175, 3200),
            (15140, 3187),
            (15128, 3142),
            (15046, 3143),
            (15052, 3287),
            (15085, 3296),
        ]
    ).intersection(parcel.buffer(-4))
    x, y, _, _, f = _ground(layer, survey, gravel, sh.Polygon())
    rgb = grade.mineral(x, y, grade.GRAVEL, 14890, 3390, (193, 184, 170), 0.86)
    south = layer.add(x, y, paint(rgb), 0, f * 57, 0)
    # Striped western wedge. The dusty paving survives the demolition
    # and reads much lighter than the adjacent bus lanes.
    lot = sh.Polygon(
        [
            (14895, 3371),
            (15040, 3376),
            (15046, 3320),
            (15039, 3157),
            (15022, 3140),
            (14912, 3316),
            (14898, 3319),
        ]
    )
    x, y, e, n, f = _ground(layer, survey, lot, sh.Polygon())
    road = grade.mineral(x, y, grade.GRAVEL, 14890, 3390, (163, 151, 136), 0.7)
    for y0, x0, x1 in [
        (3362, 14906, 15034),
        (3309, 14934, 15035),
        (3297, 14940, 15035),
        (3269, 14953, 15033),
        (3247, 14969, 15031),
        (3215, 14991, 15031),
    ]:
        m = n - y0 - 0.028 * (e - x0)
        hit = (abs(m) < 2.2) & (e > x0) & (e < x1)
        road[hit & ((e - x0) % 20 < 14)] += 17
        road[hit & ((e - x0) % 20 < 3)] -= 41
    parking = layer.add(x, y, paint(road), 0, f * 51, 0)
    # 8080 S Valley View. Reinforcement inspection BD22-51268.
    # No completed building inferred from permitted floor area.
    x, y, _, _, f = _ground(layer, survey, sh.box(13043, 217, 13115, 389), sh.Polygon())
    rgb = grade.mineral(x, y, grade.SOUTHFRONT, 13040, 420, (179, 159, 139), 1.25)
    disturbed = layer.add(x, y, paint(rgb), 0, f * 48, 0)
    return {"Sunset": south, "old lot": parking, "8080": disturbed}
