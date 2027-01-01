"""Daylight corrections around Serene, Richmar and South Point.

Local coordinates are UTM 11N metres from (650000, 3990000). The pinned
Silverado survey supplies OSM ways (© OpenStreetMap contributors, ODbL)
and December 2026 Overture footprints. May 2024 NAIP supports the arena
details and September 2025 imagery the resurfaced lot. The December 25
red band informs broad ground contrast only. No baked shadow or lamp.

For a registered change, include spa_clearance(survey, root)["sun"] in
the same checked relief patch as the new arena casters. Never patch an
input plate, static night material or the original sun grid in place.
"""

import itertools
import struct

import google_crc32c
import numpy as np
import shapely as sh
from shapely.affinity import translate

from ..south_district.grid import utm
from . import districtsurvey as ds
from . import grade
from .blocksun import ENTRY, NX, NY, X0, Y0, Footprints
from .districts import grain
from .layers import (
    HEIGHT,
    MAX_PLATE,
    NC,
    RECORD,
    STAMP,
    WIDTH,
    Layer,
    cells,
    paint,
    project,
    tile,
)
from .siteplate import Plate

ORIGIN = (650000, 3990000)
# In OSM 663082327..348 order, (Overture group 11 row, ORIGINAL SUN1
# rise). These are registration values, not estimated heights in metres.
SPA = (
    (2151, 3),
    (6111, 3),
    (6112, 4),
    (6113, 4),
    (6110, 5),
    (6109, 2),
    (6117, 3),
    (6116, 3),
    (6114, 4),
    (2150, 4),
    (2134, 5),
    (2133, 2),
    (2132, 3),
    (2135, 3),
    (2140, 4),
    (6115, 4),
    (6119, 5),
    (6120, 2),
    (6118, 3),
    (6104, 3),
    (6108, 4),
    (6107, 4),
)
AISLES = range(795783397, 795783419)
DECANO = (1430671679, 1430671680, 1430671681, 1455013777)


def _world(geom):
    return project(translate(geom, *ORIGIN))


def _sources(root):
    pairs = {k: j for k, (j, _) in enumerate(SPA, 663082327)}
    pairs[1267649852] = 1577
    required = {
        *pairs,
        *AISLES,
        *DECANO,
        690192614,
        690192616,
        1455013778,
        *range(777591635, 777591647),
    }
    ways, roads = {}, []
    for k, _, tags, points in ds.read(root, "Silverado-osm"):
        if k in required:
            ways[k] = np.asarray(points) - ORIGIN
        if "highway" not in tags and "railway" not in tags:
            continue
        line = sh.LineString(points)
        a, b, c, d = line.bounds
        if a > 665160 or c < 663480 or b > 3988200 or d < 3986100:
            continue
        # Former private courts are gone. Keep the public perimeter.
        if (
            a > 664630
            and b > 3987300
            and tags.get("highway") in ("service", "path", "footway")
        ):
            continue
        roads.append(project(line).buffer(ds.pavement(tags) + 0.08, quad_segs=5))
    if ways.keys() != required:
        raise ValueError("Incomplete Silverado way controls")
    selected = {*pairs.values(), 6103}
    plans = {
        j: translate(sh.from_wkb(wkb), -ORIGIN[0], -ORIGIN[1])
        for group, j, _, wkb in ds.read(root, "Silverado-overture")
        if group == 11 and j in selected
    }
    for k, j in pairs.items():
        osm = sh.Polygon(ways[k])
        if osm.intersection(plans[j]).area < 0.9999 * osm.area:
            raise ValueError(f"Misregistered Silverado building {k}")
    guard = sh.union_all(roads)
    sh.prepare(guard)
    return ways, plans, guard


def _address(x, y):
    u, v = x - X0, y - Y0
    return (
        v * 2 * NX + u,
        v // 2 * NX + u // 2,
        (1 << (u % 2 + 2 * (v % 2))).astype("u1"),
    )


