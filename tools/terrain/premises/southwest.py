"""Known changes south of Spanish Trail, through the Sunset industrial area.

Coordinates in metres from EPSG:32611 (650000,3990000). Existing shells
use the pinned Dec 2026 Overture extract. Surveyed extensions and parcels
are separate from the original outlines. See the district evidence notes.
"""

import numpy as np
import shapely as sh

from ..south_district.grid import world
from .districtsurvey import read
from .layers import cells, project
from .siteplate import Plate

ORIGIN = (650000, 3990000)
JOHN_ROWS = (
    (5, 8932),
    (5, 8941),
    *((8, j) for j in range(21208, 21228) if j not in (21211, 21213, 21214, 21225)),
)
CREEL_WING = [
    (8934, 3433),
    (9024, 3436),
    (9027, 3345),
    (8981, 3343),
    (8982, 3322),
    (8938, 3320),
]
RILEY = [(4345, 2994), (4417, 3057), (4563, 2889), (4489, 2827)]
SUNSET = [(5070, 2840), (5140, 2841), (5139, 2910), (5069, 2909)]
QUAIL_WEST = [(8297, 4511), (8313, 4511), (8311, 4587), (8296, 4587)]
QUAIL_EAST = [(8314, 4525), (8327, 4525), (8325, 4588), (8313, 4588)]
QUAIL_MAIN = [
    (8337, 4543),
    (8390, 4544),
    (8389, 4607),
    (8344, 4606),
    (8344, 4589),
    (8337, 4589),
]
MOUNTAIN_FIVE = [(7554, 3813), (7603, 3814), (7601, 3951), (7553, 3950)]
MOUNTAIN_SIX = [(7643, 3911), (7796, 3915), (7795, 3959), (7642, 3955)]


def ink(day, night="000000"):
    return tuple(bytes.fromhex(day + night))


PVC = ink("deded6", "373847")
BRIGHT = ink("e8e6dc", "3b3b4a")
TILT = ink("aa9e8f", "262637")
TRIM = ink("cbc3b1", "303043")
GAP = ink("54545a", "191a27")
GLASS = ink("525b60", "202436")
PEARL = ink("c7c1b7")
GRAVEL = ink("ae9a82")
CONCRETE = ink("a5a09a")
ASPHALT = ink("585a5c")
LOT = ink("626261")
CHALK = ink("bbb8aa")
TILE = ink("b2755b")
FASCIA = ink("865347")
RIDGE = ink("c89172")
GREEN = ink("556e49")
POOL = ink("458fa1")


def box(a, b, c, d):
    return [(a, b), (c, b), (c, d), (a, d)]


def ellipse(e, n, a, b, steps=24):
    t = np.arange(steps) * (2 * np.pi / steps)
    return list(zip(e + np.cos(t) * a, n + np.sin(t) * b))


