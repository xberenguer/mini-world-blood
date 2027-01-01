"""Bluegreen Club 36 at 372 E Tropicana. Daylight finish only.

© OpenStreetMap contributors (ODbL), pinned survey3 extract. NAIP 126219
(16 May 2024, 0.60 m) for broad material medians and paint registration.
Clark B22 confirms the SDT1 steps, including the high north bar (~21.6 m),
angled wing (~18.3 m) and west leg (~15.3 m). Keep the existing projection,
equipment, solar receivers and lighting. No image texture or cast shadows.
"""

from pathlib import Path

import numpy as np
import shapely as sh

from ..camino.masks import pavement
from ..south_district import grid
from .apronstudy import _ground
from .aviation import _canopy, _panels, _prior, _roofs
from .layers import paint, project
from .southwest import ORIGIN

# Whole-part medians, including the cooler low section inside the elbow.
# The exterior and its seven parts are a single hotel.
PARTS = {
    1459544527: ("angled", (243, 238, 220)),
    1459544528: ("north", (243, 238, 220)),
    1459544529: ("entry", (243, 236, 215)),
    1459544530: ("elbow", (240, 236, 217)),
    1459544531: ("inner", (224, 227, 216)),
    1459544532: ("west", (243, 238, 220)),
    1459544533: ("terrace", (244, 239, 219)),
}


def _sites(root):
    ways = grid.read_ways(root)
    hotel = ways[133897094][1]
    tags, lot = ways[133897097]
    parts = [ways[key][1] for key in PARTS]
    if (
        not sh.equals(sh.union_all(parts), hotel)
        or round(hotel.area) != 9963
        or tags.get("parking") != "surface"
        or round(lot.area) != 20132
    ):
        raise ValueError("Recheck Club 36 parts and parking")
    vicinity = lot.buffer(32)
    sh.prepare(vicinity)
    paths = [
        project(g).buffer(pavement(t) + 0.71)
        for t, g in ways.values()
        if ("highway" in t or "railway" in t) and sh.intersects(vicinity, g)
    ]
    if not paths:
        raise ValueError("Missing Club 36 aisle registration")
    return parts, lot, sh.union_all(paths)


def _roof(parts):
    def material(e, n, kind, h, s, detail):
        # Only exposed hotel membrane and its rim. Exclude mixed cells
        # containing plant or glazing as well as the walls and grade.
        allowed = (kind == 30) & (h > 0) & (s <= 1)
        owner = np.zeros(len(e), dtype="u1")
        rgb = np.full((len(e), 3), 128.0)
        names, colors = zip(*PARTS.values())
        for i, (outline, color) in enumerate(zip(parts, colors, strict=True), 1):
            hit = allowed & sh.contains_xy(outline, e + ORIGIN[0], n + ORIGIN[1])
            owner[hit] = i
            # Relative to districtmaterials' 0xd6cabc. Retain the darker
            # parapet and local grain, with less lift along the edge.
            shift = np.subtract(color, (214, 202, 188))
            rgb[hit] += np.where(s[hit, None] == 1, 0.48, 0.80) * shift
        return names, owner, rgb, True

    return material


def _parking(x, y):
    # Only full four-tap lot cells reach here. Integrate thin paint on
    # an 8 x 8 subgrid to avoid beating against the 2.865 m stripe pitch.
    # UTM 11N metres from (664000,3995000). Eight observed row backs at
    # E2000. Shorten the ends at islands, the entry and the angled wing.
    axis = (np.arange(8) + 0.5) / 8 - 0.5
    dx, dy = np.meshgrid(axis, axis)
    e, n = grid.utm(x[:, None] + dx.ravel(), y[:, None] + dy.ravel())
    e, n = e - 664000, n - 3995000
    u = e + 0.020 * (n - 1800)
    v = n - 0.020 * (e - 2000)
    rows = np.array([1766.1, 1785.1, 1803.8, 1822.8, 1841.8, 1860.5, 1879.5, 1898.5])
    d = np.min(abs(v[..., None] - rows), axis=-1)
    bank = (
        (d < 5.6)
        & (e > np.where(v < 1813, 1964, 1954))
        & (e < np.where(v > 1889, 2022, 2038))
    )
    # Repeated NAIP peaks in the relatively empty southern rows. Use
    # aggregate paint coverage only. No assumptions about occupancy.
    tick = abs((u - 1998.85 + 1.4325) % 2.865 - 1.4325)
    stripe = np.where(d < 0.72, 23, np.where(tick < 0.45, 16, 0))
    lift = np.mean(np.where(bank, stripe, 0), axis=1)
    # Halfway from the native warm pavement to the lot median. The
    # driving aisles already have a separate dark finish in SDT1.
    shift = np.subtract((62, 67, 71), (131, 117, 115)) * 0.5
    return paint(128 + shift + lift[:, None])


def add(layer, survey, root):
    """Use survey3 after earlier premises passes, including Kelch."""
    base = Path(survey.sun.filename).parent
    bay, _ = _panels(base)
    parts, lot, roads = _sites(root)
    roof = _roofs(layer, bay, (1543, 445, 1608, 514), _roof(parts))
    x, y = _ground(bay, lot, (1, 0, 6, 0))
    day, night = _prior(layer, x, y)
    index = (y + 1664) // 2 * 2880 + (x + 867) // 2
    flag = 1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2))
    free = (
        (day == 0)
        & (night == 0)
        & (survey.rise(x, y) == 0)
        & ((survey.sun[33 + 2 * index] & flag) != 0)
        & ~survey.faces(x, y).any(axis=1)
        & ~_canopy(base, x, y)
        & ~sh.intersects_xy(roads, x, y)
    )
    x, y = x[free], y[free]
    count = layer.add(x, y, _parking(x, y), 0, 255, 128)
    return {
        "total": roof["total"] + count,
        "roof": roof,
        "parking": count,
        "retained_parking": int((~free).sum()),
    }
