"""Surveyed campus surfaces. All dimensions here use 60 cm NAIP pixels.

Each detail is clipped to its OSM campus, road reservations and existing
structures. The subcell pass averages real widths before RGB24 packing.
"""

from .buildings import DURANGO, EARL, HOSPITAL, SAWYER
from .masks import mask
from .plate import KEY
from .sources import np, project, sh, utm


def fine_offsets(k):
    dy, dx = (np.mgrid[:k, :k].reshape(2, -1) + 0.5) / k - 0.5
    e, n = utm(182.5, 2124.5)
    u, v = utm(182.5 + dx, 2124.5 + dy)
    return (u - e) / 0.6, (n - v) / 0.6


class Campus:
    def __init__(self, site, wid, plan, ways, ph, roofs):
        self.plan = plan
        self.site = site
        self.ways = ways
        self.area = mask([project(ways[wid][1])]) & ~roofs
        j, i = np.nonzero(self.area & ~plan.blocked & (plan.rise == 0))
        self.j, self.i = j, i
        self.u = (ph.e[j, i] - site[0]) / 0.6
        self.v = (site[1] - ph.n[j, i]) / 0.6
        self.r, self.g, self.b, self.n = ph.rgbn[j, i].astype("i2").T
        self.live = ph.live[j, i]

    def box(self, x0, y0, x1, y1):
        return (self.u >= x0) & (self.u < x1) & (self.v >= y0) & (self.v < y1)

    def region(self, *ids):
        m = mask([project(self.ways[k][1]) for k in ids])
        return m[self.j, self.i]

    def at(self, where, res=8):
        du, dv = fine_offsets(res)
        return (
            self.j[where],
            self.i[where],
            self.u[where, None] + du,
            self.v[where, None] + dv,
        )

    def fill(self, where, tone, kind="campus"):
        m = np.zeros_like(self.area)
        m[self.j[where], self.i[where]] = True
        self.plan.flat(m, kind, tone)

    def worn_lawn(self, where):
        # Positive but weak NIR response separates the dry grass from
        # the bare patches within these older school yards.
        cover = where & (self.n > self.r + 12)
        self.fill(cover, "worn", "planting")
        self.fill(cover & (self.n > self.r + 54), "shrub", "planting")
        self.fill(cover & (self.live >= 17), "grass", "planting")
        self.fill(
            cover & (self.live >= 23) & (self.n > self.r + 117), "green", "planting"
        )


def helipad(c):
    # Registered approach at the NE corner of the hospital. Use the
    # actual white medical cross and a single border, with no aircraft.
    c.worn_lawn(c.box(563, 320, 642, 405))
    j, i, u, v = c.at(c.region(484062637), 12)
    x = u - 609.35 - 0.035 * (v - 350.6)
    y = v - 350.6 + 0.035 * (u - 609.35)
    edge = np.maximum(np.abs(x), np.abs(y))
    stamp = np.full(x.shape, KEY["pad"], "u1")
    stamp[edge > 15.8] = KEY["worn"]
    stamp[(edge > 14.1) & (edge <= 15.8)] = KEY["stripe"]
    stamp[(edge <= 7.9) & (np.minimum(abs(x), abs(y)) <= 2.95)] = KEY["white_roof"]
    c.plan.mixed(j, i, "heliport", stamp)


def hospital(c):
    # Only the inter-aisle asphalt. Existing covered bays and each
    # public, service, footway and parking aisle stroke are held out.
    parking = (
        c.box(123, 126, 292, 168)
        | c.box(121, 173, 140, 253)
        | c.box(132, 254, 293, 445)
        | c.box(132, 445, 254, 557)
        | c.box(253, 446, 279, 503)
        | c.box(130, 626, 187, 739)
        | c.box(137, 700, 366, 739)
        | c.box(435, 119, 526, 300)
        | c.box(660, 324, 726, 731)
        | c.box(561, 459, 647, 612)
        | c.box(531, 615, 647, 730)
    )
    c.fill(parking & (c.live < 8), "lot")
    helipad(c)


def diamonds(c):
    # The small west diamond has a broad pale dirt infield. The east
    # diamond has a darker, much narrower arch and a grassy interior.
    # Trace each transition by its own red excess. Do not stamp a
    # standard diamond, pitcher's mound or bases on either footprint.
    for wid, tone in ((217507231, "dirt"), (217507234, "infield")):
        m = c.region(wid)
        earth = m & (c.r > 124) & (c.r - c.g > 31) & (c.r - c.b > 54)
        c.fill(m, "worn", "playing_surface")
        c.fill(m & (c.live >= 12), "green", "playing_surface")
        c.fill(earth, tone, "playing_surface")
        assert earth.sum() > 75 and (m & (c.live >= 12)).sum() > 100
    c.worn_lawn(c.region(217507227) | c.box(565, 294, 754, 379))


