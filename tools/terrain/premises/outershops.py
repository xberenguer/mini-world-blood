"""Independent BSN1, MWLW Summerlin and SUN1 roofs for the outer valley.

Use the checked districtsurvey inputs (three *-overture.jsonl.gz files
and Centennial-osm.jsonl.gz).
Measured in EPSG:32611 on the 0.9 m USDA NAIP Craig / Centennial / Durango
panels (May-June 2024). Overture Maps Buildings Dec 2026, OpenStreetMap
contributors (ODbL). The colours are material endpoints only. No imported
brightness, vehicles, cast shade, shop names or invented emissive windows.

I checked the ground centres against lots, mountain-infill and basin.
The following sites are ranked by the number of new ground solar cells.

* Marlowe, way 1124699812. The stepped white diagonal (25/7065, 182/182
  empty) continues south and then west. The northwest bar and open blue
  canopies are distinct. The existing southwest L (25/6689) stays.
  Four storeys inform the estimated height. The footprint says 0.28 m.
  https://www.apartments.com/marlowe-centennial-hills-las-vegas-nv/467k6lk/
* UnCommons P2, way 1170364708 (3/12934, 484/538 empty). OSM layer -1
  alone would not justify a mass. The actual pale top with a centre return
  and edge breaks is visible above the drive. Its south edge and the next
  site's white strips persist in the Sep 2025 check. Keep the three existing
  perimeter buildings. https://uncommons.com/about/
* 3/12917 is the single missing western strip of five parallel low roofs
  (67/67 empty). The four adjacent strips have complete lot spans.
* Craig 29/9088 mixes open equipment with a white stepped cap. Trace only
  that cap. Its estimated rise inherits the composite height and is the
  least certain in this set. 32/20054 is the isolated east roof (40/40
  empty), with a small bite on its northeast corner.

The largest false positives have independent lot coverage. Centennial
24/6191, 6174 and 6394 have 672/673, 401/401 and 312/317 occupied centres.
Craig 29/9110 and 10464 have 246/247 and 188/198. Durango 3/8959 has
413/445. Skip the tank, uncertain private infill and 3/10057 on a road
mask. 5/3446 lacks pale roof evidence.

All heights are estimates in native rise units (~1.83 m). caster_runs
and add use the same solids. A later compatible edition must repin the
BSN1 pages and the projected VPR1 witnesses in outershops.blood together.

The separate city section covers 24/8691, 8697, 8702, 8704, 8705, 8709,
8710 at Sky Pointe, Vue 24/9699, 8311 W Sunset 3/10050 and the two hips
of 3/10063. See city_solar for the compact tables in outershopscity.blood.
These are MWLW Summerlin and SUN1, outside the basin pass.
"""

import struct
from itertools import pairwise

import google_crc32c
import numpy as np
import shapely as sh

from ..south_district.grid import utm, world
from . import districtsurvey as ds
from .blocksun import Footprints
from .layers import LEFT, TOP, Layer, city, tile
from .losee import _structures
from .siteplate import Plate


def _ink(day, night):
    return tuple(bytes.fromhex(day + night))


CHALK = _ink("e5e4db", "41414c")
LINEN = _ink("d9dbd5", "3b3c49")
JOINT = _ink("babfbb", "353645")
METAL = _ink("a3afaf", "323641")
CLAY = _ink("bfafa0", "373340")
PLASTER = _ink("ccc1af", "393744")
INSET = _ink("817f7c", "2c2b38")
ALLOY = _ink("a4a19a", "30313f")
BLUE = _ink("7998a9", "2b3244")
SPLINE = _ink("58778a", "252b3b")


def _box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _outlines(root, *, include_city=False):
    # Read the same checked, compact panels as districts. Pin both indices.
    want = {
        "Centennial": {(25, 7065): (654100, 4016900)},
        "Durango": {(3, 12934): (655000, 3992000), (3, 12917): (655600, 3992385)},
        "Craig": {(29, 9088): (668745, 4011266), (32, 20054): (669055, 4012644)},
    }
    if include_city:
        want["Centennial"].update({(24, k): SKY_ORIGIN for k in SKY})
        want["Centennial"][24, 9699] = VUE_ORIGIN
        want["Durango"].update({(3, k): SUNSET_ORIGIN for k in (10050, 10063)})
    rings = {}
    for panel, ids in want.items():
        for row, key, _, wkb in ds.read(root, panel + "-overture"):
            if (row, key) not in ids:
                continue
            poly = sh.from_wkb(wkb)
            origin = ids[row, key]
            if poly.geom_type != "Polygon" or poly.interiors or not poly.is_valid:
                raise ValueError("Changed outer roof outline")
            rings[key] = (np.array(poly.exterior.coords[:-1]) - origin).tolist()
    if len(rings) != sum(map(len, want.values())):
        raise ValueError("Incomplete outer district survey")
    return rings


