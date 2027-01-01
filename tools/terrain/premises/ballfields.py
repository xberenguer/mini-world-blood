"""Daylight baseball and softball surfaces in the Las Vegas valley.

Each entry is a reviewed OSM way (© OpenStreetMap contributors, ODbL).
The registered USDA NAIP panels determine the footprints of connected
clay, warning tracks and worn turf. No aerial colours or shadows are copied.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .blocksun import Footprints
from .districts import grain, group
from .freight import _finish
from .layers import cells, city, paint, project
from .redridge import _vacant
from .stallion import _lots

# Bounds in square metres of connected infield and track material.
# Cameron and Charleston overlap. Use only the complete panel at each site.
FIELDS = {
    "PaloVerde": {
        27574811: (1500, 2000),
        27574812: (1300, 1800),
        27574813: (1250, 1700),
        27574814: (1300, 1750),
    },
    "Veterans": {27631485: (950, 1400), 27631486: (1000, 1400)},
    "Cameron": {484155311: (4600, 5550), 484155313: (1700, 2150)},
    "BlueDiamond": {301605223: (950, 1380), 301605224: (950, 1380)},
    "Silverado": {
        428980015: (3300, 4150),
        428980016: (1950, 2450),
        428980017: (1800, 2300),
    },
    "Chinatown": {1001813238: (2350, 2900), 1001813242: (710, 1000)},
    "Charleston": {1062820458: (500, 2300)},
    "Fertitta": {718177812: (800, 2300), 718177814: (1100, 4300)},
}


def _plans(root, name):
    fields, obstacles = {}, []
    for k, _, tags, points in ds.read(root, name + "-osm"):
        if k in FIELDS[name]:
            plan = sh.Polygon(points)
            if not plan.is_valid or tags.get("sport") not in {"softball", "baseball"}:
                raise ValueError(f"Recheck field {k}")
            fields[k] = plan
        elif "highway" in tags or "railway" in tags:
            obstacles.append(
                project(sh.LineString(points)).buffer(ds.pavement(tags) + 0.25)
            )
        elif ("building" in tags or tags.get("amenity") == "parking") and len(
            points
        ) >= 3:
            obstacles.append(project(sh.Polygon(points)).buffer(0.5))
    if fields.keys() != FIELDS[name].keys():
        raise ValueError(f"Missing {name} field geometry")
    guard = sh.union_all(obstacles)
    sh.prepare(guard)
    return fields, guard


def _surface(plan, spec, bands, key):
    west, bottom, width, height, step = spec["region"]
    north = bottom + height * step
    x0, y0, x1, y1 = plan.bounds
    a = max(0, int((x0 - west) / step) - 2)
    b = max(0, int((north - y1) / step) - 2)
    c = min(width, int((x1 - west) / step) + 3)
    d = min(height, int((north - y0) / step) + 3)
    j, i = np.mgrid[b:d, a:c]
    ink = sh.contains_xy(plan, west + (i + 0.5) * step, north - (j + 0.5) * step)
    if ink.sum() * step**2 < plan.area * 0.94:
        raise ValueError(f"Short field panel {key}")
    r, g, blue = bands[0][b:d, a:c].transpose(2, 0, 1)
    ir = bands[1][b:d, a:c]
    # The two artificial infields at Fertitta have burgundy and
    # charcoal surfaces. The red threshold alone misses the latter.
    warm = (r - g > 26) & (r - blue > 32) & (g > 49)
    if key == 718177812:
        warm |= (r - g > 23) & (r > blue + 15) & (g < 76)
    if key == 718177814:
        warm |= (blue >= g - 1) & (g < 67) & (r >= g - 2)
    if key == 1062820458:
        warm &= (r - g > 38) & (g < 153)
    clay = group(warm & ink, 40)
    # Use only broad patches of low vegetation response. Do not turn
    # isolated pixels or shadows into sand, poles or fixed objects.
    dry = nd.uniform_filter(((ir - r) * 5 < ir + r).astype("f4"), size=13) > 0.55
    label = np.zeros_like(ink, dtype="u1")
    label[ink] = 1
    if key not in (718177812, 718177814):
        label[ink & dry] = 2
    label[clay] = 3
    if key in (718177812, 718177814):
        # The red track continues around the darker artificial infield.
        label[group(clay & (g >= 76), 40)] = 4
    return label, west + a * step, north - b * step, step


def _clear(layer, survey, west, x, y):
    if not city(x, y).any():
        kind, _ = _finish(survey, x, y)
        return _vacant(layer, x, y) & np.isin(kind, [1, 4]) & (survey.rise(x, y) == 0)
    if not city(x, y).all():
        raise ValueError("Split the two receiver sheets first")
    day, night = _prior(layer, x, y)
    ok = (day == 0) & (night == 0) & (survey.rise(x, y) == 0)
    ok &= ~_canopy(Path(survey.sun.filename).parent, x, y)
    ok &= ~survey.faces(x, y).any(axis=1)
    left, top = int(x.min()), int(y.min())
    q = SimpleNamespace(
        origin=(left, top), shape=(int(y.max() - top + 15), int(x.max() - left + 1))
    )
    roof, base = _lots(survey, q, np.zeros(q.shape, "u1"))
    ok &= ~((roof != 0) | base)[y - top, x - left]
    for low, high, data, stride, start in (
        (-6243, -3555, survey.west[1], 1344, 33 + 6 * 2688 * 4864),
        (-3555, -867, survey.west[0], 1344, 33 + 6 * 2688 * 4864),
        (-867, 4893, survey.sun, 2880, 33),
    ):
        select = (x >= low) & (x < high)
        if not select.any():
            continue
        u, v = x[select] - low, y[select] + 1664
        addr = v // 2 * stride + u // 2
        flag = 1 << (u % 2 + 2 * (v % 2))
        ok[select] &= (data[start + 2 * addr] & flag) != 0
        if low == -3555:
            ok[select] &= ~np.isin(addr, list(west.raised) + list(west.cover))
    return ok


def _mix(grid, x, y, key):
    label, left, top, step = grid
    v, u = (np.indices((8, 8)).reshape(2, -1) - 3.5) / 8
    e, n = utm(x[:, None] + u, y[:, None] + v)
    i = np.floor((e - left) / step).astype(int)
    j = np.floor((top - n) / step).astype(int)
    valid = (i >= 0) & (j >= 0) & (i < label.shape[1]) & (j < label.shape[0])
    tap = np.zeros_like(i, dtype="u1")
    tap[valid] = label[j[valid], i[valid]]
    clay = (185, 121, 80)
    if key in (27574811, 27631485, 1001813238):
        clay = (174, 102, 64)
    elif key == 718177812:
        clay = (125, 65, 62)
    elif key == 718177814:
        clay = (70, 53, 57)
    elif key in (301605223, 301605224):
        clay = (186, 139, 96)
    # Local turf is a brighter olive than the marker on the dark turf
    # beside Silverado. A single dark base loses the green at game scale.
    turf = (81, 121, 53)
    worn = (145, 138, 82)
    if key in (428980015, 428980016, 428980017, 718177812, 718177814):
        turf = (65, 101, 54)
    elif key in (27574811, 484155311, 484155313):
        turf = (104, 125, 60)
    elif key == 1062820458:
        # Sparse cover around the small clay quarter, visible rings
        # of regrowth and a much paler unused outfield.
        turf, worn, clay = (126, 137, 77), (169, 146, 105), (197, 138, 86)
    palette = np.array([(0, 0, 0), turf, worn, clay, (170, 104, 67)])
    active = (tap != 0).sum(axis=1)
    colors = palette[tap].sum(axis=1) / np.maximum(1, active[:, None])
    colors += grain(x, y)[:, None] * 0.55
    return paint(colors), np.where(active >= 5, np.rint(active * 226 / 64), 0)


def add(layer, survey, root):
    specs = ds.panels(root)
    west = Footprints(west=True)
    west.restore(Path(survey.sun.filename).parent, survey.west[0])
    report = {}
    for name, targets in FIELDS.items():
        spec = specs[name]
        bands = []
        for band in ("rgb", "nir"):
            p = ds.checked(root / f"{name}-{band}.png", spec[band])
            with Image.open(p) as im:
                if im.size != tuple(spec["region"][2:4]):
                    raise ValueError(f"Wrong {name} registration")
                bands.append(np.asarray(im, dtype="i2"))
        fields, guard = _plans(root, name)
        for key, (low, high) in targets.items():
            plan = fields[key]
            grid = _surface(plan, spec, bands, key)
            area = round((grid[0] >= 3).sum() * grid[3] ** 2)
            if not low <= area <= high:
                raise ValueError(f"Recheck clay area {key} at {area} square metres")
            x, y, _ = cells(project(plan))
            ok = _clear(layer, survey, west, x, y)
            ok &= ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
            x, y = x[ok], y[ok]
            color, alpha = _mix(grid, x, y, key)
            count = layer.add(x, y, color, 0, alpha, 0)
            if count < plan.area * 0.045:
                raise ValueError(f"Recheck {name} occupancy {key} at {count}")
            report[key] = count
    return {"fields": len(report), "total": sum(report.values()), "samples": report}
