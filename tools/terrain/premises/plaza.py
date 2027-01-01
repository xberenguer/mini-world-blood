"""Chinatown Plaza and Shanghai Plaza, Spring Mountain Road.

Offsets in metres from EPSG:32611 (650000, 3990000). Plans and service lanes
© OpenStreetMap contributors, ODbL, 26 Dec 2026. Overture Buildings group 14
checks the outlines. Colours and roof breaks measured on USDA NAIP RGB/NIR,
16 May 2024, checked against 12 Sep 2025 overhead. Heights on the three east
buildings, two Shanghai pavilions and monument use USGS Clark 2 B22 returns.
The other low roofs retain the registered lift. All inks are daylight only.
"""

import numpy as np
import shapely as sh

from .districtsurvey import read
from .layers import cells, project, tile
from .siteplate import Plate
from .southwest import box, ink

ORIGIN = (650000, 3990000)
WINDOW = (-246, 608, 207, 84)
CHINA, SHANGHAI = 543633659, 1226840649
GATE, WEST, SW = 543633658, 662891624, 662891627
ARCADE, RANCH, EAST = 662891628, 662891626, 662891625
SOUTH, NORTH, NOTCH = 827754609, 827754608, 827754607
LOW, HIGH, REAR = 318925583, 1381736281, 827754610
CHECK = {
    GATE: 9197,
    WEST: 8589,
    SW: 9201,
    ARCADE: 9200,
    RANCH: 9225,
    EAST: 9189,
    SOUTH: 8590,
    NORTH: 8608,
    NOTCH: 8609,
    LOW: 8591,
    HIGH: 8607,
    REAR: 8615,
}
GROUPS = (
    "gateway_court",
    "palms",
    "journey",
    "south_arcade",
    "ranch",
    "east_pavilion",
    "shanghai_court",
    "shanghai_south",
    "shanghai_north",
    "shanghai_notch",
    "shanghai_west",
    "shanghai_rear",
)

# Only the two centres' internal service network. Leave the public street,
# both drive mouths and the unregistered staggered crossing to their owner.
COURT = (
    573321079,
    573321080,
    573321081,
    573321082,
    573321083,
    573321084,
    573321085,
    573321086,
    573321087,
    573321088,
    573321089,
    573321090,
    613175313,
    1580675446,
    1580675447,
    1580675448,
)
AISLES = (791531349, 791531352, 763603083, 1366098012, 1366098013)
PARK = 1466477352


def _read(root):
    keys = {*CHECK, CHINA, SHANGHAI, PARK, *COURT, *AISLES}
    plans = {}
    street = []
    for k, _, tags, points in read(root, "Chinatown-osm"):
        if (
            tags.get("highway") == "secondary"
            and tags.get("name") == "Spring Mountain Road"
        ):
            road = sh.LineString(np.asarray(points) - ORIGIN)
            if road.intersects(sh.box(12040, 9450, 12475, 9490)):
                street.append(road)
        if k not in keys:
            continue
        q = np.asarray(points) - ORIGIN
        if k in COURT or k in AISLES:
            if tags.get("highway") != "service":
                raise ValueError(f"Changed plaza access {k}")
            plans[k] = sh.LineString(q)
        else:
            if not np.array_equal(q[0], q[-1]) or not sh.Polygon(q).is_valid:
                raise ValueError(f"Changed plaza plan {k}")
            plans[k] = sh.Polygon(q)
    if set(plans) != keys or not street:
        raise ValueError("Incomplete Spring Mountain survey")
    rows = {j: k for k, j in CHECK.items()}
    for batch, j, _, raw in read(root, "Chinatown-overture"):
        if batch == 14 and j in rows:
            k = rows.pop(j)
            if sh.hausdorff_distance(sh.from_wkb(raw), _utm(plans[k])) > 0.1:
                raise ValueError(f"Unmatched plaza footprint {k}")
    if rows:
        raise ValueError("Missing plaza footprint checks")
    return plans, sh.union_all(street).buffer(6.8)


