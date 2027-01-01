"""Stallion Mountain courts, on the registered Boulder panel.

Overture Maps Buildings 2026-12-16, © OpenStreetMap contributors (ODbL),
USDA NAIP 2024-05-16 (m_3611564_ne_11_060), USGS NV_ClarkCo_2_B22
nodes 9-303..305-384..386-252. The laser check supports the local height
distribution. Individual pitches, ridges and wall colours are estimates.

Of the 94 sites with zero SUN1/BSN1 relief, 87 have separate VLT1 spans.
Recoat those surfaces in daylight only. Seven gaps across the north edge
of SUN1 get unlit walls and roofs. The city relief patch and Stallion
companion trace the two ground lattices. No sampled shadows or new lights.
"""

from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage as nd

from ..south_district.grid import utm
from . import districtsurvey as ds
from .districts import group
from .freight import _finish
from .layers import LEFT, NC, TOP, city, paint, project, tile
from .siteplate import Plate

# Reviewed rows of group 38 in the pinned Overture extract. Do not select
# by neighbourhood bounds or include the smaller adjacent homes.
ROWS = {
    13703,
    *range(22132, 22150),
    *range(22153, 22163),
    *range(22174, 22208),
    *range(22209, 22224),
    22225,
    22226,
    22255,
    22256,
    22287,
    22300,
    22322,
    *range(22332, 22338),
    22503,
    22516,
    22517,
}
GAPS = {22174, 22287, 22300, 22322, 22333, 22336, 22337}
CROP = (1976, 66, 2676, 712)  # Boulder pixels, upper left inclusive
RISE = 0.55  # native vertical steps per metre


def _survey(root):
    spec = ds.panels(root)["Boulder"]
    if spec["region"] != [673301, 3997092, 3200, 2720, 0.9]:
        raise ValueError("Wrong Boulder grid")
    e, n, w, h, step = spec["region"]
    i, j, right, bottom = CROP
    west, north = e + i * step, n + (h - j) * step
    window = sh.box(west, n + (h - bottom) * step, e + right * step, north)
    region = [west, window.bounds[1], right - i, bottom - j, step]
    q = ds.Geometry("Boulder", dict(spec, region=region))
    q.layout(root)

    def band(name, mode):
        path = ds.checked(root / ("Boulder-" + name + ".png"), spec[name])
        with Image.open(path) as image:
            if image.mode != mode or image.size != (w, h):
                raise ValueError("Wrong Boulder band")
            return np.array(image.crop(CROP), dtype="i2")

    rgb, nir = band("rgb", "RGB"), band("nir", "L")
    homes, polygons = [], []
    for part, row, meta, raw in ds.read(root, "Boulder-overture"):
        p = sh.from_wkb(raw)
        if part == 38 and row in ROWS:
            if not (
                p.is_valid
                and p.geom_type == "Polygon"
                and not p.interiors
                and window.contains(p)
            ):
                raise ValueError(f"Unexpected Stallion footprint {row}")
            homes.append((row, p, meta[1] or 0))
            polygons.append((p, len(homes)))
        elif p.intersects(window):
            polygons.append((p, 255))
    if (
        len(homes) != 94
        or {k for k, _, _ in homes} != ROWS
        or sum(int(p.area) for _, p, _ in homes) != 37762
    ):
        raise ValueError("Incomplete Stallion registration")
    transform = Affine(step, 0, west, 0, -step, north)
    owner = rasterize(polygons, nir.shape, transform=transform, dtype="u1")
    return q, homes, rgb, nir, owner


