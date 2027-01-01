"""Changed Spring Mountain blocks, UTM 11N metres from (650000,3990000).

Clark parcel 16218503022 and Prologis / CBRE Desert Inn leasing sheet,
pp. 1-2. The registered May 2024 NAIP foundation agrees with the September
12 2025 overhead. Roof returns are separate measured patches, not shadows.
Jade and Jewel grading and the Diamond L use the December 22/25 2026
Sentinel check, construction reports and the parcel 16313503002 plan.
© OpenStreetMap contributors (ODbL), Overture Buildings December 2026.

Use with the registered Chinatown panel. No external services at bake time.
"""

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import districtsurvey as ds
from .districts import grain
from .layers import cells, project, tile
from .siteplate import Plate
from .southwest import ORIGIN, box, ink

SHELL = [
    (12587, 9857),
    (12730, 9859),
    (12730, 9752),
    (12712, 9752),
    (12712, 9770),
    (12606, 9768),
    (12606, 9749),
    (12588, 9749),
]
# Inside clear height gives a conservative lower bound for the roof.
# Native SUN1 uses 0.55 half-samples per metre, not one unit per metre.
LIFT = 32 * 0.3048 * 0.55
JADE = 1592265671
DIAMOND = [
    (10550, 9483),
    (10586, 9486),
    (10586, 9407),
    (10571, 9406),
    (10571, 9473),
    (10550, 9473),
]
# Jewel. OSM, corresponding Overture row in group 14, SUN1 rise.
# The two standing NW returns 1236483492 and 1126367895 stay protected.
REMOVED = {
    1126367885: (10427, 5),
    1126367886: (10452, 2),
    1126367894: (10453, 3),
    1126367896: (10451, 4),
}
LIMITS = {
    "prologis": (12565, 9708, 12751, 9886),
    "jade": (12464, 9500, 12626, 9676),
    "jewel": (12890, 9192, 13056, 9424),
    "diamond": (10550, 9406, 10586, 9486),
}


def _world(geom):
    return project(sh.transform(geom, lambda pts: pts + ORIGIN))


def _plate(name, groups):
    a, b, c, d = LIMITS[name]
    left, top, right, bottom = _world(sh.box(a, b, c, d)).bounds
    x, y = int(np.floor(left)) - 2, int(np.floor(top)) - 6
    window = x, y, int(np.ceil(right)) + 3 - x, int(np.ceil(bottom)) + 3 - y
    return Plate(ORIGIN, window, groups, scale=8)


