"""The completed OMNIA and BLVD footprints inside the illustrated Strip.

EPSG:32611 minus (650000, 3990000), in metres. OpenStreetMap contributors
(ODbL) way 1424222051 and the OMNIA foundation outline, Dec 2026 extract.
Terraces fitted to the operator diagrams and overhead controls documented in
DISTRICTS. Material colours and deck heights are deliberately estimates.
Do not paint the street, the Caesars drive, or a fixed light or shadow.
"""

import itertools

import shapely as sh

from .citygaps import CEMENT, CLOUD, PALE, PEBBLE, SEAM, deck, seams
from .southwest import GAP, GLASS, PVC, TILT, TRIM, campus, ink

PLASTER = ink("dfceb4", "38323a")
COPING = ink("eddcc2", "39323e")
PLUNGE = ink("419eaa", "153241")
DEEP = ink("347e91", "192c3a")
PAVING = ink("988776", "262331")
GLAZE = ink("5c6060", "1f202e")
RED = ink("ab4f40", "50292a")
BRONZE = ink("916948", "332431")
CONCRETE = ink("aaa599", "262537")


def court(p, shape, h, color):
    for area in sh.get_parts(shape):
        if area.geom_type == "Polygon" and area.area > 0.05:
            p.roof(list(area.exterior.coords), h, color)


def pools():
    # Trace the common curved outline first. The diagonal is a dry break
    # through the two rounded basins, rather than a connecting channel.
    band = sh.LineString([(14388.5, 8428.6), (14388.5, 8447.0)]).buffer(4.2)
    gap = sh.LineString([(14380, 8442.25), (14397, 8433.75)]).buffer(0.83)
    return sorted(sh.get_parts(band.difference(gap)), key=lambda g: g.centroid.y)


def omnia():
    p = campus(14386, 8446, 92, 68)
    foundation = sh.Polygon(
        [
            (14348, 8398),
            (14366, 8421),
            (14368, 8487),
            (14376, 8494),
            (14405, 8494),
            (14410, 8397),
        ]
    )
    floor = foundation.intersection(
        sh.Polygon(
            [(14369, 8401), (14405, 8401), (14404, 8489), (14377, 8489), (14369, 8481)]
        )
    )
    deck(p, floor, 2, PLASTER, GLAZE, edge=1.35)
    seats = sh.box(14379, 8415, 14398, 8463)
    court(p, seats, 2, PEBBLE)
    for pool in pools():
        court(p, pool.buffer(1.1), 2, COPING)
        court(p, pool, 2, PLUNGE)
        court(p, pool.buffer(-2.3), 2, DEEP)
    for x in [14380, 14397]:
        plunge = sh.LineString([(x, 8428), (x, 8448)]).buffer(1.06)
        court(p, plunge.buffer(0.7), 2, COPING)
        court(p, plunge, 2, PLUNGE)
    # The elevated bar bows out toward the pool. The side galleries
    # are separated from the central deck and step down at the stage.
    top = floor.intersection(
        sh.Polygon(
            [
                (14368, 8463),
                (14380, 8463),
                (14388, 8461),
                (14396, 8463),
                (14406, 8463),
                (14406, 8490),
                (14368, 8490),
            ]
        )
    )
    deck(p, top, 4, PALE, GLASS, 2, edge=1.0)
    court(p, top.buffer(-3), 4, PAVING)
    deck(
        p,
        top.intersection(sh.box(14371, 8481, 14403, 8489)),
        6,
        PLASTER,
        TILT,
        4,
        edge=1,
    )
    for x0, x1 in [(14370, 14378), (14399, 14404)]:
        gallery = sh.box(x0, 8418, x1, 8462).intersection(floor)
        deck(p, gallery, 4, COPING, PEBBLE, 2, edge=0.75)
        seams(p, gallery, x0 + 1, 8420, x0 + 1, 8461, 4, 1.4, TRIM)
    court(p, sh.box(14382, 8415, 14395, 8423), 2, PALE)
    deck(p, sh.box(14380, 8405, 14397, 8415), 4, SEAM, GAP, 2, edge=1.1)
    return p


