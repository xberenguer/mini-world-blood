"""Detached homes south of Hacienda and in the Oquendo/Patrick blocks.

Metres in EPSG:32611. Overture Buildings 2026-12-16, © OpenStreetMap
contributors (ODbL) and USDA NAIP 2024-05-16. The imagery tests the
outlines and selects a muted roof family. Neither image positions nor
acquisition light are transferred. Heights are source estimates. A home
without a defensible height gets its surveyed plan only, never a caster.
"""

from copy import copy
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image

from .. import east_blocks, east_edges, roof_tones
from . import districts, districtsurvey, westblocks
from .aviation import _canopy, _prior
from .blocksun import X0, Y0, Footprints
from .boulderhomes import _pavement
from .layers import city, paint, project
from .siteplate import Plate
from .stallion import _lots

# (sheet, west, south, east, north). The extra image context is needed
# for the four displaced controls. The two northern strips meet exactly.
NORTH = (
    ("Buffalo", 655750, 3994890, 657000, 3995610),
    ("ElCamino01", 657000, 3994890, 657450, 3995610),
)
SOUTH = (("SpanishWest", 655690, 3993480, 656550, 3994410),)
# Selection bounds, not building plans. Keep the course north of Hacienda,
# Echo Trail Park, the detention basin and the unfinished south lots out.
BLOCKS = (
    (NORTH, ((655830, 3995180, 656550, 3995538), (656570, 3994985, 657360, 3995538))),
    (
        SOUTH,
        (
            (655760, 3993958, 656490, 3994349),
            (655775, 3993550, 656084, 3993939),
            (656084, 3993745, 656187, 3993939),
        ),
    ),
)


def _ownership(name, e, n, spec, owners):
    if name == "ElCamino01":
        return (e >= 657000) & (e < 659100) & (n >= 3994908)
    owned = westblocks.ownership(e, n, spec, owners) > 0
    # Housing has a different seam from the later ground survey. Retain
    # Buffalo's 90 m east collar up to the first ElCamino01 pixel even
    # when CaminoWest owns the underlying ground from 656910. Only these
    # two sheets feed NORTH. The later material pass skips occupied keys.
    if name == "Buffalo":
        owned |= (e >= 656910) & (e < 657000) & (n >= 3994940) & (n < 3995600)
    return owned


def _aerial(root, spec, strip):
    """One-metre four-band control crop. Preserve the exact UTM seam."""
    name, left, bottom, right, top = strip
    x, y, w, h, step = spec["region"]
    box = (
        (left - x) / step,
        h - (top - y) / step,
        (right - x) / step,
        h - (bottom - y) / step,
    )
    if min(box) < 0 or box[2] > w or box[3] > h:
        raise ValueError("West housing crop outside the measured sheet")
    bands = []
    for band, mode in (("rgb", "RGB"), ("nir", "L")):
        path = districtsurvey.checked(root / f"{name}-{band}.png", spec[band])
        with Image.open(path) as src:
            if src.mode != mode or src.size != (w, h):
                raise ValueError("West housing image registration changed")
            size = (right - left, top - bottom)
            bands.append(
                np.asarray(src.resize(size, Image.Resampling.BILINEAR, box=box))
            )
    return np.dstack(bands)