def _plate(origin, bounds):
    a, b, c, d = bounds
    # Keep the supersampled work area local, with room for the lifted edge.
    x, y = np.array(_box(a, b, c, d)).T
    u, v = world(x + origin[0], y + origin[1])
    left, top = int(np.floor(u.min())) - 2, int(np.floor(v.min())) - 7
    return Plate(
        origin,
        (left, top, int(np.ceil(u.max())) - left + 3, int(np.ceil(v.max())) - top + 3),
    )


def _residence(p, outline, spine, bays):
    # Upper floors share a cream edge over inset panels at the actual steps.
    p.solid(outline, 7, CHALK, PLASTER)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if np.linalg.norm(np.subtract(a, b)) < 4:
            p.wall(a, b, 0.45, 6.45, CLAY)
        else:
            for z in (0.8, 2.45, 4.1, 5.75):
                p.wall(a, b, z, z + 0.72, INSET)
        p.wall(a, b, 6.55, 7, LINEN)
    p.rim(outline, 0.8, 7, JOINT)
    # Recessed central material and the grouped light equipment pads.
    for a, b in pairwise(spine):
        p.band(a, b, 6.0, 7, LINEN)
    for a, b in bays:
        p.band(a, b, 2.65, 7, JOINT)
        p.band(a, b, 0.9, 7, LINEN)


def _marlowe(rings):
    p = _plate((654100, 4016900), (66, -3, 250, 174))
    # Join the surveyed south return to the diagonal. Keep the courtyard
    # bite at (222..232,23..29) open. 25/7106 lies inside this return.
    south = [
        (174, 24),
        (187, 24),
        (187, 26.5),
        (215, 27),
        (215, 22),
        (233, 22.2),
        (233, 26),
        (244, 26.3),
        (245.5, 2.5),
        (235, 2.3),
        (235, 4.4),
        (232, 4.3),
        (232, 2.1),
        (226, 2),
        (226, 4),
        (222, 4),
        (222, 2),
        (214, 1.9),
        (214, 4.2),
        (205, 4),
        (205, 1.7),
        (196, 1.5),
        (196, 4),
        (193, 4),
        (193, 1.4),
        (182, 1.2),
        (182, 4.5),
        (178, 4.5),
        (178, 1),
        (172, 1),
    ]
    east = sh.union(sh.Polygon(rings[7065]), sh.Polygon(south))
    if east.geom_type != "Polygon" or east.interiors:
        raise ValueError("Disconnected Deer Springs return")
    _residence(
        p,
        list(east.exterior.coords[:-1]),
        [(202, 95), (232, 54), (235, 14), (177, 13)],
        [
            ((207, 88), (211, 82)),
            ((215, 77), (219, 71)),
            ((222, 67), (226, 61)),
            ((232, 42), (232, 36)),
            ((234, 14), (230, 14)),
            ((224, 14), (216, 14)),
            ((208, 14), (201, 14)),
            ((195, 14), (185, 14)),
        ],
    )
    # Separate upper bar. Both breaks to the existing 25/6689 stay open.
    north = [
        (69, 169),
        (86, 170),
        (86, 165),
        (90, 165),
        (90, 161),
        (94, 161),
        (94.6, 134),
        (92, 134),
        (92, 129),
        (94.8, 129),
        (95, 119),
        (92.5, 119),
        (92.5, 112),
        (95, 112),
        (95, 107),
        (92.5, 107),
        (92.5, 101),
        (95, 101),
        (95, 96),
        (92.5, 96),
        (92.5, 91),
        (73, 91),
        (73, 94),
        (69.5, 94),
        (69.4, 104),
        (72, 104),
        (72, 111),
        (69.3, 111),
        (69.1, 138),
        (72, 138),
        (72, 153),
        (69, 153),
    ]
    _residence(
        p,
        north,
        [(81.5, 165), (82.8, 95)],
        [
            ((82, 161), (82, 155)),
            ((82, 150), (82, 139)),
            ((82.5, 133), (82.5, 125)),
            ((82.5, 120), (82.5, 113)),
            ((83, 107), (83, 102)),
        ],
    )
    # Blue sheet carports. The service aisles and the central pedestrian
    # connection pass BETWEEN these individual spans. Open below the lip.
    for a, c, spans in (
        (111.5, 122.0, [(92, 121), (122, 132), (69, 86), (40, 63)]),
        (130, 140.7, [(100, 121), (69, 87), (42, 63)]),
        (149.5, 160.5, [(94, 110), (70, 87), (47, 63)]),
        (170, 179, [(69, 86), (51, 65)]),
        (187.5, 192.5, [(60, 89)]),
    ):
        for b, d in spans:
            p.solid(_box(a, b, c, d), 2, BLUE, SPLINE, 1.73)
            mid = (a + c) / 2
            if c - a > 5:
                p.band((mid, b), (mid, d), 0.9, 2, SPLINE)
            p.band((a, d), (c, d), 0.65, 2, METAL)
    return p


