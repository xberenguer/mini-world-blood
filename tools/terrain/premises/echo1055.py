"""Echo 1055, southeast of East Tropicana and Wilbur. Metres in UTM 11N.

Overture Buildings 2026-12-16, © OpenStreetMap contributors (ODbL).
USDA NAIP 126219, 2024-05-16. USGS NV_ClarkCo_2_B22 above local grade.
Aptus and R&O Construction confirm two courts above parking. Survey
colours describe materials only. No captured shadows, lights or vehicles.
"""

import gzip
import itertools
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import districtsurvey as ds
from .aviation import _canopy, _empty, _panels, _prior
from .blocksun import NX, X0, Y0, Footprints
from .boulderhomes import _pavement
from .citygaps import border
from .layers import LEFT, STAMP, TOP, Layer, color, project
from .siteplate import Plate
from .southwest import box, ink
from .stallion import _lots

ORIGIN = (667300, 3996600)
WINDOW = (2012, 244, 70, 66)
PINS = {
    "Harmon-overture.jsonl.gz": "a5faf1455fd05fb36cbfe586d3511282098d0c9e576007267e820d9599a88000",
    "Harmon-osm.jsonl.gz": "3e3f8790e7cd8b326cfd5c9a4f848bf77dddf6f47d4c37b8aeca99214e26121a",
}
# Median of 5,478 occupied laser cells at least 2 m inside. The independent
# deck medians are both 5 m. Heights are absolute above grade.
ROOF = 18.8 * 0.55
DECK = 5.0 * 0.55


def _read(root, name):
    path = root / ("Harmon-" + name + ".jsonl.gz")
    with gzip.open(ds.checked(path, PINS[path.name]), "rt") as stream:
        for line in stream:
            yield json.loads(line)


def _survey(root):
    extent = sh.box(667270, 3996580, 667500, 3996780)
    sh.prepare(extent)
    building = parcel = None
    others, roads = [], []
    for group, key, meta, wkb in _read(root, "overture"):
        geom = sh.from_wkb(wkb)
        if (group, key) == (14, 16624):
            building = geom
        elif sh.intersects(extent, geom):
            others.append((project(geom), meta[1]))
    for key, _, tags, pts in _read(root, "osm"):
        if key == 848565245:
            parcel = sh.Polygon(pts)
        if len(pts) < 2 or not ("highway" in tags or "railway" in tags):
            continue
        line = sh.LineString(pts)
        if sh.intersects(extent, line):
            roads.append(project(line).buffer(ds.pavement(tags) + 0.14))
    if (
        building is None
        or parcel is None
        or not parcel.contains(building)
        or building.geom_type != "Polygon"
        or not building.is_valid
        or round(building.area) != 6167
        or len(building.interiors) != 2
        or not roads
        or not others
    ):
        raise ValueError("Different Echo 1055 registration")
    return translate(building, -ORIGIN[0], -ORIGIN[1]), others, sh.union_all(roads)


def _plate(building):
    p = Plate(ORIGIN, WINDOW, ("podium", "pool", "green", "walk", "upper"))
    p.building(
        sh.Polygon(building.exterior),
        DECK,
        ink("c3a989", "262433"),
        ink("80756a", "191b2a"),
    )
    # West deck, the rectangular basin and L-shaped green area below it.
    p.roof(box(48, 86, 70, 99), DECK, ink("d3c9b2", "292a39"))
    p.group = 1
    p.roof(box(54.5, 88.5, 65, 94.5), DECK, ink("64afb6", "1c2b38"))
    p.group = 2
    p.roof(
        [(52, 60), (74, 60), (74, 75), (67, 75), (67, 68), (52, 68)],
        DECK,
        ink("536841", "182324"),
    )
    # The smaller court has pale, curving paving between sandy beds.
    p.group = 3
    path = [
        (105, 100),
        (109, 96),
        (116, 87),
        (116, 80),
        (111, 73),
        (109, 67),
        (106, 58),
    ]
    for a, b in itertools.pairwise(path):
        p.band(a, b, 3.5, DECK, ink("d7cbb1", "292837"))

    p.group = 4
    p.building(
        building, ROOF, ink("d9d9d2", "303240"), ink("afa294", "222432"), lo=DECK
    )
    border(p, building, ROOF, 0.95, ink("b9b6aa", "292b38"))
    # Shallow tonal breaks at visible groups of rooftop fittings.
    # Keep them flush with the membrane and inside the original shell.
    for x, y in (
        (33, 115),
        (42, 115),
        (50, 115),
        (58, 115),
        (72, 109),
        (80, 115),
        (86, 115),
        (94, 115),
        (109, 110),
        (134, 116),
        (28, 99),
        (34, 92),
        (29, 81),
        (28, 68),
        (36, 65),
        (96, 104),
        (91, 101),
        (95, 86),
        (93, 83),
        (93, 77),
        (96, 59),
        (138, 108),
        (134, 102),
        (139, 88),
        (135, 80),
        (137, 61),
        (42, 49),
        (53, 50),
        (59, 50),
        (77, 50),
        (85, 50),
        (114, 50),
    ):
        p.roof(box(x - 1.1, y - 1.6, x + 1.1, y + 1.6), ROOF, ink("acaea8", "272837"))
    return p