def _screen(survey, plans, roofs, window):
    """Replay native quarter ownership at each half-step including walls.

    Use the full precision polygon after matching the OSM way. Millimetre
    rounding alone changes a few mixed receivers on the diagonal blocks.
    """
    left, top, width, height = window
    y, x = np.mgrid[top : top + height, left : left + width].reshape(2, -1)
    cell, key, flag = _address(x, y)
    opened = (survey.sun[33 + 2 * key] & flag) != 0
    faces = survey.faces(x, y)
    grade = np.zeros_like(faces)
    screen = np.zeros_like(faces)
    for j, h in roofs:
        poly = _world(plans[j])
        sh.prepare(poly)
        a, b, c, d = poly.bounds
        at = np.flatnonzero(
            (x >= a - 1) & (x <= c + 1) & (y >= b - h / 2 - 1) & (y <= d + 1)
        )
        px = x[at, None] + [-0.25, 0.25, -0.25, 0.25]
        py = y[at, None] + [-0.25, -0.25, 0.25, 0.25]
        for z in range(h + 1):
            i, q = np.nonzero(sh.contains_xy(poly, px, py + z / 2))
            if z == 0:
                grade[at[i], q] = h
            screen[at[i], q] = h if z == h else 255
    hit = grade.any(1)
    occupied = screen.any(1)
    exact = (screen == faces).all(1) & occupied
    # Pure wall words are omitted from RFS1. Only accept all four 255s.
    walls = (screen == 255).all(1) & ~faces.any(1)
    keys, index = np.unique(key, return_inverse=True)
    high = np.zeros(len(keys), "u1")
    np.maximum.at(high, index, grade.max(1))
    rise = survey.rise(x, y)
    if np.any(occupied & (~(exact | walls) | opened)) or np.any(
        (high[index] > 0) & (high[index] != rise)
    ):
        raise ValueError("Foreign face, stale height or open roof in Silverado")
    return x, y, cell, key, flag, opened, faces, hit, screen, exact, keys[high > 0]


def _runs(x, y):
    """Sorted native (y, x inclusive, x exclusive) to clip stale detail."""
    start = np.r_[0, np.flatnonzero((np.diff(y) != 0) | (np.diff(x) != 1)) + 1]
    stop = np.r_[start[1:] - 1, len(x) - 1]
    return np.column_stack((y[start], x[start], x[stop] + 1)).astype("<i4")


def _clearance(survey, plans, roads):
    data = _screen(survey, plans, SPA, (3611, 2442, 229, 170))
    x, y, cell, key, flag, opened, faces, hit, screen, exact, remove = data
    occupied = screen.any(1)
    keys = np.union1d(remove, key[occupied])
    rows = np.empty(len(keys), ENTRY)
    rows["address"] = keys
    rows["from_h"] = survey.sun[32 + 2 * keys]
    rows["from_open"] = survey.sun[33 + 2 * keys]
    rows["to_h"] = np.where(np.isin(keys, remove), 0, rows["from_h"])
    rows["to_open"] = rows["from_open"]
    np.bitwise_or.at(rows["to_open"], keys.searchsorted(key[occupied]), flag[occupied])
    if (
        len(remove),
        int(exact.sum()),
        int(occupied.sum()),
        len(rows),
        google_crc32c.value(rows.tobytes()),
    ) != (951, 3407, 3786, 1122, 0x92ADEE28):
        raise ValueError("Changed Paradise Spa receivers or relief")
    e, n = _local(x, y)
    interior = (e >= 14755) & (e <= 15080) & (n >= -2560) & (n <= -2196)
    inside = interior | occupied
    squares = sh.box(x[inside] - 0.5, y[inside] - 0.5, x[inside] + 0.5, y[inside] + 0.5)
    hold = np.zeros_like(inside)
    hold[inside] = sh.intersects(roads, squares)
    # Separate northeast structure 11/6103 is unresolved. Preserve it and
    # its immediate surroundings, including any mixed caster/receiver.
    neighbor = _world(plans[6103].buffer(5))
    neighbor_hit = np.zeros_like(inside)
    neighbor_hit[inside] = sh.intersects(neighbor, squares)
    if np.any(neighbor_hit & occupied) or np.any(hold & hit):
        raise ValueError("Retained neighbor or road shares a Spa footprint")
    free = opened & ~faces.any(1) & ((survey.rise(x, y) == 0) | np.isin(key, remove))
    ground = interior & free & ~hold & ~neighbor_hit
    # Twelve edge cells project above the conservative Serene road guard.
    # Restore only the old quarter coverage there and at the tract edges.
    use = ground | occupied
    edge = occupied & (~interior | hold)
    alpha = np.where(edge, np.minimum(255, 64 * np.count_nonzero(screen, axis=1)), 255)
    words = faces[exact].copy().view("<u4").ravel()
    clip = use & (interior | hit) & ~hold
    return {
        "sun": rows,
        "tiles": remove,
        "cells": cell[occupied],
        "faces": np.column_stack((cell[exact], words)).astype("<u4"),
        "shared": cell[occupied & ~exact & ~(screen == 255).all(1)],
        "runs": _runs(x[clip], y[clip]),
        "material": (x[use], y[use], alpha[use], occupied[use]),
    }