def _prologis():
    p = _plate("prologis", ("parking", "court", "shell", "fixtures"))
    # Parking and hardstand edges taken from the overhead in the window
    # E12510..12825, N9640..9920. Omit transient vehicles and obstructions.
    asphalt = ink("55595b")
    stalls = ink("636666")
    paint = ink("bfbbb0")
    p.roof(
        [
            (12574, 9858),
            (12578, 9881),
            (12630, 9882),
            (12721, 9883),
            (12740, 9870),
            (12745, 9854),
            (12745, 9743),
            (12737, 9736),
            (12708, 9749),
            (12587, 9747),
            (12587, 9712),
            (12569, 9712),
        ],
        0,
        asphalt,
    )
    p.roof([(12613, 9876), (12721, 9877), (12721, 9882), (12613, 9881)], 0, stalls)
    p.roof([(12732, 9750), (12738, 9750), (12735, 9851), (12730, 9851)], 0, stalls)
    p.roof([(12569, 9714), (12575, 9714), (12577, 9789), (12571, 9789)], 0, stalls)
    # Use just clear runs of short divider paint. No presumed stall count.
    for n in (
        9752.6,
        9755.6,
        9758.5,
        9761,
        9764,
        9766.8,
        9771.5,
        9774.4,
        9776.8,
        9779.7,
        9785,
        9789.7,
        9792.6,
        9795.6,
        9798,
        9801,
        9803.8,
        9808.5,
        9811.5,
        9813.8,
        9816.8,
        9822.6,
        9827.4,
        9829.7,
        9832.6,
        9835.6,
        9837.9,
        9840.9,
        9845.6,
        9848.5,
    ):
        e = 12733 - (n - 9750) * 0.023
        p.band((e, n), (e + 5, n), 0.14, 0, paint)
    for e in (12674.3, 12677.2, 12682.5, 12687.2, 12690.1, 12693.1, 12698.4):
        p.band((e, 9876.8), (e, 9881.9), 0.14, 0, paint)
    for n in (
        9716.2,
        9719.1,
        9722.1,
        9724.4,
        9727.4,
        9732.1,
        9735,
        9737.4,
        9740.3,
        9743.2,
        9745.6,
    ):
        p.band((12569.5, n), (12574.5, n), 0.14, 0, paint)
    p.group = 1
    p.roof(
        [
            (12589, 9713),
            (12711, 9716),
            (12712, 9738),
            (12735, 9736),
            (12736, 9746),
            (12711, 9750),
            (12711, 9771),
            (12605, 9769),
            (12605, 9748),
            (12588, 9748),
        ],
        0,
        ink("b7b7ac"),
    )
    # 60 ft concrete apron along the recessed south loading face.
    p.roof(
        [(12606, 9749.7), (12712, 9751.7), (12712, 9770), (12606, 9768)],
        0,
        ink("ccc9bd"),
    )
    p.band((12615, 9751), (12615, 9768), 1.3, 0, ink("a5a49b"))
    p.band((12713, 9746), (12735, 9746), 2.3, 0, ink("c9bba4"))
    p.group = 2
    p.solid(SHELL, LIFT, ink("e5e5dc"), ink("b8b5a9"))
    # Recessed dock face, upper coping and the two returns. The marketing
    # plans disagree on doors. No evenly spaced slots or lettering.
    a, b = (12606, 9768), (12712, 9770)
    p.wall(a, b, 0, LIFT - 0.45, ink("8e8d86"))
    p.wall(a, b, LIFT - 0.45, LIFT, ink("d2cfc3"))
    p.rim(SHELL, 1.15, LIFT, ink("c1c2b8"))
    p.group = 3
    # Ten large returns. The actual middle row has only two. The long
    # diagonal across the bright roof in the aerial is not a roof finish.
    for e, n in (
        (12606, 9824),
        (12638, 9825),
        (12669, 9826),
        (12703, 9826),
        (12650, 9807),
        (12682, 9808),
        (12606, 9788),
        (12638, 9788),
        (12669, 9789),
        (12704, 9789),
    ):
        p.roof(box(e - 1.8, n - 2.1, e + 1.8, n + 2.1), LIFT, ink("999d9a"))
        p.roof(box(e - 0.95, n - 1.3, e + 0.95, n + 1.3), LIFT, ink("b9bcb4"))
    for e, n in (
        (12592, 9852),
        (12595, 9847),
        (12603, 9852),
        (12603, 9849),
        (12603, 9842),
        (12607, 9839),
        (12610, 9839),
        (12613, 9839),
        (12620, 9849),
        (12626, 9849),
        (12620, 9844),
        (12627, 9844),
        (12635, 9850),
        (12639, 9850),
        (12640, 9844),
        (12642, 9855),
        (12643, 9852),
        (12642, 9838),
        (12602, 9770),
        (12596, 9766),
        (12594, 9759),
        (12652, 9774),
        (12681, 9774),
        (12726, 9775),
        (12722, 9758),
        (12728, 9764),
    ):
        p.roof(box(e - 1.1, n - 1.05, e + 1.1, n + 1.05), LIFT, ink("a9aaa2"))
    return p


def _jade(limit):
    p = _plate("jade", ("west", "access"))
    # The lighter December area stops inside the OSM construction limit.
    # The eastern apron and surrounding occupied shops have separate owners.
    for group, core in enumerate(
        ((12465, 9605, 12625, 9675), (12525, 9500, 12578, 9605))
    ):
        p.group = group
        patch = limit.intersection(sh.box(*core))
        p.roof(list(patch.exterior.coords), 0, ink(("d4bfa2", "cbb79c")[group]))
    return p


def _jewel():
    p = _plate("jewel", ("south", "north"))
    # The 2025 clearance precedes the December grading photo. Keep the
    # unsurveyed neck, existing northwest stores and south edge out.
    p.roof(box(12890, 9192, 13056, 9335), 0, ink("c9ae8b"))
    p.group = 1
    p.roof(box(12974, 9343, 13055, 9424), 0, ink("c7b092"))
    return p


def _diamond():
    # Plan registration plus a bright L in both December surveys. Exterior
    # completion and height are unresolved. Show only the construction top.
    p = _plate("diamond", ("construction",))
    p.roof(DIAMOND, 0, ink("d8d6c8"))
    return p