def _utm(g):
    return sh.transform(g, lambda xy: xy + ORIGIN)


def _ring(g):
    return list(g.exterior.coords[:-1])


def _pad(p, g, colour):
    for face in sh.get_parts(g):
        if face.geom_type == "Polygon" and face.area > 0.2:
            p.roof(_ring(face), 0, colour)


def _round(x, y, r):
    return _ring(sh.Point(x, y).buffer(r, quad_segs=4))


def _shell(p, g, h, top, side, lip):
    outline = _ring(g)
    p.solid(outline, h, top, side)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        p.wall(a, b, h - 0.86, h, lip)
    p.rim(outline, 0.95, h, lip)


def _hip(p, a, b, width, length, base, peak, tiles):
    """A measured ridge axis with four rising slopes, including square caps."""
    a, b = np.asarray(a), np.asarray(b)
    u = b - a
    u = u / np.linalg.norm(u)
    v = np.array([-u[1], u[0]])

    def ring(r):
        return [
            a - r * length * u - r * width * v,
            b + r * length * u - r * width * v,
            b + r * length * u + r * width * v,
            a - r * length * u + r * width * v,
        ]

    lip, field, crest = tiles
    # Nested slices use Plate's depth test at each subpixel. Converging
    # hip seams are material changes, never fixed north/south shading.
    p.solid(ring(1), base, lip, lip, lo=base - 0.84)
    count = max(4, int(np.ceil((peak - base) * 6)))
    previous = ring(1)
    for j in range(1, count + 1):
        r = 1 - 0.98 * j / count
        z = base + (peak - base) * j / count
        corners = ring(r)
        p.roof(corners, z, field)
        for outer, inner in zip(previous, corners):
            p.band(outer, inner, 0.68, z, crest)
        previous = corners
    p.band(a, b, 1.08, peak, crest)


CLAY = tuple(map(ink, ("aa5830", "d58a3d", "e7ac62")))
BLUE = tuple(map(ink, ("46577a", "536da1", "879fc0")))
TEAL = tuple(map(ink, ("416963", "4a9286", "8fb0a0")))
SLATE = tuple(map(ink, ("383e43", "495154", "747d7b")))
PLASTER = ink("b7a48b")
OCHRE = ink("a56742")
PALE = ink("d9d5c6")
PAPER = ink("e5e4da")
TRIM = ink("b6ae9b")
STONE = ink("a69c8b")
FASCIA = ink("797572")
SURFACE = ink("64686a")
LANE = ink("51565b")
PAINT = ink("b4b0a1")


