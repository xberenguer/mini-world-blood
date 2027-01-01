"""James Regional Sport Park, south Durango, daylight ground only.

© OpenStreetMap contributors (ODbL), park 936906757. USDA NAIP
m_3611562_se_11_060, 16 May 2024. The Durango panel covers five whole
pitches and the north ends of six more. Use only a field-wide estimate
on those six, within the mapped turf. No printed lines, goals or events.
"""

import numpy as np
import shapely as sh
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import uniform_filter

from ..camino.masks import pavement
from ..south_district.grid import utm
from . import districtsurvey as ds
from .freight import _finish
from .layers import city, paint, project
from .redridge import _vacant

NORTH = (1007783702, 1007783701, 1007783700, 1007783698, 1007783699)
SOUTH = (1007783695, 1007783696, 1007783697, 1007783692, 1007783693, 1007783694)
PARK = 936906757
# Full widths in metres, estimated on perpendicular profiles across the
# pale concrete. The two central walks are much wider than the dividers.
WALKS = {
    8.0: (1007792174, 1007792185),
    4.5: (1007792178,),
    3.5: (1007792195, 1007792202),
    2.75: (
        1007792184,
        1007792188,
        1007792190,
        1007792191,
        1007792192,
        1007792193,
        1007792194,
        1007792196,
        1007792197,
        1007792198,
        1007792201,
        1007792204,
    ),
}
DRIVES = (1007787234, 1007787235, 698007911, 698007912, 1007792170)
CROP = (1664, 2440, 2466, 2720)
SCALE = 6


def _layout(root):
    paths = {k: width for width, ids in WALKS.items() for k in ids}
    ids = {PARK, *NORTH, *SOUTH, *paths, *DRIVES}
    controls = {}
    roads = []
    for k, _, tags, p in ds.read(root, "Durango-osm"):
        if k not in ids:
            continue
        if k in DRIVES:
            roads.append(project(sh.LineString(p)).buffer(pavement(tags) + 0.71))
        elif k in paths:
            controls[k] = sh.LineString(p).buffer(paths[k] / 2)
        else:
            controls[k] = sh.Polygon(p)
    if set(controls) != ids.difference(DRIVES) or len(roads) != len(DRIVES):
        raise ValueError("Incomplete James Regional Sport Park survey")
    # UTM 11N. Stop short of the western lot, eastern service loop and
    # play area. Keep only the surveyed blocks next to these eleven fields.
    site = controls[PARK].intersection(
        sh.union_all(
            [
                sh.box(655080, 3991080, 655565, 3991247),
                sh.box(655153, 3990939, 655765, 3991083),
            ]
        )
    )
    fields = [controls[k] for k in NORTH + SOUTH]
    if not all(site.covers(q) and 10440 < q.area < 10470 for q in fields):
        raise ValueError("Moved James playing surfaces")
    walks = sh.union_all([controls[k] for k in paths]).intersection(site)
    # Exposed mineral breaks. The footway and field masks take precedence.
    # Stop at the aerial edge in the southern gap. The infrared check
    # below excludes existing planted areas.
    apron = sh.union_all(
        [
            sh.box(655090, 3991068, 655554, 3991115),
            sh.box(655343, 3991115, 655387, 3991238),
            sh.box(655415, 3991016, 655502, 3991068),
        ]
    ).intersection(site)
    return fields, walks, apron, sh.union_all(roads)


def _bands(root, fields, x, y):
    spec = ds.panels(root)["Durango"]
    if spec["region"] != [653555, 3991016, 3200, 2720, 0.9]:
        raise ValueError("Wrong James survey grid")
    e, n, w, h, step = spec["region"]
    west, north = e + CROP[0] * step, n + (h - CROP[1]) * step

    def band(name, mode):
        path = ds.checked(root / ("Durango-" + name + ".png"), spec[name])
        with Image.open(path) as im:
            if im.size != (w, h) or im.mode != mode:
                raise ValueError("Wrong Durango band")
            return np.array(im.crop(CROP), dtype="i2")

    r, g, b = np.moveaxis(band("rgb", "RGB"), -1, 0)
    f = band("nir", "L")
    j, i = np.indices(f.shape)
    east, northing = west + (i + 0.5) * step, north - (j + 0.5) * step
    e, n = utm(x, y)
    col = np.floor((e - west) / step).astype(int).clip(0, f.shape[1] - 1)
    row = np.floor((north - n) / step).astype(int).clip(0, f.shape[0] - 1)
    # Separate broad turf condition from illumination. Reject the dark
    # fringe and bright concrete, then average over about 17 metres.
    live = (f > 150) & (g > 58) & (b < 112) & (r < 176)
    index = (f - r) / np.maximum(1, f + r)
    smooth = uniform_filter(index * live, 19) / np.maximum(
        0.01, uniform_filter(live.astype(float), 19)
    )
    levels = []
    for i, field in enumerate(fields):
        sample = live & sh.contains_xy(field, east, northing)
        if sample.sum() < (10000 if i < len(NORTH) else 3500):
            raise ValueError("Insufficient James turf evidence")
        levels.append(float(np.median(index[sample])))
    dry = (r - b > 24) & (r > 155) & (abs(f - r) < 39)
    mineral = uniform_filter(dry.astype(float), 5)[row, col] > 0.54
    # Fade this correction over the last few metres of observed gravel.
    mineral = mineral * np.clip((n - spec["region"][1]) / 12, 0, 1)
    return levels, smooth[row, col], mineral