def _controls(root, survey):
    """Use both registered outline sets. A demolition is a narrow exception."""
    if ds.panels(root)["Chinatown"]["region"] != [660376, 3998253, 3200, 2720, 0.9]:
        raise ValueError("Chinatown grid changed")
    region = sh.union_all([sh.box(*bounds) for bounds in LIMITS.values()]).buffer(24)
    region = translate(region, *ORIGIN)
    sh.prepare(region)
    roads = []
    keep = []
    removed = {}
    limit = None
    for way, _, tags, coords in ds.read(root, "Chinatown-osm"):
        if len(coords) < 2:
            continue
        line = sh.LineString(coords)
        if not sh.intersects(region, line.envelope):
            continue
        if "highway" in tags or "railway" in tags:
            roads.append(project(line).buffer(ds.pavement(tags) + 0.08, quad_segs=4))
            continue
        if len(coords) < 4 or coords[0] != coords[-1]:
            continue
        g = sh.Polygon(coords)
        if not g.is_valid:
            g = sh.make_valid(g)
        if way == JADE and tags.get("landuse") == "construction":
            limit = translate(g, -ORIGIN[0], -ORIGIN[1])
        elif "area:highway" in tags:
            roads.append(project(g))
        elif way in REMOVED:
            removed[way] = g
        elif "building" in tags or "building:part" in tags:
            keep.append(project(g))
    if limit is None or removed.keys() != REMOVED.keys():
        raise ValueError("Unregistered Jade or Jewel outline")
    stale = {}
    matches = {(14, row): way for way, (row, _) in REMOVED.items()}
    for group, row, _, data in ds.read(root, "Chinatown-overture"):
        g = sh.from_wkb(data)
        if not sh.intersects(region, g):
            continue
        if not g.is_valid:
            g = sh.make_valid(g)
        way = matches.get((group, row))
        if way is None:
            keep.append(project(g))
            continue
        old = removed[way]
        if old.intersection(g).area < 0.99 * old.union(g).area:
            raise ValueError(f"Jewel footprint mismatch at {way}")
        poly = project(old)
        h = REMOVED[way][1]
        x, y, taps = cells(poly)
        if not np.all(survey.rise(x[taps == 4], y[taps == 4]) == h):
            raise ValueError(f"Jewel elevation changed at {way}")
        stale[way] = poly
    if stale.keys() != REMOVED.keys():
        raise ValueError("Missing Jewel registration")
    streets, buildings = sh.union_all(roads), sh.union_all(keep)
    sh.prepare(streets)
    sh.prepare(buildings)
    return limit, streets, buildings, stale


def _old_surfaces(x, y, stale):
    """Replay just the four confirmed footprints at the native quarter taps."""
    px = x[:, None] + [-0.25, 0.25, -0.25, 0.25]
    py = y[:, None] + [-0.25, -0.25, 0.25, 0.25]
    grade = np.zeros(px.shape, "u1")
    projected = np.zeros_like(grade)
    for way, poly in stale.items():
        h = REMOVED[way][1]
        sh.prepare(poly)
        for step in range(h + 1):
            hit = sh.contains_xy(poly, px, py + step * 0.5)
            if step == 0:
                grade[hit] = h
            projected[hit] = h if step == h else 255
    return grade, projected


def _clearance(survey, controls):
    # SUN1 stores one maximum per 2x2 cells, RFS1 four faces per cell.
    # Reconstruct these independently. Pure walls have no sparse RFS1 word.
    from .blocksun import ENTRY

    _, _, neighbors, stale = controls
    y, x = np.mgrid[510:600, 75:175].reshape(2, -1)
    grade, old = _old_surfaces(x, y, stale)
    faces = survey.faces(x, y)
    occupied = old.any(axis=1)
    exact = (old == faces).all(axis=1)
    wall = (old == 255).all(axis=1) & ~faces.any(axis=1)
    exclusive = occupied & (exact | wall)
    shared = occupied & ~exclusive
    u, v = x + 867, y + 1664
    cell = v * 5760 + u
    addr = v // 2 * 2880 + u // 2
    flag = (1 << (u % 2 + 2 * (v % 2))).astype("u1")
    # A remaining building in the same tile vetoes removal of the tile,
    # even if it projects elsewhere in the picture.
    hit = grade.any(axis=1)
    remove = np.unique(addr[hit])
    occupied_neighbors = sh.intersects_xy(
        neighbors,
        x[:, None] + [-0.25, 0.25, -0.25, 0.25],
        y[:, None] + [-0.25, -0.25, 0.25, 0.25],
    ).any(axis=1)
    clear = ~np.isin(remove, addr[occupied_neighbors])
    remove = remove[clear]
    if not np.all(survey.rise(x[hit], y[hit]) == grade[hit].max(axis=1)):
        raise ValueError("Stale Jewel cast registration")
    if (len(remove), int(exclusive.sum()), int(shared.sum()), int(wall.sum())) != (
        163,
        669,
        4,
        78,
    ):
        raise ValueError("Changed Jewel quarter coverage")
    keys = np.union1d(remove, addr[exclusive])
    rows = np.zeros(len(keys), dtype=ENTRY)
    rows["address"] = keys
    rows["from_h"] = survey.sun[32 + 2 * keys]
    rows["from_open"] = survey.sun[33 + 2 * keys]
    rows["to_h"] = np.where(np.isin(keys, remove), 0, rows["from_h"])
    rows["to_open"] = rows["from_open"]
    np.bitwise_or.at(
        rows["to_open"], keys.searchsorted(addr[exclusive]), flag[exclusive]
    )
    if np.any(survey.sun[33 + 2 * addr[exclusive]] & flag[exclusive]):
        raise ValueError("Jewel aperture already open")
    r = exclusive & exact
    words = faces[r].copy().view("<u4").ravel()
    return {
        "sun": rows,
        "faces": np.column_stack([cell[r], words]).astype("<u4"),
        "cells": cell[exclusive],
        "shared": cell[shared],
        "tiles": remove,
    }