def _east(p, g):
    p.group = 3
    # 662891628. Set-back mechanical deck, two narrow eaves and the
    # raised central hall. Side tops 9–10 m, centre 13–14 m at 0.55/m.
    _shell(p, g[ARCADE], 3.9, PALE, PLASTER, OCHRE)
    _hip(p, (12294, 9365.6), (12317, 9366.7), 2.7, 2.5, 4.05, 5.1, CLAY)
    _hip(p, (12348, 9368.1), (12370, 9369.1), 2.8, 2.7, 4.05, 5.1, CLAY)
    _hip(p, (12325, 9360.3), (12340, 9361.0), 9.5, 6.2, 4.6, 7.4, CLAY)
    for x, y in ((12287.3, 9365.6), (12376.2, 9368.1)):
        _hip(p, (x - 0.65, y), (x + 0.65, y + 0.06), 4.8, 4.1, 4, 5.35, BLUE)
    # The pale return across the stepped north front remains distinct.
    p.band((12322, 9375.9), (12343, 9376.6), 1.45, 3.98, TRIM)
    for a, b in (
        ((12316, 9369.9), (12322, 9375.9)),
        ((12343, 9376.6), (12349, 9371.2)),
    ):
        p.band(a, b, 1.4, 3.98, TRIM)
    # Compact groups on the membrane. No equipment types inferred.
    for x, y, w in (
        (12359, 9360.3, 3.5),
        (12365.5, 9363.1, 3.7),
        (12367, 9358.7, 2.2),
        (12374.1, 9358.7, 4.7),
    ):
        p.band((x - w / 2, y), (x + w / 2, y + 0.1), 2.1, 4.1, ink("a5a499"))

    p.group = 4
    # 99 Ranch Market. Keep the SW–NE spine, the pale ridge strip
    # and the two small green hips inside the diagonal site's own roof.
    _shell(p, g[RANCH], 4.1, ink("ccc4b2"), PLASTER, OCHRE)
    _hip(p, (12401, 9367), (12414, 9380), 10.1, 6.3, 4.35, 6.43, CLAY)
    p.band((12401, 9366.8), (12414, 9379.8), 1.65, 6.5, ink("efc584"))
    for x, y in ((12391.9, 9355.5), (12421.2, 9388.9)):
        _hip(p, (x - 0.48, y), (x + 0.48, y + 0.04), 4.8, 4.22, 4.2, 5.95, TEAL)
    # The small diagonal projection into the court has its own tiled hip.
    _hip(p, (12391.6, 9382.1), (12396.5, 9387.3), 3.8, 1.7, 4.15, 5.2, CLAY)

    p.group = 5
    # East pavilion 662891625. Two short returns and a pale inset at the
    # east side interrupt the orange roof. Peak about 9–10 m.
    _shell(p, g[EAST], 3.45, CLAY[0], PLASTER, OCHRE)
    _hip(p, (12414.1, 9420.9), (12413.6, 9438.1), 11.35, 5.55, 3.62, 5.24, CLAY)
    p.band((12423.1, 9425), (12422.8, 9435.3), 4, 4.58, PALE)


def _lanes(p, ground, ids, g):
    # Draw pavement inside the measured centre perimeter only. These widths
    # separate the banks visually. They make no new routing or access claim.
    for k in ids:
        aisle = k in (573321083, 573321084, 573321087, 573321088, 791531349, 791531352)
        lane = g[k].buffer(2.95 if aisle else 3.5, quad_segs=4)
        _pad(p, lane.intersection(ground), LANE)


def _bank(p, a, b, width):
    # Thin perpendicular paint within an observed parking bank. The pitch
    # is a texture scale, not a count of stalls, vehicles or spaces.
    start = np.asarray(a)
    along = np.asarray(b) - start
    length = np.linalg.norm(along)
    vec = along / length
    across = np.array([-vec[1], vec[0]])
    p.band(a, b, width, 0, ink("707272"))
    for d in np.arange(1.3, length, 2.78):
        mid = start + vec * d
        p.band(
            mid - across * (width * 0.47), mid + across * (width * 0.47), 0.28, 0, PAINT
        )


