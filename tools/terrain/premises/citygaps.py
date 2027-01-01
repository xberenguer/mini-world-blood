"""West campuses, hospital and parking deck. EPSG:32611 metres minus (650000,3990000).

Overture Maps Buildings December 2026, OpenStreetMap contributors (ODbL),
USDA NAIP May 2024. Upper steps follow NV_ClarkCo_2_B22 classified returns
above nearby ground. Exclude USGS noise classes 7/18. Heights are rounded
estimates. Only surveyed plans cast shadows. Paint open joints, material
changes and parapets with independent day and night colours.
"""

import shapely as sh
from shapely.affinity import translate

from . import campusgrounds
from .districtsurvey import read
from .southwest import BRIGHT, GAP, GLASS, PVC, TILT, TRIM, campus, ink

# One plan per physical building. Bonanza also intersects Charleston.
PANELS = {
    "Chinatown": {
        (8, 14447): "Lindell",
        (14, 8919): "ChandllW",
        (14, 8910): "ChandllE",
        (14, 10402): "PavilionWest",
    },
    "Cameron": {(9, 9316): "Bonanza"},
    "Charleston": {
        (9, 12148): "Rawson",
        (9, 10743): "Regional",
        (9, 10502): "Ridge",
        (26, 2084): "James",
    },
    "ElCamino01": {(5, 8268): "Hospital", (5, 7147): "Stands"},
    "ElCamino00": {(5, 7944): "Axiom", (5, 7383): "Awaken"},
    "ElCamino10": {(5, 9828): "Mohawk"},
}
PEBBLE = ink("b9a68f", "262332")
PALE = ink("dfd2bc", "34313a")
STUCCO = ink("c4aa94", "2c2534")
BRICK = ink("986b59", "241e28")
CEMENT = ink("c5c3bb", "323340")
PITCH = ink("c2aea1", "2b2530")
STONE = ink("ae8975", "2a232a")
CLAY = ink("be8967", "30252d")
LIGHT = ink("d3b296", "322b32")
SEAM = ink("aea897", "292836")
DECK = ink("b0b2af", "232937")
DRIVE = ink("949390", "222431")
SAND = ink("d7bfa0", "302936")
CLOUD = ink("d3d4cc", "313140")


def plans(root, panels):
    sheets = {}
    for panel, keys in panels.items():
        for j, k, _meta, wkb in read(root, panel + "-overture"):
            if (j, k) in keys:
                name = keys[j, k]
                shape = translate(sh.from_wkb(wkb), -650000, -3990000)
                if name in sheets or not shape.is_valid or shape.geom_type != "Polygon":
                    raise ValueError("Unverified plan at " + name)
                sheets[name] = shape
    if len(sheets) != sum(map(len, panels.values())):
        raise ValueError("Incomplete site survey")
    return sheets


def border(p, poly, h, width=1.35, color=SEAM):
    # Inner parapet. It cannot bridge a roof opening or spill into a street.
    edge = poly.difference(poly.buffer(-width, join_style="mitre"))
    for ring in sh.get_parts(edge):
        if ring.geom_type == "Polygon" and ring.area > 0.2:
            delta = [0, h / 2]
            p._fill(
                p._xy(ring.exterior.coords) - delta,
                h,
                color,
                [p._xy(v.coords) - delta for v in ring.interiors],
            )


def deck(p, site, h, roof, side=TILT, lo=0, *, edge=1.35):
    for part in sh.get_parts(site):
        if part.geom_type != "Polygon" or part.area < 0.5:
            continue
        p.building(part, h, roof, side, lo)
        if edge:
            border(p, part, h, edge)


def inset(p, site, ring, h, roof, side, lo):
    deck(p, site.intersection(sh.Polygon(ring)), h, roof, side, lo, edge=1.08)


def seams(p, site, x1, y1, x2, y2, h, thickness=1.7, color=TRIM):
    stroke = sh.LineString([(x1, y1), (x2, y2)]).buffer(thickness / 2, cap_style="flat")
    for part in sh.get_parts(site.intersection(stroke)):
        if part.geom_type == "Polygon" and part.area > 0.1 and not part.interiors:
            p.roof(part.exterior.coords, h, color)