def _materials(rgb, f, owner):
    r, g, b = np.moveaxis(rgb, 2, 0)
    green = (f - r) * 100 > 24 * (f + r)
    pool = (b > r + 38) & (g > r + 19) & (g > 107) & (f < 72) & (g > 2 * f)
    # Keep a single tile colour per address, well inside the eaves.
    core = nd.minimum_filter(owner, 5) == nd.maximum_filter(owner, 5)
    valid = core & (r > 93) & (f > 69) & ~green & (b < r + 19) & (g < r + 20)
    valid &= (owner > 0) & (owner < 255)
    index, sample = owner[valid], rgb[valid]
    if np.bincount(index, minlength=95)[1:].min() < 150:
        raise ValueError("Not enough interior tile samples")
    colors = [np.median(sample[index == i], axis=0) for i in range(1, 95)]

    # No parcel rectangles. Stop at the nearer of 10 m and a neighbouring
    # building's catchment. Require connected, spectrally supported patches.
    distance, closest = nd.distance_transform_edt(owner == 0, return_indices=True)
    yard = (owner == 0) & (distance * 0.9 <= 10) & (owner[tuple(closest)] < 255)
    clear = yard & ~green & ~pool & (f > 105) & (r > 150)
    labels = np.zeros_like(owner)
    labels[group(clear & (r - b > 26) & (r - b < 0.46 * r), 16)] = 1
    labels[group(clear & (abs(r - b) < 24) & (abs(g - r) < 18), 12)] = 2
    labels[group(yard & green & (f > 68), 8)] = 3
    labels[group(yard & pool, 8)] = 4
    return colors, labels


def _middle(raw):
    # B22 roof medians (5th, 50th, 95th) were 4.2, 4.8, 5.1 m.
    # Shrink noisy Overture heights toward the local median. Sub-3 m
    # values conflict with the laser check on every one of these roofs.
    return 4.8 if raw < 3 else 4.8 + np.clip(0.4 * (raw - 4.8), -0.6, 0.3)


def caster_runs(root):
    """Reproduce the ground runs in stallion.blood from the pinned outlines.

    Each receiver sheet uses its own x origin on both sides of the cut.
    The ordinary odd-grid interior already belongs to Footprints.solid.
    """
    gaps = {
        row: (project(sh.from_wkb(raw)), round(_middle(meta[1] or 0) * RISE))
        for part, row, meta, raw in ds.read(root, "Boulder-overture")
        if part == 38 and row in GAPS
    }
    if gaps.keys() != GAPS:
        raise ValueError("Incomplete Stallion caster set")
    bounds = sh.total_bounds([p for p, _ in gaps.values()])
    left, top = np.floor(bounds[:2] / 2).astype(int) * 2 - 2
    right, bottom = np.ceil(bounds[2:]).astype(int) + 2
    result = {"rim": [], "from_city": [], "from_rim": []}
    for phase in (0, 1):
        y, x = np.mgrid[top:bottom:2, left + phase : right : 2]
        z = np.zeros_like(x)
        for p, height in gaps.values():
            inside = sh.contains_xy(p, x + 0.5, y + 0.5)
            z[inside] = np.maximum(z[inside], height)
        for row, line in zip(y[:, 0], z, strict=True):
            inner = city(x[0, 0], row)
            if phase and inner:
                continue
            name = "from_rim" if phase else ("from_city" if inner else "rim")
            for a, b in pairwise(np.flatnonzero(np.diff(np.r_[0, line, 0]))):
                if line[a]:
                    result[name].append(
                        (int(row), int(x[0, a]), int(x[0, b - 1] + 2), int(line[a]))
                    )
    return result