def _guards(layer, survey, others, roads):
    """Check the native surface and the foreground before adding any faces."""
    left, top, width, height = WINDOW
    y, x = np.mgrid[top : top + height, left : left + width]
    a, b = x.ravel(), y.ravel()
    base = Path(survey.sun.filename).parent
    q = SimpleNamespace(origin=(left, top), shape=x.shape)
    surface, grade = _lots(survey, q, np.zeros(x.shape, "u1"))
    day, night = _prior(layer, a, b)
    u, v = x - X0, y - Y0
    addr = v // 2 * NX + u // 2
    opened = survey.sun[33 + 2 * addr] & (1 << (u % 2 + 2 * (v % 2)))
    relief = layer.relief
    held = relief.raised.keys() | relief.cover.keys() | relief.removed.keys()
    free = (surface == 0) & ~grade & (opened != 0) & ~np.isin(addr, list(held))
    free &= (survey.rise(x, y) == 0) & ~survey.faces(a, b).any(1).reshape(x.shape)
    free &= ((day | night) == 0).reshape(x.shape)
    free &= _empty(_panels(base), a, b).reshape(x.shape)
    free &= ~(_canopy(base, x, y) | _pavement(base, x, y))
    sh.prepare(roads)
    cells = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
    free &= ~sh.intersects(roads, cells)
    # Keep the detached cover south of the service drive and neighbouring
    # roofs at every projected elevation, not just their ground address.
    for plan, metres in others:
        sh.prepare(plan)
        j, i = np.nonzero(sh.intersects(plan, cells))
        for shift in range(1 + int(np.ceil((metres or 5) * 0.55 / 2))):
            take = j >= shift
            free[j[take] - shift, i[take]] = False
    return free


def _night(base, x, y):
    """Leave the existing light field intact above the local ambient range."""
    raw = np.memmap(base / "south.bin", mode="r", dtype="u1")
    if (
        bytes(raw[:4]) != b"MWLV"
        or tuple(raw[:32].view("<u4")[1:5]) != (1, 3456, 1536, STAMP)
        or len(raw) != 32 + 8 * 3456 * 1536
    ):
        raise ValueError("Wrong Echo 1055 exposure grid")
    at = 3456 * (1536 + y) + x + 99
    rgb = color(raw[32:].view("<u4")[at] & 0xFFFFFF)
    return (rgb > [39, 37, 56]).any(1)


def add(layer, survey, root):
    """Stage materials and their SUN1 companion together."""
    relief = getattr(layer, "relief", None)
    if not isinstance(relief, Footprints) or relief.west:
        raise ValueError("Echo 1055 requires city SUN1 relief")
    building, others, roads = _survey(root)
    free = _guards(layer, survey, others, roads)
    p = _plate(building)
    left, top, width, height = WINDOW
    cover = (p.z >= 0).reshape(height, p.scale, width, p.scale).sum((1, 3))

    def allow(x, y, h):
        j, i = y - top, x - left
        return free[j, i] & (h > 0) & (cover[j, i] >= 4)

    target = Layer()
    target.relief = patch = Footprints()
    report = p.emit(target, opacity=236, mask=allow)
    if target.parts[1] or len(target.parts[0]) != 1 or not report["upper"]:
        raise ValueError("Echo 1055 has no clear upper plan")
    # Each solar caster represents a 2x2 tile at grade. Never raise a
    # shared tile or leave a detached caster on a clipped face.
    keys = np.array(list(patch.raised), dtype=int)
    i = X0 + 2 * (keys % NX) - left
    j = Y0 + 2 * (keys // NX) - top
    keep = free[j, i] & free[j, i + 1] & free[j + 1, i] & free[j + 1, i + 1]
    for k in keys[~keep].tolist():
        del patch.raised[k]
    for k in patch.raised.keys() - patch.cover.keys():
        del patch.raised[k]
    if set(patch.raised.values()) != {round(DECK), round(ROOF)}:
        raise ValueError("Lost Echo 1055 deck or roof relief")

    rows = target.parts[0][0]
    key = rows["key"].astype(int)
    x = LEFT + key // 65536 % 128 * 256 + key % 256
    y = TOP + key // 65536 // 128 * 256 + key // 256 % 256
    lit = _night(Path(survey.sun.filename).parent, x, y)
    rows["night"][lit] &= 0xFF000000
    layer.parts[0].append(rows)
    relief.raised.update(patch.raised)
    relief.cover.update(patch.cover)
    return dict(
        report,
        cast=len(patch.raised),
        receivers=sum(b.bit_count() for b in patch.cover.values()),
        night_preserved=int(lit.sum()),
    )