def _courtyard(p, g, ground):
    p.group = 0
    _pad(p, ground, SURFACE)
    # North–south aisles open to the covered entrance. The inner east and
    # west parking banks stop at the two narrow landscaped returns.
    for e, n, limit in (
        (12268, 9420, 9444),
        (12287, 9421, 9444),
        (12307, 9421, 9445),
        (12353, 9423, 9450),
        (12373, 9424, 9450),
        (12389, 9424, 9450),
    ):
        _bank(p, (e, n), (e - 0.04 * (limit - n), limit), 10.4)
    for x1, x2, y in (
        (12268, 12324, 9408.9),
        (12338, 12394, 9411.8),
        (12278, 12325, 9389.8),
        (12340, 12380, 9392.3),
    ):
        _bank(p, (x1, y), (x2, y + 0.044 * (x2 - x1)), 9.7)
    # Paved front walk and the inner notch on the approach to the arcade.
    for k in (EAST, RANCH, ARCADE):
        _pad(p, g[k].buffer(2.25, join_style="mitre") & ground, ink("afa69a"))
    for e in (12325.9, 12335.5):
        p.band((e, 9405.4), (e - 0.39, 9414.5), 1.95, 0, ink("9d7462"))
    _lanes(p, ground, COURT, g)

    # Two surveyed palm strips flank w573321082. Crown centres follow
    # separate NIR peaks. Keep the full width of the drive between them.
    p.group = 1
    for east, centres in (
        (12324.2, [9426.5, 9431.2, 9436, 9441, 9445.7]),
        (12335.4, [9427, 9431.9, 9437.1, 9441.9, 9446.3]),
    ):
        a, b = (east + 0.05, 9424.8), (east - 1, 9447.6)
        p.band(a, b, 3.5, 0, ink("bba991"))
        p.band(a, b, 2.45, 0, ink("867958"))
        for n in centres:
            x = east - 0.043 * (n - 9426)
            p.solid(_round(x, n, 0.34), 2.42, STONE, ink("806b50"))
            p.solid(_round(x, n, 1.72), 2.76, ink("5b7048"), ink("486044"), lo=2.21)
            p.roof(_round(x, n, 0.92), 3.02, ink("758456"))

    # Journey to the West, lvchinatownplaza.com/about/. A round centre
    # within the square paving, with a single restrained gilt silhouette.
    # B22 has only 13 elevated returns here, crest 7.2–7.3 m above grade.
    p.group = 2
    x, y = 12332.5, 9390.2
    p.roof(box(12327, 9384.8, 12338.1, 9395.5), 0, ink("b79f8c"))
    p.roof(_round(x, y, 4.42), 0, ink("ccc0a6"))
    p.roof(_round(x, y, 3.54), 0, ink("84745a"))
    p.solid(_round(x, y, 2.32), 0.71, ink("9e7d4a"), ink("796044"))
    p.solid(
        [
            (12331, 9389.3),
            (12334.6, 9389.4),
            (12334.8, 9391.4),
            (12332, 9391.8),
            (12331, 9391.2),
        ],
        3,
        ink("cb9a46"),
        ink("b98539"),
        lo=0.7,
    )
    p.solid(_round(x, y, 1.05), 3.99, ink("dab060"), ink("c79541"), lo=2.98)


def _shanghai_court(p, g, ground):
    p.group = 6
    _pad(p, ground, ink("686a69"))
    # The double-loaded middle row is long and offset from the southern
    # driveway. The north turn crosses to the narrower rear parking field.
    _bank(p, (12187.3, 9502), (12188.1, 9617), 5.7)
    _bank(p, (12204.1, 9507), (12204.3, 9621), 11.9)
    _bank(p, (12221.3, 9506), (12220.9, 9620), 5.75)
    _bank(p, (12080, 9623.6), (12181, 9627.7), 5.9)
    _bank(p, (12134, 9635.7), (12191, 9638.2), 5.75)
    p.band((12204, 9507), (12204.3, 9619), 1.5, 0, ink("b5a589"))
    for y in (9505.8, 9578.7, 9620.7):
        p.band((12199.8, y), (12208.4, y), 1.68, 0, ink("baa889"))
    for k in (SOUTH, NORTH, NOTCH, LOW, HIGH, REAR):
        _pad(p, g[k].buffer(2.1, join_style="mitre") & ground, ink("bdb4a3"))
    _lanes(p, ground, AISLES, g)