def spa_clearance(survey, root):
    """Jewel-compatible immutable clearance evidence plus grade clipping runs.

    The runs omit projected-only overhangs. The caller gates any separate
    obsolete canopy layer on the same registered, accepted relief edition.
    """
    _, plans, roads = _sources(root)
    return _clearance(survey, plans, roads)


def _local(x, y):
    e, n = utm(x, y)
    return np.asarray(e) - ORIGIN[0], np.asarray(n) - ORIGIN[1]


def _keep(layer, x, y, replaced, internal=False):
    """Retain every existing night design, and other people's raised work."""
    q = tile(x, y) * 65536 + y % 256 * 256 + x % 256
    order = q.argsort()
    keys = q[order]
    keep = np.zeros(len(x), bool)
    for records in layer.parts[0]:
        k = records["key"]
        local = records[(k >= keys[0]) & (k <= keys[-1])]
        i = keys.searchsorted(local["key"])
        found = keys[i] == local["key"]
        at = order[i[found]]
        night = local["night"][found]
        rise = night >> 24
        # The signed day tint is also used for service aisles. Only
        # override it inside a verified resurfacing or demolition.
        keep[at] = (
            ((night & 0xFFFFFF) != 0)
            | (((rise & 127) > 0) & ~replaced[at])
            | ((rise >= 128) & (not internal))
        )
    return keep


def _report(x, y, count, **extra):
    if count == 0:
        raise ValueError("No registered Silverado surface")
    return dict(
        total=int(count),
        bounds=[int(a) for a in (x.min(), y.min(), x.max(), y.max())],
        camera=[round(x.mean() * 2 - 1280), min(4736, round(y.mean() * 2 - 832))],
        **extra,
    )


def _field(e, n, scale):
    """Low-frequency mineral value variation, with no directional shading."""
    u, v = e / scale, n / scale
    i, j = np.floor(u).astype("i4"), np.floor(v).astype("i4")
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (1 - b) * ((1 - a) * grain(i, j) + a * grain(i + 1, j)) + b * (
        (1 - a) * grain(i, j + 1) + a * grain(i + 1, j + 1)
    )


def _soil(x, y, base):
    e, n = _local(x, y)
    broad = _field(e, n, 38)
    fine = _field(e, n, 10)
    return (
        np.asarray(base)
        + broad[:, None] * [1.6, 1.9, 2.2]
        + (fine + 0.76 * grain(x, y))[:, None]
    )


