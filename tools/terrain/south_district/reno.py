"""Measured infill at East Tropicana and the west LAS fence.

UTM 11N metres from 664000 E, 3995000 N. The four Desert Rose courts
already have an independent installer and solar filter in desertrose.blood.
"""

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate

from . import grounds, recent

MOTEL, HANGAR = 68, 69


def _measure(grid, out, field, roads, outline, limits, *, airside=False):
    at, face, e, n = recent.local(grid, outline)
    kind, rise, plan, detail = out[at].T
    # Never complete a fragment across a sheet cut or double an older fit.
    if not grid.inside[at].all() or rise.any():
        return None
    free = (kind == 0) | (kind == grounds.PLANT) | (kind == grounds.PAVED)
    if grid.name == "corridor" or airside:
        # Generic concrete and gravel were classified before these roofs.
        # Keep aprons, equipment, markings and protected taxi paths.
        free |= ((kind == grounds.SLAB) | (kind == grounds.ISLAND)) & (plan == 0)
    accept = free & (detail == 0) & ~roads[at]
    if not accept.any():
        return None
    z = field.height[at]
    low, high = limits
    good = (z >= low) & (z <= high)
    if np.count_nonzero(good) < 0.8 * z.size:
        raise ValueError(f"Insufficient B22 roof returns at {outline.bounds}")
    # Preserve measured pitches. Limit small edge dropouts and isolated
    # high returns to the range observed on this roof, never its neighbour.
    bottom, top = np.percentile(z[good], [2, 98])
    heights = np.clip(z, bottom, top)
    return at, face, e, n, heights, accept


def _motels(grid, out, field, roads):
    # Each long pitch and its crossbars share a single footprint and
    # normals. Follow the roughly 1.15 degree turn of the two brown roofs.
    for east, north, stem, bars, half in (
        (1117, 1399, (1332, 1466), (1326, 1472.5), 18.5),
        (1114.1, 1526.2, (1532, 1568), (1526.25,), 18.0),
    ):
        pieces = [sh.box(east - 7.7, stem[0], east + 7.7, stem[1])]
        for y in bars:
            pieces.append(sh.box(east - half, y - 7.8, east + half, y + 7.8))
        outline = rotate(sh.union_all(pieces), 1.15, (east, north))
        data = _measure(grid, out, field, roads, outline, (4.8, 8.4))
        if data is None:
            continue
        at, face, e, n, heights, accept = data
        x = abs(e - east + 0.0201 * (n - north))
        y = n - 0.0201 * (e - east)
        ridge = (x < 0.85) & (y >= stem[0]) & (y < stem[1])
        for centre in bars:
            across = abs(y - centre)
            hip = abs(x - across - (half - 7.8)) < 1.0
            ridge |= (across < 7.8) & (((across < 0.85) & (x < half - 7.8)) | hip)
        recent.insert(out, at, face, MOTEL, heights, ridge, accept)

    # The pale C is south of the registered Studio 6 comb. The eastern
    # opening includes its own service loop, small building and pool.
    court = sh.Polygon(
        [
            (1194, 1374),
            (1270, 1374),
            (1270, 1383),
            (1203, 1383),
            (1203, 1433.5),
            (1270, 1433.5),
            (1270, 1442.5),
            (1194, 1442.5),
        ]
    )
    data = _measure(grid, out, field, roads, court, (4.7, 7.4))
    if data is not None:
        at, face, _, _, heights, accept = data
        skin = np.where((face >> 4) == 1, 3, 2)
        recent.insert(out, at, face, MOTEL, heights, skin, accept)