def _garage(rings):
    p = _plate((655000, 3992000), (86, 322, 159, 414))
    # Overture 7.11 m. The layer tag describes stacking, not a depth
    # measurement. Follow only the upper surface between the retail wings.
    deck = _ink("c8d0cf", "3b404c")
    curb = _ink("adbab9", "353947")
    recess = _ink("787e80", "292d39")
    roof = rings[12934]
    p.solid(roof, 4, deck, ALLOY)
    # The western edge is open between the concrete bands. Leave the
    # adjoining north, east and south buildings to BSN1.
    for z in (0.55, 2.3):
        p.wall((91.9, 331.7), (90.3, 403.8), z, z + 1.05, recess)
    p.rim(roof, 1.25, 4, LINEN)
    # The central stepped return and pale joints run along the garage
    # axis. No parked cars, arrows, or fabricated parking occupancy.
    for u in (98, 108, 127, 136, 146):
        p.band((u + 0.7, 333), (u - 0.8, 402), 0.75, 4, LINEN)
    for a, b in pairwise([(109, 344), (108, 373), (127, 373.4), (126.5, 395)]):
        p.band(a, b, 1.65, 4, curb)
        p.band(a, b, 0.65, 4, INSET)
    for a, b, c, d in [
        (96.5, 402, 103, 407),
        (124, 402, 138, 408),
        (92.4, 355, 97, 366),
        (149, 384, 153, 397),
    ]:
        p.roof(_box(a, b, c, d), 4, CHALK)
        p.rim(_box(a, b, c, d), 0.8, 4, JOINT)
    return p


def _strip(rings):
    # Only the narrow western rectangle, never the other four roofs or
    # the lanes. Its 1.97 m attribute rounds to one native rise unit.
    p = _plate((655600, 3992385), (-6, -71, 6, 72))
    ring = rings[12917]
    p.solid(ring, 1, CHALK, ALLOY)
    p.rim(ring, 0.65, 1, JOINT)
    p.band((-1.2, 68.5), (1.5, -67), 1, 1, LINEN)
    return p


def _plant(rings):
    # Overture 16.34 m is an estimate for a composite outline. Keep it
    # on the continuous stepped roof only. Clip out west equipment, all
    # south pipework and the smaller detached cap beyond it.
    p = _plate((668745, 4011266), (-9, -6, 24, 29))
    white = sh.Polygon([(-4, -2), (15.5, -2), (15.5, 9), (21, 9), (21, 26), (-4, 26)])
    cap = sh.intersection(sh.Polygon(rings[9088]), white)
    ring = list(cap.exterior.coords[:-1])
    p.solid(ring, 9, CHALK, _ink("b6b5a9", "343541"))
    p.rim(ring, 0.95, 9, LINEN)
    for a, b in pairwise([(1, 17), (12.8, 17), (12.8, 12), (14, 12), (14, 2)]):
        p.band(a, b, 1.2, 9, JOINT)
    for a, b in [(-0.6, 20), (2.8, 18.3), (8.5, 20), (10.5, 21.5)]:
        p.roof(_box(a, b, a + 1.6, b + 1.8), 9, ALLOY)
    return p


def _east(rings):
    # The little white east cap has a cut-in at its northeast edge.
    # The long covered strip above it is a separate object.
    p = _plate((669055, 4012644), (-13, -13, 14, 14))
    cap = sh.difference(sh.Polygon(rings[20054]), sh.box(6, 7.5, 12, 12))
    ring = list(cap.exterior.coords[:-1])
    p.solid(ring, 2, CHALK, CLAY)
    p.rim(ring, 0.95, 2, LINEN)
    p.band((-8.5, 0.1), (9.5, 0.6), 0.85, 2, LINEN)
    return p