def _verify(image, outlines, left, bottom):
    """Cross-register using other rows. Only the checks follow that offset."""
    key = (0, left, bottom, image.shape[1], image.shape[0])
    local = roof_tones.position(np.asarray(outlines), key, 1.0)
    shifts = roof_tones.alignment(image, local, 1.0)
    if shifts is None:
        raise ValueError("Unconfirmed west housing alignment")
    # Thin gaps between neighboring homes can hide a third wall. For
    # these rows also test whether the measured *interior* colour ends
    # at the perimeter on multiple sides and survives one-pixel shifts.
    rgb, count, valid, scatter, delta = roof_tones.interiors(
        image, roof_tones.unobstructed(image), local, 1.0, shifts
    )
    strength, imbalance = roof_tones.boundaries(image, local, 1.0, shifts, rgb)
    coherent = (
        (count >= 12)
        & (valid.min(axis=1) >= 80)
        & (delta <= 15)
        & (scatter <= 32)
        & (strength >= 35)
        & (imbalance <= 65)
    )
    ok = np.zeros(len(local), bool)
    for shift in np.unique(shifts, axis=0):
        take = (shifts == shift).all(1)
        clear, scores = east_edges.verify(image, local[take], shift)
        # The usual three-wall test. In the closely spaced rows one side
        # often touches another similar roof. Also allow two sustained
        # runs if both contrast and edge support beat the controls.
        run, edge, sides, balance, contrast = scores[:, 0].T
        reference = np.median(scores[:, 1:], axis=1)
        pair = (
            (sides >= 2)
            & (balance < 0.91)
            & (run >= 0.20)
            & (edge >= 0.34)
            & (run >= reference[:, 0] + 0.10)
            & (edge >= reference[:, 1] + 0.10)
            & (contrast >= 35)
            & (contrast >= 1.30 * reference[:, 4])
        )
        contour = (
            coherent[take]
            & (sides >= 1)
            & (edge >= 0.25)
            & (contrast >= 30)
            & (contrast >= 1.15 * reference[:, 4])
        )
        ok[take] = clear & (east_blocks.supported(scores) | pair | contour)
    return ok


def _guards(layer, survey, strips):
    """Immutable obstruction mask, in native cells, including projected spans."""
    _, left, bottom, _, top = strips[0]
    box = project(sh.box(left, bottom, strips[-1][3], top))
    l, t, r, b = np.floor(box.bounds).astype(int)
    y, x = np.mgrid[t - 16 : b + 17, l - 16 : r + 17]
    if not city(x, y).all() or x.min() < -3555:
        raise ValueError("West housing exceeds the registered city")
    q = SimpleNamespace(origin=(l - 16, t - 16), shape=x.shape)
    spans, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    day, night = _prior(layer, x.ravel(), y.ravel())
    q.hard = grade | (spans != 0) | (survey.rise(x, y) != 0)
    q.hard |= ((day != 0) | (night != 0)).reshape(q.shape)
    q.hard |= survey.faces(x.ravel(), y.ravel()).any(1).reshape(q.shape)
    for patch in layer.relief:
        take = (x >= patch.x0) & (x < patch.x0 + 2 * patch.nx)
        if not take.any():
            continue
        u, v = x[take] - patch.x0, y[take] - Y0
        addr = v // 2 * patch.nx + u // 2
        grid = survey.west[0] if patch.west else survey.sun
        start = 33 + (6 * 2688 * 4864 if patch.west else 0)
        opened = grid[start + 2 * addr] & (1 << (u % 2 + 2 * (v % 2)))
        held = patch.raised.keys() | patch.cover.keys() | patch.removed.keys()
        q.hard[take] |= (opened == 0) | np.isin(addr, list(held))
    base = Path(survey.sun.filename).parent
    q.keep = _canopy(base, x, y) | _pavement(base, x, y)
    q.open = np.zeros(q.shape, bool)
    q.bands = np.zeros((*q.shape, 9), "i2")
    q.owner = np.zeros(q.shape, "i4")
    return q


