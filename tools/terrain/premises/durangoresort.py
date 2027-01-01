"""Durango Casino & Resort, VPR1 insert over the southwest district.

UTM 11N offsets from 654000, 3992000. Source plan © OpenStreetMap
contributors, ODbL, w1170364751 v8 and w1170364750 v2 vicinity, Dec 2026.
USDA NAIP May 16 2024 and the Sept 12 2025 overhead establish the older
decks, yard, terraces and mechanical runs. Station Casinos' Dec 2025
south garage photo, 2026 property map and Suffolk's Dec 28 2026 topping-out
photo supersede the two old parking lots. No imagery or input files required.

One rise unit is half a sample. The 216 ft tower estimate (NSHE June 2025,
BFF10b p21, and Vegas Inc Oct 17 2022) gives 36. The other heights retain
the BSN1 register or fit nearby visible storeys. They are not lidar readings.
VPR1 holds projected receivers only. caster_runs exposes the principal
ground changes separately for a solar consumer. Never bake a sun direction.
"""

import itertools

import numpy as np
import shapely as sh

from ..south_district.grid import utm
from .layers import Layer, Survey
from .siteplate import Plate

LEFT, TOP, WIDTH, HEIGHT = -496, 3374, 214, 146
S = 6
ORIGIN = (654000, 3992000)
GROUPS = ("podium", "west_deck", "south_deck", "terraces", "garden", "north", "tower")
TOWER = [(617.37, 253.37), (641.04, 253.77), (640.05, 311.8), (616.5, 311.4)]
SOUTH = [(694, 114), (792, 115.6), (790, 248.3), (692, 246.7)]
LINK = [
    (693, 246.5),
    (790, 248),
    (789, 266),
    (777, 266),
    (777, 276),
    (750, 281),
    (694, 279),
]
# The former lot is a work boundary. Leave the wedge, truck apron, marquee
# and perimeter drive open beyond the two partial slabs.
REAR = [
    (642, 447),
    (679, 447),
    (719, 440),
    (744, 440),
    (744, 479),
    (719, 479),
    (719, 488),
    (641, 489),
]
FRONT = [(641, 486), (691, 486), (690, 539), (666, 548), (640, 548)]
# Retain the steps of the original low-rise footprint on both sides of
# the garage junction, including the south hotel bay and the patio insets.
HOUSE = [
    (569.8, 428.1),
    (571, 356.7),
    (567.8, 356.7),
    (569.3, 265.7),
    (581, 265.8),
    (581.2, 256.6),
    (599.6, 256.9),
    (599.4, 266.5),
    (617.15, 266.77),
    (617.37, 253.37),
    (641.04, 253.77),
    (640.82, 266.81),
    (656.2, 267.5),
    (688.9, 267.6),
    (688.7, 276.4),
    (760.2, 277.6),
    (759.8, 300.6),
    (753.6, 300.5),
    (753.4, 309.6),
    (762.9, 307.3),
    (768, 327.9),
    (750.1, 332.3),
    (744.2, 332.1),
    (743.5, 351),
    (769.1, 344.8),
    (773.6, 363.3),
    (767.2, 364.9),
    (770.5, 378.3),
    (776.8, 376.7),
    (780.9, 393.4),
    (783, 394.7),
    (773.7, 425.4),
    (759.8, 421.2),
    (730, 421),
    (730, 414.7),
    (679.4, 414.5),
    (664.6, 428.4),
    (643.1, 428.1),
    (643, 435.7),
    (635.8, 435.6),
    (635.9, 429.2),
]
WEST = [
    (538, 539.8),
    (538.3, 523.8),
    (538.7, 518.3),
    (540.3, 427.7),
    (569.8, 428.1),
    (635.9, 429.2),
    (635.8, 435.6),
    (635.414, 453.107),
    (634.238, 542.214),
    (629.3, 542.1),
    (629.2, 548.2),
    (568.5, 547.3),
    (542.7, 547),
    (542.8, 541.7),
    (539.8, 541.6),
]


def _ink(day, night):
    # Night here is before the shared exposure curve, with no glow halo.
    return tuple(bytes.fromhex(day + night))


IVORY = _ink("e1d2b5", "66543e")
CAP = _ink("f0e6cf", "786443")
STONE = _ink("c4b08d", "584d41")
JOINT = _ink("877d70", "39363a")
BRONZE = _ink("77533e", "4e4039")
GLASS = _ink("483c39", "3a3437")
OPEN = _ink("413f42", "302e34")
STEEL = _ink("646a70", "3b3d44")
PVC = _ink("e2dfd3", "474650")
EDGE = _ink("f2ecdc", "5a5555")
SEAM = _ink("bfb8ab", "404049")
LEAF = _ink("526442", "252c30")
PAVERS = _ink("c7b99f", "504844")