SITES = {
    "marlowe": _marlowe,
    "uncommons": _garage,
    "west_strip": _strip,
    "craig_cap": _plant,
    "craig_east": _east,
}


def _runs(p, survey):
    # Same representative point as durangoresort.caster_runs. Never
    # use the y-lifted surface itself as a ground solar silhouette.
    left, top, width, height = p.window
    y, x = np.mgrid[top // 2 * 2 : top + height : 2, left // 2 * 2 : left + width : 2]
    z = np.zeros_like(x)
    for ring, h in p.casters:
        inside = sh.contains_xy(sh.Polygon(ring), x + 0.5, y + 0.5)
        z[inside] = np.maximum(z[inside], h)
    if city(x[z > 0], y[z > 0]).any():
        raise ValueError("Crossed the inner solar sheet")
    # Keep the original P2 perimeter casters. The ground representatives
    # were checked separately against the two lot packs. Projected lot
    # spans are excluded when painting the material.
    z[survey.rise(x, y) > 0] = 0
    for row, values in zip(y[:, 0], z):
        for a, b in pairwise(np.flatnonzero(np.diff(np.r_[0, values, 0]))):
            if values[a]:
                yield int(row), int(x[0, a]), int(x[0, b - 1] + 2), int(values[a])


def caster_runs(survey, root):
    """Named (world y, left, exclusive right, rise) spans for outershops."""
    rings = _outlines(root)
    out = {}
    for name, make in SITES.items():
        _check(survey, name)
        out[name] = list(_runs(make(rings), survey))
    return out


# Same local BSN1 page checks as the runtime. No registration by filename.
_PAGES = {
    "marlowe": (46, 36, 189991440, 0x2D6E8664),
    "uncommons": (72, 55, 286011472, 0x2305793D),
    "west_strip": (73, 54, 285363040, 0xD6980AED),
    "craig_cap": (68, 30, 92359536, 0xA306683B),
    "craig_east": (67, 29, 88685088, 0x214A293B),
}


def _check(survey, name):
    ix, iy, at, crc = _PAGES[name]
    data = survey.rim
    if struct.unpack_from("<I", data, 8256 + 4 * (128 * iy + ix))[0] != at:
        raise ValueError("Moved BSN1 site " + name)
    high, n = struct.unpack_from("<HH", data, at)
    stop = at + 3152 + (16384 if high else 0) + n * 192
    if not 0 < n <= 1024 or google_crc32c.value(bytes(data[at:stop])) != crc:
        raise ValueError("Changed BSN1 site " + name)


# Installation checks all these interior witnesses. Refuse a partial
# overlay if a newer layer has already claimed any one of them.
_WITNESS = {
    "marlowe": (
        (-7025, -1360, 247, 7, 0xE5E4DB, 0x41414C),
        (-6965, -1372, 247, 7, 0xE5E4DB, 0x41414C),
        (-6953, -1364, 247, 7, 0xE5E4DB, 0x41414C),
        (-6998, -1359, 247, 2, 0x7998A9, 0x2B3244),
    ),
    "uncommons": (
        (-283, 3369, 247, 4, 0xC8D0CF, 0x3B404C),
        (-269, 3369, 247, 4, 0xC8D0CF, 0x3B404C),
    ),
    "west_strip": (
        (-154, 3272, 247, 1, 0xE0E0D8, 0x3F3F4B),
        (-132, 3288, 247, 1, 0xDFE0D8, 0x3E3F4B),
    ),
    "craig_cap": (
        (-1401, -2884, 247, 9, 0xE5E4DB, 0x41414C),
        (-1397, -2885, 247, 9, 0xE5E4DB, 0x41414C),
    ),
    "craig_east": (
        (-1674, -3209, 247, 2, 0xE5E4DB, 0x41414C),
        (-1670, -3209, 247, 2, 0xE5E4DB, 0x41414C),
    ),
}


def _anchors(name, rows):
    for x, y, alpha, z, day, night in _WITNESS[name]:
        key = tile(x, y) * 65536 + 256 * (y % 256) + x % 256
        index = rows["key"] == key
        if not (
            index
            & (rows["day"] == ((alpha << 24) | day))
            & (rows["night"] == ((z << 24) | night))
        ).any():
            raise ValueError("Missing outer solar witness " + name)


def _protected(layer, page, sheet=1):
    # The checked source plate is sorted. Later contributions can arrive
    # in any order. Read only this page of the large original array.
    hold = np.zeros(65536, bool)
    for j, rows in enumerate(layer.parts[sheet]):
        if not len(rows):
            continue
        keys = rows["key"]
        lo, hi = page * 65536, (page + 1) * 65536
        if j == 0 and len(rows) > 65536:
            a, b = keys.searchsorted([lo, hi])
            rows = rows[a:b]
        else:
            rows = rows[(keys >= lo) & (keys < hi)]
        hold[rows["key"] & 65535] |= (rows["night"] & 0x7FFFFFFF) != 0
    return hold


def add(layer, survey, root):
    """Register the original rim sites and the three city locations."""
    if getattr(layer, "relief", None) is not None:
        raise ValueError("Outer shops have their own registered solar tables")
    rings = _outlines(root, include_city=True)
    audit = {}
    for name, make in SITES.items():
        _check(survey, name)
        ix, iy, _, _ = _PAGES[name]
        page = iy * 128 + ix
        hold = _protected(layer, page)
        p = make(rings)
        runs = list(_runs(p, survey))
        if not runs or any(
            tile(x, y) != page or tile(end - 1, y) != page for y, x, end, _ in runs
        ):
            raise ValueError("Unmatched outer caster window " + name)

        def exposed(x, y, _h, page=page, name=name, hold=hold):
            if city(x, y).any() or (tile(x, y) != page).any():
                raise ValueError("Unmatched outer receiver window " + name)
            kind = survey.kind(x, y)
            return (
                ~np.isin(kind, (-1, 1, 2, 3))
                & ~_structures(survey, x, y)
                & ~hold[256 * (y % 256) + x % 256]
            )

        taps = p.emit(layer, opacity=247, mask=exposed)["total"]
        if taps:
            _anchors(name, layer.parts[1][-1])
        audit[name] = {
            "taps": taps,
            "cells": sum((b - a) // 2 for _, a, b, _ in runs),
            "peak": max(h for _, _, _, h in runs),
            "runs": len(runs),
        }
    audit.update(_city_add(layer, survey, root, rings))
    return audit


# These three plates are geographically in the city. MWLW Summerlin
# owns x < -3555, not the identically sized MWLW West. The two Sunset
# roofs are north of the SUN1 southern cutoff. Their local compact solar
# edits are installed with the validated city VPR1, never the BSN1 sweep.
#
# Overture Maps Buildings Dec 2026, NAIP Centennial (2024-06-01) and
# Durango (2024-05-16), checked against the Sep 2025 overhead survey.
# Elevations use USGS NV_ClarkCo_2_B22 local returns. Slopes, eaves and
# the quiet facade bands are model estimates. No floor-by-floor lighting.
SKY = (8691, 8697, 8702, 8704, 8705, 8709, 8710)
SKY_ORIGIN = (656900, 4014800)
VUE_ORIGIN = (656600, 4016100)
SUNSET_ORIGIN = (655400, 3992900)
SAND = _ink("c1a68e", "35323e")
FELT = _ink("c7ccc7", "3b3c47")
ZINC = _ink("94999a", "2c303b")
REVEAL = _ink("736c64", "292733")


def _fascia(p, ring, base, eave, levels):
    # The upper edges are copings and the lower strips are recessed
    # surfaces. No face is assigned a fixed sun direction.
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.wall(a, b, 0, eave, base)
        if np.linalg.norm(np.subtract(a, b)) > 4:
            for i in range(levels):
                lo = (i + 0.30) * eave / levels
                p.wall(a, b, lo, lo + 0.38 * eave / levels, INSET)
        p.wall(a, b, eave - 0.25, eave, REVEAL)


def _hip(p, ring, base, eave, peak, pitch, roof, levels, panels=()):
    """Solve the viewing ray on the sloping surface of each actual wing."""
    poly = sh.Polygon(ring)
    edge = poly.boundary
    # Ground contours use the identical physical roof function, split at
    # rounding thresholds. Keep every separate wing of a receding hip.
    p.casters.append((p._xy(ring), round(eave)))
    for h in range(round(eave) + 1, round(peak) + 1):
        core = poly.buffer(-(h - 0.5 - eave) / pitch, quad_segs=3)
        for part in sh.get_parts(core):
            if not part.is_empty and part.area > 0:
                p.casters.append((p._xy(part.exterior.coords[:-1]), h))

    _fascia(p, ring, base, eave, levels)
    p.roof(ring, eave, roof)
    # All slopes recede more slowly than the camera ray. The projected
    # eave bounds the surface, including the full opening between wings.
    y, x = np.nonzero((p.owner == p.group) & (p.z == np.float32(eave)))
    u = p.window[0] - 0.5 + (x + 0.5) / p.scale
    v = p.window[1] - 0.5 + (y + 0.5) / p.scale + eave * 0.5
    a, b = utm(u, v)
    c, d = utm(u, v + 0.5)
    de, dn = c - a, d - b
    a, b = a - p.origin[0], b - p.origin[1]
    e, n = a, b

    def distance(east, north):
        return sh.distance(sh.points(east, north), edge)

    for _ in range(6):
        inset = distance(e, n)
        rise = np.minimum(inset * pitch, peak - eave)
        e, n = a + rise * de, b + rise * dn
    p.z[y, x] = eave + rise
    # Surface changes only on the measured trim, ridge caps, seams
    # and pale insets. Hips are symmetric through every solar azimuth.
    bend = 4 * inset - sum(
        distance(e + dx, n + dy)
        for dx, dy in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))
    )
    cap = (inset > 1.6) & (bend > 0.78)
    joint = (inset > 1.3) & (bend < -0.7)
    trim = np.select((inset < 0.88, cap, joint), (-23, 19, -12), 0)
    p.rgb[y, x, :3] = np.asarray(roof[:3]) + trim[:, None]
    for patch in panels:
        shape = sh.Polygon(patch)
        mask = sh.contains_xy(shape, e, n)
        framed = mask & (sh.distance(sh.points(e, n), shape.boundary) < 0.78)
        p.rgb[y[mask], x[mask]] = CHALK
        p.rgb[y[framed], x[framed]] = FELT