def _sheet(q, root, strip, spec, owners, bounds, plans):
    name, left, bottom, right, top = strip
    frame = sh.box(left, bottom, right, top)
    streets = []
    exclude = []
    for _, _, tags, points in districtsurvey.read(root, name + "-osm", spec.get("osm")):
        if tags.get("highway") in ("residential", "living_street"):
            streets.append(sh.LineString(points))
        if len(points) < 4 or points[0] != points[-1]:
            continue
        if (
            tags.get("landuse") in ("construction", "commercial", "industrial")
            or tags.get("natural") in ("water", "sand")
            or tags.get("leisure") in ("park", "golf_course", "pitch")
            or tags.get("amenity") in ("school", "parking")
            or tags.get("building") in ("roof", "garage", "carport", "shed")
        ):
            exclude.append(sh.Polygon(points))
    roads = sh.STRtree(streets)
    forbidden = sh.STRtree(exclude)
    # Crop only the temporary world lattice. Layout retains its absolute
    # projected origin. Spectrum must still use the full original panel.
    pitch = spec["region"][4]
    region = (
        left,
        bottom,
        round((right - left) / pitch),
        round((top - bottom) / pitch),
        pitch,
    )
    geo = districtsurvey.Geometry(name, dict(spec, region=region))
    geo.layout(root)
    owned = _ownership(name, geo.e, geo.n, spec, owners)
    use = owned & (geo.e >= left) & (geo.e < right) & (geo.n >= bottom) & (geo.n < top)
    geo.visible = use
    blocked = districts.preserve(geo) | geo.aisle[geo.take] | geo.lot[geo.take]
    a, b = q.origin
    idx = (geo.y[use] - b, geo.x[use] - a)
    if q.bands[idx].any():
        raise ValueError("Duplicated west housing sheet")
    q.open[idx] = ~blocked[use]
    # Restrict the nine-sample classifier to the receiver crop, preserving
    # the source image dimensions, pixel centres and checksums.
    taps = copy(geo)
    taps.spec = spec
    taps.x, taps.y, taps.e, taps.n = (v[use] for v in (geo.x, geo.y, geo.e, geo.n))
    q.bands[idx] = taps.spectrum(root).T
    roof = geo.roof[geo.take][use]
    ids = np.zeros(len(geo.size), "i4")
    seq = 0
    for j, k, meta, wkb in districtsurvey.read(
        root, name + "-overture", spec.get("overture")
    ):
        g = sh.from_wkb(wkb)
        if g.area < 12:
            continue
        seq += 1
        ids[seq] = 1 + j * 1000000 + k
        if not g.is_valid or abs(geo.size[seq] - g.area) > 1e-4:
            raise ValueError("Unmatched west housing footprint")
        if (
            not 90 <= g.area <= 345
            or g.geom_type != "Polygon"
            or g.interiors
            or meta[0] not in (None, "house", "detached", "residential")
            or not bounds.covers(g)
            or not frame.covers(g.centroid)
        ):
            continue
        e, n = g.centroid.coords[0]
        if not _ownership(name, np.asarray(e), np.asarray(n), spec, owners):
            continue
        if not len(roads.query(g.centroid, predicate="dwithin", distance=38)) or len(
            forbidden.query(g, predicate="intersects")
        ):
            continue
        rect = g.minimum_rotated_rectangle
        lengths = np.linalg.norm(
            np.diff(np.asarray(rect.exterior.coords), axis=0), axis=1
        )
        if lengths.min() < 6 or lengths.max() > 32 or g.area < 0.66 * rect.area:
            continue
        plans.append(((j, k), g, meta[1], name, int(ids[seq])))
    q.owner[idx] = ids[roof]
    return _aerial(root, spec, strip)


def _tone(samples):
    # Use one interior material, never a spatial brightness gradient.
    r, g, b, ir, green, pool, neutral, warm, clear = samples.T
    neutral_roof = (neutral >= 5) & (np.abs(r - b) <= 18)
    tile = (r >= g - 3) & (r >= b) & ((neutral + warm >= 5) | (r - b >= 25))
    good = (
        (green <= 1)
        & (pool == 0)
        & (clear >= 7)
        & (ir >= 60)
        & (r > 100)
        & (r < 244)
        & (neutral_roof | tile)
    )
    if good.sum() < max(5, 0.60 * len(samples)):
        return None
    rgb = np.median(samples[good, :3], axis=0)
    # Compressed clay / sand / taupe endpoints. Keep neighbouring roofs
    # distinct without importing aerial exposure or mottled shadows.
    base = (166, 144, 124) if rgb[0] - rgb[2] >= 20 else (157, 151, 143)
    tone = 0.65 * rgb + 0.35 * np.array(base)
    limit = (204, 180, 158) if rgb[0] - rgb[2] >= 20 else (182, 178, 173)
    return np.rint(np.clip(tone, (133, 103, 83), limit)).astype(int)


def _height(metres):
    # Many ML values are near zero, including whole residential rows.
    # A rejected value must not borrow a height from its neighbour.
    return 0.55 * metres if metres is not None and 2.5 <= metres <= 9 else 0.0


