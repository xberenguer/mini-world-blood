"""Charleston · Southwest Lot and Rose Warren, west solar grid only.

UTM 11N metres from (659000, 4002000). Pinned Charleston OSM ways
(© OpenStreetMap contributors, ODbL), December 2026 Overture Buildings
and USDA NAIP 126251, May 2024. The aerial determines bank extents, paint
rhythm and paving changes, never the location or colour of parked cars.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from shapely.affinity import translate

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .districts import grain
from .layers import cells, paint, project
from .siteplate import Plate
from .southwest import ink
from .stallion import _lots

ORIGIN = (659000, 4002000)
LOT = 1414571732
CROSS = {561443809, 561443811, 561443813, 561443815, 1422758413}
AISLES = {
    561436118,
    *CROSS,
    561443814,
    *range(561443816, 561443834),
    *range(561443835, 561443840),
}

# E at N=400, south and north limits and phase along each double bank.
# The 2.74–2.75 m repeat is visible across both halves of the lot. The
# first three banks end at the worn western pad. Shorten each subsequent
# northeast bank against the measured return, never square off the curve.
BANKS = (
    (-145.4, 346, 378, 1.00),
    (-126.6, 346, 378, -1.08),
    (-107.6, 347, 378, -0.47),
    (-88.9, 347, 453, 0.19),
    (-70.0, 354, 455, 0.85),
    (-51.2, 361, 456, -1.32),
    (-32.1, 362, 457, -0.76),
    (-13.5, 362, 456, -0.11),
    (5.6, 344, 452, 0.40),
    (24.2, 344, 448, 1.14),
    (43.2, 344, 446, -1.16),
    (62.1, 345, 445, -0.57),
    (81, 346, 443, 0.01),
    (100, 346, 443, 0.61),
    (118.9, 347, 445, 1.11),
    (138, 348, 451, -1.01),
    (157, 348, 456, -0.47),
    (176.1, 349, 463, 0.08),
    (195, 359, 469, -1.18),
    (213.6, 378, 472, -0.65),
    (233.2, 398, 474, -0.12),
    (253.2, 427, 477, 0.50),
)


def _world(g):
    return project(translate(g, *ORIGIN))


def _survey(root):
    lot = school = None
    ways = {}
    for key, version, tags, pts in ds.read(root, "Charleston-osm"):
        if key == LOT and version == 4:
            lot = sh.Polygon(np.asarray(pts) - ORIGIN)
        if key == 131686085:
            school = sh.Polygon(np.asarray(pts) - ORIGIN)
        if "highway" in tags or "railway" in tags:
            line = sh.LineString(np.asarray(pts) - ORIGIN)
            if sh.intersects(line, sh.box(-210, 270, 320, 1690)):
                ways[key] = tags, line
    plans = {
        row: translate(sh.from_wkb(raw), -ORIGIN[0], -ORIGIN[1])
        for group, row, _, raw in ds.read(root, "Charleston-overture")
        if group == 26 and row in (81, 82, 83, 85, 89)
    }
    if (
        lot is None
        or round(lot.area) != 59552
        or school is None
        or len(plans) != 5
        or not school.contains(plans[81])
    ):
        raise ValueError("Charleston footprint registration changed")
    registered = {
        k
        for k, (t, g) in ways.items()
        if t.get("service") == "parking_aisle" and lot.intersects(g)
    }
    if registered != AISLES:
        raise ValueError("Charleston aisle registration changed")
    return lot, plans, ways


def _paths(ways, site, omit=()):
    paths = sh.union_all(
        [
            _world(g).buffer(ds.pavement(t) + 0.08, quad_segs=5)
            for k, (t, g) in ways.items()
            if k not in omit and sh.dwithin(g, site, 22)
        ]
    )
    sh.prepare(paths)
    return paths


def _ownership(layer, survey, x, y):
    """Protect the actual span projections, old relief and previous design."""
    left, top = x.min(), y.min()
    shape = (int(y.max() - top + 15), int(x.max() - left + 1))
    q = SimpleNamespace(origin=(left, top), shape=shape)
    roof, ground = _lots(survey, q, np.zeros(shape, "u1"))
    held = ((roof != 0) | ground)[y - top, x - left]
    u, v = x + 3555, y + 1664
    addr = v // 2 * 1344 + u // 2
    flag = 1 << (u % 2 + 2 * (v % 2))
    solar = survey.west[0][33 + 6 * 2688 * 4864 + 2 * addr]
    old, night = _prior(layer, x, y)
    opened = (survey.rise(x, y) == 0) & ((solar & flag) != 0) & ~held & (night == 0)
    west = layer.relief
    if west.raised or west.cover:
        opened &= ~np.isin(addr, list(west.raised))
        opened &= ~np.isin(addr, list(west.cover))
    canopy = _canopy(Path(survey.rim.filename).parent, x, y)
    return opened, canopy, old


def _materials(ways):
    # Keep the diagonal drives separate from the bank between them.
    # At the northeast the outer row follows the curved curb.
    def routes(keys, width):
        return sh.union_all(
            [ways[k][1].buffer(width, quad_segs=6) for k in sorted(keys)]
        )

    drives = routes(AISLES - CROSS, 3.25)
    main = routes(CROSS, 3.65)
    dark = sh.Polygon(
        [
            (-14, 326),
            (188, 327),
            (238, 357),
            (228, 376),
            (153, 371),
            (64, 365),
            (16, 362),
            (4, 355),
            (-13, 355),
        ]
    )
    pad = sh.Polygon([(-163, 465), (-100, 462), (-95, 382), (-158, 379)])
    east = sh.Polygon(
        [
            (100, 457),
            (111, 394),
            (116, 372),
            (184, 370),
            (240, 383),
            (302, 435),
            (291, 502),
            (168, 491),
        ]
    )
    diagonal = sh.LineString([(-79, 332), (-43, 347), (-4, 348)]).buffer(
        5.6, cap_style="flat"
    )
    # One-sided strip on the outside of way 561443809. The pale curb
    # peaks 12.5–13 m from the surveyed turn, outside the 5 m bays.
    bend = ways[561443809][1]

    def outside(d):
        return bend.buffer(-d, single_sided=True, quad_segs=12)

    edge = outside(13.4).difference(outside(12.1))
    bank = outside(11.8).difference(outside(5.5))
    masks = (drives, main, dark, pad, east, diagonal, edge, bank)
    for g in masks:
        sh.prepare(g)
    return masks, bend


def _tones(e, n, materials):
    masks, bend = materials
    drives, main, dark, pad, east, angled, edge, bank = (
        sh.contains_xy(g, e, n) for g in masks
    )
    # Separate the light eastern resurfacing, older west slab and the
    # irregular worn strip at the south. No darkening from parked objects.
    base = np.full(e.shape, 151.0)
    base[east] = 164
    base[dark] = 127
    base[pad] = 134
    base[angled] = 155
    base[drives & ~pad] -= 16
    base[main] -= 19
    base[edge] = 188
    base[bank] = 168
    # The short pale inset interrupts the darker southern strip.
    inset = e + 0.067 * (n - 367)
    base[(inset > 4) & (inset < 14) & (n > 358) & (n < 382) & ~main] = 169

    def stripes(i, u, v, phase):
        # Integrate a fine line across the sample spacing. Keep its area
        # small enough for the paint to disappear naturally at distance.
        d = np.abs((v - phase + 1.372) % 2.744 - 1.372)
        stripe = np.clip((0.37 - d) * 1.14, 0, 0.42)
        spine = np.clip((0.56 - np.abs(u)) * 1.1, 0, 0.62)
        base[i] += 9 + (214 - base[i]) * np.maximum(stripe, spine)

    for origin, south, north, phase in BANKS:
        k = 0.061 if origin < -14 else 0.067
        j = np.flatnonzero((n >= south) & (n <= north) & (np.abs(e - origin) < 12))
        r = np.hypot(1, k)
        u = (e[j] - origin + k * (n[j] - 400)) / r
        v = (n[j] - 400 - k * (e[j] - origin)) / r
        take = (np.abs(u) < 5.5) & ~main[j] & ~drives[j] & ~pad[j] & ~angled[j]
        stripes(j[take], u[take], v[take], phase)
    # Short angled bays on the southwest jog. The axial lane changes
    # direction at the surveyed joint, so the two banks end separately.
    j = np.flatnonzero(angled & ~main & ~drives)
    for a, b, phase in (((-79, 332), (-43, 347), -0.89), ((-43, 347), (-4, 348), 0.17)):
        dx, dy = np.subtract(b, a)
        length = np.hypot(dx, dy)
        v = ((e[j] - a[0]) * dx + (n[j] - a[1]) * dy) / length
        u = ((n[j] - a[1]) * dx - (e[j] - a[0]) * dy) / length
        take = (v >= 0) & (v < length) & (np.abs(u) < 5.45)
        stripes(j[take], u[take], v[take], phase)
    # Cross-aisle stalls along the outside, up to the two breaks in
    # the curb. The perpendicular bays fan out around the eastern turn.
    j = np.flatnonzero(bank)
    station = sh.line_locate_point(bend, sh.points(e[j], n[j]))
    for start, end, pitch, phase in (
        (39, 74, 3.15, -1.11),
        (75, 113, 3.02, -1.49),
        (113, 146, 2.74, 0.34),
    ):
        k = (station >= start) & (station < end)
        d = np.abs((station[k] - phase + pitch / 2) % pitch - pitch / 2)
        base[j[k]] += np.clip((0.42 - d) * 41, 0, 17)
    # The north end of the eastern bank is a single shallow row.
    along = (e - 184) * 0.9954 + (n - 480) * 0.0959
    across = (n - 480) * 0.9954 - (e - 184) * 0.0959
    k = (along > 0) & (along < 83) & (across > -0.6) & (across < 5.1) & ~main
    d = np.abs((along[k] + 0.61 + 1.37) % 2.74 - 1.37)
    base[k] = 166 + np.clip((0.4 - d) * 40, 0, 16)
    # The single blue U at the southeast corner of the western pad
    # is large enough to resolve. Keep its open centre and any car ink.
    blue = (e > -90.6) & (e < -82.6) & (n > 381) & (n < 390)
    blue &= (n < 385) | (e < -88.2) | (e > -85)
    blue |= (e > -93.6) & (e <= -90.6) & (n > 381) & (n < 383)
    return base, blue


def _parking(layer, survey, lot, ways):
    x, y, _ = cells(_world(lot))
    free, canopy, old = _ownership(layer, survey, x, y)
    # A missing record would leave the earlier heavy coat as the winner.
    # Signed zero at unit opacity is identity for every lighting level
    # and the wide renderer also skips it. Do not disturb raised artwork.
    restore = free & canopy & (old != 0)
    restored = layer.add(x[restore], y[restore], 0x808080, 0, 1, 128)
    guard = _paths(ways, lot, AISLES)
    take = (
        free
        & ~canopy
        & ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    )
    x, y = x[take], y[take]
    masks = _materials(ways)
    sh.prepare(lot)
    v, u = np.mgrid[0:8, 0:8].reshape(2, -1) / 8 - 0.4375
    total = 0
    for start in range(0, len(x), 512):
        i, j = x[start : start + 512], y[start : start + 512]
        e, n = utm(i[:, None] + u, j[:, None] + v)
        e, n = e - ORIGIN[0], n - ORIGIN[1]
        inside = sh.contains_xy(lot, e, n)
        rows = np.nonzero(inside)[0]
        taps, blue = _tones(e[inside], n[inside], masks)
        count = inside.sum(1)
        gray = np.bincount(rows, taps, minlength=len(i)) / np.maximum(1, count)
        gray += grain(i, j) * 0.68
        rgb = gray[:, None] + [2, 0, -4]
        if blue.any():
            fraction = np.bincount(rows[blue], minlength=len(i)) / np.maximum(1, count)
            rgb += fraction[:, None] * ([100, 136, 153] - rgb)
        total += layer.add(
            i, j, paint(rgb), 0, np.rint(count * 224 / 64).astype(int), 0
        )
    return {"paving": total, "restored": restored, "aisles": len(AISLES)}


def _warren(layer, survey, plans, ways):
    from .citygaps import border

    # 26/81. Stop before the north crosswalk (1354354630) and leave
    # the east return to its registered crowns and the existing shelter.
    original = plans[81]
    ring = original.intersection(sh.box(-172.4, 1595, -113.8, 1654.8))
    ring = ring.difference(sh.box(-118, 1594, -110, 1628))
    if len(ring.interiors) != 1 or round(sh.Polygon(ring.interiors[0]).area) != 352:
        raise ValueError("Rose Warren courtyard changed")
    p = Plate(ORIGIN, (-2205, 431, 48, 37), scale=8)
    h = 5.48 * 0.55
    p.building(ring, h, ink("dcdad2"), ink("bea990"))
    border(p, ring, h, 1.05, ink("c3bcb0"))

    l, t, w, b = p.window
    y, x = np.mgrid[t : t + b, l : l + w].reshape(2, -1)
    free, canopy, _ = _ownership(layer, survey, x, y)
    reserved = sh.union_all(
        [_paths(ways, original), *[_world(plans[k]) for k in (82, 83, 85, 89)]]
    )
    sh.prepare(reserved)
    allow = free & ~canopy & ~sh.intersects_xy(reserved, x, y)

    # Plate.emit normally registers the entire ground ring. Exclude
    # every 2 x 2 casting tile touching a held cell, at grade rather
    # than the elevated screen position. Projected coverage is separate.
    u = (x + 3555) // 2 * 2 - 3555
    v = (y + 1664) // 2 * 2 - 1664
    bad = ~allow & sh.intersects_xy(_world(original).buffer(5), x, y)
    omit = sh.union_all(sh.box(u[bad] - 0.5, v[bad] - 0.5, u[bad] + 1.5, v[bad] + 1.5))
    ground = _world(ring).difference(omit)
    p.casters = [
        (g, h) for g in sh.get_parts(ground) if g.geom_type == "Polygon" and g.area > 0
    ]

    def use(xx, yy, _h):
        return allow[(yy - t) * w + xx - l]

    return p.emit(layer, opacity=237, mask=use)["total"]


def add(layer, survey, root):
    """Run after the district ground material with Footprints(west=True)."""
    if not getattr(getattr(layer, "relief", None), "west", False):
        raise ValueError("Charleston needs the VSW1 relief collector")
    lot, plans, ways = _survey(root)
    result = _parking(layer, survey, lot, ways)
    result["warren"] = _warren(layer, survey, plans, ways)
    return result