def _spa(layer, clearance):
    x, y, alpha, old = clearance["material"]
    keep = _keep(layer, x, y, old, internal=True)
    if np.any(old & keep):
        raise ValueError("Registered night feature on a former Spa roof")
    x, y = x[~keep], y[~keep]
    # May demolition supersedes the old apartment grid and its drives.
    # No finished replacement or permanent islands at this survey date.
    rgb = grade.mineral(x, y, grade.SPA, 14730, -2180, (187, 165, 142), 1.65)
    count = layer.add(x, y, paint(rgb), 0, alpha[~keep], 0)
    return _report(
        x,
        y,
        count,
        apartments=len(SPA),
        retired=int(old.sum()),
        tiles=len(clearance["tiles"]),
        runs=len(clearance["runs"]),
    )


def _free(survey, x, y):
    _, key, flag = _address(x, y)
    return (
        (survey.rise(x, y) == 0)
        & ~survey.faces(x, y).any(1)
        & ((survey.sun[33 + 2 * key] & flag) != 0)
    )


def _ground(layer, survey, shape, guard, internal=False):
    x, y, coverage = cells(_world(shape))
    squares = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
    use = _free(survey, x, y) & ~sh.intersects(guard, squares)
    use &= ~_keep(layer, x, y, np.zeros(len(x), bool), internal)
    x, y = x[use], y[use]
    e, n = _local(x, y)
    return x, y, e, n, coverage[use]


def _worksites(layer, survey, ways, roads):
    # Serene Pines, 17720701017/018. The plan's 17.7 m design height
    # is not a roof survey. Blend disturbed material outward through the
    # documented setbacks. Stop before the existing complex to the east.
    pines = sh.box(14240, -2395, 14380, -2191)
    x, y, e, n, c = _ground(layer, survey, pines, roads)
    dist = sh.distance(sh.points(e, n), sh.box(14265, -2370, 14361, -2223))
    fade = np.clip(1 - dist / 21, 0, 1)
    rgb = _soil(x, y, (191, 160, 126))
    alpha = np.rint(c * 58 * fade)
    use = alpha > 0
    count = layer.add(x, y, paint(rgb), 0, alpha, 0)
    first = _report(x[use], y[use], count)

    # Decano has an actual subdivision polygon and the four surveyed
    # streets. Distinguish the bladed pads, leaving road beds and street
    # corners entirely to the street layer. No assumed home/lot pattern.
    decano = sh.Polygon(ways[1455013778]).intersection(
        sh.box(13540, -3823, 13704, -3455)
    )
    x, y, e, n, c = _ground(layer, survey, decano, roads)
    routes = sh.MultiLineString([ways[k] for k in DECANO])
    d = sh.distance(sh.points(e, n), routes)
    # More exposed fill on the approach to the compacted street edges.
    near = np.clip((19 - d) / 10, 0, 1)
    rgb = _soil(x, y, (202, 172, 136)) - near[:, None] * [14, 20, 22]
    count = layer.add(x, y, paint(rgb), 0, c * 58, 0)
    return first, _report(x, y, count, streets=len(DECANO))


