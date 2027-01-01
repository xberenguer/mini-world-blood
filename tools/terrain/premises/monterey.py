"""Daylight finishes on existing International Villas and Monterey Grand Manor roofs.

Clark County subdivision check, © OpenStreetMap contributors (ODbL),
Overture Buildings December 2026, NAIP 126219 on 16 May 2024 and
NV_ClarkCo_2_B22 heights. UTM 11N metres. Reuse the actual SUN1 grade,
apertures, projection and lights. No extrusion or shadow in this pass.
"""

import gzip
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _empty, _panels, _prior
from .boulderhomes import _pavement
from .layers import LEFT, Layer, project
from .siteplate import Plate
from .stallion import _lots

PINS = {
    "Harmon-overture.jsonl.gz": "a5faf1455fd05fb36cbfe586d3511282098d0c9e576007267e820d9599a88000",
    "Harmon-osm.jsonl.gz": "3e3f8790e7cd8b326cfd5c9a4f848bf77dddf6f47d4c37b8aeca99214e26121a",
    "h0-rgb.png": "eccf8c3793de87dc21981bdd2a15aaa3726cccc4e90be95b131d6cc16817ff62",
    "h0-nir.png": "b3a94d83b52d31c6249fe8fb53c9317d79e65e933a089e3ea7c74dd280be6c37",
    "h0-z.npy": "2939e6b5bd77ac2d76b41e885d2325fb9c2cf3c715dec9bde6a06a7dadb60563",
}
MANOR = set(range(604325571, 604325606))
VILLAS = {
    *range(791233205, 791233223),
    *range(791364973, 791364991),
    *range(1243659028, 1243659052),
    *range(1243659179, 1243659187),
    1268662447,
    1268662448,
}
WINDOW = (1280, 430, 204, 164)
CROP = (1150, 955, 2023, 1365)


def _read(root, name):
    with gzip.open(ds.checked(root / name, PINS[name]), "rt") as f:
        for line in f:
            yield json.loads(line)


def _survey(root):
    area = sh.box(665280, 3997090, 665775, 3997310)
    found = {}
    guards = []
    pad = None
    for key, _, tags, points in _read(root, "Harmon-osm.jsonl.gz"):
        if key in MANOR or key in VILLAS:
            g = sh.Polygon(points)
            if (
                tags.get("building") not in ("yes", "residential")
                or not g.is_valid
                or not area.contains(g)
            ):
                raise ValueError(f"Recheck Harmon plan {key}")
            found[key] = g
        elif key == 1251379057:
            pad = sh.Polygon(points)
            guards.append(project(pad))
        elif key == 1416399098:
            guards.append(project(sh.Polygon(points)))
        elif "highway" in tags and len(points) >= 2:
            line = sh.LineString(points)
            if line.intersects(area):
                guards.append(project(line).buffer(ds.pavement(tags) + 0.14))
    if (
        set(found) != (MANOR | VILLAS)
        or pad is None
        or any(pad.intersects(g) for g in found.values())
    ):
        raise ValueError("Recheck housing boundary at the Kelch earthworks")
    # The county identifies the subdivisions. The two building extracts
    # share some outlines, so use their overlap only as registration.
    shapes = []
    for group, _, _, wkb in _read(root, "Harmon-overture.jsonl.gz"):
        if group == 14:
            g = sh.from_wkb(wkb)
            if area.contains(g.centroid):
                shapes.append(g)
    other = sh.union_all(shapes)
    if any(g.intersection(other).area < 0.75 * g.area for g in found.values()):
        raise ValueError("Harmon footprint mismatch")

    def band(name):
        with Image.open(ds.checked(root / name, PINS[name])) as im:
            if im.size != (2500, 2520):
                raise ValueError("Wrong Harmon aerial registration")
            return np.array(im.crop(CROP), dtype="i2")

    path = ds.checked(root / "h0-z.npy", PINS["h0-z.npy"])
    z = np.load(path, mmap_mode="r", allow_pickle=False)
    if z.shape != (2520, 2500) or z.dtype != np.dtype("<i2"):
        raise ValueError("Wrong Harmon laser grid")
    # B22 rows increase northwards and store decimetres, unlike NAIP.
    return (
        found,
        sh.union_all(guards),
        (band("h0-rgb.png"), band("h0-nir.png"), z[::-1]),
    )