def _box(a, b, c, d):
    return [(a, b), (c, b), (c, d), (a, d)]


class _Plate(Plate):
    def __init__(self):
        super().__init__(ORIGIN, (LEFT, TOP, WIDTH, HEIGHT), GROUPS, S)


def _tower(p):
    p.group = GROUPS.index("tower")
    # Rectify the eastward lean in the overhead. The end wall is the actual
    # 23.6 m OSM return just west of hotel valet. It is not the roof centroid.
    a, b, _c, d = map(np.asarray, TOWER)

    def sw(u, v):
        return a + u * (b - a) / 23.6 + v * (d - a) / 58

    def plan(x, y, u, v):
        return [sw(i, j) for i, j in _box(x, y, u, v)]

    def west(i, j, low, high, ink):
        p.wall(sw(0, i), sw(0, j), low, high, ink)

    p.solid(TOWER, 35, IVORY, IVORY)
    p.wall(a, b, 0, 35, _ink("dfcba4", "866a46"))
    # Two deep slots in the cream end, and the return to the long glazing.
    for i, j in [(13.4, 15.2), (20.3, 21.45)]:
        p.wall(sw(i, 0), sw(j, 0), 2.5, 31.8, BRONZE)
    west(4.8, 55.9, 4, 31.5, _ink("6e4b32", "45383a"))
    west(1.8, 4, 5.6, 31.5, BRONZE)
    # The copper curtain wall reads as one surface at native scale.
    # Thin floor reveals alternate with the much larger asymmetric frame.
    for z in np.arange(7.0, 31.0, 2.08):
        west(4.8, 55.9, z, z + 0.33, GLASS)
    for t in np.arange(7, 55, 3.85):
        west(t, t + 0.44, 5, 31.5, _ink("997655", "55443b"))
    for u, v in [
        (4, 5.5),
        (7, 8.5),
        (16, 17.5),
        (20.6, 21.9),
        (34.5, 35.9),
        (38.5, 39.9),
        (54, 55.3),
    ]:
        west(u, v, 5, 31.5, IVORY)
    for z in (10.6, 13.9, 17.3, 20.6, 24.0, 27.3):
        west(2, 20.8, z, z + 0.72, IVORY)
    west(34.7, 55.8, 11.9, 12.7, IVORY)
    west(34.7, 55.8, 14.7, 15.5, IVORY)
    west(44.1, 45, 12.2, 15.0, IVORY)
    # North end of the parapet. The complete DURANGO wordmark spans
    # about six native samples. Keep its dark footprint, no text overlay.
    west(8, 58, 31.1, 31.9, CAP)
    west(30.8, 52.3, 32.45, 33.85, _ink("3d342a", "977e54"))
    p.solid(plan(-0.8, 0, 24.3, 58.6), 35.4, CAP, STONE, 34.5)
    p.solid(plan(0, -1.5, 24.5, 10.8), 36, EDGE, IVORY, 34)
    p.roof(plan(3.2, 11, 19.4, 56), 35.45, JOINT)
    p.roof(plan(4.7, 12, 18, 55), 35.5, _ink("b1aa9a", "48454a"))
    p.roof(plan(13.4, 12.4, 18, 54.4), 35.6, STEEL)
    for n in (17, 29, 42):
        p.roof(plan(5.3, n, 11.8, n + 4.7), 35.9, EDGE)


