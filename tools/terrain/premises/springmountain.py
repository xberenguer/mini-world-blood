"""Chinatown Plaza, 4205 Spring Mountain. Original gate and west arcade.

Measured footprints and patches stay with the local survey. © OpenStreetMap
contributors, ODbL. USDA NAIP 2024-05-16. The lvchinatownplaza.com/about/
entry photo and UNLV's dusk photograph inform the warm gate finish.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district.grid import utm
from .layers import Layer, Survey, paint, project, tile

PIN = "0181d1d330c727239a2c922c488d3fb7d531eb3fea9a21ab2613ee25bea3ab77"
GATE = 543633658
WEST = 662891624
ARCADE = 662891627


def _access(roads):
    # Conservative exclusions in metres, not surveyed pavement widths.
    # Only the registered gate top may be above the covered driveway.
    drive = None
    avoid = []
    for key, kind, service, points in roads:
        if kind == "service":
            half = 2.9 if service == "parking_aisle" else 3.6
        elif kind in ("path", "footway", "steps"):
            half = 1.1
        else:
            half = 11.5
        road = sh.LineString(points).buffer(half)
        if key == 573321082:
            drive = road
        else:
            avoid.append(road)
    if drive is None:
        raise ValueError("Missing Chinatown Plaza entrance")
    return project(sh.union_all(avoid)), project(drive)


def add(layer: Layer, survey: Survey, root: Path) -> dict:
    """Apply once after ordinary premises. Return new receiver counts."""
    raw = (root / "plaza.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Unregistered Spring Mountain survey")
    data = json.loads(raw)
    # East of this window the original Strip wing owns the native pass.
    y, x = np.mgrid[634:685, -143:-99].reshape(2, -1)
    local = (y % 256) * 256 + x % 256
    keep = ~np.isin(local, data["protected"])
    base = int(tile(x[0], y[0])) * 65536
    for part in layer.parts[0]:
        keys = part["key"]
        here = keys[(keys >= base) & (keys < base + 65536)]
        if len(here):
            keep &= ~np.isin(local, here - base)

    faces = survey.faces(x, y)
    heights = survey.rise(x, y)
    px = x[:, None] + [-0.25, 0.25, -0.25, 0.25]
    py = y[:, None] + [-0.25, -0.25, 0.25, 0.25]
    streets, drive = _access(data["roads"])
    road = sh.union_all([streets, drive])
    traffic = sh.contains_xy(road, px, py)
    # A roof may project in front of a street. Do not tint a mixed
    # receiver if even one visible ground quarter belongs to that street.
    keep &= ~((faces == 0) & traffic).any(axis=1)
    day = np.zeros((len(x), 3))
    night = np.zeros_like(day)
    alpha = np.zeros(len(x), dtype=int)
    rise = np.zeros_like(alpha)
    audit = {}

    for key, h in ((GATE, 4), (WEST, 3), (ARCADE, 5)):
        src = data["roofs"][str(key)]
        shape = sh.Polygon(src["ring"])
        plan = sh.contains_xy(project(shape), x, y)
        if not plan.any() or np.median(heights[plan]) != h:
            raise ValueError(f"Changed Chinatown Plaza height for {key}")
        # One RFS1 height step is half a world sample. A mixed edge
        # contributes only its measured quarters, never a new silhouette.
        clay_area = sh.union_all([sh.Polygon(p) for p in src["tile"]])
        finish = project(shape.intersection(clay_area))
        top = (faces == h) & sh.contains_xy(finish, px, py + h / 2)
        guard = streets if key == GATE else road
        top &= ~sh.contains_xy(guard, px, py + h / 2)
        count = top.sum(axis=1)
        shared = ((faces != 0) & (faces != h) & (faces != 255)).any(axis=1)
        take = keep & ~shared & (count > 0) & (alpha == 0)
        clay = np.array(src["clay"])
        if key == GATE:
            # The measured long axis places the ridge. Hint at the warm
            # red trim on the inner lip, never on an unresolved wall tap.
            e, n = utm(x, y + h / 2)
            a, b = np.asarray(src["ring"])[1:3]
            d = (b - a) / np.linalg.norm(b - a)
            cross = (n - shape.centroid.y) * d[0] - (e - shape.centroid.x) * d[1]
            ridge = np.clip(1 - np.abs(cross) / 2.3, 0, 1)[:, None]
            lit = clay + [0, 5, 8] + ridge * [16, 28, 21]
            low = [113, 78, 39] + ridge * [35, 32, 17]
            red = np.clip((-cross - 1.5) / 4, 0, 0.45)[:, None]
            day[take] = (lit * (1 - red) + [151, 60, 40] * red)[take]
            night[take] = (low * (1 - red) + [93, 41, 30] * red)[take]
            alpha[take] = count[take] * 53
        else:
            day[take] = clay + [-11, -4, 14]
            night[take] = [74, 55, 43]
            alpha[take] = count[take] * 43
        rise[take] = h
        audit[str(key)] = int(take.sum())

    # A blank face word can also mean an omitted wall. Demand an open
    # SUN1 aperture, zero rise and the entire cell clear of every drive.
    u, v = x + 867, y + 1664
    aperture = survey.sun[33 + 2 * (v // 2 * 2880 + u // 2)]
    open_sky = (aperture & (1 << (u % 2 + 2 * (v % 2)))) != 0
    ground = keep & open_sky & (faces == 0).all(axis=1) & (heights == 0)
    boxes = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
    sh.prepare(road)
    ground &= sh.disjoint(road, boxes)
    ground &= sh.covers(project(sh.Polygon(data["lot"])), boxes)
    plants = project(sh.union_all([sh.Polygon(p) for p in data["plants"]]))
    plant = sh.contains_xy(plants, px, py)
    beds = ground & plant.any(axis=1)
    day[beds], night[beds] = [92, 100, 73], [23, 30, 27]
    alpha[beds] = plant[beds].sum(axis=1) * 34
    audit["planting"] = int(beds.sum())

    # Four closed rings between mapped service lanes. One measured tone
    # per court, retaining most of the original grain and night exposure.
    audit["parking"] = 0
    for court in data["courts"]:
        area = project(sh.Polygon(court["ring"]))
        take = ground & (alpha == 0) & sh.covers(area, boxes)
        day[take], night[take] = court["tone"], [36, 38, 47]
        alpha[take] = 82
        audit["parking"] += int(take.sum())
    audit["cells"] = layer.add(x, y, paint(day), paint(night), alpha, rise)
    return audit
