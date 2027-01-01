"""Mesa Vista trial, restricted to the reviewed pool outlines.

Small water surfaces only receive a daytime appearance. Integrate in the
native receiver plane, before ASCII conversion. No swim symbols, billboards,
light sources or enlarged footprints. Overture and the native foreground
mask decide what is hidden. Other districts are independent.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import districtsurvey as ds
from .aviation import _canopy, _prior
from .boulderhomes import _pavement
from .layers import HEIGHT, LEFT, TOP, WIDTH, city, color, paint, project

PIN = "7819b387a5682350749ed523835259dc14927a53d08b07a7ebc44c594035d168"
# Daylit water tones. Tree shade and sunset are handled by the renderer.
TONES = {
    "dark": (27, 125, 146),
    "blue": (23, 155, 206),
    "aqua": (38, 183, 196),
    "teal": (27, 163, 171),
}


def shapes(root):
    features = json.loads(ds.checked(root / "mesavista.json", PIN).read_text())
    houses = [
        sh.from_wkb(row[-1]) for row in ds.read(root / "older", "ElCamino11-overture")
    ]
    tree = sh.STRtree(houses)
    result = []
    for index, tone, wkt in features:
        p = translate(sh.from_wkt(wkt), 650000, 3990000)
        if not (
            p.is_valid
            and 7 < p.area < 85
            and sh.box(659200, 3995020, 659770, 3995620).covers(p)
        ):
            raise ValueError("Unregistered pool")
        # Real plans outrank a coarse 2x2 caster cell. Remove every roof
        # intersection before subpixel coverage and foreground checks.
        hits = tree.query(p, predicate="intersects")
        visible = p.difference(sh.union_all([houses[i] for i in hits]))
        if visible.area < 0.6 * p.area:
            raise ValueError(f"Unexpected roof overlap at {index}")
        result.append((index, TONES[tone], project(visible)))
    return result


def samples(p):
    """Fractional coverage, including undrawn corners at a property edge."""
    left, top, right, bottom = p.bounds
    y, x = np.mgrid[
        int(np.floor(top - 0.5)) : int(np.ceil(bottom + 0.5)),
        int(np.floor(left - 0.5)) : int(np.ceil(right + 0.5)),
    ]
    x, y = x.ravel(), y.ravel()
    widths = sh.area(sh.intersection(p, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)))
    sel = widths > 0.045
    return x[sel], y[sel], widths[sel]


def receivers(x, y, area, which):
    """One winning pool per display sample. Resolve a shared edge only once."""
    valid = (
        (x >= LEFT) & (x < LEFT + WIDTH) & (y >= TOP) & (y < TOP + HEIGHT) & (area > 0)
    )
    k = np.flatnonzero(valid)
    key = (y[k] - TOP) * WIDTH + x[k] - LEFT
    order = np.lexsort((-area[k], key))
    keep = k[order[np.r_[True, np.diff(key[order]) != 0]]] if len(k) else k
    return x[keep], y[keep], area[keep], which[keep]


def exposure(layer, survey, x, y, auto):
    """VPM and CNP are core indexes. Never read a fringe address through them."""
    base = Path(survey.sun.filename).parent
    core = city(x, y)
    wall = survey.faces(x, y)
    canopy = np.zeros(len(x), bool)
    road = np.zeros_like(canopy)
    day = np.zeros(len(x), "u4")
    night = np.zeros_like(day)
    for i, m in enumerate((core, ~core)):
        if not m.any():
            continue
        a, b = x[m], y[m]
        parts = SimpleNamespace(parts=[layer.parts[i]])
        day[m], night[m] = _prior(parts, a, b)
        if i == 0:
            canopy[m] = _canopy(base, a, b)
            road[m] = _pavement(base, a, b)
        else:
            kind = survey.kind(a, b)
            # Keep road paint, buildings and lamps, including closed blinds.
            road[m] = ~np.isin(kind, [-1, 0, 2, 4])
            canopy[m] = kind == 4
    visible = (4 - np.count_nonzero(wall, axis=1)) * 0.25
    if auto:
        # The high resolution plan is still checked against the baked
        # foreground when exact wall taps are unavailable.
        coarse = (~core) | (x < -867)
        visible[coarse & (survey.rise(x, y) > 0)] = 0
        # Leave prior custom night panels, golf water and signed tints
        # alone. Active holes and resort pools have separate materials.
        road |= night != 0
    return day, night, visible, road, canopy


def expose(layer, survey, plans, auto):
    points = [samples(p) for _, _, p in plans]
    x, y, area = (np.concatenate(col) for col in zip(*points, strict=True))
    which = np.repeat(np.arange(len(points)), [len(z[0]) for z in points])
    x, y, area, which = receivers(x, y, area, which)
    day, night, visible, road, canopy = exposure(layer, survey, x, y, auto)
    # Sub-character sizes otherwise disappear twice, first at ground
    # resolution, then during the 5 by 7 glyph integration. Compensate
    # only inside sampled edges. Do not change a single coverage address.
    weight = np.sqrt(area) * np.sqrt(visible) * np.where(canopy, 0.7, 1.0)
    keep = (weight > 0.1) & ~road & ((night >> 24) == 0)
    prior = (day >> 24).astype("i2")
    pigment = np.asarray([c for _, c, _ in plans], float)[which]
    coverage = (np.clip(weight, 0, 1) * 253).round().astype("i2")
    # Earlier two-endpoint artwork keeps its exact night opacity and
    # colour. Where two daylight sources meet, composite in source space.
    alpha = np.where(night != 0, prior, np.maximum(prior, coverage))
    ratio = np.minimum(1, coverage / np.maximum(1, alpha))
    coat = color(day & 0xFFFFFF)
    updated = paint(coat + (pigment - coat) * ratio[:, None])
    count = layer.add(x[keep], y[keep], updated[keep], night[keep], alpha[keep], 0)
    seen = np.bincount(which[keep], weights=weight[keep], minlength=len(plans))
    return count, seen


def add(layer, survey, root):
    plans = shapes(root)
    count, seen = expose(layer, survey, plans, False)
    return {
        "pools": len(plans) - 1,
        "smaller_water_features": 1,
        "samples": count,
        "exposed": int((seen > 0).sum()),
        "coverage": {
            name: round(float(value), 2)
            for (name, _, _), value in zip(plans, seen, strict=True)
        },
    }