def _finish(g, bands):
    rgb, ir, z = bands
    a, b, c, d = g.bounds
    j, i = np.mgrid[
        int((3997896 - d) / 0.6) : int((3997896 - b) / 0.6) + 1,
        int((a - 664572) / 0.6) : int((c - 664572) / 0.6) + 1,
    ]
    e = 664572 + 0.6 * (i + 0.5)
    n = 3997896 - 0.6 * (j + 0.5)
    inside = sh.contains_xy(g.buffer(-1), e, n)
    j, i = j[inside], i[inside]
    taps = j - CROP[1], i - CROP[0]
    sample = rgb[taps]
    r = sample[:, 0]
    f = ir[taps]
    h = z[j, i]
    good = (h > 21) & (h < 98) & (r >= 90) & ((f - r) * 100 < 22 * (f + r))
    if good.sum() < 110 or not 50 <= np.median(h[good]) <= 75:
        raise ValueError("Unconfirmed residential roof")
    tones = sample[good]
    # A dark warm surround with a pale centre is characteristic of two
    # diagonal groups. Measure the share, never trace individual shadows.
    warm = (tones[:, 0] - tones[:, 2] > 21) & (tones[:, 0] < 177)
    fraction = warm.mean()
    if fraction > 0.28:
        trim = np.median(tones[warm], axis=0) * 0.48 + np.array([148, 117, 95]) * 0.52
        inner = (
            np.median(tones[~warm], axis=0) * 0.62 + np.array([197, 186, 171]) * 0.38
        )
        width = 1.6 + 1.6 * fraction
    else:
        inner = 0.60 * np.median(tones, axis=0) + 0.40 * np.array([185, 176, 160])
        trim = inner - [28, 29, 29]
        width = 0.88
    return np.rint([inner, trim]).astype(int), width


def _draw(p, plan, h, palette, width):
    roof, trim = palette
    p.roof(list(plan.exterior.coords), h, (*roof, 0, 0, 0))
    # Keep every notch of the actual plan, including the stepped
    # returns around Grand Drive. Use a narrow lip inside the cap.
    left, top, _, _ = WINDOW
    scale = p.scale
    a, b, c, d = project(plan).bounds
    x0, y0 = np.floor(
        [(a - left + 0.5) * scale, (b - top + 0.5 - h / 2) * scale]
    ).astype(int)
    x1, y1 = np.ceil(
        [(c - left + 0.5) * scale, (d - top + 0.5 - h / 2) * scale]
    ).astype(int)
    y, x = np.nonzero(p.owner[y0:y1, x0:x1] == p.group)
    x += x0
    y += y0
    e, n = utm(left - 0.5 + (x + 0.5) / scale, top - 0.5 + (y + 0.5) / scale + h / 2)
    dist = sh.distance(plan.exterior, sh.points(e, n))
    ink = np.where((dist < width)[:, None], trim, roof)
    ink += np.where(abs(dist - width) < 0.24, 10, 0)[:, None]
    p.rgb[y, x, :3] = ink