def school(p, site):
    # Three upper roofs. The central passage has a south diagonal and
    # links the north and east wings around a 42 x 27 metre opening.
    deck(p, site, 2.8, PVC, STONE)
    deck(p, site.intersection(sh.box(8460, 12440, 8630, 12502)), 3.45, PALE, STONE, 2.8)
    mid = [
        (8544, 12499),
        (8640, 12503),
        (8637, 12547),
        (8595, 12547),
        (8591, 12569),
        (8562, 12566),
        (8562, 12527),
        (8556, 12527),
        (8554, 12536),
        (8546, 12536),
    ]
    inset(p, site, mid, 4.65, BRIGHT, PEBBLE, 2.8)
    east = [
        (8638, 12561),
        (8681, 12562),
        (8686, 12470),
        (8652, 12469),
        (8651, 12491),
        (8638, 12490),
    ]
    inset(p, site, east, 5.95, CLOUD, TILT, 2.8)
    inset(
        p,
        site,
        [(8557, 12578), (8604, 12579), (8604, 12602), (8556, 12600)],
        5.7,
        BRIGHT,
        TILT,
        2.8,
    )
    for a, b, c, d in (
        (8468, 12534, 8546, 12535),
        (8522, 12536, 8520, 12585),
        (8467, 12506, 8547, 12508),
        (8504, 12506, 8523, 12534),
    ):
        seams(p, site, a, b, c, d, 2.8, 2.2, TRIM)
    seams(p, site, 8462, 12467, 8546, 12469, 3.45, 1.8, TILT)
    seams(p, site, 8638, 12510, 8684, 12511, 5.95, 2.1, SEAM)
    seams(p, site, 8652, 12491, 8684, 12492, 5.95, 2, PVC)
    seams(p, site, 8548, 12533, 8548, 12509, 4.65, 3, BRIGHT)
    # Distinct service pad on the upper east block.
    inset(
        p,
        site,
        [(8653, 12516), (8670, 12516), (8670, 12532), (8653, 12532)],
        6.35,
        PVC,
        TILT,
        5.95,
    )


def hospital(p, site):
    # The apparent voids in the outline are lower decks, unlike the
    # open courts at Bonanza and Silver Ridge. East helipad stays open.
    for hole in site.interiors:
        deck(p, sh.Polygon(hole), 2.5, PITCH, STONE)
    deck(p, site, 3.4, PALE, STONE)
    west = [
        (8349, 5437),
        (8380, 5427),
        (8386, 5270),
        (8357, 5276),
        (8351, 5283),
        (8355, 5400),
    ]
    inset(p, site, west, 6.75, CEMENT, STUCCO, 3.4)
    north = [(8348, 5437), (8379, 5427), (8378, 5350), (8353, 5350)]
    inset(p, site, north, 8.9, CLOUD, PEBBLE, 6.75)
    for a, b, c, d in (
        (8390, 5399, 8466, 5400),
        (8403, 5366, 8470, 5368),
        (8434, 5323, 8431, 5466),
    ):
        seams(p, site, a, b, c, d, 3.4, 1.65, TRIM)
    # Four measured roof-equipment banks above the east deck.
    for x, y, l in [
        (8405, 5428, 14),
        (8432, 5438, 10),
        (8409, 5362, 16),
        (8443, 5370, 13),
    ]:
        pad = sh.box(x, y, x + 5, y + l).intersection(site)
        deck(p, pad, 3.95, BRIGHT, TRIM, 3.4, edge=0)
    # White SW bed tower, mechanically distinct raised centre strip.
    a, b = (8268, 5292), (8337, 5335)
    base = sh.LineString([a, b]).buffer(12, cap_style="square")
    deck(p, base, 9.0, BRIGHT, STUCCO)
    cap = sh.LineString([(8268, 5292), (8336, 5334)]).buffer(4.7, cap_style="flat")
    deck(p, cap, 10.75, CEMENT, TRIM, 9, edge=1.1)
    for h in (2, 4.1, 6.2):
        for u, v in zip(base.exterior.coords, list(base.exterior.coords)[1:]):
            if sh.distance(sh.Point(u), sh.Point(v)) > 28:
                p.wall(u, v, h, h + 0.67, GLASS)


def rawson(p, site):
    # The large central void and the internal white courts stay open.
    deck(p, site, 3.1, PITCH, STONE)
    deck(
        p, site.intersection(sh.box(9380, 12356, 9542, 12435)), 3.65, STUCCO, BRICK, 3.1
    )
    band = sh.LineString(
        [(9412, 12366), (9422, 12376), (9477, 12379), (9498, 12398)]
    ).buffer(5.4, join_style="mitre")
    for section in sh.get_parts(site.intersection(band)):
        if section.area > 1:
            p.roof(section.exterior.coords, 3.65, PVC)
    for ring in (
        [
            (9486, 12424),
            (9510, 12408),
            (9532, 12426),
            (9520, 12404),
            (9530, 12384),
            (9486, 12418),
        ],
        [(9456, 12400), (9464, 12398), (9464, 12382), (9456, 12382)],
        [(9397, 12376), (9416, 12358), (9422, 12370), (9401, 12385)],
    ):
        inset(p, site, ring, 5, PALE, STONE, 3.65)


def axiom(p, site):
    ramp = sh.box(7779, 2867, 7810, 2885)
    deck(p, site, 3.45, DRIVE, GAP)
    # Separate heights on opposite sides, north and south drive aisles.
    edge = site.difference(ramp)
    for x0, x1, h, c in ((7750, 7798, 5.05, DECK), (7798, 7840, 4, CEMENT)):
        side = edge.intersection(sh.box(x0, 2845, x1, 2906))
        deck(p, side, h, c, GLASS, 3.45)
        for y in [2853, 2898]:
            seams(p, side, x0, y, x1, y + 0.5, h, 1.6, TRIM)
            for x in range(x0 + 2, x1, 3):
                seams(p, side, x, y, x, y + (5 if y > 2880 else -5), h, 0.36, BRIGHT)
    deck(
        p,
        site.intersection(sh.box(7829, 2898, 7836, 2905)),
        6.9,
        BRIGHT,
        TRIM,
        4,
        edge=0,
    )


