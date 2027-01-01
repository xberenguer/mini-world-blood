"""Daylight additions west and northwest of St John. EPSG:32611 minus ORIGIN.

ElCamino01/11, USDA NAIP 16 May 2024 at 60 cm, checked against September
2025 overheads. Overture Buildings December 2026 group 8. Street, building
and site controls © OpenStreetMap contributors (ODbL). The colours are
materials only. Preserve all lamp and night channels and let SUN1 cast.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage
from shapely.affinity import translate

from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .blocksun import NX, X0, Y0, Footprints
from .boulderhomes import _pavement
from .layers import Layer, project
from .siteplate import Plate
from .southranch import _free
from .southwest import ORIGIN, box, ink
from .stallion import _lots

# Row, rounded plan area in m². These are distinct strips even where their
# projected edges nearly meet. Do not close the drives at either end.
SHELTERS = {20777: 671, 20778: 278, 20774: 668, 20775: 246}
ALTURA = 21616
# Panel, local water seed E/N and expected connected area in 60 cm samples.
BASINS = {
    "ElCamino01": (
        (8336.9, 6152.6, 94),
        (8339.6, 6080.4, 107),
        (8685.7, 5703.7, 57),
        (9019.0, 5671.5, 114),
        (9048.8, 5488.7, 83),
    ),
    "ElCamino11": ((9444.4, 5721.3, 112), (9463.5, 5764.0, 101)),
}


def _water(rgb, nir, count):
    """Only the connected blue-green, low-NIR return at a reviewed seed."""
    r, g, b = np.asarray(rgb, dtype="i2").transpose(2, 0, 1)
    f = np.asarray(nir, dtype="i2")
    wet = (b > r + 43) & (g > r + 35) & (f < g - 35) & (b > 109) & (g > 101) & (f < 87)
    labels, _ = ndimage.label(ndimage.binary_closing(wet))
    centre = labels[12, 12]
    j, i = np.nonzero(labels == centre)
    if not centre or len(i) != count:
        raise ValueError("Pool registration changed")
    # Union on integer pixel edges before transforming. Keep the small
    # coves, with no spreading into a second return or across a dry deck.
    water = sh.coverage_union_all(sh.box(i, j, i + 1, j + 1))
    if water.geom_type != "Polygon" or water.interiors:
        raise ValueError("Unexpected pool boundary")
    return np.asarray(water.exterior.coords)


def _pools(root):
    specs = ds.panels(root)
    pools = {}
    for name, seeds in BASINS.items():
        spec = specs[name]
        e, n, width, height, step = spec["region"]
        windows = {}
        for x, y, area in seeds:
            i = int((ORIGIN[0] + x - e) / step) - 12
            j = int((n + height * step - ORIGIN[1] - y) / step) - 12
            windows[round(x)] = (i, j, area)
        # Decode one pinned band at a time. Retain just the tiny windows.
        chips = {}
        for band, mode in (("rgb", "RGB"), ("nir", "L")):
            path = ds.checked(root / f"{name}-{band}.png", spec[band])
            with Image.open(path) as image:
                if image.mode != mode or image.size != (width, height) or step != 0.6:
                    raise ValueError("Wrong El Camino imagery")
                for key, (i, j, _) in windows.items():
                    chips[key, band] = image.crop((i, j, i + 25, j + 25))
        for key, (i, j, area) in windows.items():
            ring = _water(chips[key, "rgb"], chips[key, "nir"], area)
            pools[key] = (ring + [i, j]) * [step, -step] + [
                e - ORIGIN[0],
                n + height * step - ORIGIN[1],
            ]
    return pools


def _survey(root):
    plans, guards = {}, {}
    keep = {27525093, 27831075, 484062637}  # parish, ward, helipad
    for name, wanted in (("ElCamino01", SHELTERS), ("ElCamino11", {ALTURA: 841})):
        for group, row, heights, raw in ds.read(root, name + "-overture"):
            if group != 8 or row not in wanted:
                continue
            plan = translate(sh.from_wkb(raw), -ORIGIN[0], -ORIGIN[1])
            if round(plan.area) != wanted[row] or plan.interiors or row in plans:
                raise ValueError("Unregistered church district roof")
            plans[row] = plan, round(heights[1] * 0.55)
        for key, _, tags, points in ds.read(root, name + "-osm"):
            if key in guards or len(points) < 2:
                continue
            polygon = (
                key in keep
                or "building" in tags
                or tags.get("leisure") == "golf_course"
            )
            if not polygon and "highway" not in tags and "railway" not in tags:
                continue
            line = sh.LineString(points)
            a, b, c, d = line.bounds
            if a > 659570 or c < 658280 or b > 3996270 or d < 3995440:
                continue
            if polygon and line.is_ring:
                guards[key] = project(sh.Polygon(line)).buffer(0.3)
            else:
                guards[key] = project(line).buffer(ds.pavement(tags), quad_segs=5)
    if plans.keys() != {*SHELTERS, ALTURA} or not keep <= guards.keys():
        raise ValueError("Incomplete El Camino controls")
    return plans, sh.union_all(list(guards.values()))


def _shelter(p, plan, h):
    # A single half row after rounding. The source heights are estimates,
    # not a clearance survey. An open carport has no facade or paved base.
    if h != 1:
        raise ValueError("Hospital canopy rise changed")
    p.roof(list(plan.exterior.coords), h, ink("d5d9d5"))
    p.casters.append((project(translate(plan, *ORIGIN)), h))


def _tops(plans):
    plan, h = plans[ALTURA]
    if h != 3:
        raise ValueError("Altura rise changed")
    a = Plate(ORIGIN, (-73, 1792, 32, 24), ("altura",), scale=10)
    # Keep all of the stepped returns and separate the two short warm
    # southern eaves from the broad, nearly white membrane.
    a.building(plan, h, ink("cabfac"), ink("b59c80"))
    inside = plan.buffer(-0.55, join_style="mitre")
    a.roof(list(inside.exterior.coords), h, ink("e0ddd3"))
    for g in sh.get_parts(plan.intersection(sh.box(9469, 6211, 9518, 6215))):
        a.roof(list(g.exterior.coords), h, ink("c89170"))
    b = Plate(ORIGIN, (-231, 2126, 42, 32), tuple(map(str, SHELTERS)), scale=10)
    for index, key in enumerate(SHELTERS):
        b.group = index
        _shelter(b, *plans[key])
    return a, b


def _courts(p):
    # Measured slab and slight rotation from ElCamino01. Subsampled
    # markings follow the two sets of doubles lines and service boxes.
    def point(x, y):
        return (8337.7 + x - 0.032 * y, 6116.8 + y + 0.032 * x)

    def clipped(x, y, w, h, cut):
        return [
            point(x + u, y + v)
            for u, v in (
                (-w + cut, -h),
                (w - cut, -h),
                (w, -h + cut),
                (w, h - cut),
                (w - cut, h),
                (-w + cut, h),
                (-w, h - cut),
                (-w, -h + cut),
            )
        ]

    p.roof(clipped(0, 0, 18.4, 18.0, 2.1), 0, ink("738777"))
    stripe = ink("bbc1a4")
    for middle in (-9.0, 9.0):
        doubles = [point(middle + x, y) for x, y in box(-5.48, -11.88, 5.48, 11.88)]
        p.roof(doubles, 0, ink("65805b"))
        p.rim(doubles, 0.48, 0, stripe)
        for sign in (-1, 1):
            x = middle + sign * 4.11
            y = sign * 6.4
            p.band(point(x, -11.88), point(x, 11.88), 0.40, 0, stripe)
            p.band(point(middle - 4.11, y), point(middle + 4.11, y), 0.42, 0, stripe)
        p.band(point(middle, -6.4), point(middle, 6.4), 0.40, 0, stripe)
        p.band(point(middle - 6.2, 0), point(middle + 6.2, 0), 0.53, 0, ink("475747"))
    # Pale decks north and south terminate before the diagonal apartments.
    p.group = 1
    p.roof(clipped(0.3, 38.2, 6.0, 10.6, 1.3), 0, ink("dfcfb2"))
    p.roof(clipped(0.6, -37.0, 5.5, 8.1, 1.5), 0, ink("d5bd99"))


def _ground(pools):
    water = ink("438fa1")
    p = Plate(
        ORIGIN, (-379, 2020, 48, 34), ("tennis", "decks", "north", "south"), scale=12
    )
    _courts(p)
    for i, key in enumerate((8337, 8340), 2):
        p.group = i
        p.roof(pools[key], 0, water)
    yield p
    for key, ring in pools.items():
        if key in (8337, 8340):
            continue
        point = project(translate(sh.Polygon(ring).centroid, *ORIGIN))
        p = Plate(
            ORIGIN,
            (round(point.x) - 6, round(point.y) - 6, 12, 12),
            (f"pool_{key}",),
            scale=12,
        )
        p.roof(ring, 0, water)
        yield p


# SUN1 native extent for the small windows including foreground lot lift.
LEFT, TOP = -383, 1788


def _clearance(layer, survey, plates):
    q = SimpleNamespace(origin=(LEFT, TOP), shape=(390, 460))
    windows = np.zeros(q.shape, bool)
    for p in plates:
        x, y, w, h = p.window
        if (
            x < LEFT
            or y < TOP
            or x + w > LEFT + q.shape[1]
            or y + h + 14 > TOP + q.shape[0]
        ):
            raise ValueError("Church courts outside protected bounds")
        windows[y - TOP : y - TOP + h, x - LEFT : x - LEFT + w] = True
    j, i = np.nonzero(windows)
    x, y = i + LEFT, j + TOP
    roof, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    base = Path(survey.sun.filename).parent
    relief = layer.relief
    reserved = relief.raised.keys() | relief.cover.keys() | relief.removed.keys()
    address = (y - Y0) // 2 * NX + (x - X0) // 2
    day, night = _prior(layer, x, y)
    windows[j, i] = (
        _free(survey, x, y)
        & (roof[j, i] == 0)
        & ~grade[j, i]
        & ~np.isin(address, list(reserved))
        & ~_canopy(base, x, y)
        & ~_pavement(base, x, y)
        & (day == 0)
        & (night == 0)
    )
    return windows


def _clip(patch, clear, guards):
    # A receiver is one projected cell. A caster is a whole 2x2 tile at
    # grade. Do not install a ghost caster when a canopy edge was clipped.
    for k in list(patch.raised):
        x = X0 + k % NX * 2
        y = Y0 + k // NX * 2
        block = clear[y - TOP : y - TOP + 2, x - LEFT : x - LEFT + 2]
        if (
            k not in patch.cover
            or block.shape != (2, 2)
            or not block.all()
            or sh.intersects_xy(guards, x + 0.5, y + 0.5)
        ):
            del patch.raised[k]


def _emit_one(p, target, clear, guards):
    left, top, w, h = p.window
    shape = (h, p.scale, w, p.scale)
    count = (p.z >= 0).reshape(shape).sum((1, 3))
    # Test the final lifted destination as well as the caster at grade.
    # Count even the partly covered water where a deck has the majority.
    y, x = np.nonzero(count >= 0.05 * p.scale**2)
    ok = clear[y + top - TOP, x + left - LEFT] & ~sh.intersects_xy(
        guards, x + left, y + top
    )
    visible = np.zeros((h, w), bool)
    visible[y[ok], x[ok]] = True

    def permitted(x, y, rise):
        return visible[y - top, x - left]

    result = p.emit(target, opacity=237 if p.casters else 225, mask=permitted)
    result.pop("total")
    if "decks" in p.groups:
        for key in ("north", "south"):
            wet = (p.owner == p.groups.index(key)).reshape(shape).sum((1, 3))
            water_cells = int(np.count_nonzero(visible & (wet >= 0.05 * p.scale**2)))
            result["decks"] -= water_cells - result[key]
            result[key] = water_cells
    return result


def _emit(plates, clear, guards):
    target = Layer()
    target.relief = patch = Footprints()
    sh.prepare(guards)
    report = {}
    for p in plates:
        report.update(_emit_one(p, target, clear, guards))
    _clip(patch, clear, guards)
    return target, report


def add(layer, survey, root):
    """Append targeted daytime coatings and merge their SUN1 companion."""
    relief = getattr(layer, "relief", None)
    if not isinstance(relief, Footprints) or relief.west:
        raise ValueError("Church courts require SUN1 relief")
    plans, guards = _survey(root)
    plates = (*_tops(plans), *_ground(_pools(root)))
    clear = _clearance(layer, survey, plates)
    target, report = _emit(plates, clear, guards)
    patch = target.relief
    if target.parts[1]:
        raise ValueError("Unexpected rim coverage")
    layer.parts[0].extend(target.parts[0])
    relief.raised.update(patch.raised)
    relief.cover.update(patch.cover)
    return dict(
        report,
        total=sum(report.values()),
        casters=len(patch.raised),
        receivers=sum(m.bit_count() for m in patch.cover.values()),
    )