def _parking(layer, survey, ways):
    # 9175 S Las Vegas Blvd. The access loop follows the chamfer and
    # shortened southeast ranks. Use the real 22 aisle segments, including
    # the western dogleg. The cross aisle connects every segment pair.
    loop = sh.Polygon(ways[690192614])
    through = sh.LineString(ways[690192616])
    aisles = sh.MultiLineString([ways[k] for k in AISLES])
    if not loop.is_valid or any(
        g.distance(through) > 0.01 or g.distance(loop.boundary) > 0.01
        for g in aisles.geoms
    ):
        raise ValueError("Unmatched 9175 parking controls")
    buildings = sh.union_all(
        [_world(sh.Polygon(ways[k])) for k in range(777591635, 777591647)]
    )
    x, y, e, n, c = _ground(layer, survey, loop.buffer(3), buildings, internal=True)
    # Soften narrow lips and planting breaks into the parking material
    # at four registered quarter centres. No old cars or painted shadows.
    px = x[:, None] + [-0.25, 0.25, -0.25, 0.25]
    py = y[:, None] + [-0.25, -0.25, 0.25, 0.25]
    pe, pn = _local(px, py)
    points = sh.points(pe, pn)
    cross = sh.distance(points, through)
    edge = sh.distance(points, loop.boundary)
    rank = sh.distance(points, aisles)
    lane = (rank < 3.3) | (cross < 3.7) | (edge < 3.25)
    # Narrow warm breaks at the ends of the ranks are visible in the
    # 2024 plan. Keep the actual through lane open at every intersection.
    end = ((cross >= 3.7) & (cross < 6.15)) | ((edge >= 3.25) & (edge < 5.4))
    island = end & (rank > 4.2) & ~lane
    rgb = np.where(lane[..., None], [71, 72, 73], [91, 90, 89])
    rgb = np.where(island[..., None], [145, 127, 105], rgb).mean(1)
    rgb += (grain(x, y) * 0.63 + _field(e, n, 25) * 0.47)[:, None]
    count = layer.add(x, y, paint(rgb), 0, c * 62, 0)
    return _report(x, y, count, aisles=len(AISLES), retained_shops=12)


# Farnam, 1267649852. B22 gives about 7–9 m at the open edge, 11 m
# at the ridge. Native height units are half-samples at 0.55 per metre.
EAVE, PEAK = 8 * 0.55, 11 * 0.55
RIDGE = 0.555
# Centres of the paired pale marks on only the western roof plane.
CAPS = np.array(
    [
        (14059.9, -3242.9),
        (14068.4, -3242.4),
        (14060.8, -3258.2),
        (14069.0, -3257.8),
        (14061.7, -3273.5),
        (14070.2, -3272.8),
        (14062.5, -3288.5),
        (14070.8, -3288.0),
        (14063.4, -3303.8),
        (14071.7, -3303.4),
        (14064.3, -3319.1),
        (14072.5, -3318.5),
    ]
)


def _gable(p, ring):
    """Project two inclined sheets, with the same oxide on both slopes."""
    sw, se, ne, nw = ring
    if not (sw[0] < se[0] and nw[0] < ne[0] and nw[1] > sw[1] and ne[1] > se[1]):
        raise ValueError("Rotated Farnam footprint")

    def across(u):
        return np.array([nw + u * (ne - nw), sw + u * (se - sw)])

    ridge = across(RIDGE)
    left, top, w, h = p.window
    s = p.scale
    for side in (0, 1):
        eave = across(side)
        edge = p._xy(eave) - [0, EAVE / 2]
        crest = p._xy(ridge) - [0, PEAK / 2]
        q = sh.Polygon([edge[0], edge[1], crest[1], crest[0]])
        a, b, c, d = q.bounds
        xx, yy = int(a) - 1, int(b) - 1
        if xx < left or yy < top or c >= left + w - 1 or d >= top + h - 1:
            raise ValueError("Farnam roof exceeds working plate")
        y, x = np.ogrid[
            (yy - top) * s : (int(d) + 2 - top) * s,
            (xx - left) * s : (int(c) + 2 - left) * s,
        ]
        wx = left - 0.5 + (x + 0.5) / s
        wy = top - 0.5 + (y + 0.5) / s
        i, j = np.nonzero(sh.contains_xy(q, wx, wy))
        u, v = np.linalg.solve(
            np.column_stack((crest[0] - edge[0], edge[1] - edge[0])),
            np.stack([wx[0, j] - edge[0, 0], wy[i, 0] - edge[0, 1]]),
        )
        z = EAVE + (PEAK - EAVE) * np.clip(u, 0, 1)
        # Lips and ridge are material edges. No directional face bias.
        span = np.linalg.norm(ridge[0] - eave[0])
        lip = (u * span < 0.75) | (v < 0.008) | (v > 0.992)
        cap = (1 - u) * span < 0.65
        rgb = np.where(lip[:, None], [161, 78, 66], [194, 93, 81])
        rgb[cap] = [209, 114, 96]
        if side == 0:
            en = (
                eave[0]
                + u[:, None] * (ridge[0] - eave[0])
                + v[:, None] * (eave[1] - eave[0])
            )
            for e, n in CAPS:
                rgb[(en[:, 0] - e) ** 2 + (en[:, 1] - n) ** 2 < 1.15**2] = [
                    190,
                    170,
                    164,
                ]
        iy, ix = y[i, 0], x[0, j]
        p.z[iy, ix] = z
        p.rgb[iy, ix, :3] = rgb
        p.owner[iy, ix] = 1
        # Use the same planes at grade for the coarse SUN1 tile centres,
        # with splits only where the rounded casting height changes.
        split = [0, (4.5 - EAVE) / (PEAK - EAVE), (5.5 - EAVE) / (PEAK - EAVE), 1]
        for high, (a, b) in enumerate(itertools.pairwise(split), 4):
            q0 = eave + (ridge - eave) * a
            q1 = eave + (ridge - eave) * b
            p.casters.append((p._xy([*q0, *q1[::-1]]), high))