def _deck(p, south):
    p.group = GROUPS.index("south_deck" if south else "west_deck")
    outer = SOUTH if south else WEST
    anchor = np.array(outer[0] if south else outer[3])
    width, length = (98, 132) if south else (95, 118)

    def at(u, v):
        return anchor + [u - 0.016 * v, v + 0.016 * u]

    def rect(a, b, c, d):
        return [at(u, v) for u, v in _box(a, b, c, d)]

    deck = _ink("a19e98", "403f48") if south else _ink("b9bdb9", "474951")
    field = _ink("939292", "3c3c45") if south else _ink("a6acaa", "43454c")
    p.solid(outer, 10, deck, OPEN)
    # Light spandrels, recessed open levels and piers. Geometry remains
    # behind both the podium and the projecting west stair screen.
    faces = [(0, 3), (0, 1)] if south else [(3, 2), (2, 1), (1, 0), (3, 4)]
    for i, j in faces:
        a, b = np.array(outer[i]), np.array(outer[j])
        distance = np.linalg.norm(b - a)
        along = (b - a) / distance
        # Keep the deep pairs of bays legible across the five native
        # screen rows. The two intervening rails are narrower.
        for z, thick in [(2, 0.37), (4.1, 0.89), (6, 0.36), (8.2, 0.92), (10, 0.74)]:
            p.wall(a, b, z - thick, z, IVORY)
        for t in np.linspace(1, distance - 1, round(distance / 8.7) + 1):
            q = a + t * along
            p.wall(q - along, q + along, 0, 9.8, IVORY)
    if south:
        # Perforated central veil on the west facade, beside the entry.
        def screen(t):
            return anchor + t * (np.array(SOUTH[-1]) - anchor) / length

        p.wall(screen(52), screen(73), 0.6, 10, IVORY)
        for t in np.arange(53, 73, 2.6):
            p.wall(screen(t), screen(t + 1.15), 1, 9.7, JOINT)
        for z in (3, 5.7, 8.4):
            p.wall(screen(52), screen(73), z, z + 0.58, STONE)
    # Parallel double ranks visible on the exposed deck. Resolve the
    # actual painted divisions at subpixel scale. No stationary car dots.
    p.rim(outer, 1.7, 10, EDGE)
    for centre in np.arange(15.5, length - 5, 19.25):
        for side in (-1, 1):
            v = centre + side * 2.65
            p.roof(rect(6, v - 2.45, width - 6, v + 2.45), 10, field)
            for u in np.arange(6.5, width - 5.9, 2.75):
                p.band(at(u, v - 2.42), at(u, v + 2.42), 0.29, 10, EDGE)
        p.band(at(6, centre), at(width - 6, centre), 0.87, 10, EDGE)
    if not south:
        # The NW deck has an inset on the long west side and a separate
        # projecting lift by the joint. Keep the detached utility building.
        p.roof(rect(0.6, 67, 19.3, 97), 10, JOINT)
        p.roof(rect(0.8, 68, 17.3, 96), 10, _ink("c2c0b7", "484852"))
        p.band(at(17.8, 67), at(17.8, 96), 2.1, 10, STEEL)
        p.solid(rect(86, 0, 95, 9), 11.5, EDGE, STONE, 10)
        for u, v in [(3, 3), (width - 7, length - 8), (4, length - 8)]:
            p.roof(rect(u - 1, v - 1, u + 3, v + 3), 10, SEAM)
            p.roof(rect(u, v, u + 2, v + 2), 10, JOINT)