def _sky(rings):
    # Sky Pointe at Tenaya. Two crosswise pairs, the short northern
    # bar, and two different lengthwise hips beside the existing pool.
    # Sample medians 7.6-7.9 m, crests about 8.8 m. Preserve the small
    # intervening buildings, end drives and the pool itself.
    p = _plate(SKY_ORIGIN, (-7, -4, 95, 125))
    p.groups = tuple(str(k) for k in SKY)
    finishes = ("a4a49b", "a7a69e", "bca599", "a8a8a0", "a2a59f", "a1a49b", "b1a096")
    for i, (k, finish) in enumerate(zip(SKY, finishes, strict=True)):
        p.group = i
        _hip(p, rings[k], PLASTER, 3.8, 4.84, 0.134, _ink(finish, "34333e"), 2)
    return p


def _vue(rings):
    # The two pale centres sit inside tawny hipped surrounds. The large
    # notch between them is the parking court. 24/9722 to the east
    # already has its own registered surface and caster.
    p = _plate(VUE_ORIGIN, (15, 17, 108, 73))
    panels = [
        [
            (35.5, 37),
            (45.7, 36.2),
            (47.7, 60.9),
            (41.8, 61.4),
            (41.6, 59.7),
            (37.5, 60.1),
            (37.3, 57.7),
            (34.8, 57.9),
            (34.4, 52.4),
            (36.7, 52.2),
        ],
        [
            (80.9, 33),
            (90.6, 32.2),
            (91.9, 47.1),
            (95.1, 46.9),
            (95.7, 53.5),
            (92.5, 53.9),
            (93.0, 59.1),
            (83.1, 60.0),
        ],
    ]
    _hip(p, rings[9699], CLAY, 5.24, 6.24, 0.15, SAND, 3, panels)
    return p