def draw(name, site):
    x0, y0, x1, y1 = site.bounds
    if name == "Hospital":
        x0 = 8245
    p = campus(
        (x0 + x1) / 2,
        (y0 + y1) / 2,
        int(0.32 * (x1 - x0 + y1 - y0)) + 36,
        int(0.23 * (x1 - x0 + y1 - y0)) + 38,
    )
    if name in ("ChandllW", "ChandllE", "Awaken") and len(site.interiors) != 1:
        raise ValueError("Expected open court")
    if name == "Bonanza":
        p = campusgrounds.school()
        school(p, site)
    elif name == "Axiom":
        axiom(p, site)
    elif name == "Hospital":
        p = campusgrounds.hospital()
        hospital(p, site)
    elif name == "Rawson":
        rawson(p, site)
    elif name == "Regional":
        deck(p, site, 3, PVC, STONE)
        upper = site.intersection(sh.box(9266, 12752, 9293, 12777))
        deck(p, upper, 6, ink("96a1a2", "292932"), TILT, 3)
    elif name == "Ridge":
        deck(p, site, 2.65, LIGHT, BRICK)
        for line in (
            (8634, 12855, 8734, 12858),
            (8738, 12853, 8736, 12915),
            (8636, 12908, 8712, 12910),
        ):
            seams(p, site, *line, 2.65, 1.8, CLAY)
    elif name == "James":
        deck(p, site, 6.25, PVC, PEBBLE)
        seams(p, site, 11045, 13940, 11035, 13965, 6.25, 3.4, TRIM)
    elif name == "Lindell":
        deck(p, site, 2.6, BRIGHT, PEBBLE)
        deck(
            p, site.intersection(sh.box(10449, 9112, 10498, 9155)), 5.2, PVC, BRICK, 2.6
        )
        seams(p, site, 10449, 9118, 10449, 9149, 5.2, 2.4, SEAM)
    elif name in ("ChandllW", "ChandllE"):
        # Two distinctly different lengths of open court. Both have the
        # same setback to the central walkway, pool and parking surface.
        if name == "ChandllW":
            p = campus(12075, 10246, 70, 53)
            p.roof(
                [(12087, 10232), (12085, 10265), (12130, 10267), (12131, 10232)],
                0,
                DRIVE,
            )
            p.roof(
                [(12108, 10238), (12107, 10252), (12115, 10252), (12116, 10238)],
                0,
                ink("59989d"),
            )
            for x in (12095, 12124):
                campusgrounds.bank(p, (x, 10236), (x - 1, 10263), 6, 10)
        h = 3.2 if name == "ChandllW" else 3.1
        deck(p, site, h, CLOUD, PEBBLE, edge=1.2)
        for x in (x0 + 12, x1 - 12):
            seams(p, site, x, y0, x - 1.8, y1, h, 1.1, SEAM)
    elif name == "Awaken":
        deck(p, site, 2.2, TRIM, STUCCO, edge=0.85)
        for x in (7726, 7746):
            seams(p, site, x, 4258, x - 1, 4290, 2.2, 3.4, GLASS)
    elif name == "Stands":
        # Upper walkway on the west, treads down to the track on the east.
        deck(p, site, 1.5, PVC, TILT, edge=0)
        for x, h, c, lo in [(7977, 2.05, CEMENT, 1.5), (7973, 2.7, BRIGHT, 2.05)]:
            deck(
                p,
                site.intersection(sh.box(7963, 5098, x, 5175)),
                h,
                c,
                TILT,
                lo,
                edge=0,
            )
        for y in (5111, 5136, 5163):
            seams(p, site, 7964, y, 7986, y, 2.7, 1.5, TILT)
    elif name == "PavilionWest":
        deck(p, site, 4.1, PVC, TILT)
        west = site.intersection(sh.box(12998, 8766, 13027, 8804))
        deck(p, west, 5.25, BRIGHT, PEBBLE, 4.1)
    elif name == "Mohawk":
        # The 26–28 ft interior informs this approximate exterior step.
        deck(p, site, 4.8, BRIGHT, TILT)
        seams(p, site, 10831, 3993, 10891, 3997, 4.8, 1.4, TRIM)
    else:
        raise ValueError("Unknown site")
    return p


def add(layer, survey, root):
    west, inner = layer.relief
    result = {}
    try:
        for name, site in plans(root, PANELS).items():
            plate = draw(name, site)
            start, _, width, _ = plate.window
            if start <= -867 < start + width or start < -3555:
                raise ValueError("Split site requires both light grids")
            layer.relief = west if start < -867 else inner
            result[name] = plate.emit(layer, 235)["total"]
    finally:
        layer.relief = None
    return result