# Simplify only short bends and small equipment setbacks. Preserve the two
# service returns, the concave west entrance and the curved SW corner.
BLVD = sh.Polygon(
    [
        (14512, 7264),
        (14513, 7251),
        (14494, 7251),
        (14490, 7245),
        (14491, 7227),
        (14487, 7220),
        (14487, 7210),
        (14490, 7206),
        (14490, 7184),
        (14487, 7183),
        (14489, 7166),
        (14542, 7167),
        (14552, 7171),
        (14557, 7174),
        (14560, 7186),
        (14579, 7186),
        (14579, 7194),
        (14576, 7196),
        (14560, 7196),
        (14560, 7192),
        (14556, 7192),
        (14556, 7201),
        (14566, 7204),
        (14561, 7207),
        (14561, 7214),
        (14556, 7214),
        (14556, 7275),
        (14548, 7276),
        (14547, 7291),
        (14549, 7291),
        (14549, 7288),
        (14556, 7288),
        (14556, 7313),
        (14558, 7313),
        (14558, 7327),
        (14575, 7327),
        (14575, 7336),
        (14562, 7336),
        (14562, 7347),
        (14560, 7347),
        (14560, 7343),
        (14554, 7341),
        (14553, 7350),
        (14503, 7349),
        (14503, 7345),
        (14493, 7345),
        (14493, 7352),
        (14488, 7352),
        (14490, 7287),
        (14489, 7278),
        (14512, 7279),
    ]
)


def blvd():
    p = campus(14527, 7259, 128, 94)
    deck(p, BLVD, 5, CONCRETE, GLAZE, edge=1.55)
    west = [
        (14488, 7352),
        (14490, 7287),
        (14489, 7278),
        (14512, 7279),
        (14512, 7264),
        (14513, 7251),
        (14494, 7251),
        (14490, 7245),
        (14491, 7227),
        (14487, 7220),
        (14487, 7210),
        (14490, 7206),
        (14490, 7184),
        (14487, 7183),
        (14489, 7166),
        (14542, 7167),
    ]
    for a, b in itertools.pairwise(west):
        p.wall(a, b, 2, 3, PEBBLE)
        p.wall(a, b, 4, 5, CLOUD)
    # The open court continues along the back of the western restaurants.
    court(p, sh.box(14514, 7279, 14531, 7335), 5, PAVING)
    court(p, sh.box(14515, 7211, 14529, 7263), 5, PEBBLE)
    court(p, sh.box(14492, 7210, 14513, 7233), 5, PALE)
    seams(p, BLVD, 14504, 7266, 14519, 7276, 5, 3.5, GLASS)
    seams(p, BLVD, 14504, 7267, 14519, 7277, 5, 1.0, TRIM)
    for plan in [
        [(14494, 7304), (14507, 7304), (14507, 7348), (14494, 7348)],
        [
            (14512, 7336),
            (14532, 7336),
            (14532, 7290),
            (14524, 7271),
            (14534, 7271),
            (14549, 7291),
            (14549, 7347),
            (14512, 7347),
        ],
        [(14529, 7209), (14549, 7209), (14549, 7255), (14529, 7255)],
        [(14491, 7233), (14513, 7233), (14513, 7250), (14491, 7250)],
        [(14510, 7174), (14549, 7174), (14549, 7201), (14510, 7201)],
        [(14493, 7189), (14501, 7189), (14501, 7197), (14493, 7197)],
    ]:
        top = sh.Polygon(plan).intersection(BLVD)
        deck(p, top, 7, PVC, BRONZE, 5, edge=1.35)
        court(p, top.buffer(-3), 7, CLOUD)
    # The red band belongs to the curved bay, not the entire frontage.
    bay = sh.box(14492, 7280, 14514, 7304).buffer(-5).buffer(5)
    deck(p, bay, 7, RED, RED, 5, edge=0)
    court(p, bay.buffer(-2.1), 7, CEMENT)
    seams(p, BLVD, 14551, 7293, 14551, 7340, 5, 2, TRIM)
    seams(p, BLVD, 14552, 7210, 14552, 7265, 5, 2, SEAM)
    return p


