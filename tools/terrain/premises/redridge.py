"""Red Ridge Park, daylight materials on the existing Durango BSN1 ground.

© OpenStreetMap contributors (ODbL). USDA NAIP 16 May 2024,
m_3611562_{se,ne}_11_060. Use the checked Durango RGB and near infrared
mosaics for class boundaries only. All colours are material estimates.
The VPR1 signed ground mode retains exposure, texture and the night plate.
"""

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..camino.masks import pavement
from ..south_district.grid import utm
from . import districtsurvey as ds
from .districts import group
from .freight import _finish
from .layers import cells, city, paint, project, tile

PARK = 464455362
DIAMONDS = (464455358, 464455359)
COURSE = 1343615098
LOT = 1343610009
AISLES = (442373573, 442373575, 442373576, 607992074)
# Arby, Quarterhorse, Maule and El Capitan.
STREETS = (98568396, 294899960, 624153664, 894532261)
PLAZA = 1343604239
COMPACTED = (1343604247, 1343604248, 1343604250, 1343604252, 1343604254)
CROSSINGS = tuple(range(1343610010, 1343610015))
WALKS = (
    *range(1343600875, 1343600879),  # between the fields
    *range(1343604241, 1343604246),
    *range(1343604249, 1343604256, 2),  # links between compacted paths
    1343600870,
    1343600873,
    442373578,
    442373579,
    442373582,
    584497054,
    464455363,
)
KEEP = (
    *range(1343600880, 1343600884),  # dugouts
    *range(1343610018, 1343610023),  # shelters
    1343604240,
    1343600872,
    1343600874,
    464455356,
    464455357,
    464455361,
    1343612180,
    1343612172,
    27750748,
)
CROP = (196, 1300, 704, 1795)  # pixels in Durango, right and bottom exclusive

# Day material and opacity. Preserve the unpainted outfield crescents.
FINISH = {
    "infield": (196, 132, 82, 231),
    "track": (182, 122, 81, 223),
    "bed": (175, 150, 118, 205),
    "grass": (101, 119, 63, 179),
    "walk": (211, 192, 161, 206),
    "parking": (150, 143, 135, 154),
    "compacted": (169, 146, 117, 165),
}


def _survey(root):
    spec = ds.panels(root)["Durango"]
    if spec["region"] != [653555, 3991016, 3200, 2720, 0.9]:
        raise ValueError("Wrong Red Ridge registration")
    e, n, w, h, step = spec["region"]
    i, j = CROP[:2]
    west, north = e + i * step, n + (h - j) * step

    def band(name, mode):
        path = ds.checked(root / ("Durango-" + name + ".png"), spec[name])
        with Image.open(path) as im:
            if im.size != (w, h) or im.mode != mode:
                raise ValueError("Wrong Durango band")
            return np.asarray(im.crop(CROP), dtype="i2")

    lines = WALKS + COMPACTED + CROSSINGS + STREETS + AISLES
    wanted = {PARK, COURSE, PLAZA, LOT, *DIAMONDS, *KEEP, *lines}
    ways = {}
    streets = []
    for ident, _, tags, points in ds.read(root, "Durango-osm"):
        if ident not in wanted:
            continue
        way = sh.LineString(points) if ident in lines else sh.Polygon(points)
        ways[ident] = way
        if ident in STREETS + AISLES + CROSSINGS:
            # Project the full brush first, then exclude even partly
            # touched native cells alongside the walks and lot edges.
            streets.append(project(way).buffer(pavement(tags) + 0.71))
    if ways.keys() != wanted or not all(g.is_valid for g in ways.values()):
        raise ValueError("Missing or invalid Red Ridge geometry")
    rgb, ir = band("rgb", "RGB"), band("nir", "L")
    return ways, (west, north, step), rgb, ir, sh.union_all(streets)


