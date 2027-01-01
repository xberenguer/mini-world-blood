"""Open ground between the Boulevard and the west airfield."""

import numpy as np
from shapely import LineString, Polygon, box
from shapely.affinity import translate

from .grounds import APRON, PAVED, SAND, SERVICE, SLAB, WORK


def fill(grid, out, blocked, buildings):
    if grid.name not in ("bay", "corridor"):
        return
    e, n = grid.e, grid.n
    clear = ~blocked & ~buildings

    def stamp(shape, kind, plan=0, detail=0):
        hit = grid.mask([translate(shape, 664000, 3995000)]) & clear
        out[hit] = [kind, 0, plan, detail]

    def trace(points, radius, *material):
        stamp(LineString(points).buffer(radius, cap_style="flat"), *material)

    # Dark southern aircraft apron and the lighter equipment verge. Keep
    # service road 28573602, taxilanes and unconnected public lots apart.
    if 183152838 in grid.ways:
        south = clear & grid.mask([grid.ways[183152838][1]])
        south &= (e >= 704) & (e < 975) & (n < -105) & (n > -355)
        out[south] = [APRON, 0, 2, 0]
        out[south & (e < 765) & (n < -167)] = [APRON, 0, 3, 0]
        lane = LineString([(664820, 3994687), (664846, 3994746), (664866, 3994793)])
        out[south & grid.mask([lane.buffer(0.55)])] = [APRON, 0, 2, 4]

    # Apron north of CBP. The concrete runs past the older mapped perimeter.
    # The oblique dark margin separates it from the channel and service lot.
    north = Polygon(
        [
            (697, 197),
            (764, 198),
            (760, 321),
            (904, 324),
            (914, 144),
            (884, 69),
            (783, 69),
            (748, 113),
            (697, 114),
        ]
    )
    stamp(north.buffer(5.4), APRON, 5)
    stamp(north, APRON, 4)
    trace([(831, 303), (833, 205)], 0.69, APRON, 4, 3)
    stamp(
        Polygon(
            [(744, 330), (754, 334), (756, 435), (862, 438), (898, 436), (898, 330), (767, 324)]
        ),
        SAND,
        2,
    )
    stamp(box(765, 369, 790, 434), SAND, 3)
    stamp(Polygon([(611, 261), (704, 262), (704, 442), (612, 440)]), SLAB, 2)

    # Mottled open land east of Giles. Four pale pads remain at the edge.
    north_lot = Polygon(
        [(714, 933), (732, 901), (882, 904), (892, 921), (890, 1101), (739, 1099), (714, 1078)]
    )
    stamp(north_lot, SAND, 2)
    trace([(726, 899), (842, 902), (884, 902), (892, 908), (893, 993)], 2, SAND, 3)
    for left, right in [(849, 870), (872, 886)]:
        for bottom in (992, 1018):
            stamp(box(left, bottom, right, bottom + 16), SLAB, 2)
    stamp(box(867, 1034, 875, 1093), SLAB, 2)

    # Open service yard west of Oasis and narrow stack runs on the other
    # side of the channel. Omit any individual vehicle or temporary load.
    stamp(Polygon([(660, 474), (713, 469), (713, 527), (696, 548), (660, 540)]), SAND, 1)
    stamp(box(675, 477, 695, 534), SAND, 3)
    stamp(box(738, 470, 762, 522), SERVICE, 4)
    stamp(box(768, 470, 908, 519), PAVED)
    stamp(Polygon([(733, 542), (759, 542), (758, 861), (732, 859)]), SAND, 2)
    stamp(Polygon([(735, 736), (756, 737), (756, 855), (734, 854)]), PAVED)

    # Stalled Dream parcel. Represent exposed light concrete, retaining
    # edges and core openings only. No crane, roof height or occupancy.
    if 1125260326 in grid.ways:
        parcel = grid.ways[1125260326][1]
        inside = grid.mask([parcel.buffer(-1.5)]) & clear
        out[inside] = [WORK, 0, 0, 0]
        edge = ~grid.mask([parcel.buffer(-6.2)])
        out[inside & edge] = [WORK, 0, 1, 0]
        west = (e > 558) & (e < 622) & (n > -187) & (n < -128)
        out[inside & west] = [WORK, 0, 2, 0]
        core = (np.abs(e - 651) < 8) & (np.abs(n + 157) < 11)
        out[inside & core] = [WORK, 0, 3, 0]
        out[inside & (e > 688) & (n < -146) & ~edge] = [WORK, 0, 4, 0]

    # Clark County TRMC0216 and TRMC0195. Stop at both ends of TRMC0215
    # and at the twin buried boxes. Channel bed 12 ft, depth 5 ft, side
    # slopes 1.5:1. Keep the service roads and bridge above the channel.
    for points in [
        [
            (658.6, 225.3),
            (713.3, 227.8),
            (723.2, 229.0),
            (728.5, 232.7),
            (729.5, 239.4),
            (727.8, 447.4),
        ],
        [(727.7, 459.6), (719.6, 872.1)],
    ]:
        trace(points, 4.115, SERVICE, 1)
        trace(points, 1.829, SERVICE, 2)