def _office(rings):
    # 8311 W Sunset. The north recess breaks the coping. The two lines
    # of equipment interrupt the pale membrane, leaving the centre open.
    # The 10 m sheet and ~12 m upstands are represented independently.
    p = _plate(SUNSET_ORIGIN, (66, 112, 154, 151))
    ring = rings[10050]
    _fascia(p, ring, PLASTER, 5.45, 3)
    p.casters.append((p._xy(ring), 5))
    p.roof(ring, 5.45, LINEN)
    p.rim(ring, 1.05, 5.45, CHALK)

    def xy(u, v):
        return (70.5 + u - 0.020 * v, 116.6 + v + 0.020 * u)

    def block(a, b, c, d):
        return [xy(a, b), xy(c, b), xy(c, d), xy(a, d)]

    p.roof(block(6, 5.6, 73.5, 23.4), 5.45, FELT)
    p.rim(block(6, 5.6, 73.5, 23.4), 0.92, 5.45, JOINT)
    for u in (16.2, 23.8, 31.5, 39.0, 46.7, 54.1, 61.7):
        p.band(xy(u, 6.5), xy(u, 22.3), 0.52, 5.45, LINEN)
    for a, b, c, d in (
        (10, 8, 15.7, 11.2),
        (18, 10.4, 21.6, 12.8),
        (23.3, 8, 28, 10.8),
        (31.5, 8, 34.7, 11.9),
        (37.4, 8.3, 41.6, 11),
        (49.6, 9.2, 56.5, 12.2),
        (60, 8.3, 65.8, 10.8),
        (10.6, 16.5, 16.2, 20.5),
        (21.2, 18.8, 25.2, 21.4),
        (44.8, 17, 48.8, 20.8),
        (54.6, 17.8, 58.3, 21.2),
        (62, 18.7, 68.4, 21.9),
    ):
        p.solid(block(a, b, c, d), 6.55, METAL, ALLOY, 5.45)
        p.band(xy(a, d - 0.45), xy(c, d - 0.45), 0.84, 6.55, LINEN)
    return p


