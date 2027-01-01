"""Register two replaced KLAS profiles, without modifying the base survey.

Use the checked south_district inputs (survey3) as root. The optional
premises pass only neutralises verified, displaced warehouse tints. Blood
owns the silhouettes, night preservation, receivers and solar elevations.

Recheck the native span table with
python -B -m tools.terrain.premises.airporteast SOURCE SURVEY3 --check
or omit --check to emit the table on stdout. No destination is opened.

© OpenStreetMap contributors (ODbL), ways 172577663, 296778998, 1382413811,
309496280. USGS Clark B22 returns and 2024-05-16 NAIP 126219. The 2025
overhead confirms the footprints. Coordinates in metres from UTM 11N
(650000,3990000). The 10 m December 2026 observations cannot fix edges.
"""

import argparse
import json
from pathlib import Path

import google_crc32c
import numpy as np
import shapely as sh

from ..south_district import grid
from .aviation import _empty, _panels, _prior
from .layers import Survey, project
from .southwest import ORIGIN

STORE = 172577663
INN = 296778998
# Windows aligned to SUN1. Positions are world cells, elevations half-samples.
SITES = {STORE: (2073, 622, 44, 32, 3, 3), INN: (1843, 404, 32, 28, 10, 5)}
# West and east B22 edges sampled in 10 m strips. Preserve the small NE notch.
FITTED = [
    (16532.5, 5653),
    (16534.9, 5554),
    (16579, 5555),
    (16577.5, 5644.5),
    (16571.8, 5644.5),
    (16571.8, 5654),
]


def _stamp(words):
    h = 14695981039346656037
    for v in words.ravel().tolist():
        h = ((h ^ v) * 1099511628211) & ((1 << 64) - 1)
    return h


def _spans(mask, flag):
    # One byte each for first, exclusive end, row and material bit.
    spans = []
    for y, row in enumerate(mask):
        edges = np.flatnonzero(np.diff(np.r_[False, row, False]))
        spans.extend(
            (flag << 24) + (y << 16) + (int(b) << 8) + int(a)
            for a, b in edges.reshape(-1, 2)
        )
    return spans


def _project(mask, h):
    # Project the full column, including all-wall words omitted from RFS1.
    out = np.zeros_like(mask, dtype="u1")
    for j in range(h + 1):
        view = out[: len(mask) - j]
        view[mask[j:]] = 255 if j < h else h
    return out