def add(layer, survey, root):
    """Use the registered Durango panels. No new relief or lamps."""
    fields, walks, apron, roads = _layout(root)
    shapes = [project(g) for g in [apron, *fields, walks]]
    a, b, c, d = sh.total_bounds(shapes)
    left, top = int(np.floor(a)), int(np.floor(b))
    width, height = int(np.ceil(c)) - left + 1, int(np.ceil(d)) - top + 1
    transform = Affine.translation(left - 0.5, top - 0.5) * Affine.scale(1 / SCALE)
    fine = rasterize(
        [(g, k) for k, g in enumerate(shapes, 1)],
        (height * SCALE, width * SCALE),
        transform=transform,
        dtype="u1",
    )
    patches = fine.reshape(height, SCALE, width, SCALE).transpose(0, 2, 1, 3)
    j, i = np.nonzero(patches.any((2, 3)))
    x, y = i + left, j + top
    if city(x, y).any():
        raise ValueError("James Regional crossed the rim")
    kind, day = _finish(survey, x, y)
    free = (kind == 1) & (survey.rise(x, y) == 0)
    free &= ~sh.intersects_xy(roads, x, y) & _vacant(layer, x, y)
    x, y, day = x[free], y[free], day[free]
    labels = patches[j[free], i[free]].reshape(-1, SCALE**2)
    levels, local, dry = _bands(root, fields, x, y)
    r, g, b = day.T
    # Exclude mixed tree edges and any ink other than the original
    # sports turf, path and sand. Keep every earlier registered change.
    turf = (g - r > 29) & (g - b >= 53) & (b >= 30) & (g >= 107)
    earth = (r >= 125) & (r > g) & (r - g <= 18) & (g - b >= 40)
    path = earth | turf | ((r >= 155) & (r > g) & (g - b >= 12))
    amount = np.zeros(len(x), dtype=int)
    colors = np.zeros_like(day)
    # Count each retained record once, by its strongest contribution.
    peak = np.zeros(len(x), dtype=int)
    primary = np.zeros(len(x), dtype=int)

    def coat(label, ok, opacity, target):
        weight = (labels == label).sum(1) * opacity * ok
        amount[:] += weight
        colors[:] += weight[:, None] * target
        primary[weight > peak] = label
        np.maximum(peak, weight, out=peak)

    coat(1, earth, np.rint(dry * 200).astype(int), (192, 173, 143))
    for i, level in enumerate(levels):
        # North shows a drier western group and greener eastern pair.
        # The southern panel edge never becomes a seam across the turf.
        vigor = level
        if i < len(NORTH):
            vigor = level + np.clip(local - level, -0.10, 0.10) * 0.65
        green = np.clip((vigor - 0.16) / 0.29, 0, 1)
        target = np.stack(
            [147 - 54 * green, 135 - 11 * green, 81 - 19 * green], axis=-1
        )
        coat(i + 2, turf, 174, np.rint(target))
    coat(len(shapes), path, 209, (211, 200, 180))
    alpha = np.rint(amount / SCALE**2)
    change = np.rint(colors / np.maximum(amount[:, None], 1) - day).clip(-128, 127)
    take = (alpha >= 10) & np.any((change * alpha[:, None] + 128) // 256 != 0, axis=1)
    nums = np.bincount(primary[take], minlength=len(shapes) + 1)
    names = ("apron", *NORTH, *SOUTH, "walk")
    counts = {str(name): int(nums[k]) for k, name in enumerate(names, 1)}
    # Signed daylight deltas ride the existing moving sun. No new height.
    counts["total"] = layer.add(
        x[take], y[take], paint(change[take] + 128), 0, alpha[take], 128
    )
    return counts