def _shanghai_roofs(p, g):
    # W827754609 and w827754608. Use the B22 crest range 11–13 m on
    # both wings. White rectangles are the exposed flat portions within
    # the hipped roofs. Leave the passage between the wings at grade.
    p.group = 7
    _shell(p, g[SOUTH], 4.65, SLATE[1], STONE, FASCIA)
    for y in (9511.1, 9541.2):
        _hip(p, (12240, y - 6), (12240, y + 5.25), 11.9, 6.12, 4.8, 6.4, SLATE)
        panel = box(12233.6, y - 6.5, 12246.4, y + 6.4)
        p.solid(panel, 6.49, PAPER, TRIM, lo=5.94)
        p.rim(panel, 0.84, 6.51, TRIM)
    p.band((12240, 9499.8), (12240, 9551.4), 3.05, 6.53, PALE)

    p.group = 8
    _shell(p, g[NORTH], 4.55, SLATE[1], STONE, FASCIA)
    for y in (9584.8, 9600.4):
        _hip(p, (12236.5, y - 3.2), (12236.5, y + 3.2), 9.4, 4.9, 4.7, 6.22, SLATE)
        p.band((12230.6, y), (12242.4, y), 2.8, 6.32, PAPER)
    p.band((12236.7, 9579), (12236.4, 9604.9), 4.55, 6.39, PAPER)

    p.group = 9
    _shell(p, g[NOTCH], 4, PAPER, PLASTER, TRIM)
    p.band((12229.5, 9645.6), (12248, 9646.3), 0.68, 4.01, ink("c8c5bb"))

    p.group = 10
    _shell(p, g[LOW], 5, ink("bbb7ab"), STONE, FASCIA)
    _shell(p, g[HIGH], 3, ink("c2beb2"), STONE, FASCIA)
    for y in (9559.3, 9567):
        p.roof(box(12175.4, y - 2.35, 12180.1, y + 2.36), 3.16, PAPER)

    p.group = 11
    _shell(p, g[REAR], 3.14, SLATE[1], STONE, FASCIA)
    for x, y in ((12154.9, 9651.8), (12179.5, 9653)):
        _hip(p, (x - 6.8, y - 0.29), (x + 6.7, y + 0.29), 7.5, 5.6, 3.24, 4.45, SLATE)
        p.roof(box(x - 4.9, y - 5.1, x + 5.1, y + 5.05), 4.51, PAPER)
    p.band((12147.4, 9651.5), (12188.6, 9653.2), 2.45, 4.56, PALE)


def _scene(g):
    p = Plate(ORIGIN, WINDOW, GROUPS, scale=10)
    # Stay inside the curb line. The small lot and fuel businesses west
    # of Shanghai's two parallel arcades are separate properties.
    court = g[CHINA].buffer(-2.7)
    shanghai = g[SHANGHAI].buffer(-1.3) & g[PARK].buffer(3.8)
    _courtyard(p, g, court)
    _shanghai_court(p, g, shanghai)
    _east(p, g)
    _shanghai_roofs(p, g)
    return p


def _prior(layer):
    # Both properties share a single VPR1 tile. Keep all previously lit
    # work, including every springmountain gate, eave, tree and parking tap.
    base = 65536 * tile(WINDOW[0], WINDOW[1])
    here = []
    for part in layer.parts[0]:
        k = part["key"]
        rows = part[(k >= base) & (k < base + 65536)]
        if len(rows):
            here.append(rows)
    if not here:
        return np.empty(0, "u4"), np.empty(0, "u4")
    records = np.concatenate(here)
    return records["key"], records["key"][(records["night"] & 0xFFFFFF) != 0]


def _guards(g, street, survey):
    # Verify the prior registration before substituting surveyed relief.
    # Include the sweep of the three original western buildings, not just
    # the earlier hand-picked roof highlights.
    protect = [project(_utm(street))]
    for k, h in (
        (GATE, 4),
        (WEST, 3),
        (SW, 5),
        (ARCADE, 2),
        (RANCH, 4),
        (EAST, 4),
        (SOUTH, 6),
        (NORTH, 4),
        (NOTCH, 4),
        (LOW, 5),
        (HIGH, 3),
        (REAR, 4),
    ):
        plan = project(_utm(g[k]))
        x, y, a = cells(plan)
        if np.median(survey.rise(x[a >= 3], y[a >= 3])) != h:
            raise ValueError(f"Changed Spring Mountain registration for {k}")
        if k in (GATE, WEST, SW):
            for step in range(h + 1):
                protect.append(
                    sh.transform(plan, lambda pts, z=step * 0.5: pts - [0, z])
                )
    reserved = sh.union_all(protect)
    area = project(_utm(g[CHINA] | g[SHANGHAI]))
    sh.prepare(reserved)
    sh.prepare(area)
    return area, reserved