# Four clearly enclosed blue-grey rooftop inserts. Each has a bright
# roof surround on all sides in the May survey. Keep just the resolved
# outline, without inferring equipment type, height or operation.
# Overture group/row -> EPSG:32611 (west, south, east, north).
INSETS = {
    (5, 5520): (656701, 3995402, 656704, 3995411),
    (5, 5631): (656953, 3995206, 656957, 3995215),
    (5, 6669): (657147, 3995336, 657157, 3995338),
    (5, 4690): (655882, 3994129, 655887, 3994134),
}


def _draw(g, plan, h, tone, key):
    """Resolve wall returns, inset eaves and the plan at the lifted position."""
    left, top, right, bottom = plan.bounds
    x0, y0 = int(np.floor(left)) - 1, int(np.floor(top - h / 2)) - 1
    width = int(np.ceil(right)) - x0 + 2
    height = int(np.ceil(bottom)) - y0 + 2
    plate = Plate((0, 0), (x0, y0, width, height))
    # A narrow edge belongs to the roof itself. No off-site dark stroke.
    edge = (*(tone - 21), 0, 0, 0)
    if h:
        wall = (*np.rint(tone * 0.67 + (13, 12, 10)).astype(int), 0, 0, 0)
        plate.building(g, h, edge, wall)
    else:
        plate.roof(g.exterior.coords, 0, edge)
    for inner in sh.get_parts(g.buffer(-0.77, join_style="mitre")):
        if inner.area > 1:
            plate.roof(inner.exterior.coords, h, (*tone, 0, 0, 0))
    if key in INSETS:
        inset = sh.box(*INSETS[key])
        if not g.contains(inset):
            raise ValueError("West housing inset outside registered outline")
        plate.roof(inset.exterior.coords, h, (91, 96, 101, 0, 0, 0))
    s = plate.scale
    shape = (height, s, width, s)
    area = (plate.z >= 0).reshape(shape).sum((1, 3))
    j, i = np.nonzero(area >= 0.35 * s * s)
    rgb = plate.rgb[:, :, :3].reshape(*shape, 3).sum((1, 3))[j, i]
    color = paint(rgb / area[j, i, None])
    rise = np.rint(plate.z.reshape(shape).max((1, 3))[j, i]).astype(int)
    alpha = np.rint(232 * area[j, i] / (s * s)).astype(int)
    return x0 + i, y0 + j, color, alpha, rise


