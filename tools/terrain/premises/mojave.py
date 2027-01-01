"""Mojave HS, North Las Vegas. Offline day-only VPR1 ground, once per campus.

OSM (OpenStreetMap contributors, ODbL) bounds and Overture Buildings veto.
Field-local dimensions in metres from the registered, supplied north-up view.
No image payload, lighting, structures or relief. Run before generic pitches.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh

from tools.terrain.premises import districts, layers, yardlinks
from tools.terrain.premises import districtsurvey as ds
from tools.terrain.premises import gridyards as gy

# This ONE grid's 180 m vector halo contains the full northern end.
GRID = "Grid666000_4012000"
OSM = "9be2239bc5472f5444db640d14851fc6f91ebe96ed875da7a590122bfb13c230"
OVERTURE = "01d6d95bf441d616f029515c6f7165652773392fcbdd48e6d0a8b99f07666fa9"
SCHOOL = 130771388
BASEBALL = (134611556, 134611570)  # west, east
CENTER = (667492.18, 4013858.29)
NAMES = (
    "",
    "west_grass",
    "east_grass",
    "clay",
    "worn",
    "court",
    "court_line",
    "track",
    "curb",
    "apron",
    "turf",
    "endzone",
    "field_line",
)
RGB = np.array(
    [
        (0, 0, 0),
        (134, 132, 83),
        (147, 138, 93),
        (177, 95, 61),
        (157, 124, 79),
        (74, 117, 99),
        (144, 162, 136),
        (153, 81, 67),
        (181, 148, 120),
        (83, 133, 78),
        (58, 116, 73),
        (145, 72, 57),
        (180, 188, 155),
    ],
    dtype="i2",
)

# East and south relative to the football midfield. Clip to the actual pitches.
WEST = sh.Polygon(
    [
        (-314, -202),
        (-314, -233),
        (-306, -237),
        (-292, -237),
        (-283, -233),
        (-279, -225),
        (-279, -215),
        (-283, -203),
        (-289, -201),
        (-305, -199),
    ]
)
EAST = sh.Polygon(
    [
        (-40, -188),
        (-38, -214),
        (-33, -221),
        (-25, -228),
        (-10, -228),
        (-1, -224),
        (7, -214),
        (9, -203),
        (5, -184),
        (-1, -181),
        (-30, -184),
    ]
)
WORN = sh.Polygon(
    [
        (-33, -189),
        (-33, -206),
        (-27, -210),
        (-17, -210),
        (-9, -202),
        (-9, -194),
        (-14, -185),
        (-26, -184),
    ]
)


def _geometry(folder):
    reserve, shapes = [], {}
    bounds = sh.box(667145, 4013740, 667586, 4014170)
    for key, _, tags, pts in ds.read(folder, GRID + "-osm", OSM):
        if key in (SCHOOL, *BASEBALL):
            shapes[key] = sh.Polygon(pts)
        if len(pts) >= 3 and ("building" in tags or "building:part" in tags):
            g = sh.Polygon(pts)
            if bounds.intersects(g):
                reserve.append(layers.project(g).buffer(0.35))
        if "highway" in tags and len(pts) >= 2:
            g = sh.LineString(pts)
            if bounds.intersects(g):
                reserve.append(layers.project(g).buffer(ds.pavement(tags) + 0.2))
    for _, _, _, raw in ds.read(folder, GRID + "-overture", OVERTURE):
        g = sh.from_wkb(raw)
        if bounds.intersects(g):
            reserve.append(layers.project(g).buffer(0.35))
    return shapes[SCHOOL], tuple(shapes[k] for k in BASEBALL), sh.union_all(reserve)


def _surface(u, v, west, east):
    k = np.zeros(u.shape, "u1")
    k[west], k[east] = 1, 2
    k[(west & sh.contains_xy(WEST, u, v)) | (east & sh.contains_xy(EAST, u, v))] = 3
    k[east & sh.contains_xy(WORN, u, v)] = 4

    # The slab and visible north-south lines survive. Labels obscure court count.
    slab = (u >= -52) & (u <= 65) & (v >= -129.5) & (v <= -92)
    k[slab] = 5
    line = np.zeros_like(slab)
    for col in (-49.5, -39, -24.7, -9.1, 9.1, 24.7, 39.1, 54.7):
        line |= abs(u - col) <= 0.5
    k[slab & line & (abs(v + 110.5) < 12)] = 6

    # Oval with a longer straight on its west side and the south red inset.
    x, y = abs(u), abs(v)
    r = np.hypot(x, np.maximum(0, y - 40.8))
    k[(r <= 46.8) | ((u >= -46.8) & (u <= -37.8) & (y <= 84))] = 7
    k[r < 38.3] = 8
    k[r < 37.5] = 9
    k[(r < 38.3) & (np.hypot(u, v - 73) < 12)] = 7
    # Simplified major gridiron markings, softened at receiver resolution.
    field = (x <= 24.4) & (y <= 54.864)
    k[field] = 10
    k[field & (y > 45.72)] = 11
    stripe = abs(y - 9.144 * np.rint(y / 9.144)) < 0.44
    k[field & ((x >= 23.5) | stripe)] = 12
    return k


def _sample(x, y, campus, diamonds):
    # Average only covered taps. Alpha carries the subcell area at every edge.
    a, b = np.mgrid[-2:3, -2:3].reshape(2, -1) / 5
    e, n = ds.utm(x[:, None] + a, y[:, None] + b)
    de, dn = e - CENTER[0], n - CENTER[1]
    u, v = 0.999796 * de + 0.02023 * dn, 0.02023 * de - 0.999796 * dn
    for shape in (campus, *diamonds, WEST, EAST, WORN):
        sh.prepare(shape)
    k = _surface(u, v, *(sh.contains_xy(g, e, n) for g in diamonds))
    k[~sh.contains_xy(campus, e, n)] = 0
    count = (k > 0).sum(1)
    keep = count > 0
    x, y, k, count = x[keep], y[keep], k[keep], count[keep]
    rgb = RGB[k].sum(1) / count[:, None] + districts.grain(x, y)[:, None] / 2
    # Use the centre for accounting, or the closest covered tap on partial edges.
    label = k[np.arange(len(k)), np.argmin(a * a + b * b + (k == 0), axis=1)]
    return x, y, layers.paint(rgb), (count * 248 + 12) // 25, label


def add(layer, survey, root):
    """Return per-grid counts like interchanges.add. All four areas are on rim."""
    campus, diamonds, guard = _geometry(Path(root) / "gridvectors")
    search = sh.union_all([*diamonds, sh.box(667430, 4013760, 667565, 4013993)])
    x, y, _ = layers.cells(layers.project(campus.intersection(search.buffer(2))))
    win = SimpleNamespace(
        origin=(int(x.min()), int(y.min())),
        shape=(int(np.ptp(y)) + 1, int(np.ptp(x)) + 1),
    )
    keys = yardlinks._window(yardlinks._index(layer), win)
    kind = survey.kind(x, y)
    # The broad Washburn substrate reaches into the verified south bend.
    # Only the oval/straight mask can paint here. Road buffers still veto the
    # entire receiver, including cells that just touch the pavement margin.
    e, n = ds.utm(x, y)
    bend = (e >= 667438) & (e <= 667545) & (n >= 4013772) & (n <= 4013788)
    free = (survey.rise(x, y) == 0) & (np.isin(kind, (0, 1)) | ((kind == 4) & bend))
    free &= ~districts.taken(keys, x, y)
    sh.prepare(guard)
    free &= ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    if not free.any():
        return {}
    x, y, day, alpha, label = _sample(x[free], y[free], campus, diamonds)
    if not len(x):
        return {}
    if layers.city(x, y).any() or sum(map(len, layer.parts[1])) + len(x) > gy.LIMIT:
        raise ValueError("Mojave HS exceeds the rim plate bounds or budget")
    layer.add(x, y, day, 0, alpha, 0)
    counts = {NAMES[i]: int(n) for i, n in enumerate(np.bincount(label)) if n}
    return {GRID: dict(city=0, rim=len(x), total=len(x), **counts)}