def _podium(p):
    p.group = GROUPS.index("podium")
    p.solid(HOUSE, 10, PVC, STONE)
    p.rim(HOUSE, 1.8, 10, EDGE)
    # Ballroom projection, service face and garden-facing bronze glazing.
    west = _ink("b8a286", "594b43")
    p.wall((567.8, 356.7), (569.3, 265.7), 0, 10, west)
    p.wall((569.3, 265.7), (581, 265.8), 0.8, 6.2, BRONZE)
    p.wall((581.2, 256.6), (599.6, 256.9), 0.6, 5, GLASS)
    p.wall((599.4, 266.5), (617.2, 266.8), 0.5, 5, BRONZE)
    for e in [582, 586, 591, 596]:
        p.wall((e, 256.6), (e + 1.1, 256.6), 0.4, 5.5, IVORY)
    p.solid(_box(575, 300, 613, 340), 11.2, _ink("d6cec0", "45444d"), STONE, 10)
    p.rim(_box(575, 300, 613, 340), 2, 11.2, EDGE)
    p.roof(_box(572, 273, 614, 287), 10, _ink("d2c9b9", "44424b"))
    p.band((575, 287), (613, 287), 1.9, 10, SEAM)
    # Long central white roof and the dogleg where the lower bays begin.
    center = [
        (627, 332),
        (647, 332),
        (647, 327),
        (711, 327),
        (711, 353),
        (731, 353),
        (731, 413),
        (677, 413),
        (663, 425),
        (627, 425),
    ]
    p.solid(center, 11, _ink("ebe7d9", "4c4951"), JOINT, 10)
    p.rim(center, 1.3, 11, EDGE)
    for a, b in [
        ((646, 270), (646, 322)),
        ((656, 270), (656, 322)),
        ((657, 321), (710, 321)),
        ((583, 341), (625, 341)),
    ]:
        p.band(a, b, 1.7, 10, SEAM)
    p.roof(_box(644, 273, 654, 317), 10, _ink("b2b2a8", "42424a"))
    # The mechanical bank is a measured series of compact transverse
    # units on a common bed, interrupted by the long pale return duct.
    p.roof(_box(601, 342, 626, 416), 10, _ink("aaa9a1", "383941"))
    p.band((622, 342), (622, 414), 4.4, 10, EDGE)
    for n in [346, 353.5, 361, 368, 376, 383.5, 391, 398.5, 405, 412]:
        p.solid(
            _box(603, n - 2.5, 618, n + 2.5), 11.5, _ink("c9caca", "46464c"), STEEL, 10
        )
        p.roof(_box(604, n - 1.8, 608, n + 1.8), 11.5, STEEL)
        p.roof(_box(613, n - 1.9, 617, n + 1.9), 11.5, EDGE)
    for a, b, c, d in [
        (590, 371, 597, 382),
        (590, 400, 597, 409),
        (619, 416, 624, 423),
        (641, 285, 645, 294),
    ]:
        p.solid(_box(a, b, c, d), 11.5, SEAM, JOINT, 10)
        p.roof(_box(a + 1, b + 0.5, c, d - 1), 11.5, EDGE)
    # Hotel valet is a separate four-unit caster. The west and east
    # columns flank the loop. There is no solid wall across its driveway.
    canopy = [(648, 237), (671, 237.4), (670.5, 266.8), (647.5, 266.5)]
    for a in (649, 669):
        p.solid(_box(a, 239, a + 1.6, 241), 4, IVORY, STONE)
    p.solid(canopy, 4, _ink("b4a995", "504843"), BRONZE, 3.1)
    p.rim(canopy, 1.6, 4, IVORY)
    # The completed south addition fills the strip behind the new garage.
    p.solid(LINK, 7, _ink("d7d2c4", "47454b"), STONE)
    p.rim(LINK, 1.6, 7, EDGE)
    p.band((710, 258), (757, 259), 3.7, 7, SEAM)
    p.roof(_box(655, 269, 690, 277), 10, SEAM)


def _terraces(p):
    p.group = GROUPS.index("terraces")
    # Three differently angled projections. Follow the breaks of the
    # eastern footprint. A ribbed open canopy sits in each lower recess.
    bays = [
        [
            (731, 388),
            (738, 386),
            (775, 381),
            (781, 394),
            (772, 424),
            (756, 418),
            (731, 418),
        ],
        [(738, 360), (765, 351), (772, 380), (738, 386)],
        [(730, 281), (759, 281), (757, 308), (765, 311), (760, 332), (730, 332)],
    ]
    for ring in bays:
        p.solid(ring, 11.5, _ink("d7cbb5", "514949"), BRONZE, 10)
        p.rim(ring, 2.5, 11.5, EDGE)
    # Round return on the north terrace.
    arc = [
        (739 + 27 * np.cos(t), 402 + 26 * np.sin(t))
        for t in np.linspace(-0.59, 0.63, 13)
    ]
    for a, b in itertools.pairwise(arc):
        p.band(a, b, 2.45, 11.5, JOINT)
    p.band((744, 396), (755, 404), 1.5, 11.5, EDGE)
    for box in [
        (734, 391, 741, 398),
        (736, 404, 741, 416),
        (736, 288, 743, 296),
        (733, 310, 739, 324),
        (738, 365, 743, 373),
    ]:
        p.solid(_box(*box), 13, SEAM, JOINT, 11.5)
    for a, b, c, d in [(747, 334, 771, 347), (760, 274, 777, 291)]:
        p.solid(_box(a, b, c, d), 5.8, BRONZE, STONE, 5)
        for u in np.arange(a, c, 2.9):
            p.band((u, b), (u, d), 1.35, 5.8, IVORY)
    p.band((756, 354), (762, 375), 3.7, 11.5, STEEL)
    p.band((754, 309), (758, 327), 2.5, 11.5, STONE)