def campus(e, n, w, h):
    x, y = world(e + ORIGIN[0], n + ORIGIN[1])
    return Plate(ORIGIN, (int(x) - w // 2, int(y) - h // 2, w, h), scale=6)


def outlines(root):
    # Only visible structures used by this pass. No joining small
    # neighboring roofs across a driveway or garden.
    catalog = {}
    for name, keys in [
        ("ElCamino11", [*JOHN_ROWS, (8, 21151)]),
        ("ElCamino00", [(5, i) for i in (7364, 7366, 8200, 8061)]),
        ("ElCamino10", [(5, 8074), (5, 8075)]),
        (
            "Durango",
            [(3, i) for i in (13019, 13660, 13862, 13863, 13864, 13865, 13866)],
        ),
    ]:
        for group, k, _, raw in read(root, name + "-overture"):
            if (group, k) not in keys:
                continue
            p = sh.from_wkb(raw)
            if not p.is_valid or p.geom_type != "Polygon" or p.area < 100:
                raise ValueError("Unrecognized campus outline")
            catalog[k] = list(np.array(p.exterior.coords[:-1]) - ORIGIN)
        if any(k not in catalog for group, k in keys):
            raise ValueError(f"Missing campus at {name}")
    return catalog


def local_lift(survey, outline):
    geo = project(sh.Polygon(np.asarray(outline) + ORIGIN))
    x, y, cover = cells(geo)
    h = survey.rise(x, y)
    samples = h[(h > 0) & (cover >= 3)]
    if samples.size < 6:
        raise ValueError("Missing solar surface")
    return int(np.median(samples))


def membrane(p, outline, h, material=PVC):
    p.solid(outline, h, material, TILT)
    p.rim(outline, 1.25, h, TRIM)
    p.rim(outline, 0.5, h, BRIGHT)


def stripe(p, a, b, side, n):
    """Parking rhythm in the measured bank. Never stamp parked cars."""
    pa, pb = np.array(a), np.array(b)
    for t in np.linspace(0, 1, n + 1):
        v = pa + t * (pb - pa)
        p.band(v, v + side, 0.23, 0, CHALK)


def hip(p, outline, h, terra, ridge):
    """Small non-directional hip ridges. Sun and shade remain dynamic."""
    p.solid(outline, h, terra, FASCIA)
    p.rim(outline, 1.15, h, FASCIA)
    a, b = ridge
    p.band(a, b, 1.15, h, RIDGE)


def el_camino(layer, survey, rows):
    p = campus(9332, 5598, 90, 76)
    p.roof([(9292, 5548), (9374, 5549), (9375, 5605), (9292, 5605)], 0, ASPHALT)
    for n in (5554, 5574, 5586, 5600):
        stripe(p, (9297, n), (9369, n + 0.8), (0, 4.7), 26)
    h = local_lift(survey, rows[21151])
    hip(p, rows[21151], h, ink("b8644f"), ((9309, 5624), (9344, 5624)))
    for n in (5610, 5637):
        p.band((9296, n), (9309, 5624), 1, h, RIDGE)
        p.band((9356, n), (9344, 5624), 1, h, RIDGE)
    for e in (9311, 9332, 9354, 9369):
        p.roof(ellipse(e, 5605, 2, 2), 0, GREEN)
    # Stop at the curb across from the parish. The villa rows are east
    # of the festival grounds and use a separate piece of the mesh.
    left = p.emit(layer, 233)["total"]
    p = campus(9682, 5575, 146, 109)
    p.roof([(9592, 5487), (9771, 5490), (9772, 5661), (9592, 5658)], 0, ink("958973"))
    for e in (9612, 9634, 9656, 9681, 9706, 9729, 9751):
        p.band((e, 5510), (e - 1.5, 5638), 5.8, 0, ink("70685d"))
    for n in (5510, 5633):
        p.band((9596, n), (9769, n + 4), 5.7, 0, ink("71695f"))
    for _, k in JOHN_ROWS:
        ring = rows[k]
        h = local_lift(survey, ring)
        a, b, c, d = sh.Polygon(ring).bounds
        p.solid(ring, h, ink("ceb594"), ink("877764"))
        p.rim(ring, 1.1, h, ink("af8d6c"))
        if d - b > c - a:
            p.band(((a + c) / 2, b + 4), ((a + c) / 2, d - 4), 2.2, h, ink("dfcdb3"))
        else:
            p.band(
                (a + 4, (b + d) / 2), (c - 4, (b + d) / 2 + 1.2), 2.2, h, ink("e3cfb4")
            )
    p.roof(box(9667, 5562, 9680, 5586), 0, ink("cfc5a8"))
    p.roof(box(9669, 5567, 9677, 5583), 0, POOL)
    right = p.emit(layer, 213)["total"]
    return {"west": left, "east": right, "row_outlines": len(JOHN_ROWS)}


def post(layer, survey, rows):
    p = campus(9445, 3700, 122, 90)
    p.roof([(9382, 3674), (9459, 3674), (9461, 3747), (9383, 3746)], 0, LOT)
    for e in (9384, 9398, 9459):
        stripe(p, (e, 3679), (e, 3721), (4.8, 0), 15)
    p.roof(ellipse(9459, 3739, 15, 14), 0, CONCRETE)
    p.roof(ellipse(9459, 3739, 11, 10), 0, LOT)
    p.roof(ellipse(9459, 3739, 5, 5), 0, GRAVEL)
    h = local_lift(survey, rows[8074])
    hip(p, rows[8074], h, ink("bc8a79"), ((9427, 3703), (9449, 3704)))
    p.band((9422, 3696), (9455, 3697), 2, h, FASCIA)
    p.band((9424, 3679), (9453, 3729), 1.9, h, ink("d0a28b"))
    p.solid(ellipse(9439, 3686, 5.6, 5.6), h + 2, ink("b27a4a"), ink("7b523c"), h)
    p.roof(ellipse(9439, 3686, 2.8, 2.8), h + 2, ink("cc9966"))
    hip(
        p,
        rows[8075],
        local_lift(survey, rows[8075]),
        TILE,
        ((9494, 3703), (9515, 3681)),
    )
    return p.emit(layer, 232)["total"]


def oquendo(layer, survey, rows):
    p = campus(7866, 4314, 198, 143)
    p.roof(box(7796, 4215, 7914, 4287), 0, GREEN)
    # Long northern shade structures and the gap to the east hall.
    p.roof(box(7655, 4364, 7820, 4395), 0, LOT)
    p.solid(box(7661, 4374, 7810, 4391), 2, ink("465158"), ink("394145"))
    for e in (7776, 7796):
        p.solid(box(e, 4318, e + 14, 4359), 2, ink("4c565d"), ink("414447"))
    membrane(p, rows[7366], local_lift(survey, rows[7366]), BRIGHT)
    membrane(p, rows[7364], local_lift(survey, rows[7364]), ink("a7aaa4"))
    p.band((7939, 4328), (7939, 4378), 1.9, 3, ink("8c8d85"))
    return p.emit(layer, 228)["total"]


def quail(layer, survey, rows):
    p = campus(8345, 4530, 143, 109)
    p.roof([(8292, 4453), (8396, 4455), (8393, 4609), (8289, 4608)], 0, ASPHALT)
    p.roof(box(8293, 4542, 8308, 4578), 0, CONCRETE)
    stripe(p, (8334, 4529), (8387, 4530), (0, 4.6), 18)
    for outline in (QUAIL_WEST, QUAIL_EAST, QUAIL_MAIN):
        membrane(p, outline, 3, BRIGHT)
    h = local_lift(survey, rows[8200])
    p.solid(rows[8200], h, ink("b25d3f"), ink("865232"))
    p.roof(box(8354, 4470, 8374, 4492), h, PVC)
    p.rim(rows[8200], 0.9, h, RIDGE)
    for e in (8294, 8328, 8388):
        p.roof(ellipse(e, 4456, 3, 2), 0, GREEN)
    return p.emit(layer, 236)["total"]


def dock_face(p, a, b, n, height):
    # Consolidate door banks when their spacing falls below character size.
    a, b = np.array(a), np.array(b)
    p.band(a, b, 3.5, 0, PEARL)
    for k in range(n):
        first = a + (b - a) * ((k + 0.17) / n)
        last = a + (b - a) * ((k + 0.83) / n)
        p.wall(first, last, 0.4, min(2.5, height), GAP)


def mountain(layer):
    p = campus(7674, 3890, 176, 142)
    p.roof([(7536, 3797), (7810, 3802), (7806, 3974), (7532, 3971)], 0, LOT)
    p.roof(
        [
            (7601, 3817),
            (7642, 3817),
            (7641, 3858),
            (7799, 3861),
            (7796, 3915),
            (7641, 3912),
            (7640, 3951),
            (7600, 3950),
        ],
        0,
        CONCRETE,
    )
    stripe(p, (7540, 3821), (7539, 3946), (5.1, 0), 42)
    stripe(p, (7649, 3960), (7790, 3964), (0, 5.1), 46)
    for ring in (MOUNTAIN_FIVE, MOUNTAIN_SIX):
        membrane(p, ring, 6, BRIGHT)
    dock_face(p, (7602.8, 3820), (7601.2, 3944), 18, 6)
    dock_face(p, (7650, 3911.2), (7790, 3914.85), 20, 6)
    return p.emit(layer, 239)["total"]


def creel(layer, survey, rows):
    p = campus(9071, 3410, 201, 151)
    p.roof(
        [
            (8918, 3331),
            (8938, 3332),
            (8934, 3433),
            (9019, 3436),
            (9018, 3498),
            (8913, 3494),
        ],
        0,
        LOT,
    )
    p.roof([(8984, 3316), (9081, 3320), (9081, 3349), (8981, 3344)], 0, CONCRETE)
    h = local_lift(survey, rows[8061])
    membrane(p, rows[8061], h, ink("e5dbcf"))
    membrane(p, CREEL_WING, h, BRIGHT)
    # Membrane breaks follow the two transverse service banks. Keep the
    # original low return on the south elevation and its narrow purple cap.
    p.band((9024, 3435), (9027, 3345), 2.2, h, ink("bdb8ab"))
    p.roof([(9099, 3320), (9113, 3320), (9112, 3347), (9098, 3347)], h, ink("a2959d"))
    for a, b in ((8948, 9014), (9040, 9199)):
        for n in (3369, 3407):
            if n < 3430:
                p.band((a, n), (b, n + 0.041 * (b - a)), 0.95, h, ink("bfbab3"))
    return p.emit(layer, 225)["total"]


def ashley(layer):
    p = campus(4450, 2941, 260, 179)
    # OSM w1170366397 still classifies the entire drive as recreation ground.
    # The store and access loop occupy the island. The outer edge is rock
    # landscaping between the pavement and the curving freeway ramp.
    edge = [
        (4261, 3080),
        (4315, 3081),
        (4347, 3086),
        (4364, 3083),
        (4513, 3094),
        (4517, 3089),
        (4523, 3034),
        (4535, 3002),
        (4547, 2984),
        (4568, 2962),
        (4599, 2937),
        (4614, 2921),
        (4624, 2905),
        (4633, 2883),
        (4638, 2860),
        (4640, 2756),
        (4631, 2747),
        (4588, 2750),
        (4542, 2758),
        (4501, 2772),
        (4440, 2800),
        (4370, 2852),
        (4342, 2882),
        (4309, 2924),
        (4280, 2973),
        (4264, 3014),
        (4254, 3048),
        (4254, 3068),
        (4256, 3077),
    ]
    p.roof(edge, 0, ink("b5a18a", "212232"))
    p.rim(edge, 2.5, 0, ink("988873", "1e1e2d"))
    p.roof(
        [
            (4270, 3062),
            (4426, 3080),
            (4505, 3082),
            (4509, 3030),
            (4526, 2990),
            (4516, 2988),
            (4452, 3057),
            (4408, 3070),
            (4290, 3053),
        ],
        0,
        ink("777579"),
    )
    p.roof(
        [
            (4580, 2919),
            (4608, 2892),
            (4627, 2841),
            (4628, 2770),
            (4608, 2769),
            (4522, 2795),
            (4509, 2823),
            (4577, 2896),
        ],
        0,
        ink("85827c"),
    )
    for a, b in [
        ((4291, 2997), (4336, 2926)),
        ((4336, 2926), (4412, 2852)),
        ((4412, 2852), (4495, 2806)),
        ((4495, 2806), (4572, 2778)),
    ]:
        p.band(a, b, 8.4, 0, ink("70685e"))
    p.roof([(4448, 3060), (4498, 3065), (4504, 3020), (4491, 3014)], 0, GRAVEL)
    for e, n in (
        (4288, 3029),
        (4317, 2962),
        (4367, 2901),
        (4509, 3014),
        (4592, 2864),
        (4627, 2811),
        (4449, 2831),
        (4596, 2775),
    ):
        p.roof(ellipse(e, n, 3.8, 3.6), 0, GREEN)
    p.roof(
        [
            (4280, 3044),
            (4416, 3077),
            (4489, 2999),
            (4512, 2970),
            (4588, 2880),
            (4561, 2809),
            (4496, 2821),
            (4400, 2889),
            (4337, 2971),
        ],
        0,
        LOT,
    )
    p.roof(
        [(4303, 3030), (4344, 2992), (4489, 2827), (4475, 2827), (4327, 2985)],
        0,
        ASPHALT,
    )
    p.roof([(4311, 2995), (4361, 2935), (4379, 2952), (4340, 2998)], 0, CONCRETE)
    for d in (0, 16, 32, 48):
        stripe(
            p,
            (4501 + d * 0.67, 2825 - d * 0.73),
            (4569 + d * 0.67, 2882 - d * 0.73),
            (-3.5, 3.7),
            32,
        )
    p.band((4425, 3055), (4579, 2880), 5, 0, ASPHALT)
    membrane(p, RILEY, 6, BRIGHT)
    p.wall(RILEY[2], RILEY[3], 0.4, 4.4, GLASS)
    return p.emit(layer, 249)["total"]


def lifetime(layer):
    # Operator confirms three floors. Bright roof limits from December
    # have ~10 m uncertainty. Leave pool placement open until surveyed.
    p = campus(5105, 2875, 84, 70)
    membrane(p, SUNSET, 8, ink("d4cbb8", "393641"))
    for a, b in ((SUNSET[0], SUNSET[1]), (SUNSET[3], SUNSET[0])):
        a, b = np.array(a), np.array(b)
        for low, high in ((0.4, 2.1), (3, 4.5), (5.4, 7.0)):
            p.wall(a, b, low, high, GLASS)
        for t in np.linspace(0.03, 0.97, 7):
            p.wall(a + (b - a) * (t - 0.014), a + (b - a) * (t + 0.014), 0, 7.6, TRIM)
    return p.emit(layer, 208)["total"]


def badura(layer, rows):
    p = campus(5470, 2070, 296, 226)
    # Both pairs of long returns have their loading bays facing in.
    # Preserve the cross street and the separate access roads between pairs.
    for bounds in (
        (5208, 1964, 5340, 2026),
        (5462, 1930, 5521, 2075),
        (5655, 1931, 5715, 2079),
    ):
        court = box(*bounds)
        p.roof(court, 0, CONCRETE)
        p.rim(court, 3.3, 0, LOT)
    for k in (13660, 13866, 13863, 13862, 13865, 13864):
        membrane(p, rows[k], 6, PVC)
    membrane(p, rows[13019], 7, BRIGHT)
    return p.emit(layer, 231)["total"]


def add(layer, survey, root):
    rows = outlines(root)
    return {
        "church_neighbors": el_camino(layer, survey, rows),
        "st_michael": post(layer, survey, rows),
        "awaken": oquendo(layer, survey, rows),
        "rainbow": quail(layer, survey, rows),
        "mountain_west": mountain(layer),
        "warehouse": creel(layer, survey, rows),
        "ashley": ashley(layer),
        "life_time": lifetime(layer),
        "badura": badura(layer, rows),
    }
