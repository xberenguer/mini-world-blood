"""Jones, Patrick and Sunset. New parcels in gaps in the December vectors.

Sources and registration bounds in docs/DISTRICTS.md. Court axes and roof
locations are field estimates. No tenant logos or fictitious occupancy.
"""

import numpy as np
import shapely as sh

from .southwest import (
    ASPHALT,
    BRIGHT,
    CONCRETE,
    GAP,
    GRAVEL,
    LOT,
    ORIGIN,
    PVC,
    TRIM,
    box,
    campus,
    ellipse,
    ink,
    local_lift,
    membrane,
    read,
    stripe,
)

OFFICES = [
    box(e - 14, n - 14, e + 14, n + 14)
    for e, n in [(9787, 4358), (9792, 4305), (9743, 4299)]
]
HALL = [(9886, 4006), (9919, 4007), (9918, 4037), (9888, 4036)]
POST = [(9888, 3751), (9936, 3755), (9940, 3696), (9892, 3693)]
MOHAWK = [(10721, 4013), (10781, 4017), (10784, 3967), (10724, 3963)]
SUNSET = [
    (10282, 3263),
    (10347, 3269),
    (10350, 3235),
    (10346, 3230),
    (10325, 3229),
    (10325, 3221),
    (10286, 3221),
]
CHURCH = [(10280, 3397), (10323, 3400), (10327, 3333), (10284, 3330)]
CLUB = [(9140, 4703), (9172, 4705), (9171, 4720), (9139, 4719)]
COURT = ink("426b86")
MESH = ink("414949")
LINE = ink("ccd4c6")


def tennis(layer):
    # Four southern and two northwestern courts on a rotated parcel.
    # Line coverage is integrated at sub-sample scale.
    p = campus(9147, 4707, 75, 68)
    edge = [(9105, 4660), (9100, 4751), (9189, 4754), (9194, 4664)]
    p.roof(edge, 0, GRAVEL)
    p.roof(
        [
            (9137, 4700),
            (9188, 4703),
            (9186, 4751),
            (9102, 4748),
            (9103, 4741),
            (9137, 4742),
        ],
        0,
        ASPHALT,
    )
    p.band((9183, 4691), (9180, 4749), 10, 0, LOT)
    stripe(p, (9144, 4739), (9172, 4740), (0, 5), 10)
    membrane(p, CLUB, 3, TRIM)
    for e, n in [
        (9115, 4682),
        (9133, 4683),
        (9151, 4684),
        (9169, 4685),
        (9113, 4722),
        (9131, 4723),
    ]:

        def uv(x, y, e=e, n=n):
            return (e + x - 0.047 * y, n + y + 0.047 * x)

        def rect(a, b, c, d):
            return [uv(x, y) for x, y in box(a, b, c, d)]

        shell = rect(-8.9, -18.2, 8.9, 18.2)
        p.roof(shell, 0, ink("537957"))
        p.rim(shell, 0.65, 0, MESH)
        field = rect(-5.49, -11.89, 5.49, 11.89)
        p.roof(field, 0, COURT)
        p.rim(field, 0.22, 0, LINE)
        p.rim(rect(-4.11, -6.4, 4.11, 6.4), 0.16, 0, LINE)
        p.band(uv(0, -6.4), uv(0, 6.4), 0.17, 0, LINE)
        p.band(uv(-6, 0), uv(6, 0), 0.63, 0, MESH)
    p.rim(edge, 0.64, 0, MESH)
    return p.emit(layer, 252)["total"]


def offices(layer):
    p = campus(9765, 4328, 93, 78)
    p.roof([(9724, 4281), (9811, 4287), (9805, 4379), (9723, 4376)], 0, ASPHALT)
    for outline in OFFICES:
        membrane(p, outline, 3, BRIGHT)
    return p.emit(layer, 221)["total"]


def assembly(layer):
    p = campus(9903, 4021, 64, 60)
    p.roof([(9874, 3999), (9937, 4002), (9934, 4051), (9872, 4048)], 0, LOT)
    membrane(p, HALL, 3, ink("dbd4c7", "32303b"))
    p.solid(box(9885, 4026, 9892, 4037), 5, TRIM, ink("9f866a", "2a2330"))
    p.wall((9885, 4026), (9885, 4037), 0, 2, GAP)
    return p.emit(layer, 215)["total"]