def _apartments(rings):
    # 3/10063 contains one outline. The dated view resolves two hips
    # with a short, open east-west break near N3992995. Follow the
    # surveyed western returns and open the narrow remaining neck.
    p = _plate(SUNSET_ORIGIN, (172, 47, 202, 142))
    p.groups = ("north", "south")
    plan = sh.Polygon(rings[10063])
    gap = sh.Polygon([(173, 93), (200, 93.5), (200, 95.5), (173, 95)])
    parts = sorted(sh.get_parts(plan.difference(gap)), key=lambda g: -g.centroid.y)
    if len(parts) != 2 or any(g.area < 780 for g in parts):
        raise ValueError("Unmatched Sunset apartment break")
    for i, g in enumerate(parts):
        p.group = i
        x, y = ((186.2, 116.2), (187.0, 72.8))[i]
        panels = [
            _box(x - 4.5, y - 2, x + 4.5, y + 2),
            _box(x - 1.4, y + 4, x + 1.3, y + 10),
            _box(x - 1.4, y - 11, x + 1.3, y - 5),
        ]
        _hip(
            p, list(g.exterior.coords[:-1]), PLASTER, 5.16, 6.42, 0.137, ZINC, 3, panels
        )
    return p


CITY_SITES = {
    "sky_pointe": _sky,
    "vue": _vue,
    "sunset_office": _office,
    "sunset_apartments": _apartments,
}


def _service(root):
    # Preserve mapped approaches at the foot of each receiver, including
    # the narrow private aisle between Vue's wings. Sunset's nearest
    # centreline is more than 12 m from either new footprint.
    site = sh.union_all([sh.Point(pt).buffer(180) for pt in (SKY_ORIGIN, VUE_ORIGIN)])
    streets = []
    for _, _, tags, pts in ds.read(root, "Centennial-osm"):
        if "highway" not in tags or len(pts) < 2:
            continue
        line = sh.LineString(pts)
        if line.intersects(site):
            streets.append(line.buffer(ds.pavement(tags), quad_segs=4))
    return sh.union_all(streets)