def _garden(p):
    p.group = GROUPS.index("garden")
    # The private drives west of the cabanas and south of the lawn
    # stay open. The long planted strip stops before the valet parking.
    p.roof(
        [(540, 198), (551, 198), (551, 176), (604, 176), (604, 253), (540, 253)],
        0,
        PAVERS,
    )
    p.roof(_box(554, 177, 591, 198), 0, _ink("657c48", "283233"))
    p.roof(_box(596, 177, 604, 197), 0, LEAF)
    p.roof(_box(539, 201, 551, 250), 0, _ink("9b947e", "45413d"))
    for edge in [
        (550, 199, 553, 250),
        (600, 199, 604, 251),
        (553, 248, 600, 253),
        (553, 175, 597, 178),
    ]:
        p.roof(_box(*edge), 0.1, LEAF)
    # Two staggered ends, shallow shelves and the two larger pavilions
    # at the corners. Water is a material with no static sun or reflection.
    pool = [
        (569, 211),
        (578.5, 211),
        (578.5, 217),
        (584.5, 217),
        (584.5, 241),
        (575, 241),
        (575, 235),
        (569, 235),
    ]
    p.rim(pool, 3, 0, EDGE)
    p.roof(pool, 0, _ink("53bec6", "327b8c"))
    p.roof(_box(569, 211, 578.5, 215), 0, _ink("91d4d2", "487e8c"))
    p.roof(_box(575, 237, 584.5, 241), 0, _ink("91d4d2", "487e8c"))
    for a, b, c, d in [(579, 201, 589, 211), (563, 237, 574, 247)]:
        for x in (a, c - 1):
            p.solid(_box(x, b, x + 0.9, b + 1), 2, IVORY, STONE)
        p.solid(_box(a, b, c, d), 2.4, EDGE, IVORY, 1.85)
    for a, row in [
        (554, [203, 209, 215, 221, 227, 233]),
        (593, [203, 210, 217, 224, 231, 238, 245]),
    ]:
        for n in row:
            p.solid(_box(a, n - 2.2, a + 5.4, n + 2.2), 1.9, CAP, JOINT)
    # Small overlapping crowns along the photographed cabana and
    # service edges. No implied inventory, no random trunks or shadows.
    for e, row in [
        (540, [206, 218, 225, 236, 246]),
        (552, [200, 214, 227, 236]),
        (563, [204, 217, 230]),
        (590, [212, 225, 237]),
        (603, [185, 197, 208, 223, 234, 245]),
    ]:
        for n in row:
            crown = [
                (e + 3.6 * np.cos(t), n + 3.9 * np.sin(t))
                for t in np.arange(8) * np.pi / 4
            ]
            p.solid(crown, 4, LEAF, _ink("46513c", "252930"), 3)
            p.band((e - 2, n), (e + 2, n), 2, 4, _ink("798357", "313433"))


def _north(p):
    p.group = GROUPS.index("north")
    # Old inset parking rows are now under the works, not continued
    # through them. Preserve both perimeter roads and the separate sign.
    boundary = [
        (638, 449),
        (679, 449),
        (716, 439),
        (780, 439),
        (780, 502),
        (766, 512),
        (668, 552),
        (638, 552),
    ]
    p.roof(boundary, 0, _ink("ad9c84", "36353b"))
    # The exposed east bays and the gaps below the ribs deliberately
    # reveal the unfinished floor. No completed facade or fixed crane.
    raw = _ink("9e9f9b", "404148")
    ribs = _ink("cac5b6", "4d4a48")
    mesh = _ink("6c6860", "34363d")
    p.solid(REAR, 12, _ink("bdbcb3", "42434a"), mesh)
    p.rim(REAR, 1.7, 12, ribs)
    for a, b in itertools.pairwise(REAR):
        a, b = np.array(a), np.array(b)
        for u in np.linspace(0, 0.97, 7):
            p.wall(a + (b - a) * u, a + (b - a) * (u + 0.032), 0, 12, ribs)
        for z in (3, 6, 8.7, 11.5):
            p.wall(a, b, z, z + 0.5, STEEL)
    p.solid(FRONT, 7, raw, OPEN)
    p.rim(FRONT, 1.5, 7, ribs)
    # Partial upper landing and the cluster of upstands at the scaffold.
    # Exposed deck returns stop before the free-standing open bays.
    p.roof(_box(644, 488, 682, 501), 7, _ink("879598", "39434b"))
    for u, v in [(652, 491), (663, 492), (672, 506)]:
        p.solid(_box(u, v, u + 5, v + 6), 8.7, ribs, STEEL, 7)
    for a, b in [(690, 489), (744, 440)]:
        c, d = (719, 526) if a == 690 else (775, 478)
        p.solid(_box(a, b, c, d), 3.5, raw, OPEN, 2.8)
        for u in np.linspace(a, c, 5):
            for v in (b, d):
                p.solid(_box(u, v, u + 1, v + 1), 7, STEEL, STEEL)
            p.band((u, b), (u, d), 1.2, 7, ribs)
        for v in np.arange(b, d, 3.8):
            p.band((a, v), (c, v), 1.55, 7, OPEN)
    for z in (3.3, 6.5):
        p.wall((641, 486), (691, 486), z, z + 0.48, ribs)
    for u in np.arange(641, 691, 9.3):
        p.wall((u, 486), (u + 1.6, 486), 0, 7, STEEL)
    # Lower deck continuing toward the uncovered east frame.
    p.roof(_box(720, 480, 738, 503), 3.5, raw)
    for u in (722, 729, 737):
        p.band((u, 480), (u, 503), 1.3, 3.5, ribs)
    p.band((648, 494), (681, 494), 2.5, 7, SEAM)
    p.band((645, 457), (732, 457), 1.6, 12, STEEL)
    p.band((649, 478), (714, 478), 1.6, 12, STEEL)