def _hangars(grid, out, field, roads):
    # South gable, flat white roof, then the tan roof with a bevel along
    # the southeast apron. All finish south of the N1138 sheet join.
    for roof, points, limits in (
        (
            "gable",
            [(1274.5, 895), (1339, 896), (1338.6, 956.6), (1274, 955.7)],
            (11.7, 16.9),
        ),
        (
            "white",
            [(1325.4, 1092.9), (1376, 1093.8), (1375.5, 1131.3), (1325, 1130.6)],
            (14.8, 18.5),
        ),
        (
            "tan",
            [(1426, 1092), (1460.5, 1092.4), (1471, 1116), (1470.7, 1136), (1425.5, 1135.5)],
            (9.7, 12.7),
        ),
    ):
        data = _measure(grid, out, field, roads, sh.Polygon(points), limits)
        if data is None:
            continue
        at, face, e, n, heights, accept = data
        skin = np.where((face >> 4) == 1, 1, 3 if roof == "tan" else 0)
        if roof == "gable":
            skin[abs(n - 925.5 - 0.014 * (e - 1307)) < 0.95] = 2
        elif roof == "white":
            skin[heights > 17.1] = 1
        recent.insert(out, at, face, HANGAR, heights, skin, accept)


def _koval(grid, out, field, roads):
    # The long hangar and its lower attached strips already belong to
    # 118369025. Keep the gap south of it and the two narrower shoulders
    # of the detached white roof. No height inferred from the apron.
    south = sh.Polygon(
        [
            (1378, 1296),
            (1397.5, 1296.5),
            (1397.2, 1310),
            (1395.5, 1310),
            (1395.5, 1317.5),
            (1380, 1317.2),
            (1380, 1309.5),
            (1377.8, 1309.5),
        ]
    )
    data = _measure(grid, out, field, roads, south, (5.9, 8.0), airside=True)
    if data is not None:
        at, face, _, _, heights, accept = data
        recent.insert(out, at, face, HANGAR, heights, (face >> 4) == 1, accept)

    # Five independent white shade roofs across the parking aisle. Add
    # 0.7 m to the usual clearance on the two higher roofs to keep the
    # projected lip at least a metre from the aisle centreline.
    aisle = translate(grid.ways[241974967][1], -664000, -3995000)
    for east, north, limits in (
        (1313.2, 1573.1, (3.4, 4.3)),
        (1314.1, 1530.2, (3.4, 4.3)),
        (1316.2, 1471.5, (2.1, 2.9)),
        (1317.7, 1417, (2.1, 2.9)),
        (1319.7, 1356, (2.1, 2.9)),
    ):
        strip = sh.box(east - 2.85, north - 13.7, east + 2.85, north + 13.7)
        clearance = 3.6 if north > 1500 else 2.9
        outline = rotate(strip, 1.6).difference(aisle.buffer(clearance))
        data = _measure(grid, out, field, roads, outline, limits, airside=True)
        if data is not None:
            at, face, _, _, heights, accept = data
            recent.insert(out, at, face, HANGAR, heights, 0, accept)


def _apron(grid, out, roads):
    # Concrete, not a helipad symbol. The broad material vote already
    # found much of these slabs but missed worn edges and aircraft gaps.
    slabs = sh.union_all(
        [
            sh.Polygon([(1156, 694), (1176, 700), (1199, 628), (1178.5, 622)]),
            sh.Polygon([(1210, 716), (1228, 727), (1268, 662), (1249, 651)]),
            sh.Polygon([(1177, 690), (1216, 707), (1229, 686), (1186, 666)]),
            sh.Polygon([(1209, 622), (1229, 629), (1239, 596), (1218.5, 590)]),
            sh.Polygon([(1100, 679), (1111, 679), (1112, 641), (1101, 641)]),
        ]
    )
    footprint = translate(slabs, 664000, 3995000).intersection(grid.ways[183152837][1])
    at = np.nonzero(grid.mask([footprint]) & grid.inside & ~roads)
    kind, rise, plan, detail = out[at].T
    # Protected taxi lanes are blank. Keep them and all detailed markings.
    missing = (kind == grounds.APRON) & (rise == 0) & (plan == 0) & (detail == 0)
    out[at[0][missing], at[1][missing], 2] = 1


def extend(grid, out, field, roads):
    """Refine roofs and apron concrete after base buildings, before sheet emission."""
    if grid.name == "hangar":
        _motels(grid, out, field, roads)
        _koval(grid, out, field, roads)
    elif grid.name == "corridor":
        _hangars(grid, out, field, roads)
        _apron(grid, out, roads)
