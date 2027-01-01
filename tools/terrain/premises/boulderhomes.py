"""Equity Lifestyle on the Boulder panel. All geometry is in UTM 11N.

Overture Maps Buildings 2026-12-16, group 38. © OpenStreetMap
contributors (ODbL). USDA NAIP m_3611564_ne_11_060_20240516, sampled
only for broad roof finishes. The supplied heights are estimates. No
inferred RV pitches, pavement, gardens, lights or fixed cast shadows.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image

from ..camino.sources import verified
from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .blocksun import NX, X0, Y0, Footprints
from .districts import grain
from .layers import LEFT, STAMP, TOP, Layer, city, paint, project
from .siteplate import Plate
from .stallion import _lots

WINDOW = (3374, -1632, 246, 192)
RISE = 0.55
# Pinned survey row keys. Start with the 67 south and central homes,
# then continue around the loop on the same residential parcel.
# fmt: off
CORE = {
    3299, 3302, 3303, 3311, 3313, 3320, 3324, 3325, 3327, 3328,
    3329, 3332, 3333, 3335, 3336, 3337, 3338, 3339, 3341, 3343,
    3345, 3347, 3348, 3349, 3350, 3353, 3356, 3357, 3359, 3368,
    3369, 3371, 3425, 22663, 22673, 22730, 22735, 22748, 22750, 22753,
    22754, 22755, 22757, 22758, 22761, 22762, 22763, 22764, 22765, 22769,
    22771, 22772, 22776, 22778, 22779, 22782, 22788, 22791, 22792, 22793,
    22794, 22805, 22809, 22810, 22824, 22825, 22826,
}
MORE = {
    3374, 3378, 3381, 3382, 3422, 3423, 22588, 22589, 22590, 22591,
    22595, 22596, 22597, 22600, 22601, 22605, 22606, 22608, 22610, 22613,
    22615, 22617, 22620, 22621, 22624, 22625, 22628, 22653, 22655, 22658,
    22659, 22660, 22671, 22672, 22682, 22724, 22734, 22738, 22742, 22795,
    22806, 22812, 22816, 22820, 22822,
}
# fmt: on


def _survey(root):
    streets = []
    lots = {}
    for way, version, tags, points in ds.read(root, "Boulder-osm"):
        if way in (1052316286, 1212143075) and version == 3:
            lots[way] = sh.Polygon(points)
        if "highway" in tags and len(points) >= 2:
            line = sh.LineString(points)
            if line.intersects(sh.box(674500, 3998820, 674970, 3999290)):
                streets.append(project(line).buffer(ds.pavement(tags) + 0.14))
    parcel = lots[1052316286]
    if (
        abs(parcel.area - 148002.36) > 1
        or parcel.intersection(lots[1212143075]).area
        or not streets
    ):
        raise ValueError("Boulder parcel registration changed")
    homes = {}
    sh.prepare(parcel)
    for group, key, meta, wkb in ds.read(root, "Boulder-overture"):
        if group != 38:
            continue
        g = sh.from_wkb(wkb)
        if parcel.contains(g):
            homes[key] = (g, meta[1])
    if (
        len(homes) != 254
        or len(CORE | MORE) != 112
        or not (CORE | MORE) <= homes.keys()
    ):
        raise ValueError("Boulder footprint registration changed")
    return homes, sh.union_all(streets), project(parcel)


def _pavement(base, x, y):
    """VPM1. Read just the 64-square blocks in the plate."""
    buf = np.memmap(verified(base / "city-pavement.bin"), "u1", "r")
    index = buf[64 : 64 + 174 * 76 * 4].view("<u4")
    keys = []
    for t in np.unique((y + 1664) // 64 * 174 + (x + 6243) // 64):
        pos = int(index[t])
        if pos:
            groups = buf[pos : pos + 24].view("<u8")
            start = pos + 24
            for mask in groups.tolist():
                while mask:
                    b = (mask & -mask).bit_length() - 1
                    mask &= mask - 1
                    lo = (t % 174) * 64 - 6243 + b % 8 * 8
                    top = (t // 174) * 64 - 1664 + b // 8 * 8
                    word = int.from_bytes(buf[start : start + 8], "little")
                    start += 8
                    while word:
                        c = (word & -word).bit_length() - 1
                        keys.append((top + c // 8) * 16384 + lo + c % 8)
                        word &= word - 1
    return np.isin(y * 16384 + x, keys)


def _guards(layer, survey, streets):
    base = Path(survey.sun.filename).parent
    left, top, width, height = WINDOW
    y, x = np.mgrid[top : top + height, left : left + width]
    if not city(x, y).all() or x.min() < 3357:
        raise ValueError("Boulder requires the eastern SUN1 survey")
    q = SimpleNamespace(origin=(left, top), shape=x.shape)
    surface, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    day, night = _prior(layer, x.ravel(), y.ravel())
    # Allow only the exact generic mineral / concrete endpoints of
    # districts.ground underneath the eaves. Retain signed paving,
    # plants, water, older structures and all bespoke night work.
    clear = day == 0
    noise = grain(x.ravel(), y.ravel())[:, None]
    for tone, alpha in (
        ((205, 170, 132), 176),
        ((205, 181, 154), 192),
        ((215, 196, 166), 188),
        ((215, 203, 182), 190),
        ((196, 157, 119), 190),
        ((185, 145, 110), 188),
        ((179, 137, 102), 175),
        ((182, 169, 148), 188),
        ((173, 162, 148), 192),
        ((146, 144, 139), 190),
        ((169, 165, 154), 190),
        ((197, 192, 177), 178),
    ):
        clear |= day == (paint(noise + tone) | (alpha << 24))
    held = (~clear | (night != 0)).reshape(q.shape)
    vegetation = _canopy(base, x, y)
    roads = sh.intersects_xy(streets, x, y)
    paved = _pavement(base, x, y)
    u, v = x - X0, y - Y0
    address = v // 2 * NX + u // 2
    opened = survey.sun[33 + 2 * address] & (1 << (u % 2 + 2 * (v % 2)))
    occupied = np.isin(
        address,
        list(
            layer.relief.raised.keys()
            | layer.relief.cover.keys()
            | layer.relief.removed.keys()
        ),
    )
    blocked = (
        (surface != 0)
        | grade
        | (survey.rise(x, y) != 0)
        | survey.faces(x.ravel(), y.ravel()).any(1).reshape(q.shape)
        | (opened == 0)
        | occupied
    )
    return blocked, vegetation, roads, paved, held


def _bands(root):
    spec = ds.panels(root)["Boulder"]
    if spec["region"] != [673301, 3997092, 3200, 2720, 0.9]:
        raise ValueError("Wrong Boulder registration")
    e, n, w, h, step = spec["region"]
    box = (1340, 287, 1851, 785)

    def crop(key):
        with Image.open(
            ds.checked(root / ("Boulder-" + key + ".png"), spec[key])
        ) as image:
            if image.size != (w, h) or image.mode != ("RGB" if key == "rgb" else "L"):
                raise ValueError("Boulder image dimensions changed")
            return np.asarray(image.crop(box), dtype="i2")

    return e + box[0] * step, n + (h - box[1]) * step, step, crop("rgb"), crop("nir")


def _samples(g, bands):
    x, y, pitch, rgb, nir = bands
    a, b, c, d = g.bounds
    j, i = np.mgrid[
        int((y - d) / pitch) : int((y - b) / pitch) + 1,
        int((a - x) / pitch) : int((c - x) / pitch) + 1,
    ]
    e = x + (i + 0.5) * pitch
    n = y - (j + 0.5) * pitch
    inside = sh.contains_xy(g.buffer(-0.95), e, n)
    z = rgb[j[inside], i[inside]]
    ir = nir[j[inside], i[inside]]
    r = z[:, 0]
    veg = (ir - r) * 100 > 22 * (ir + r)
    return np.column_stack((e[inside], n[inside])), z, veg


def _tone(z):
    """Compress albedo into two local families of painted metal."""
    r, g, b = z.T
    tan = np.array((180, 156, 132)) + np.clip(0.5 * (g - 150), -13, 23)[:, None]
    grey = (
        np.array((0, 2, 0)) + np.clip(0.74 * ((r + g + b) / 3) + 48, 145, 217)[:, None]
    )
    return np.where(((r - b > 24) & (r > g))[:, None], tan, grey)


def _finish(g, bands):
    """Accept a side strip only if its contrast persists along the roof."""
    points, z, veg = _samples(g, bands)
    good = ~veg & (z[:, 0] > 96) & (z[:, 2] > 76)
    if len(z) < 30 or veg.mean() > 0.15 or good.mean() < 0.65:
        raise ValueError("Insufficient roof support in Boulder")
    points, z = points[good], z[good]
    ring = np.array(g.minimum_rotated_rectangle.exterior.coords)
    edges = np.diff(ring, axis=0)
    length = np.linalg.norm(edges, axis=1)
    width = length.min()
    across = edges[length.argmin()] / width
    along = np.array([-across[1], across[0]])
    u = points @ across
    v = points @ along
    # Find a single boundary between two finishes, never an image texture.
    # Two broad halves should agree on which side is light or warm.
    shades = _tone(z)

    def median(which):
        return np.rint(np.median(shades[which], axis=0)).astype(int)

    ink = median(slice(None))
    base = np.abs(shades - ink).sum()
    best = 0.15 * base
    half = v < np.median(v)
    result = (ink, ink, across, None)
    for t in np.linspace(0.21, 0.79, 11) * width + min(ring @ across):
        side = u < t
        if min(side.sum(), (~side).sum()) < max(12, 0.17 * len(z)):
            continue
        a, b = median(side), median(~side)
        delta = a - b
        if np.max(abs(delta)) < 29:
            continue
        score = base - np.abs(shades[side] - a).sum() - np.abs(shades[~side] - b).sum()
        if score <= best:
            continue
        if all(
            min((test & side).sum(), (test & ~side).sum()) >= 5
            and (median(test & side) - median(test & ~side)) @ delta
            > 0.52 * (delta @ delta)
            for test in (half, ~half)
        ):
            best = score
            result = (a, b, across, t)
    return result


def _paint(p, g, metres, bands):
    a, b, axis, split = _finish(g, bands)
    h = metres * RISE
    roof = (a + b) // 2
    wall = np.rint(roof * 0.62 + [19, 17, 15]).astype(int)
    p.building(g, h, (*roof, 32, 33, 49), (*wall, 21, 22, 37))
    # Work in physical metres on the visible roof only. Keep returns and
    # cut-ins in the source polygon and draw the edge inwards.
    left, top, _, _ = p.window
    s = p.scale
    plan = p.casters[-1][0]
    u, v, w, d = plan.bounds
    x0, y0 = np.floor([(u - left + 0.5) * s, (v - top + 0.5 - h / 2) * s]).astype(int)
    x1, y1 = np.ceil([(w - left + 0.5) * s, (d - top + 0.5 - h / 2) * s]).astype(int)
    box = np.s_[y0:y1, x0:x1]
    y, x = np.nonzero((p.owner[box] == p.group) & (p.z[box] == np.float32(h)))
    x += x0
    y += y0
    east, north = utm(left - 0.5 + (x + 0.5) / s, top - 0.5 + (y + 0.5) / s + h / 2)
    trim = ~sh.contains_xy(g.buffer(-0.62), east, north)
    material = a
    if split is not None:
        seam = east * axis[0] + north * axis[1] - split
        material = np.where((seam < 0)[:, None], a, b)
        trim |= np.abs(seam) < 0.23
    p.rgb[y, x, :3] = material - 17 * trim[:, None]
    return split is not None


def _sites(homes, hard):
    """Test all original ground centres through the estimated lift, not just centroids."""
    left, top, _, _ = WINDOW
    neighbours = np.zeros_like(hard)
    selected = []
    for k, (g, h) in sorted(homes.items()):
        plan = project(g)
        a, b, c, d = plan.bounds
        y, x = np.mgrid[
            int(np.ceil(b)) : int(np.floor(d)) + 1,
            int(np.ceil(a)) : int(np.floor(c)) + 1,
        ]
        hit = sh.contains_xy(plan, x, y)
        i, j = x[hit] - left, y[hit] - top
        if k not in CORE and k not in MORE:
            for lift in range(int(np.ceil(h * RISE / 2)) + 1):
                neighbours[j - lift, i] = True
            continue
        if not g.is_valid or not 1.7 <= h <= 5 or g.area < 95 or len(i) < 8:
            raise ValueError(f"Recheck Boulder dimensions on row {k}")
        if any(hard[j - t, i].any() for t in range(1 + max(1, round(h * RISE / 2)))):
            raise ValueError(f"Existing Boulder structure or planting on row {k}")
        selected.append((k, g, h))
    return selected, neighbours


def _lamps(base, y, x):
    """Retain the MWLE night pass wherever it rises above the local unlit range."""
    raw = np.memmap(base / "valley.bin", mode="r", dtype="u1")
    if bytes(raw[:4]) != b"MWLE" or tuple(raw[:32].view("<u4")[2:7]) != (
        1536,
        3200,
        5760,
        1664,
        STAMP,
    ):
        raise ValueError("Unmatched Boulder night plate")
    pixel = (y + 1664) * 1536 + x - 3357
    start = 32 + 3 * (1536 * 3200 + 5760 * 1664 + pixel)
    return (raw[start[:, None] + [2, 1, 0]] > [31, 32, 54]).any(axis=1)


def add(layer, survey, root):
    """Append the registered relief and city taps together or neither."""
    relief = getattr(layer, "relief", None)
    if not isinstance(relief, Footprints) or relief.west:
        raise ValueError("Boulder requires the SUN1 relief companion")
    homes, streets, parcel = _survey(root)
    blocked, vegetation, roads, paved, held = _guards(layer, survey, streets)
    selected, neighbours = _sites(homes, blocked | vegetation)
    free = ~(blocked | vegetation | roads | paved | held | neighbours)
    # Also limit the resolved centres. An upward lift and antialiasing
    # can move an edge tap beyond an otherwise fully contained plan.
    left, top, width, height = WINDOW
    y, x = np.ogrid[top : top + height, left : left + width]
    free &= sh.contains_xy(parcel, x, y)
    bands = _bands(root)
    p = Plate((0, 0), WINDOW)
    splits = 0
    for idx, (_, g, h) in enumerate(selected, 1):
        p.group = idx
        splits += _paint(p, g, h, bands)

    # Keep a measurable roof at normal zoom, even next to a signed curb.
    scale = p.scale
    shape = (height, scale, width, scale)
    centre = slice(scale // 2, None, scale)
    count = (p.z >= 0).reshape(shape).sum((1, 3))
    visible = free & (count >= scale * scale / 2)
    hits = np.bincount(p.owner[centre, centre][visible], minlength=len(selected) + 1)[
        1:
    ]
    if hits.min() < 6:
        raise ValueError("Boulder roof obscured")
    # Keep the new material and shadow rows private until both
    # registrations pass. SUN1 samples its 2x2 tiles at grade.
    target = Layer()
    target.relief = patch = Footprints()
    p.owner.fill(0)
    p.group = 0

    def allowed(x, y, h):
        j, i = y - top, x - left
        return free[j, i] & (count[j, i] >= 4) & (h > 0)

    result = p.emit(target, opacity=237, mask=allowed)
    if target.parts[1] or len(target.parts[0]) != 1:
        raise ValueError("Boulder crossed the city seam")
    rows = target.parts[0][0]
    # Clip grade only, keeping Plate.emit's individual receiver flags.
    k = np.array(list(patch.raised), dtype=int)
    u, v = X0 + 2 * (k % NX), Y0 + 2 * (k // NX)
    x, y = u - left, v - top
    # The source road radius is continuous. Test it at the same tile
    # centre as the actual plan. VPM1, signed streets and earlier work
    # remain protected in all four corners, even on mixed tiles.
    clear = ~(blocked | vegetation | paved | held)
    keep = clear[y, x] & clear[y + 1, x] & clear[y, x + 1] & clear[y + 1, x + 1]
    keep &= ~sh.intersects_xy(streets, u + 0.5, v + 0.5)
    for addr in k[~keep].tolist():
        del patch.raised[addr]
    if not patch.raised.keys() <= patch.cover.keys():
        raise ValueError("Boulder caster lost its visible surface")
    for (plan, _), (row, _, _) in zip(p.casters, selected, strict=True):
        if sh.contains_xy(plan, u[keep] + 0.5, v[keep] + 0.5).sum() < 2:
            raise ValueError(f"No clear Boulder caster for row {row}")
    word = rows["key"].astype(int)
    x = LEFT + word // 65536 % 128 * 256 + word % 256
    y = TOP + word // 65536 // 128 * 256 + word // 256 % 256
    lamp = _lamps(Path(survey.sun.filename).parent, y, x)
    rows["night"][lamp] &= 0xFF000000
    receivers = sum(b.bit_count() for b in patch.cover.values())
    relief.raised.update(patch.raised)
    relief.cover.update(patch.cover)
    layer.parts[0].append(rows)
    return {
        "total": result["total"],
        "homes": len(selected),
        "core": len(CORE),
        "extra": len(MORE),
        "splits": splits,
        "square_metres": round(sum(g.area for _, g, _ in selected)),
        "least": int(hits.min()),
        "cast": len(patch.raised),
        "receivers": receivers,
        "tiles": len(patch.raised.keys() | patch.cover.keys()),
        "night_preserved": int(lamp.sum()),
    }