def jewel_clearance(survey, root):
    """Read-only integration evidence. No mutation of Live SUN1 or RFS1.

    sun gives candidate old/new ENTRY pairs. faces gives (RFS1 index, old
    word) for whole obsolete words only. cells includes the pure walls.
    shared is explicitly excluded. The standard additive loader cannot
    apply removals. Keep this evidence separate from the ordinary relief.
    """
    return _clearance(survey, _controls(root, survey))


def _protect(layer, x, y, obsolete):
    keys = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    order = keys.argsort()
    sorted_keys = keys[order]
    keep = np.zeros(len(x), bool)
    prior = keep.copy()
    for records in layer.parts[0]:
        k = records["key"]
        here = records[(k >= sorted_keys[0]) & (k <= sorted_keys[-1])]
        index = sorted_keys.searchsorted(here["key"])
        found = sorted_keys[index] == here["key"]
        at = order[index[found]]
        night = here["night"][found]
        # Retain lit, additive and raised work. Only the identified former
        # Jewel roofs can supersede a previous raised daylight material.
        prior[at] = True
        signed = (night >> 24) >= 128
        keep[at] = (
            ((night & 0xFFFFFF) != 0) | signed | (((night >> 24) > 0) & ~obsolete[at])
        )
    return keep, prior


def _emit(layer, survey, name, p, controls, clearance):
    _, roads, neighbors, _ = controls
    left, top, width, height = p.window
    # Slight isotropic material variation to avoid a single flat fill.
    # Do not transfer contrast from the diagonal shadow or the crane.
    y, x = np.mgrid[top : top + height, left : left + width]
    s = p.scale
    field = p.rgb.reshape(height, s, width, s, 6)
    # A zero night endpoint also selects the central daylight-only path.
    if field[..., 3:].any():
        raise ValueError(f"Night material in daylight-only {name} patch")
    noise = grain(x, y)[:, None, :, None, None]
    field[..., :3] = np.clip(field[..., :3].astype("i2") + noise, 0, 255)
    report = {}

    def allowed(x, y, h):
        rise = survey.rise(x, y)
        faces = survey.faces(x, y)
        u, v = x + 867, y + 1664
        address = v // 2 * 2880 + u // 2
        aperture = survey.sun[33 + 2 * address]
        open_sky = (aperture & (1 << (u % 2 + 2 * (v % 2)))) != 0
        face = (faces != 0).any(axis=1)
        ground = screen = np.zeros(len(x), bool)
        if name == "jewel":
            ground = np.isin(address, clearance["tiles"])
            screen = np.isin(v * 5760 + u, clearance["cells"])
        # Reserve full native cells wherever even one sampled edge would
        # touch a road or a retained building. Require clear relief elsewhere.
        squares = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
        road = sh.intersects(roads, squares)
        building = sh.intersects(neighbors, squares)
        clear = ((rise == 0) | ground) & (~face | screen) & (open_sky | screen)
        hold, prior = _protect(layer, x, y, screen)
        use = clear & ~(road | building | hold)
        if not use.any():
            raise ValueError(f"No registered material left at {name}")
        report.update(
            bounds=[int(f(a[use])) for f in (np.min, np.max) for a in (x, y)],
            east=int((use & (x >= -99)).sum()),
            replacing=int((use & prior).sum()),
            road_guard=int(road.sum()),
            retained=int(((building | hold | ~clear) & ~road).sum()),
        )
        if name == "jewel":
            report.update(
                old_receivers=int((use & face).sum()),
                old_tiles=len(np.unique(address[use & ground])),
            )
        return use

    return dict(
        **p.emit(
            layer, opacity=250 if name in ("prologis", "jewel") else 228, mask=allowed
        ),
        **report,
    )


def add(layer, survey, root):
    """Append to the city plate after districts. Bounds are inclusive x,y,x,y."""
    controls = _controls(root, survey)
    panels = {
        "prologis": _prologis(),
        "jewel": _jewel(),
        "jade": _jade(controls[0]),
        "diamond": _diamond(),
    }
    clearance = _clearance(survey, controls)
    return {
        name: _emit(layer, survey, name, p, controls, clearance)
        for name, p in panels.items()
    }