def _house(plate, row, poly, raw, tile_rgb):
    middle = _middle(raw)
    eave = (middle - 0.68) * RISE
    ring = list(poly.exterior.coords)[:-1]
    xy = plate._xy(ring)
    added = row in GAPS
    if added:
        plate.casters.append((xy, middle * RISE))
    roof = np.rint(tile_rgb).astype(int)
    side = np.rint(roof * 0.68 + [10, 10, 12]).astype(int)
    dark_wall = (15, 15, 23) if added else (0, 0, 0)
    dark_roof = (29, 28, 40) if added else (0, 0, 0)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        plate.wall(a, b, 0, eave, (*side, *dark_wall))
    plate.roof(ring, eave, (*roof, *dark_roof))

    # Look down each covered sightline to the hip surface. A point's
    # rise above the eaves is proportional to its distance to the closest
    # edge, including the returns around notches. The slope is shallow
    # enough that the eave silhouette contains the entire pitched roof.
    left, top, _, _ = plate.window
    s = plate.scale
    uv = (xy - [left - 0.5, top - 0.5 + eave / 2]) * s
    x0, y0 = np.floor(uv.min(axis=0)).astype(int)
    x1, y1 = np.ceil(uv.max(axis=0)).astype(int)
    box = np.s_[y0:y1, x0:x1]
    y, x = np.nonzero(
        (plate.owner[box] == plate.group) & (plate.z[box] == np.float32(eave))
    )
    x, y = x + x0, y + y0
    u = left - 0.5 + (x + 0.5) / s
    v = top - 0.5 + (y + 0.5) / s + eave / 2
    e, n = utm(u, v)
    de, dn = utm(u, v + RISE / 2)
    de, dn = de - e, dn - n
    edge = poly.exterior

    def distance(east, north):
        return sh.distance(sh.points(east, north), edge)

    east, north = e, n
    for _ in range(5):
        d = distance(east, north)
        lift = 0.26 * d
        east, north = e + de * lift, n + dn * lift
    plate.z[y, x] = eave + RISE * lift
    # A narrow cap where two planes meet. No preferred sun direction.
    bend = 4 * d - sum(
        distance(east + a, north + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
    )
    trim = np.where(d < 0.75, -17, np.where((d > 1.25) & (bend > 0.7), 15, 0))
    plate.rgb[y, x, :3] = roof + trim[:, None]


def _lots(survey, q, footprint):
    """Match the VLT1 ground address of the frontmost projected surface.

    Unlike a simple building mask this separates two touching roofs, even
    where an older neighbour has no matching outline in the current panel.
    VLB1 and VIB1 are independent and never eligible for a recoat here.
    """
    folder = Path(survey.rim.filename).parent
    left, top = q.origin
    height, width = q.shape
    # Spans start up to 199 samples left of their last covered column.
    # Geometry already pads the crop by 14 rows for the maximum 40 m lift.
    cols = range((left - 199 - LEFT) // 256, (left + width - 1 - LEFT) // 256 + 1)
    rows = range((top - TOP) // 256, (top + height - 1 - TOP) // 256 + 1)
    tiles = [128 * y + x for y in rows for x in cols]
    lift = np.full(q.shape, -1, "i1")
    grade = np.where(footprint > 0, footprint, 255)
    start = 32 + 4 * (NC + 1)
    for name, magic in (
        ("lots", b"VLT1"),
        ("mountain-infill", b"VLB1"),
        ("city-homes", b"VIB1"),
    ):
        data = np.memmap(folder / (name + ".bin"), mode="r", dtype="u1")
        index = data[32:start].view("<u4")
        if bytes(data[:4]) != magic or start + int(index[-1]) * 8 > len(data):
            raise ValueError(f"Wrong {name} span registration")
        for t in tiles:
            dx, dy = LEFT + t % 128 * 256 - left, TOP + t // 128 * 256 - top
            spans = data[start + 8 * int(index[t]) : start + 8 * int(index[t + 1])]
            for u, v, length, _, rise in spans.reshape(-1, 8)[:, :5].astype(int):
                x, y, end = max(0, u + dx), v + dy, min(width, u + dx + length)
                if 0 <= y < height and x < end:
                    lift[y, x:end] = (rise + 1) // 3
                    if magic != b"VLT1":
                        grade[y, x:end] = 255
    # lot_roof_finish takes the greatest vertical depth at each receiver.
    # 0 is open, 255 is protected, 1..94 name the corresponding homes.
    surface = np.zeros(q.shape, "u1")
    for depth in range(int(lift.max()) + 1):
        hit = lift[depth:] >= depth
        surface[: height - depth][hit] = grade[depth:][hit]
    return surface, lift >= 0


def _open(layer, survey, q):
    x, y = q.x, q.y
    kind, _ = _finish(survey, x, y)
    ok = city(x, y) | np.isin(kind, (0, 4))
    ok &= ~((q.road | q.aisle | q.reserved | q.building | q.lot)[q.take])
    ok &= ~survey.faces(x, y).any(axis=1) & (survey.rise(x, y) == 0)
    # Prior VPR1 ground may be refined. Keep raised work, signed finishes
    # and all registered night colours on both sides of the sheet seam.
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    lo, hi = key.min(), key.max()
    for parts in layer.parts:
        for part in parts:
            keys = part["key"]
            held = keys[(keys >= lo) & (keys <= hi) & (part["night"] != 0)]
            if len(held):
                ok &= ~np.isin(key, held)
    return ok


def _yards(layer, q, labels, valid):
    x, y = q.x[valid], q.y[valid]
    west, south, w, h, step = q.spec["region"]
    v, u = np.mgrid[-1:2, -1:2].reshape(2, 9) / 3
    e, n = utm(x[:, None] + u, y[:, None] + v)
    i = np.floor((e - west) / step).astype(int)
    j = np.floor(h - (n - south) / step).astype(int)
    sample = labels[j.clip(0, h - 1), i.clip(0, w - 1)]
    # Area mix across the nine sub-taps. Unclassified ground stays open.
    palette = np.array(
        [(0, 0, 0), (197, 169, 139), (190, 185, 174), (83, 107, 67), (61, 143, 164)]
    )
    count = (sample > 0).sum(1)
    hits = count >= 3
    color = palette[sample[hits]].sum(1) / count[hits, None]
    total = layer.add(x[hits], y[hits], paint(color), 0, count[hits] * 23, 0)
    return {
        "yard": total,
        "planted": int(((sample[hits] == 3).sum(1) >= 3).sum()),
        "water": int(((sample[hits] == 4).sum(1) >= 3).sum()),
    }


def add(layer, survey, root):
    """Apply after valley.add with the same panel root and SUN1 relief.

    existing/new count native taps on VLT1/gap houses. yard counts
    separate daylight taps. houses/gaps count individual outlines.
    """
    q, homes, rgb, nir, owner = _survey(root)
    colors, labels = _materials(rgb, nir, owner)
    footprint = q.burn([(project(p), i) for i, (_, p, _) in enumerate(homes, 1)])
    surface, at_grade = _lots(survey, q, footprint)
    ground = footprint[q.take]
    count = np.bincount(ground, minlength=95)[1:]
    spans = np.bincount(ground[at_grade[q.take]], minlength=95)[1:]
    added = np.array([row in GAPS for row, _, _ in homes])
    if (
        count.min() < 25
        or spans[added].any()
        or np.any(spans[~added] < 0.8 * count[~added])
    ):
        raise ValueError("Stallion lot registration changed")

    plate = Plate((0, 0), (*q.origin, *q.shape[::-1]), ("existing", "new"))
    for i, (home, color) in enumerate(zip(homes, colors, strict=True), 1):
        plate.group = i
        _house(plate, *home, color)
    ok = _open(layer, survey, q)
    # Reserve adjacent Overture homes and their projected eaves even
    # when a corresponding legacy span is absent.
    other = (q.roof != 0) & (footprint == 0)
    j, i = q.take
    for lift in range(4):
        ok &= ~other[j + lift, i]
    s = plate.scale
    shape = (q.shape[0], s, q.shape[1], s)
    # Clip at sub-tap resolution before the colour reduction. A boundary
    # cell can contain two houses, but a VLT1 window must always keep
    # its zero night word. Clear rejected colours as Plate.emit sums
    # the entire subgrid and divides by the occupied count.
    new = np.r_[False, added]
    expected = np.where(new[plate.owner], 0, plate.owner)
    reject = expected.reshape(shape) != surface[:, None, :, None]
    reject = reject.reshape(plate.z.shape) & (plate.owner != 0)
    plate.z[reject] = -1
    plate.rgb[reject] = 0
    plate.owner[reject] = 0
    occupied = plate.owner.reshape(shape).any((1, 3))[q.take]
    take = ok & occupied
    centres = plate.owner[s // 2 :: s, s // 2 :: s][q.take]
    witnesses = np.bincount(centres[take], minlength=95)[1:]
    if witnesses.min() < 20:
        raise ValueError("Stallion roof lost at the exposure mask")
    accepted = q.field(take)
    plate.owner = new[plate.owner].astype("u1")
    left, top = q.origin
    result = plate.emit(
        layer, opacity=232, mask=lambda x, y, h: accepted[y - top, x - left]
    )
    yard = ok & (surface[q.take] == 0) & (ground == 0) & ~occupied
    result.update(_yards(layer, q, labels, yard))
    result["total"] += result["yard"]
    result.update(houses=len(homes), gaps=len(GAPS), least=int(witnesses.min()))
    return result