def _materials(ways, grid, rgb, ir):
    west, north, step = grid
    j, i = np.indices(ir.shape)
    east, northing = west + (i + 0.5) * step, north - (j + 0.5) * step

    def inside(g):
        sh.prepare(g)
        return sh.contains_xy(g, east, northing)

    r, g, b = np.moveaxis(rgb, -1, 0)
    warm = (r - g > 29) & (r - b > 48) & (g > 76)
    labels = np.zeros_like(ir, dtype="u1")
    report = {}
    for name, way in zip(("north", "south"), DIAMONDS):
        field = inside(ways[way])
        clay = warm & field
        # The deep lobe is the infield. A nine-metre opening separates
        # the two finishes without widening the arc or filling the grass.
        core = nd.distance_transform_edt(clay) * step >= 9
        inner = clay & (nd.distance_transform_edt(~core) * step <= 9)
        if not (0.55 < clay.sum() / field.sum() < 0.62 and 1600 < inner.sum() < 2100):
            raise ValueError("Unrecognised Red Ridge infield")
        labels[clay] = 2
        labels[inner] = 1
        report[name] = {
            "clay_m2": round(float(clay.sum()) * step**2, 1),
            "infield_m2": round(float(inner.sum()) * step**2, 1),
            "percent": round(float(clay.sum() / field.sum()) * 100, 2),
        }

    # Broad mineral planting beds run through the disc golf lawn. Join
    # small holes left by individual plants, never trace shade boundaries.
    ring = inside(ways[COURSE])
    mineral = (ir - r) * 10 < ir + r
    soil = mineral & (r - b > 14) & (g > 76) & ring
    beds = group(nd.binary_closing(soil, iterations=2), 95) & ring
    lawn = nd.median_filter((ir - r) * 4 > ir + r, size=5)
    labels[ring & lawn] = 4
    labels[beds] = 3

    # The closed loop outlines the paved plaza. Open walks are narrow
    # corridors, with their width clipped again at observed concrete.
    paths = sh.union_all([ways[k] for k in WALKS]).buffer(1.6)
    garden = sh.union_all([ways[k] for k in COMPACTED]).buffer(1.25)
    labels[inside(garden) & mineral & (g > 90) & (r - b > 17)] = 7
    concrete = (r > 166) & (g > 146) & (b > 111) & mineral
    foot = inside(paths) | inside(ways[PLAZA])
    lot = inside(ways[LOT])
    pavement = mineral & (r > 101) & (abs(r - g) < 23) & (abs(r - b) < 37)
    labels[foot | lot] = 0
    labels[lot & ~foot & group(nd.median_filter(pavement, size=5), 60)] = 6
    labels[foot & nd.binary_closing(concrete, iterations=1)] = 5
    labels[~inside(ways[PARK])] = 0
    return labels, report