def pylon():
    """Entrance island, ~36 m high. Draw each face on the upright sign plane.

    The reader is blank. No active ad, outline bulbs, or light cone are
    supported by the observations after the September 2026 power loss.
    """
    p = campus(15348, 10685, 36, 42)

    def pin(s, u=-1.4):
        return (15348 + 0.895 * s + 0.446 * u, 10685 - 0.446 * s + 0.895 * u)

    a, b = p._xy([pin(-12), pin(12)])
    slope = (b[1] - a[1]) / (b[0] - a[0])

    def face(points, color):
        pts = p._xy([pin(s) for s, z in points])
        pts[:, 1] -= [z * 0.275 for s, z in points]
        p._fill(pts, (a[0], a[1], slope), color)

    def pane(s, t, z, h, paint):
        face([(s, z), (t, z), (t, h), (s, h)], paint)

    # Keep the caster close to the measured, narrow centre plane. The
    # shoulders thin toward the two high points of the 3DEP profile.
    for width, h in [(8, 13), (5, 17), (3.1, 20)]:
        p.casters.append(
            (p._xy([pin(-width), pin(width), pin(width, 1.9), pin(-width, 1.9)]), h)
        )

    ochre = ink("d8ac55", "30252b")
    rose = ink("b96562", "34212c")
    board = ink("423844", "161624")
    paper = ink("e7d7ba", "363442")
    pane(-1.4, 1.4, 0, 9, BRONZE)
    for s in [-5, 5.5]:
        face([(s - 3.5, 0), (s - 2.5, 2), (s, 2.5), (s + 2.5, 2), (s + 3.5, 0)], rose)
        pane(s - 0.8, s + 0.8, 0.5, 1.8, ochre)
    face([(-12, 7), (-10, 4), (-8, 2), (-1, 2), (-1, 8), (-7, 8), (-8, 6)], ochre)
    face([(1, 2), (10, 2), (10, 4), (7, 6), (7, 8), (1, 8)], ochre)
    for s in [-4, 4]:
        pane(s - 3, s + 3, 6.5, 8.3, paper)
    pane(-8, 8, 8, 20.5, ochre)
    pane(-7.4, 7.4, 14, 20, board)
    pane(-7.4, -2.7, 8.7, 13.3, board)
    pane(-2, 7.4, 8.7, 13.3, board)
    pane(-8, 8, 20.5, 25, rose)
    for z in [21, 23]:
        pane(-6.1, 6.1, z, z + 1.3, paper)
    face([(-11, 21), (-10, 24), (-6, 26), (-6, 23)], paper)
    face([(-8, 25), (-5, 28), (-4, 31), (-2, 31), (0, 28), (5, 26), (7, 25)], ochre)
    face([(-5, 31), (-3, 36), (0, 31)], rose)
    face([(-5, 31), (-3, 27), (0, 27), (1, 31), (-2, 33)], paper)
    pane(-2.4, -0.4, 29.2, 30.7, RED)
    pane(4, 5, 25, 33, paper)
    face(
        [(2.4, 33.5), (3.5, 35.8), (5.8, 35.8), (7, 33.5), (6, 31.2), (3.5, 31.2)], rose
    )
    pane(4, 5.5, 32, 34.7, paper)
    return p


def add(layer, survey, root):
    return {
        name: factory().emit(layer, 236)["total"]
        for name, factory in [("OMNIA", omnia), ("BLVD", blvd), ("Circus", pylon)]
    }