def _registration(survey):
    # Only the Durango BSN1 edition with a single rise-10 host is valid.
    # Test every occupied plan centre, including the complete wall travel.
    y, x = np.mgrid[3414:3496, -491:-348]
    e, n = utm(x, y)
    mask = np.zeros(x.shape, dtype=bool)
    for ring in (HOUSE, WEST):
        mask |= sh.contains_xy(sh.Polygon(ring), e - ORIGIN[0], n - ORIGIN[1])
    u, v = x[mask], y[mask]
    if len(u) != 4361 or not np.all(survey.rise(u, v) == 10):
        raise ValueError("Unmatched Durango podium and west garage casters")
    for offset in range(6):
        if not np.all(survey.kind(u, v - offset) == 3):
            raise ValueError("Unmatched Durango projected wall or roof")
    # The new decks replace open ground only. Fail on a future base
    # containing a different building, new wall or a revised caster grid.
    y, x = np.mgrid[3392:3505, -480:-288]
    e, n = utm(x, y)
    empty = np.zeros(x.shape, dtype=bool)
    for ring in (SOUTH, FRONT, REAR):
        empty |= sh.contains_xy(sh.Polygon(ring), e - ORIGIN[0], n - ORIGIN[1])
    if np.any(survey.rise(x[empty], y[empty])):
        raise ValueError("Durango expansion has already been built in this survey")
    return len(u)


def caster_runs():
    """Extra BSN1 ground runs as (y, left, exclusive right, rise), even world x/y.

    Use max(old, rise) for these solids on the matching plate only. The
    tower needs a separate high-caster path beyond BASIN_HIGH. Do not feed
    the projected VPR1 x/y back into the ground map or cast the open steel.
    """
    y, x = np.mgrid[3392:3506:2, -470:-282:2]
    e, n = utm(x + 0.5, y + 0.5)
    z = np.zeros(x.shape, dtype="u1")
    for ring, rise in [(LINK, 7), (FRONT, 7), (SOUTH, 10), (REAR, 12), (TOWER, 36)]:
        z[sh.contains_xy(sh.Polygon(ring), e - ORIGIN[0], n - ORIGIN[1])] = rise
    for row, values in zip(y[:, 0], z):
        edges = np.flatnonzero(np.diff(np.r_[0, values, 0]))
        for a, b in itertools.pairwise(edges):
            if values[a]:
                yield int(row), int(x[0, a]), int(x[0, b - 1] + 2), int(values[a])


def _scene():
    p = _Plate()
    _podium(p)
    _deck(p, False)
    _deck(p, True)
    _terraces(p)
    _garden(p)
    _north(p)
    _tower(p)
    return p


def cover_runs(survey):
    """Additional visible masonry for traffic, as (y, left, exclusive right).

    In contrast to caster_runs these are projected unit samples. Omit the
    garden, thin beam edges, open ground and already-reserved BSN1 cells.
    """
    _registration(survey)
    p = _scene()
    solid = (p.z >= 2) & (p.owner != GROUPS.index("garden"))
    cover = solid.reshape(HEIGHT, S, WIDTH, S).sum((1, 3)) >= S * S // 2
    j, i = np.nonzero(cover)
    cover[j, i] &= survey.kind(i + LEFT, j + TOP) != 3
    for row, mask in enumerate(cover):
        edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
        for a, b in edges.reshape(-1, 2):
            yield row + TOP, int(a + LEFT), int(b + LEFT)


def add(layer: Layer, survey: Survey, root) -> dict:
    """Call last over the district. No input folder or temporary pack needed."""
    registered = _registration(survey)
    return dict(registered=registered, **_scene().emit(layer))