def _parking(ways, x, y):
    """Reserve every possible parked-car tap, including mixed edges."""
    # maproads.road_brush and streetscape.roadside operate in half samples.
    # Reserve both sides at every slot, irrespective of seed or attendance.
    radius = 5 * 0.323
    blocked = np.zeros_like(x, dtype=bool)
    for ident in AISLES:
        p = 2 * np.asarray(project(ways[ident]).coords) + 0.5
        delta = np.diff(p, axis=0)
        lengths = np.linalg.norm(delta, axis=1)
        along = np.r_[0, np.cumsum(lengths)]
        steps = np.arange(2.5, along[-1], 5)
        seg = np.searchsorted(along, steps, side="right") - 1
        unit = delta[seg] / lengths[seg, None]
        center = p[seg] + (steps - along[seg])[:, None] * unit
        normal = unit[:, ::-1] * [-1, 1] * (radius + 1.5)
        # Include both neighbours near a quantisation boundary. The
        # source panel stores UTM vertices rounded to a millimetre.
        sides = np.vstack((center - normal, center + normal))
        taps = sides[:, None, :] + [(0, 0), (1, 0), (2, 1)]
        uncertainty = 0.02 * np.array([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        brushes = np.floor((taps.reshape(-1, 1, 2) + uncertainty) / 2)
        u, v = brushes.astype(int).reshape(-1, 2).T
        blocked |= np.isin(y * 32768 + x, v * 32768 + u)
    return blocked


def _vacant(layer, x, y):
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    lo, hi = key.min(), key.max()
    free = np.ones(len(key), bool)
    for part in layer.parts[1]:
        k = part["key"]
        held = k[(k >= lo) & (k <= hi)]
        if len(held):
            free &= ~np.isin(key, held)
    return free


def add(layer, survey, root):
    """Pass the pinned district panel directory. No relief companion."""
    ways, grid, rgb, ir, streets = _survey(root)
    labels, report = _materials(ways, grid, rgb, ir)
    x, y, _ = cells(project(ways[PARK]))
    if city(x, y).any():
        raise ValueError("Red Ridge left the rim")
    kind, day = _finish(survey, x, y)
    # Retain crowns, growing lawns, water, roofs, solar relief and every
    # earlier VPR1 mark. Include kind 4 only for clear ground under glow.
    safe = np.isin(kind, [1, 4]) & (survey.rise(x, y) == 0)
    safe &= ~sh.intersects_xy(streets, x, y) & ~_parking(ways, x, y)
    keep = project(sh.union_all([ways[k] for k in KEEP])).buffer(0.71)
    safe &= ~sh.intersects_xy(keep, x, y) & _vacant(layer, x, y)
    x, y, day = x[safe], y[safe], day[safe]

    west, north, step = grid
    v, u = (np.indices((6, 6)).reshape(2, -1) - 2.5) / 6
    e, n = utm(x[:, None] + u, y[:, None] + v)
    i = np.floor((e - west) / step).astype(int)
    j = np.floor((north - n) / step).astype(int)
    if ((i < 0) | (j < 0) | (i >= labels.shape[1]) | (j >= labels.shape[0])).any():
        raise ValueError("Short Red Ridge crop")
    samples = labels[j, i]
    r, g, b = day.T
    # BSN1 can also store mixed tree edges in its finished ground class.
    pitch = (g >= 107) & (g - r >= 27) & (g - b >= 68)
    course = (r >= 125) & (r > g) & (r - g <= 17) & (g - b >= 42)
    path = (r >= 119) & (r >= g) & (g - b > 9)
    asphalt = (r >= 120) & (r - g >= 12) & (r - g <= 26) & (g - b >= 3) & (g - b <= 15)
    # Keep mixed path-edge samples free of the adjacent grass and asphalt.
    center = project(sh.union_all([ways[k] for k in WALKS + COMPACTED]))
    off_walk = ~sh.intersects_xy(center.buffer(0.6), x, y)
    course &= off_walk
    allowed = (pitch, pitch, course, course, path, asphalt & off_walk, path)
    # Count sub-taps before dividing. A half-integer opacity must round
    # the same way regardless of the order of the contributing colours.
    weights = np.zeros((len(x), len(FINISH)), dtype="i4")
    for col, ok in enumerate(allowed):
        weights[:, col] = (samples == col + 1).sum(1) * ok
    rgba = np.array(list(FINISH.values()))
    coverage = weights * rgba[:, 3]
    total = coverage.sum(1)
    strength = np.rint(total / samples.shape[1])
    target = coverage @ rgba[:, :3] / np.maximum(total[:, None], 1)
    tint = np.rint(target - day).clip(-128, 127)
    valid = (strength >= 10) & (np.abs(tint).max(1) >= 3)
    valid &= np.any((tint * strength[:, None] + 128) // 256 != 0, axis=1)
    # 128 means additive, zero rise. No ink survives at night. Signed
    # changes retain the live solar contribution instead of repainting it.
    report["total"] = layer.add(
        x[valid], y[valid], paint(128 + tint[valid]), 0, strength[valid], 128
    )
    dominant = coverage[valid].argmax(1)
    report["surfaces"] = dict(
        zip(FINISH, np.bincount(dominant, minlength=len(FINISH)).tolist())
    )
    return report