def track(c):
    # The fitted turf axis follows the NAIP sidelines. 19 transverse
    # paint peaks are 7.62 source pixels apart. The straight, separate
    # west sprint extension is retained beyond the tangent points.
    j, i, u, v = c.at(c.box(577, 401, 754, 704), 12)
    co, si = np.cos(0.0343), np.sin(0.0343)
    x = (u - 666.12) * co - (v - 551.60) * si
    y = (u - 666.12) * si + (v - 551.60) * co
    ax, ay = abs(x), abs(y)
    radius = np.hypot(x, np.maximum(ay - 66.0, 0))
    extension = (x >= -78) & (x < -62.5) & (ay <= 144)
    inside = (radius <= 78) | extension
    write = inside.mean(axis=1) >= 0.5
    surface = np.full(x.shape, KEY["gravel"], "u1")
    surface[inside] = KEY["track"]
    surface[(radius <= 62.5) & ~extension] = KEY["green"]
    # Red round pad on the south arc and the narrow east strip.
    surface[(np.hypot(x, y - 123) < 26) | ((x > 50) & (x < 53.5) & (ay < 80))] = KEY[
        "track"
    ]
    surface[(ax <= 50) & (ay <= 96)] = KEY["turf"]
    field = (ax <= 41.4) & (ay <= 91.5)
    surface[field & (ay >= 76.2)] = KEY["navy"]
    # Muted area coverage of the observed end-zone gold. Different
    # widths at each end. No synthetic type or painted lettering.
    north = (y <= -80) & (y >= -87.5) & (ax < 28.1)
    south = (y >= 79.9) & (y <= 87.6) & (ax < 36.4)
    surface[north] = KEY["north_paint"]
    surface[south] = KEY["south_paint"]
    side = (abs(ax - 41.4) < 0.86) & (ay <= 92)
    end = (abs(ay - 91.5) < 0.53) & (ax <= 42)
    transverse = (
        (abs(y - np.rint(y / 7.62) * 7.62) < 0.125) & (ay < 76.45) & (ax <= 41.4)
    )
    surface[side | end | transverse] = KEY["chalk"]
    c.plan.mixed(j[write], i[write], "playing_surface", surface[write])
    # Existing footprints or verified seating strips only. The sparse
    # hits do not resolve seating height, so no new wall or caster.
    c.fill(
        c.box(745, 488, 762, 605) & (c.r > 184) & (c.g > 179),
        "seating",
        "playing_surface",
    )


def courts(c, ids, apron, playing, *, runoff=False):
    # Align the long axes to the independent OSM court quadrilaterals.
    # At Sawyer the tagged outline includes the green run-off. The
    # playable inner boxes are visible in NAIP at 18 by 40 pixels.
    j, i, u, v = c.at(apron)
    result = np.full(u.shape, KEY["grass"] if playing == "mat" else KEY["shrub"], "u1")
    if playing == "walk":
        result.fill(KEY["apron"])
    for key in ids:
        geom = c.ways[key][1]
        xy = sh.get_coordinates(geom.minimum_rotated_rectangle)[:-1]
        xy = (xy - np.array(c.site)) / np.array([0.6, -0.6])
        centre = xy.mean(0)
        edges = np.roll(xy, -1, axis=0) - xy
        lengths = np.linalg.norm(edges, axis=1)
        major = edges[np.argmax(lengths)] / lengths.max()
        u0, v0 = u - centre[0], v - centre[1]
        a = abs(major[1] * u0 - major[0] * v0)
        b = abs(major[0] * u0 + major[1] * v0)
        w, h = (9.0, 20.0) if runoff else (lengths.min() / 2, lengths.max() / 2)
        in_bounds = (a < w) & (b < h)
        result[in_bounds] = KEY[playing]
        line = (abs(a - w) < 0.17) | (abs(b - h) < 0.17) | (b < 0.13)
        if playing != "walk":
            line |= (abs(b - 10.6) < 0.14) & (a < 7.1)
        result[line & (a < w + 0.18) & (b < h + 0.18)] = KEY["chalk"]
    c.plan.mixed(j, i, "playing_surface", result)


def durango(c):
    c.fill(c.region(217507468, 217507475) & (c.live < 8), "paving")
    diamonds(c)
    courts(c, range(1560300191, 1560300199), c.region(217507225), "court")
    courts(c, range(1560300199, 1560300205), c.region(217507219), "walk")
    track(c)


def sawyer(c):
    c.fill(
        (c.box(72, 152, 111, 367) | c.box(299, 144, 362, 357)) & (c.live < 8), "paving"
    )
    c.fill(c.box(127, 410, 306, 504) & (c.live < 7), "apron")
    courts(
        c,
        range(484062638, 484062642),
        c.region(*range(484062638, 484062642)),
        "mat",
        runoff=True,
    )
    lawn = c.box(74, 526, 388, 680) | c.box(309, 377, 385, 526)
    c.worn_lawn(lawn)
    dirt = c.box(78, 610, 162, 688) | c.box(304, 606, 391, 684)
    c.fill(
        dirt & (c.r - c.g > 30) & (c.r > 158) & (c.live < 8), "clay", "playing_surface"
    )


def earl(c):
    c.worn_lawn(c.box(70, 42, 391, 79) | c.box(193, 78, 397, 149))
    paved = (
        c.box(69, 86, 187, 153)
        | c.box(287, 155, 397, 244)
        | c.box(356, 244, 398, 319)
        | c.box(115, 302, 205, 352)
    )
    c.fill(paved & (c.live <= 4), "yard")


def apply(plan, ph, ways, roofs, buildings):
    for site, wid, draw in (
        (HOSPITAL, 144461369, hospital),
        (DURANGO, 1008744069, durango),
        (SAWYER, 144461359, sawyer),
        (EARL, 263420886, earl),
    ):
        draw(Campus(site, wid, plan, ways, ph, roofs))
    # West bleachers sit on an Overture footprint. A single edge hit
    # cannot establish a height. Preserve only the observed pale finish.
    bleachers = mask([project(buildings[5, 7147][1])])
    plan.flat(bleachers & (ph.white >= 14), "playing_surface", "seating")