def _caster(q, target, plan, h):
    """The caster occupies grade, while the receiver flags follow the image."""
    patch = Footprints(west=target.west)
    patch.solid(plan, h)
    addr = np.asarray(list(patch.raised), dtype=int)
    i = target.x0 + 2 * (addr % target.nx) - q.origin[0]
    j = Y0 + 2 * (addr // target.nx) - q.origin[1]
    clear = q.free[j, i] & q.free[j + 1, i] & q.free[j, i + 1] & q.free[j + 1, i + 1]
    return {k: patch.raised[k] for k in addr[clear].tolist()}


def _join(q, plans):
    """Carry the full signed ring through the old centroid-clipped extract.

    Buffalo rows 5/{6577,6581,6609,6613,6635} extend east of 657000
    without a matching ElCamino01 record. Only fill unclaimed ownership
    at true interior centres. Neither the underlying guards nor the
    spectral samples from that side of the join may be replaced.
    """
    for _, g, _, _, owner in plans:
        if not g.bounds[0] < 657000 < g.bounds[2]:
            continue
        j, i = _interior(q, project(g))
        empty = q.owner[j, i] == 0
        q.owner[j[empty], i[empty]] = owner


def _interior(q, plan):
    a, b, c, d = plan.bounds
    y, x = np.mgrid[
        int(np.ceil(b)) : int(np.floor(d)) + 1, int(np.ceil(a)) : int(np.floor(c)) + 1
    ]
    hit = sh.contains_xy(plan, x, y)
    return y[hit] - q.origin[1], x[hit] - q.origin[0]


def _house(q, home, patches):
    key, g, metres, _, owner = home
    plan = project(g)
    a, _, c, _ = plan.bounds
    j, i = _interior(q, plan)
    if len(i) < 8 or (q.owner[j, i] != owner).any():
        return "conflict"
    h = _height(metres)
    # Reject a partially represented house as a whole. Guard its entire
    # sweep, not just its centroid or the final top plane.
    if any(q.hard[j - t, i].any() for t in range(1 + int(np.ceil(h / 2)))):
        return "present"
    if q.free[j, i].mean() < 0.76:
        return "protected"
    tone = _tone(q.bands[j, i])
    if tone is None:
        return "material"
    x, y, color, alpha, z = _draw(g, plan, h, tone, key)
    i, j = x - q.origin[0], y - q.origin[1]
    keep = (
        q.free[j, i] & ~q.used[j, i] & ((q.owner[j, i] == owner) | (q.owner[j, i] == 0))
    )
    if keep.sum() < 7 or keep.mean() < 0.70:
        return "protected"
    if h:
        if a < X0 <= c or (x[keep].min() < X0 <= x[keep].max()):
            return "seam"
        target = patches[0 if a < X0 else 1]
        cast = _caster(q, target, plan, h)
        if not cast or max(z[keep]) == 0:
            return "protected"
        if target.raised.keys() & cast.keys():
            return "conflict"
        target.raised.update(cast)
        lifted = keep & (z > 0) & (alpha >= 100)
        target.receivers(x[lifted], y[lifted])
    q.used[j[keep], i[keep]] = True
    q.records.append((x[keep], y[keep], color[keep], alpha[keep], z[keep]))
    return "raised" if h else "plan"


def _block(layer, survey, root, specs, owners, strips, areas, patches):
    q = _guards(layer, survey, strips)
    bounds = sh.union_all([sh.box(*rectangle) for rectangle in areas])
    plans, crops = [], []
    for strip in strips:
        name = strip[0]
        folder = root / "older" if name == "ElCamino01" else root
        crops.append(_sheet(q, folder, strip, specs[name], owners, bounds, plans))
    if len({p[0] for p in plans}) != len(plans):
        raise ValueError("Repeated west housing footprint")
    _join(q, plans)
    verified = _verify(np.hstack(crops), [v[1] for v in plans], *strips[0][1:3])
    q.free = q.open & ~q.keep & ~q.hard
    q.used = np.zeros(q.shape, bool)
    q.records = []
    counts = {}
    for home, supported in zip(plans, verified, strict=True):
        name = home[3]
        tally = counts.setdefault(name, {"raised": 0, "plan": 0})
        result = _house(q, home, patches) if supported else "aerial"
        tally[result] = tally.get(result, 0) + 1
    return counts, q.records


def add(layer, survey, root):
    """Run after earlier registered artwork and before the ground survey."""
    west, relief = layer.relief
    if not (
        isinstance(west, Footprints)
        and west.west
        and isinstance(relief, Footprints)
        and not relief.west
    ):
        raise ValueError("West homes need the west and SUN1 relief pair")
    specs, owners = westblocks.sheets()
    specs["ElCamino01"] = districtsurvey.panels(root / "older")["ElCamino01"]
    patches = (Footprints(west=True), Footprints())
    rows, panels = [], {}
    for strips, areas in BLOCKS:
        counts, parts = _block(
            layer, survey, root, specs, owners, strips, areas, patches
        )
        panels.update(counts)
        rows.extend(parts)
    total = 0
    if rows:
        x, y, color, alpha, z = (np.concatenate(v) for v in zip(*rows, strict=True))
        if not city(x, y).all() or len(np.unique(y * 16384 + x)) != len(x):
            raise ValueError("Ambiguous west housing receiver")
        total = layer.add(x, y, color, 0, alpha, z)
        for prior, new in zip((west, relief), patches, strict=True):
            prior.raised.update(new.raised)
            prior.cover.update(new.cover)
    return {
        "total": total,
        "panels": panels,
        "homes": sum(d["raised"] + d["plan"] for d in panels.values()),
        "raised": sum(d["raised"] for d in panels.values()),
        "cast": sum(len(p.raised) for p in patches),
        "receivers": sum(v.bit_count() for p in patches for v in p.cover.values()),
    }