def _spans(x, y):
    """Disjoint world runs (row, first, exclusive end) for the 199-wide wing."""
    result = []
    for row in np.unique(y):
        columns = np.sort(x[y == row])
        for run in np.split(columns, np.flatnonzero(np.diff(columns) > 1) + 1):
            result.append((int(row), int(run[0]), int(run[-1] + 1)))
    return result


WING_Y = 622


def _wing_limits(spans):
    """Exclusive offsets in the left 99 columns, in increasing row order."""
    first = [99] * 60
    end = [0] * 60
    for y, a, b in spans:
        j = y - WING_Y
        if not 0 <= j < len(first) or a < -99 or b > 0:
            raise ValueError("Plaza wing bounds changed")
        first[j] = min(first[j], 99 + a)
        end[j] = max(end[j], 99 + b)
    return [a if b else 0 for a, b in zip(first, end)], end


def add(layer, survey, root):
    """Use the Chinatown survey directory after districts and springmountain."""
    g, street = _read(root)
    area, reserved = _guards(g, street, survey)
    prior, lit = _prior(layer)
    p = _scene(g)
    audit = {}
    left, top, width, height = WINDOW
    taps = (p.z >= 0).reshape(height, p.scale, width, p.scale).sum((1, 3))
    if np.any(p.rgb[..., 3:]):
        raise ValueError("Plaza surfaces must leave the registered night intact")

    def mask(x, y, h):
        key = tile(x, y) * 65536 + y % 256 * 256 + x % 256
        rect = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
        allow = sh.disjoint(reserved, rect) & ~np.isin(key, lit)
        # Leave foreign roofs, walls and hidden ground untouched. The
        # custom shells have their own exact projected outline and height.
        u, v = x + 867, y + 1664
        bits = survey.sun[33 + 2 * (v // 2 * 2880 + u // 2)]
        clear = (bits & (1 << (u % 2 + 2 * (v % 2)))) != 0
        field = clear & ~survey.faces(x, y).any(1) & (survey.rise(x, y) == 0)
        allow &= (h > 0) | (field & sh.covers(area, rect))
        # Reject slivers on the adjacent Shanghai shop roofs. At this
        # threshold a stray edge cannot replace the older measured finish.
        allow &= taps[y - top, x - left] >= 16
        wing = allow & (x >= -99)
        spans = _spans(x[wing], y[wing])
        # World [a,b) is wings[y*199 + 99+a : y*199 + 99+b].
        # Do not enable the full bounding box. The neighbouring blocks
        # already have many ordinary VPR1 records with a zero night word.
        start, stop = _wing_limits(spans)
        stale = np.setdiff1d(prior, key[wing])
        gaps = []
        for i, (a, b) in enumerate(zip(start, stop)):
            row = WING_Y + i
            base = tile(-99, row) * 65536 + row % 256 * 256 + 157
            extras = stale[(stale >= base + a) & (stale < base + b)]
            gaps.extend((row, int(k % 256) - 256) for k in extras)
        audit.update(
            wing=int(wing.sum()),
            wing_y=WING_Y,
            wing_left=start,
            wing_end=stop,
            wing_gaps=gaps,
            replaced=int(np.isin(key[allow], prior).sum()),
            wing_replaced=int(np.isin(key[wing], prior).sum()),
        )
        if gaps:
            audit["wing_runs"] = spans
        return allow

    return {**p.emit(layer, 239, mask), **audit}
