"""Two metal roofs east of Steele Elementary and thirteen Silverado roofs. Metres in EPSG:32611.

Overture Buildings 2026-12-16, © OpenStreetMap contributors (ODbL).
USDA NAIP 2024-05-16, panels 126222 and 126221. Use roof interiors
for material medians only. Heights and shallow pitches are estimates.
The existing SUN1 pass owns all cast light. No yards or street changes.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .blocksun import NX, X0, Y0, Footprints
from .boulderhomes import _pavement, _samples
from .layers import LEFT, STAMP, TOP, Layer, city, project
from .siteplate import Plate
from .stallion import _lots

# Overture group, row keys, UTM selection including neighbours, native
# canvas with room for the previous lot projection beyond the last row.
SITES = {
    "BlueDiamond": (
        5,
        (1945, 1946),
        (658049, 3990800, 658160, 3990950),
        (918, 3090, 76, 66),
    ),
    "Silverado": (
        11,
        (6461, 6462, 6464, 6465, 6466, 6488, 6501, 6511, 6515, 6516, 6623, 6624, 6627),
        (665527, 3987795, 665858, 3988010),
        (3812, 2264, 142, 110),
    ),
}
RISE = 0.55


def _inputs(root, name):
    group, keys, bounds, window = SITES[name]
    region = sh.box(*bounds)
    sh.prepare(region)
    others = []
    sites = {}
    for j, key, t, wkb in ds.read(root, name + "-overture"):
        shape = sh.from_wkb(wkb)
        if j == group and key in keys:
            if not (
                region.contains(shape)
                and shape.is_valid
                and shape.geom_type == "Polygon"
                and not shape.interiors
                and 3 <= t[1] <= 7
            ):
                raise ValueError(f"Unexpected {name} outline {key}")
            sites[key] = (shape, t[1])
        elif region.intersects(shape):
            others.append((project(shape), t[1]))
    if set(sites) != set(keys) or len(sites) != len(keys):
        raise ValueError(f"Missing {name} roof")
    ways = {}
    roads = []
    for key, _, t, points in ds.read(root, name + "-osm"):
        if key in (1452001451, 1452001453, 464490964, 754181030):
            ways[key] = points
        if len(points) < 2 or "highway" not in t:
            continue
        path = sh.LineString(points)
        if region.intersects(path):
            roads.append(project(path).buffer(ds.pavement(t) + 0.14))
    if name == "BlueDiamond":
        parcel = sh.Polygon(ways[464490964])
        if 754181030 not in ways or not all(
            parcel.contains(g) for g, h in sites.values()
        ):
            raise ValueError("Unregistered Steele access")
    else:
        for k in (1452001451, 1452001453):
            roads.append(project(sh.Polygon(ways[k])))
        # Court east of the pool, reserved with a margin for the surround.
        roads.append(project(sh.box(665775, 3987878, 665810, 3987899)))
    spec = ds.panels(root)[name]
    east, north, w, h, step = spec["region"]
    a, b, c, d = bounds
    box = (
        int((a - east) / step),
        int(h - (d - north) / step),
        int((c - east) / step) + 1,
        int(h - (b - north) / step) + 1,
    )
    if not (0 <= box[0] < box[2] <= w and 0 <= box[1] < box[3] <= h):
        raise ValueError("Roof outside the matched aerial")

    def crop(key):
        with Image.open(
            ds.checked(root / (name + "-" + key + ".png"), spec[key])
        ) as im:
            if im.size != (w, h) or im.mode != ("RGB" if key == "rgb" else "L"):
                raise ValueError("Wrong roof band")
            return np.asarray(im.crop(box), dtype="i2")

    bands = (
        east + step * box[0],
        north + step * (h - box[1]),
        step,
        crop("rgb"),
        crop("nir"),
    )
    return sites, others, sh.union_all(roads), bands, window


def _guard(layer, survey, others, roads, window):
    left, top, width, height = window
    y, x = np.mgrid[top : top + height, left : left + width]
    if not city(x, y).all() or y.min() < 1536 or x.min() < X0:
        raise ValueError("Expected the southern MWLE and SUN1 sheets")
    base = Path(survey.sun.filename).parent
    q = SimpleNamespace(origin=(left, top), shape=x.shape)
    surface, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    day, night = _prior(layer, x.ravel(), y.ravel())
    claimed = ((day | night) != 0).reshape(q.shape)
    u, v = x - X0, y - Y0
    addr = v // 2 * NX + u // 2
    occupied = (
        layer.relief.raised.keys()
        | layer.relief.cover.keys()
        | layer.relief.removed.keys()
    )
    opened = survey.sun[33 + 2 * addr] & (1 << (u % 2 + 2 * (v % 2)))
    hard = (
        (surface != 0)
        | grade
        | (survey.rise(x, y) != 0)
        | survey.faces(x.ravel(), y.ravel()).any(1).reshape(q.shape)
    )
    hard |= np.isin(addr, list(occupied)) | (opened == 0) | _canopy(base, x, y)
    solid = ~(hard | _pavement(base, x, y) | (night != 0).reshape(q.shape))
    free = solid & ~claimed & ~sh.intersects_xy(roads, x, y)
    # Exclude adjacent plans and their visible upper edges, including
    # the low, partly occupied perimeter strip 5/1947.
    for plan, h in others:
        a, b, c, d = plan.bounds
        sl = np.s_[
            max(0, int(b) - top) : max(0, int(d) + 1 - top),
            max(0, int(a) - left) : max(0, int(c) + 1 - left),
        ]
        xx, yy = x[sl], y[sl]
        take = sh.intersects_xy(plan, xx, yy)
        i, j = xx[take] - left, yy[take] - top
        for lift in range(1 + int(np.ceil((h or 5) * RISE / 2))):
            free[np.maximum(j - lift, 0), i] = False
    return hard, solid, free


def _building(p, key, g, h, bands):
    metal = key in (1945, 1946)
    _, rgb, vegetation = _samples(g, bands)
    valid = ~vegetation & (rgb[:, 0] > 110) & (rgb[:, 2] > 95)
    if valid.sum() < 90 or valid.mean() < 0.60:
        raise ValueError(f"Unconfirmed roof colour {key}")
    raw = np.median(rgb[valid], axis=0)
    if metal:
        if raw[1] - raw[0] < 14 or abs(raw[1] - raw[2]) > 8:
            raise ValueError("Expected blue-grey sheet metal")
        roof = np.rint(0.72 * raw + 0.28 * np.array([147, 165, 173])).astype(int)
    else:
        if raw[0] - raw[2] < 10:
            raise ValueError("Expected warm tile")
        roof = np.rint(0.8 * raw + 0.2 * np.array([194, 175, 156])).astype(int)
    # Place the supplied representative height between eave and crest.
    eave = (h - (0.32 if metal else 0.6)) * RISE
    wall = np.rint(roof * 0.63 + [16, 15, 14]).astype(int)
    p.building(g, eave, (*roof, 32, 32, 48), (*wall, 20, 21, 35))
    plan = p.casters[-1][0]
    p.casters[-1] = (plan, h * RISE)
    left, top, _, _ = p.window
    scale = p.scale
    a, b, c, d = plan.bounds
    x0, y0 = np.floor(
        [(a - left + 0.5) * scale, (b - top + 0.5 - eave / 2) * scale]
    ).astype(int)
    x1, y1 = np.ceil(
        [(c - left + 0.5) * scale, (d - top + 0.5 - eave / 2) * scale]
    ).astype(int)
    clip = np.s_[y0:y1, x0:x1]
    y, x = np.nonzero((p.owner[clip] == p.group) & (p.z[clip] == np.float32(eave)))
    x += x0
    y += y0
    u = left - 0.5 + (x + 0.5) / scale
    v = top - 0.5 + (y + 0.5) / scale + eave / 2
    e0, n0 = utm(u, v)
    de, dn = utm(u, v + RISE / 2)
    de, dn = de - e0, dn - n0

    def distance(e, n):
        return sh.distance(g.exterior, sh.points(e, n))

    # Intersect the same orthographic sightline with the shallow gable
    # or hipped tile surface. A trim follows the original cut-ins.
    ridge = 658088.2 if key == 1945 else 658116.1
    e, n = e0, n0
    for _ in range(5):
        lift = (
            0.068 * np.maximum(0, 9 - abs(e - ridge))
            if metal
            else 0.225 * distance(e, n)
        )
        e, n = e0 + de * lift, n0 + dn * lift
    p.z[y, x] = eave + RISE * lift
    dist = distance(e, n)
    trim = np.where(dist < 0.67, -17, 0)
    if metal:
        # NAIP shows two separate north-south cap strips and two short
        # pale rectangles on each roof. No assumption about their use.
        trim += np.where(abs(e - ridge) < 0.58, 34, 0)
        first, second = (658083.2, 658095.2) if key == 1945 else (658113.7, 658123.2)
        spot = ((abs(e - first) < 1.05) & (abs(n - 3990881) < 0.8)) | (
            (abs(e - second) < 1.45) & (abs(n - 3990879.1) < 1.15)
        )
        trim += np.where(spot, 36, 0)
    else:
        bend = 4 * dist - sum(
            distance(e + dx, n + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        trim += np.where((dist > 1.1) & (bend > 0.65), 17, 0)
    ink = roof + trim[:, None]
    # Two dark rectangular finishes on the southern slopes. Leave the
    # ambiguous dark fringe of 6462 alone. No shadow or equipment model.
    if key == 6488:
        ink[(e > 665590.7) & (e < 665593.4) & (n > 3987883.4) & (n < 3987888.7)] = (
            99,
            105,
            110,
        )
    if key == 6623:
        ink[(e > 665812.1) & (e < 665816.7) & (n > 3987855.4) & (n < 3987858.1)] = (
            97,
            102,
            108,
        )
    p.rgb[y, x, :3] = ink


def _sheet(layer, survey, root, name):
    sites, others, roads, bands, window = _inputs(root, name)
    hard, solid, free = _guard(layer, survey, others, roads, window)
    left, top, width, height = window
    p = Plate((0, 0), window)
    for idx, (key, (g, h)) in enumerate(sorted(sites.items()), 1):
        p.group = idx
        _building(p, key, g, h, bands)
        plan = p.casters[-1][0]
        a, b, c, d = plan.bounds
        y, x = np.mgrid[int(b) : int(d) + 1, int(a) : int(c) + 1]
        take = sh.contains_xy(plan, x, y)
        j, i = y[take] - top, x[take] - left
        if not len(j) or any(
            hard[j - dy, i].any() for dy in range(1 + max(1, round(h * RISE / 2)))
        ):
            raise ValueError(f"Occupied ground or projected centre on {key}")

    scale = p.scale
    cover = (p.z >= 0).reshape(height, scale, width, scale).sum((1, 3))
    middle = slice(scale // 2, None, scale)
    ids = p.owner[middle, middle][free & (cover >= scale * scale / 2)]
    hits = np.bincount(ids, minlength=len(sites) + 1)[1:]
    if hits.min() < 6:
        raise ValueError(f"Insufficient visible roof in {name}")
    target = Layer()
    target.relief = patch = Footprints()
    p.owner.fill(0)
    p.group = 0

    def allow(x, y, h):
        i, j = x - left, y - top
        return free[j, i] & (cover[j, i] >= 4) & (h > 0)

    p.emit(target, opacity=237, mask=allow)
    if target.parts[1] or len(target.parts[0]) != 1:
        raise ValueError("Unexpected sheet crossing")
    # Check the four original samples and the actual road radius at the
    # caster centre. Do not move the caster up to the roof projection.
    keys = np.array(list(patch.raised), dtype=int)
    u, v = X0 + 2 * (keys % NX), Y0 + 2 * (keys // NX)
    i, j = u - left, v - top
    keep = solid[j, i] & solid[j, i + 1] & solid[j + 1, i] & solid[j + 1, i + 1]
    keep &= ~sh.intersects_xy(roads, u + 0.5, v + 0.5)
    for k in keys[~keep].tolist():
        del patch.raised[k]
    if not patch.raised.keys() <= patch.cover.keys():
        raise ValueError("Caster without a visible roof")
    for plan, _ in p.casters:
        if not sh.contains_xy(plan, u[keep] + 0.5, v[keep] + 0.5).any():
            raise ValueError(f"Lost {name} caster")
    rows = target.parts[0][0]
    # Preserve local night light above unlit valley ambient. A zero
    # night word retains the original MWLE lamp through both lenses.
    raw = np.memmap(Path(survey.sun.filename).with_name("valley.bin"), "u1", "r")
    if bytes(raw[:4]) != b"MWLE" or tuple(raw[:32].view("<u4")[2:7]) != (
        1536,
        3200,
        5760,
        1664,
        STAMP,
    ):
        raise ValueError("Unexpected southern night plate")
    word = rows["key"].astype(int)
    x = LEFT + word // 65536 % 128 * 256 + word % 256
    y = TOP + word // 65536 // 128 * 256 + word // 256 % 256
    south = 1536 * 3200
    offset = 32 + 3 * (south + 5760 * 1664 + south + (y - 1536) * 5760 + x + 867)
    lit = (raw[offset[:, None] + [2, 1, 0]] > [31, 32, 54]).any(1)
    rows["night"][lit] &= 0xFF000000
    return (
        rows,
        patch,
        {
            "roofs": len(sites),
            "samples": len(rows),
            "least": int(hits.min()),
            "night_preserved": int(lit.sum()),
            "cast": len(patch.raised),
            "receivers": sum(b.bit_count() for b in patch.cover.values()),
            "tiles": len(patch.raised.keys() | patch.cover.keys()),
        },
    )


def add(layer, survey, root):
    """Stage both surveys before appending anything to the city sheet."""
    relief = getattr(layer, "relief", None)
    if not isinstance(relief, Footprints) or relief.west:
        raise ValueError("Steele requires SUN1 relief")
    work = {k: _sheet(layer, survey, root, k) for k in SITES}
    for rows, patch, _ in work.values():
        layer.parts[0].append(rows)
        relief.raised.update(patch.raised)
        relief.cover.update(patch.cover)
    return {key: report for key, (_, _, report) in work.items()}