def post(layer):
    p = campus(9912, 3724, 75, 60)
    p.roof([(9883, 3691), (9958, 3694), (9953, 3770), (9880, 3766)], 0, ASPHALT)
    stripe(p, (9889, 3762), (9934, 3766), (0, -5), 15)
    stripe(p, (9952, 3699), (9948, 3757), (-5, 0), 19)
    membrane(p, POST, 4, PVC)
    p.solid(
        [(9902, 3732), (9924, 3733), (9926, 3715), (9904, 3714)], 5, BRIGHT, TRIM, 4
    )
    return p.emit(layer, 226)["total"]


def mohawk(layer):
    p = campus(10750, 3990, 89, 72)
    p.roof([(10707, 3944), (10703, 4046), (10791, 4053), (10795, 3951)], 0, LOT)
    p.roof([(10721, 4012), (10781, 4016), (10780, 4042), (10720, 4039)], 0, CONCRETE)
    membrane(p, MOHAWK, 5, BRIGHT)
    return p.emit(layer, 225)["total"]


def sunset(layer):
    p = campus(10305, 3352, 130, 118)
    p.roof([(10254, 3323), (10346, 3331), (10336, 3491), (10245, 3487)], 0, LOT)
    for e in (10258, 10282, 10306, 10327):
        stripe(p, (e, 3409), (e - 4, 3482), (5, 0), 25)
    p.band((10294, 3402), (10289, 3484), 2.75, 0, GRAVEL)
    p.band((10333, 3345), (10342, 3336), 6, 0, CONCRETE)
    membrane(p, CHURCH, 5, PVC)
    membrane(p, SUNSET, 5, BRIGHT)
    return p.emit(layer, 232)["total"]


def update_roofs(layer, survey, root):
    shells = {}
    for name, idx in [
        ("ElCamino00", 7968),
        ("ElCamino11", 4550),
        ("ElCamino11", 4568),
        ("ElCamino11", 4556),
    ]:
        for _, i, _, data in read(root, name + "-overture"):
            if idx == i:
                shells[i] = list(
                    np.asarray(sh.from_wkb(data).exterior.coords[:-1]) - ORIGIN
                )
                break
    count = 0
    for idx in (7968, 4550, 4568):
        outline = shells[idx]
        c = sh.Polygon(outline).centroid
        p = campus(c.x, c.y, 122, 94)
        h = local_lift(survey, outline)
        p.roof(outline, h, BRIGHT)
        p.rim(outline, 1.2, h, TRIM)
        count += p.emit(layer, 175)["total"]
    # Reopen the courtyard slots in the old solid hotel projection.
    p = campus(11190, 5129, 135, 91)
    h = local_lift(survey, shells[4556])
    if h != 10:
        raise ValueError("Otonomus elevation mismatch")
    for e, n, width in ((11140, 5123, 23), (11194, 5128, 38), (11246, 5131, 23)):

        def at(x, y, e=e, n=n):
            return (e + x - 0.085 * y, n + y + 0.085 * x)

        rim = [at(x, y) for x, y in box(-width / 2, -22.5, width / 2, 22.5)]
        # West and south sides facing the viewer occlude part of the
        # lower court. Clip the floor and inner walls at the roof opening.
        opening = sh.Polygon(p._xy(rim) - [0, h / 2])
        floor = sh.Polygon(p._xy(rim) - [0, 0.5])
        p._fill(p._xy(rim) - [0, h / 2], h, ink("857562", "23232e"))

        def inset(poly, color, opening=opening):
            g = opening.intersection(poly)
            if not g.is_empty and g.area > 0.05:
                p._fill(np.asarray(g.exterior.coords[:-1]), h, color)

        inset(floor, ink("bba685", "282836"))
        if width > 30:
            inset(
                sh.Polygon(p._xy(ellipse(11188, 5129, 5.6, 5.6)) - [0, 0.5]),
                ink("4d8f9c", "102635"),
            )
        p.rim(rim, 1.1, h, TRIM)
    return {"membranes": count, "courts": p.emit(layer, 237)["total"]}


def add(layer, survey, root):
    return {
        "tennis": tennis(layer),
        "offices": offices(layer),
        "assembly": assembly(layer),
        "post": post(layer),
        "warehouse": mohawk(layer),
        "sunset": sunset(layer),
        "updates": update_roofs(layer, survey, root),
    }