def _arena_plate(survey, plans, roads):
    # Stop at the service gap before South Point's point_halls. Neither
    # the resort nor the I-15 pylon is an owner on the gable.
    window = (3670, 2810, 110, 88)
    data = _screen(survey, plans, [(1577, 3)], window)
    x, y, _, key, _, opened, faces, _, screen, exact, tiles = data
    old = screen.any(1)
    if (old.sum(), exact.sum(), len(tiles)) != (503, 479, 128):
        raise ValueError("Changed Farnam receiver registration")
    p = Plate(ORIGIN, window, ("footing", "gable"), scale=8)
    # Tan exercise yards on either end, including exposed footing below
    # the eaves. The north pylon and the service road remain independent.
    outline = [
        (14049, -3112),
        (14100, -3110),
        (14104, -3229),
        (14110, -3322),
        (14112, -3377),
        (14061, -3379),
        (14054, -3324),
        (14050, -3232),
    ]
    p.roof(outline, 0, (215, 185, 144, 0, 0, 0))
    ring = np.asarray(plans[1577].exterior.coords)[:-1]
    _gable(p, ring)
    # Fine material grain. The open arena has no painted solid walls.
    s = p.scale
    rgb = p.rgb.reshape(window[3], s, window[2], s, 6)
    off = grain(x, y).reshape(window[3], 1, window[2], 1, 1)
    rgb[..., :3] = np.clip(rgb[..., :3].astype("i2") + off, 0, 255)
    free = opened & ~faces.any(1) & ((survey.rise(x, y) == 0) | np.isin(key, tiles))
    # A few slivers of the raised eave project into the service gap.
    # Clip them on both the material and the optional receiver patch.
    guard = sh.intersects(roads, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    depth = p.z.reshape(window[3], s, window[2], s).transpose(0, 2, 1, 3)
    depth[guard.reshape(window[3], window[2])] = -1
    return p, x, y, old, free


def farnam_receivers(survey, root):
    """Optional in-memory roof update, in RFS1 cell order.

    Each little-endian u32 triple is (address, old word, new word).
    Absent old words count as zero. Replace the whole set atomically
    with the matching relief. A new zero is real exposed ground under
    an open eave. Keep that in-memory tap for the four horizon tests,
    never write it to the registered RFS1 file, which forbids zero words.
    """
    _, plans, roads = _sources(root)
    p, x, y, old, _ = _arena_plate(survey, plans, roads)
    _, _, w, h = p.window
    s = p.scale // 2
    z = p.z.reshape(h, 2, s, w, 2, s).transpose(0, 3, 1, 4, 2, 5).reshape(-1, 4, s, s)
    # One projected height at the centre of each visible quarter.
    high = np.maximum(z, 0)
    mid = high[:, :, s // 2 - 1 : s // 2 + 1, s // 2 - 1 : s // 2 + 1]
    count = (mid > 0).sum((2, 3))
    tap = np.where(count >= 2, mid.sum((2, 3)) / np.maximum(1, count), 0)
    words = np.rint(tap).astype("u1").view("<u4").ravel()
    cell, _, _ = _address(x, y)
    use = old | (high.max((1, 2, 3)) > 0)
    before = survey.faces(x[use], y[use]).copy().view("<u4").ravel()
    triples = np.column_stack((cell[use], before, words[use])).astype("<u4")
    if (
        triples.shape != (540, 3)
        or google_crc32c.value(triples.tobytes()) != 0x448D8ACC
    ):
        raise ValueError("Changed Farnam gable registration")
    return triples


def _arena(layer, survey, plans, roads):
    p, _x, _y, old, free = _arena_plate(survey, plans, roads)
    window = p.window
    width = window[2]
    report = {}

    def allow(ax, ay, h):
        i = (ay - window[1]) * width + ax - window[0]
        # Existing surveyed daytime relief may be replaced only on this
        # footprint. Include this module's own gable for a repeat bake.
        use = free[i] | old[i]
        use &= ~_keep(layer, ax, ay, old[i] | (h > 0))
        if np.any(~use & (h > 0)) or np.count_nonzero(use & old[i]) != int(old.sum()):
            raise ValueError("Farnam ground or road registration changed")
        report.update(_report(ax[use], ay[use], int(use.sum()), old=int(old.sum())))
        return use

    return {**p.emit(layer, mask=allow), **report}


def add(layer, survey, root):
    ways, plans, roads = _sources(root)
    clearance = _clearance(survey, plans, roads)
    spa = _spa(layer, clearance)
    arena = _arena(layer, survey, plans, roads)
    lot = _parking(layer, survey, ways)
    pines, decano = _worksites(layer, survey, ways, roads)
    return {
        "paradise_spa": spa,
        "farnam": arena,
        "las_vegas_blvd_9175": lot,
        "serene_pines": pines,
        "decano": decano,
    }


# VSR1 is an optional companion to the finished VPR1/VSC1 pair. Only
# the local payload is pinned: a new West or airport section can have
# different plate/relief CRCs without changing these footprints.
def _ranch_plate(path, expected):
    """Verify the registered day words without unpacking a whole city."""
    size = path.stat().st_size
    start = 32 + 4 * (NC + 1)
    if not start + 4 <= size <= MAX_PLATE:
        raise ValueError("Bad Silverado city plate length")
    with path.open("rb") as f:
        stamp = f.read(32)
        count = struct.unpack_from("<I", stamp, 16)[0]
        if (
            struct.unpack("<4s7I", stamp)
            != (b"VPR1", STAMP, 0, NC, count, WIDTH, HEIGHT, 12)
            or start + 12 * count + 4 != size
        ):
            raise ValueError("Unregistered Silverado plate")
        edges = np.fromfile(f, dtype="<u4", count=NC + 1).astype("i8")
        if (
            edges[0]
            or edges[-1] != count
            or np.any(np.diff(edges) < 0)
            or np.any(np.diff(edges) > 65536)
        ):
            raise ValueError("Bad Silverado plate index")
        tiles = expected["key"] >> 16
        for k in np.unique(tiles):
            lo, hi = edges[k : k + 2]
            f.seek(start + 12 * lo)
            block = np.fromfile(f, RECORD, count=hi - lo)
            coords = block["key"] & 65535
            want = expected[tiles == k]
            idx = np.searchsorted(coords, want["key"] & 65535)
            if np.any(idx >= len(block)):
                raise ValueError("Missing Silverado material")
            found = block[idx]
            key = (
                (want["key"] & 65535)
                | ((want["day"] >> 24) << 16)
                | (want["night"] & 0xFF000000)
            )
            if (
                np.any(found["key"] != key)
                or np.any(found["day"] != (want["day"] & 0xFFFFFF))
                or np.any(found["night"] != 0)
            ):
                raise ValueError("Changed Silverado material or night endpoint")
        f.seek(0)
        crc = 0
        while f.tell() < size - 4:
            part = f.read(min(1048576, size - 4 - f.tell()))
            if not part:
                raise ValueError("Truncated Silverado plate")
            crc = google_crc32c.extend(crc, part)
        if f.read(4) != struct.pack("<I", crc):
            raise ValueError("Damaged Silverado plate")
    return crc


def _ranch_relief(path, plate, expected):
    if not 36 <= path.stat().st_size <= 28 + 8 * 65536:
        raise ValueError("Bad Silverado relief length")
    data = path.read_bytes()
    checksum = google_crc32c.value(data[:-4])
    if (
        struct.unpack_from("<4s5I", data)
        != (b"VSC1", STAMP, plate, NX, NY, (len(data) - 28) // 8)
        or (len(data) - 28) % 8
        or struct.unpack_from("<I", data, len(data) - 4)[0] != checksum
    ):
        raise ValueError("Damaged or unpaired Silverado relief")
    rows = np.frombuffer(data, ENTRY, offset=24, count=(len(data) - 28) // 8)
    a = rows["address"]
    x, y = a % NX, a // NX
    here = ((x >= 2253) & (x <= 2340) & (y >= 2068) & (y <= 2114)) | (
        (x >= 2289) & (x <= 2307) & (y >= 2253) & (y <= 2266)
    )
    if (
        np.any(a[1:] <= a[:-1])
        or not np.array_equal(rows[here], expected)
        or google_crc32c.value(expected.tobytes()) != 0x3AF8E10E
    ):
        raise ValueError("Missing or conflicting Spa or Farnam relief")
    return checksum


def write_ranch(survey, root, output):
    """Write output/premises-ranch.bin after both main sheets are final.

    VSR1 has a 32-byte little-endian header, 129 (y, x0, x1) half-open
    native spans, 540 (RFS1 address, old, new) triples and a CRC32C of
    the preceding bytes. Every component is u32. The payload checksum
    is constant. The header binds this instance to both released files.
    """
    _, plans, roads = _sources(root)
    clearance = _clearance(survey, plans, roads)
    receivers = farnam_receivers(survey, root)
    layer = Layer()
    layer.relief = Footprints()
    _spa(layer, clearance)
    _arena(layer, survey, plans, roads)
    # Check the two affected properties only. Neither an arbitrary site
    # with a valid CRC nor a mismatched West plate can enable the edits.
    expected = np.concatenate(layer.parts[0])
    plate = _ranch_plate(output / "premises-city.bin", expected)
    table = np.sort(
        np.concatenate([clearance["sun"], layer.relief.table(survey.sun)]),
        order="address",
    )
    relief = _ranch_relief(output / "premises-relief.bin", plate, table)
    spans = clearance["runs"]
    payload = spans.tobytes() + receivers.tobytes()
    signature = google_crc32c.value(payload)
    if (len(spans), len(receivers), signature) != (129, 540, 0xB65F2288):
        raise ValueError("Unreviewed Silverado companion")
    buf = (
        struct.pack(
            "<4s7I",
            b"VSR1",
            STAMP,
            plate,
            relief,
            len(spans),
            len(receivers),
            0x380FB3C6,
            signature,
        )
        + payload
    )
    checksum = google_crc32c.value(buf)
    dest = output / "premises-ranch.bin"
    temp = dest.with_suffix(".pending")
    temp.write_bytes(buf + struct.pack("<I", checksum))
    temp.replace(dest)
    return {
        "bytes": len(buf) + 4,
        "plate": plate,
        "relief": relief,
        "payload": signature,
        "crc32c": checksum,
        "spans": len(spans),
        "receivers": len(receivers),
    }