def _open(layer, survey, roads):
    base = Path(survey.sun.filename).parent
    left, top, width, height = WINDOW
    y, x = np.mgrid[top : top + height, left : left + width]
    q = SimpleNamespace(origin=(left, top), shape=x.shape)
    surface, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    day, night = _prior(layer, x.ravel(), y.ravel())
    free = (surface == 0) & ~grade & ((day | night) == 0).reshape(q.shape)
    # The eastern 100 columns of the original Strip margin already have
    # individual trees, courtyards and some bright roof accents. Accept
    # only their light warm surfaces. This also excludes every leaf_paint
    # colour used by the seasonal foliage pass.
    path = ds.checked(
        base / "margins.png",
        "0a05fd523880cadafe087c2fa8aec0916bc85cc68c9443256c09a885fec861ae",
    )
    with Image.open(path) as old:
        r, g, b = np.asarray(
            old.crop((1180, top, 1280, top + height)).convert("RGB"), dtype="i2"
        ).transpose(2, 0, 1)
    free[:, :100] &= (
        (r >= 140) & (g >= 108) & (r >= g + 4) & (r >= b + 8) & (g + 6 >= b) & (r < 247)
    )
    free &= ~_canopy(base, x, y) & ~_pavement(base, x, y)
    free &= ~sh.intersects_xy(roads, x, y)
    free &= _empty(_panels(base), x.ravel(), y.ravel()).reshape(q.shape)
    # We are recoating existing roofs. RFS1 is the surface to match,
    # with four independent heights per tap. Never paint a wall (255).
    faces = survey.faces(x.ravel(), y.ravel()).reshape(*q.shape, 4)
    # Require a blocked ground aperture at the existing projected
    # surface. Never convert an open pavement tap to a roof.
    u, v = x + 867, y + 1664
    mask = survey.sun[33 + 2 * (v // 2 * 2880 + u // 2)]
    free &= (mask & (1 << (u % 2 + 2 * (v % 2)))) == 0
    return free, survey.rise(x, y), faces


def add(layer, survey, root):
    """Day exposure only. Keep the original lights and relief in both lenses.

    The native east wing is columns 99..198 in the 199-wide margin.
    Apply .Survey on its cache refresh after leaf_exposure. World x >=
    1380 already follows the ordinary regional material path.
    """
    homes, roads, bands = _survey(root)
    free, rise, faces = _open(layer, survey, roads)
    left, top, width, height = WINDOW
    p = Plate((0, 0), WINDOW)
    owners = sorted(homes)
    surrounds = 0
    for idx, key in enumerate(owners, 1):
        g = homes[key]
        plan = project(g)
        a, b, c, d = plan.bounds
        y, x = np.mgrid[int(b) : int(d) + 1, int(a) : int(c) + 1]
        inside = sh.contains_xy(plan, x, y)
        values = rise[y[inside] - top, x[inside] - left]
        h = int(np.median(values))
        if not 2 <= h <= 5 or (values == h).mean() < 0.7:
            raise ValueError(f"Recheck SUN1 geometry on {key}")
        colors, lip = _finish(g, bands)
        p.group = idx
        _draw(p, g, h, colors, lip)
        surrounds += lip > 1

    s = p.scale
    shape = (height, s, width, s)
    occupied = (p.z >= 0).reshape(shape).sum((1, 3))
    h = p.z.reshape(shape).max((1, 3)).astype(int).clip(min=0)
    y, x = np.indices(free.shape)
    # At odd half steps the surface straddles two original rows.
    supported = (rise[(y + h // 2).clip(max=height - 1), x] == h) | (
        rise[(y + (h + 1) // 2).clip(max=height - 1), x] == h
    )
    registered = (faces == h[:, :, None]).all(axis=2)
    keep = free & supported & registered & (occupied >= s * s * 0.42)
    centre = p.owner[s // 2 :: s, s // 2 :: s]
    hits = np.bincount(centre[keep], minlength=len(homes) + 1)[1:]
    if hits.min() < 4:
        raise ValueError(f"Recheck exposed roofs at {owners[hits.argmin()]}")
    target = Layer()
    p.owner.fill(0)
    p.group = 0
    result = p.emit(target, opacity=222, mask=lambda x, y, h: keep[y - top, x - left])
    if target.parts[1] or len(target.parts[0]) != 1:
        raise ValueError("Unexpected Harmon sheet")
    rows = target.parts[0][0]
    # Keep more of the illustration's texture in the original wing.
    key = rows["key"].astype(int)
    wing = LEFT + key // 65536 % 128 * 256 + key % 256 < 1380
    color = rows["day"][wing]
    rows["day"][wing] = (color & 0xFFFFFF) | ((((color >> 24) * 7 + 5) // 10) << 24)
    layer.parts[0].append(rows)
    return {
        "homes": len(homes),
        "villas": len(VILLAS),
        "manor": len(MANOR),
        "surrounds": int(surrounds),
        "samples": result["total"],
        "least": int(hits.min()),
        "east_wing": int(wing.sum()),
    }