def _city_records(survey, name, p, streets):
    # Use the common 2x2 grade and four separate projection flags. The
    # Summerlin sheet has its own odd x origin, but MWLW's regular pitch.
    summer = p.origin in (SKY_ORIGIN, VUE_ORIGIN)
    relief = Footprints(west=summer)
    if summer:
        relief.x0 = -6243
    source = survey.west[1] if summer else survey.sun
    if summer:
        if struct.unpack_from("<I", source, len(source) - 4) != (0x8B6271AA,):
            raise ValueError("Wrong Summerlin edition")
    elif struct.unpack_from("<3I", source, 8) != (0x2135795E, 0xD8AB8858, 0x74A4F5FB):
        raise ValueError("Wrong Sunset edition")
    offset = 32 + 6 * 2688 * 4864 if summer else 32
    page = _CITY_PAGE[name]
    for shape, high in p.casters:
        relief.solid(shape, high)

    def clear(x, y, h):
        if not city(x, y).all() or (tile(x, y) != page).any():
            raise ValueError("Changed city projection " + name)
        if (x < relief.x0).any() or (x >= relief.x0 + 2 * relief.nx).any():
            raise ValueError("Wrong city solar sheet " + name)
        k = (y + 1664) // 2 * relief.nx + (x - relief.x0) // 2
        tap = offset + 2 * k
        free = (source[tap] == 0) & (source[tap + 1] == 15)
        if summer:
            free &= ~sh.contains_xy(streets, *utm(x, y + h * 0.5))
        else:
            free &= ~survey.faces(x, y).any(1)
        return free

    # Draw off to the side so that a future conflict cannot silently
    # leave a half-finished facade with the previous full casting mask.
    target = Layer()
    stats = p.emit(target, opacity=242, mask=clear)
    if len(target.parts[0]) != 1 or target.parts[1]:
        raise ValueError("Missing city registration " + name)
    records = target.parts[0][0]
    key = records["key"].astype(int)
    x = LEFT + 256 * (page % 128) + key % 256
    y = TOP + 256 * (page // 128) + key // 256 % 256
    raised = (records["night"] >> 24 > 0) & (records["day"] >> 24 >= 100)
    relief.receivers(x[raised], y[raised])
    rows = relief.table(source)
    if (
        np.any(rows["from_h"] != 0)
        or np.any(rows["from_open"] != 15)
        or not len(rows)
        or rows["to_h"].max() > 7
    ):
        raise ValueError("Changed local solar source " + name)
    # 24-bit tile, 4-bit new rise, 4-bit remaining ground aperture.
    # The old pair is always (0,15). No actor, old roof or upper mask
    # bit may be discarded. Blood checks each set before applying any.
    words = (
        (rows["address"] << 8) | (rows["to_h"].astype("<u4") << 4) | rows["to_open"]
    ).astype("<u4")
    return records, words, stats


_CITY_PAGE = {
    "sky_pointe": 4659,
    "vue": 4530,
    "sunset_office": 6984,
    "sunset_apartments": 6984,
}


# (material CRC32C, relief CRC32C) per group on the reviewed inputs.
_CITY_CRC = {
    "sky_pointe": (0x04624F14, 0xCA77D8F3),
    "vue": (0xC5AA7DF8, 0x0D6E5790),
    "sunset_office": (0x9DA41DD3, 0xA6142E99),
    "sunset_apartments": (0xA9251B36, 0x8C156D46),
}


def _registration(records):
    """Exact VPR1 spans, independent of earlier or unrelated page records."""
    packed = records.copy()
    keys = packed["key"] & 65535
    if np.any(keys[1:] <= keys[:-1]):
        raise ValueError("Unordered city receivers")
    packed["key"] = (
        keys | ((packed["day"] >> 24) << 16) | (packed["night"] & 0xFF000000)
    )
    packed["day"] &= 0xFFFFFF
    packed["night"] &= 0xFFFFFF
    cuts = np.r_[
        0, np.flatnonzero((np.diff(keys) != 1) | (keys[1:] % 256 == 0)) + 1, len(keys)
    ]
    # Bits 8..23 hold the first local key. The low byte is the count.
    spans = [(int(keys[a]) << 8) | int(b - a) for a, b in pairwise(cuts)]
    if max(np.diff(cuts)) > 255 or len(records) > 768:
        raise ValueError("Enlarged native registration " + str(len(records)))
    return spans, google_crc32c.value(packed.tobytes())


def city_solar(survey, root):
    """Return (solar words, local VPR1 spans, VPR1 CRC32C) in native order."""
    rings = _outlines(root, include_city=True)
    streets = _service(root)
    result = {}
    for name, make in CITY_SITES.items():
        records, words, _ = _city_records(survey, name, make(rings), streets)
        result[name] = (words, *_registration(records))
    return result


def _city_add(layer, survey, root, rings):
    streets = _service(root)
    out = {}
    for name, make in CITY_SITES.items():
        records, words, stats = _city_records(survey, name, make(rings), streets)
        _, digest = _registration(records)
        if (digest, google_crc32c.value(words.tobytes())) != _CITY_CRC[name]:
            raise ValueError("City plate changed, repin native relief for " + name)
        page = _CITY_PAGE[name]
        occupied = _protected(layer, page, sheet=0)[records["key"] & 65535]
        if occupied.any() and not occupied.all():
            raise ValueError("Partial overlay on a prior raised or lit site " + name)
        if not occupied.any():
            layer.parts[0].append(records)
        out[name] = {
            "taps": 0 if occupied.all() else len(records),
            "cells": int(np.count_nonzero((words >> 4) & 15)),
            "edits": len(words),
            "peak": int(((words >> 4) & 15).max()),
            "coverage": stats,
        }
    return out