def _cells(a):
    h, w = a.shape
    return a.reshape(h // 2, 2, w // 2, 2).transpose(0, 2, 1, 3).reshape(-1, 4)


def _tile(a):
    h, w = a.shape
    return a.reshape(h // 4, 4, w // 4, 4).max((1, 3)).ravel()


def _height(root, way, outline):
    name = "terminal" if way == STORE else "forecourt"
    _, x0, y0, _, _ = grid.AREAS[name]
    a, b, c, d = np.rint((np.array(outline.bounds) - [x0, y0, x0, y0]) / 0.60).astype(
        int
    )
    z = np.load(grid.verified(root / (name + "-z.npy")), mmap_mode="r")[b:d, a:c]
    y, x = np.mgrid[b:d, a:c]
    inside = sh.contains_xy(
        outline.buffer(-3), x0 + (x + 0.5) * 0.60, y0 + (y + 0.5) * 0.60
    )
    # The local height product stores tenths of a metre, zero for no return.
    m = float(np.median(z[inside & (z > 0)])) * 0.1
    if (
        abs(m - (5.7 if way == STORE else 8.4)) > 0.21
        or round(0.55 * m) != SITES[way][5]
    ):
        raise ValueError(f"Stale airport roof elevation for {way}: {m}")
    return round(m, 1)


def _site(way, ways, survey, panels, root):
    left, top, w, h, old_h, new_h = SITES[way]
    y, x = np.mgrid[top : top + h, left : left + w].reshape(2, -1)
    v, u = np.mgrid[: 2 * h, : 2 * w]
    px, py = left + u * 0.5 - 0.25, top + v * 0.5 - 0.25

    def inside(outline):
        return sh.contains_xy(project(outline), px, py)

    previous = sh.Polygon(ways[str(way)][1])
    outline = sh.Polygon(np.asarray(FITTED) + ORIGIN) if way == STORE else previous
    old = inside(previous)
    new = inside(outline)
    porch = inside(sh.Polygon(ways["1382413811"][1]))
    water = inside(sh.Polygon(ways["309496280"][1]))
    # Two pale membrane finishes, including the small brighter rectangle
    # on the east of the connector. Do not put a box or a light on it.
    pale = new & inside(sh.box(666661, 3996606, 666667.5, 3996614))
    spans = (
        _spans(old, 1) + _spans(new, 2)
        if way == STORE
        else _spans(old, 3) + _spans(porch, 4) + _spans(water, 8) + _spans(pale, 16)
    )
    a, b, door = _project(old, old_h), _project(new, new_h), _project(porch, 5)
    # Re-expose the mapped drives where the old elevated silhouette
    # obscured them. Match maproads.road_brush at the same quarter taps.
    # No widening, markings or changes to any of the approach roads.
    lanes = (946225797,) if way == STORE else (296779000, 296779001, 296779002)
    lines = []
    for key in lanes:
        tags, points, _ = ways[str(key)]
        if tags.get("highway") != "service" or "width" in tags:
            raise ValueError("Changed airport service lane")
        lines.append(project(sh.LineString(points)))
    distance = sh.distance(sh.union_all(lines), sh.points(px, py))
    pavement = distance <= 0.5 * (5 * 0.323)
    curb = (distance <= 0.5 * (5 * 0.323 + 0.5)) & ~pavement
    if ((pavement | curb) & (new | porch | water)).any():
        raise ValueError("Airport fit obstructs a service lane")
    clearing = _cells(a != 0).any(1).reshape(h, w).repeat(2, 0).repeat(2, 1)
    visible = clearing & (b == 0) & (door == 0)
    spans += _spans(visible & pavement, 32) + _spans(visible & curb, 64)
    if way == INN:
        # Exclude the planted north margin. The deck follows the walled
        # inner court on NAIP, not a guessed ring around the water.
        deck = inside(sh.box(666644, 3996619, 666659, 3996630))
        spans += _spans(visible & deck & ~water, 128)
    old_face = _cells(np.where(door, door, a))
    new_face = _cells(np.where(door, door, b))
    touched = _cells((a != 0) | (b != 0) | water).any(1)
    # Preserve the entrance, including the two mixed cells where a former
    # hotel wall and its adjoining canopy now meet at the same elevation.
    edit = touched & (~_cells(door != 0).any(1) | (old_face != new_face).any(1))
    expected = old_face.copy()
    expected[(expected == 255).all(1)] = 0
    before = survey.faces(x, y)
    if not np.array_equal(before[touched], expected[touched]):
        raise ValueError("Old airport roof or canopy no longer matches")
    i = (y + 1664) // 2 * 2880 + (x + 867) // 2
    flag = 1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2))
    opened = survey.sun[33 + 2 * i] & flag != 0
    if np.any((opened == old_face.any(1)) & touched):
        raise ValueError("Changed airport ground aperture")
    ground = _tile(old | new)
    owned = ground.repeat(4).reshape(h // 2, w // 2, 2, 2).transpose(0, 2, 1, 3).ravel()
    managed = owned | touched
    if not _empty(panels, x[managed], y[managed]).all():
        raise ValueError("An airport profile belongs to another district")
    keys = np.unique(i)
    source = survey.sun[32 + 2 * keys]
    maximum = _tile(np.maximum(old * old_h, porch * 5))
    if not np.array_equal(source[ground], maximum[ground]):
        raise ValueError("Airport caster shared or already changed")
    raised = _tile(np.maximum(new * new_h, porch * 5))
    high = np.where(ground, raised, source)
    opening = survey.sun[33 + 2 * keys].copy()
    covered = edit & new_face.any(1)
    clear = edit & ~covered
    np.bitwise_or.at(opening, keys.searchsorted(i[clear]), flag[clear].astype("u1"))
    np.bitwise_and.at(
        opening, keys.searchsorted(i[covered]), ~flag[covered].astype("u1")
    )
    # Flat window hashes include all adjacent RFS1 words. Scope SUN1 to
    # the affected tiles so the neighbouring fuel tanks remain independent.
    live = np.isin(keys, i[managed])
    old_sun = source.astype("u4") + survey.sun[33 + 2 * keys].astype("u4") * 256
    new_sun = high.astype("u4") + opening.astype("u4") * 256
    resolved = before.copy()
    resolved[edit] = new_face[edit]
    resolved[(resolved == 255).all(1)] = 0
    stamps = (
        _stamp(before.copy().view("<u4")),
        _stamp(np.where(live, old_sun, 0)),
        _stamp(resolved.view("<u4")),
        _stamp(np.where(live, new_sun, 0)),
    )
    audit = {
        "way": way,
        "meters": _height(root, way, outline),
        "old_taps": int(old.sum()),
        "new_taps": int(new.sum()),
        "cells": int(edit.sum()),
        "retired": int(clear.sum()),
        "casters": int((source != high).sum()),
        "masks": int((opening != survey.sun[33 + 2 * keys]).sum()),
        "pool_taps": int(np.count_nonzero(water & (b == 0))),
        "drive_taps": int(np.count_nonzero(visible & (pavement | curb))),
    }
    retired = _cells(a == old_h).any(1) & ~_cells(b == new_h).any(1)
    return spans, stamps, audit, x[retired], y[retired]


def _profiles(survey, root):
    ways = json.loads(grid.verified(root / "ways.json").read_bytes())
    panels = _panels(Path(survey.sun.filename).parent)
    return [_site(w, ways, survey, panels, root) for w in SITES]


def _native(profiles):
    lines = [
        "namespace projector",
        "",
        "// Generated by tools.terrain.premises.airporteast. Half-open grade runs.",
        "// © OpenStreetMap contributors (ODbL), USGS Clark B22, NAIP 126219.",
    ]
    for tag, (runs, marks, _, _, _) in zip(("STORE", "INN"), profiles):
        lines += ["", f"const AIR_EAST_{tag}:[u32;{len(runs)}]=["]
        for i in range(0, len(runs), 7):
            lines.append("    " + ",".join(f"0x{v:08x}" for v in runs[i : i + 7]) + ",")
        lines[-1] = lines[-1][:-1]
        lines.extend(
            [
                "]",
                f"const AIR_EAST_{tag}_MARKS:[u64;4]=[",
                "    " + ",".join(f"0x{v:016x}" for v in marks) + "]",
            ]
        )
    return "\n".join(lines) + "\n"


def _checked(profiles):
    src = Path(__file__).resolve().parents[3] / "src" / "airporteastplan.blood"
    if src.read_text().rstrip() != _native(profiles).rstrip():
        raise ValueError("Regenerate and review the airport profile spans")


def _obsolete(layer, profile):
    _, _, _, x, y = profile
    day, night = _prior(layer, x, y)
    take = (night == 131 << 24) & (day != 0)
    words = np.column_stack((x[take], y[take], day[take], night[take])).astype("<u4")
    return x[take], y[take], google_crc32c.value(words.tobytes())


def add(layer, survey, root):
    """After older VPR1 surveys. Retain every light and surviving tint."""
    profiles = _profiles(survey, root)
    _checked(profiles)
    x, y, mark = _obsolete(layer, profiles[0])
    if len(x) and (len(x), mark) != (17, 0xB8FC606F):
        raise ValueError("Unrecognized warehouse tint on the old west edge")
    total = layer.add(x, y, 0x808080, 0, 1, 128)
    return {"total": total, "sites": [v[2] for v in profiles]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("survey3", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    profiles = _profiles(Survey(args.source), args.survey3)
    if args.check:
        _checked(profiles)
        print(json.dumps([v[2] for v in profiles]))
    else:
        print(_native(profiles), end="")
