"""KLAS north of 08L/26R and the three T3 surface lots, daylight only.

Pass the same survey3 root as airporteast. Only cross-rgb.png and ways.json
are needed. NAIP 126219 (2024-05-16, 0.60 m), © OpenStreetMap contributors
(ODbL). Overhead dated 2025-09-12 confirms the broad finishes. No assumption
about the composition of the blue-green material or current occupancy.
"""

from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from rasterio.features import shapes
from rasterio.transform import Affine
from shapely.geometry import shape

from ..camino.masks import pavement
from ..south_district import grid
from .aviation import _canopy, _panels, _prior, _window
from .layers import cells, paint, project

# Whole-area RGB medians of NAIP pixel centres inside each boundary. T3
# west and middle are on terminal, east on delta. Keep only broad colour
# differences. Dark gaps, cars and acquisition shadows supply no pattern.
LOTS = {
    143873739: (174, 167, 153),
    143873736: (171, 165, 152),
    143873364: (168, 162, 146),
}
# Descending component area in square metres on cross, before the inset.
ISLANDS = (
    (9990, (54, 129, 127)),
    (1500, (49, 126, 126)),
    (520, (52, 124, 124)),
)


def _islands(root):
    """Resolve only the three connected fields. Keep even small fixture gaps."""
    _, east, north, width, height = grid.AREAS["cross"]
    s = grid.SPACING
    x0, x1 = (round((x - east) / s) for x in (666290, 666500))
    y0, y1 = (height - round((y - north) / s) for y in (3994260, 3993980))
    with Image.open(grid.verified(root / "cross-rgb.png")) as image:
        if image.size != (width, height) or image.mode != "RGB":
            raise ValueError("Unexpected cross survey registration")
        crop = np.asarray(image.crop((x0, y0, x1, y1)), dtype="i2")
    r, g, b = np.moveaxis(crop, 2, 0)
    cool = (
        (g - r > 28)
        & (b - r > 24)
        & (np.minimum(g, b) > 55)
        & (abs(g - b) < 40)
        & (r < 130)
    )
    transform = Affine(s, 0, east + s * x0, 0, -s, north + s * (height - y0))
    regions = shapes(cool.astype("u1"), mask=cool, transform=transform)
    pieces = sorted((shape(g) for g, _ in regions), key=lambda p: -p.area)
    if [round(p.area) for p in pieces if p.area > 240] != [a for a, _ in ISLANDS]:
        raise ValueError("Recheck the three KLAS infield boundaries")
    return [p.buffer(-1.5) for p in pieces[: len(ISLANDS)]]


def _taxi_exclusion(line):
    """Reserve potential edge lamps, including those suppressed at crossings."""
    # All surrounding taxiways use the default 22 m brush. streetscape
    # starts 18 half-taps in and carries the 36 half-tap pitch through
    # bends. Restrict the extra clearance to those stations, preserving
    # the two smaller infields between them.
    points = np.asarray(project(line).coords)
    step = np.diff(points, axis=0)
    length = np.hypot(*step.T)
    distance = np.r_[0, length.cumsum()]
    station = np.arange(9.0, distance[-1], 18.0)
    i = distance.searchsorted(station, side="right") - 1
    unit = step[i] / length[i, None]
    centre = points[i] + (station - distance[i])[:, None] * unit
    edge = unit[:, ::-1] * [-1, 1] * ((22 * 0.323 + 2.8) / 2)
    # field_pin adds half a tap before integer conversion. map_lamp
    # includes squared distances below nine on the integer grid.
    pins = np.floor(np.vstack((centre + edge, centre - edge)) + 0.25)
    return sh.MultiPoint(pins).buffer(2.9)


def _sites(root):
    islands = _islands(root)
    ways = grid.read_ways(root)
    lots = []
    for key in LOTS:
        tags, outline = ways[key]
        if tags.get("parking") != "surface" or outline.geom_type != "Polygon":
            raise ValueError(f"Expected T3 surface parking at {key}")
        lots.append(outline)

    # The southern tip reaches the SDT1 26 m runway reserve. Also clear the
    # three-cell rwy_illuminate fringe around the 80 ft edge lights. Extend
    # all buffers by the furthest corner of a world cell, even on footways.
    vicinity = sh.union_all([p.envelope.buffer(80) for p in islands + lots])
    sh.prepare(vicinity)
    roads, air = [], []
    for tags, geom in ways.values():
        if not sh.intersects(vicinity, geom):
            continue
        kind = tags.get("aeroway")
        if kind in ("runway", "stopway", "taxiway", "taxilane"):
            runway = kind in ("runway", "stopway")
            strip = project(geom.buffer(26 if runway else 15))
            air.append(strip.buffer(3.71 if runway else 0.71))
            if not runway:
                if geom.geom_type != "LineString" or "width" in tags:
                    raise ValueError("Recheck the KLAS taxiway edge stations")
                air.append(_taxi_exclusion(geom))
        if "highway" in tags or "railway" in tags:
            roads.append(project(geom).buffer(pavement(tags) + 0.71))
    if not roads or not air:
        raise ValueError("Missing T3 aisle or KLAS pavement registration")
    return islands + lots, sh.union_all(roads + air)


def _ground(panel, polygon, expected):
    """Four matching flat taps with no foreground projection on any of them."""
    x, y, coverage = cells(project(polygon))
    x, y = x[coverage == 4], y[coverage == 4]
    left, top = x.min(), y.min()
    taps, _, front = _window(panel, (left, top, x.max() + 1, y.max() + 1))
    rows = (y - top)[:, None] * 2 + [0, 0, 1, 1]
    cols = (x - left)[:, None] * 2 + [0, 1, 0, 1]
    match = (taps[rows, cols] == expected).all(axis=(1, 2))
    visible = (front[rows + 1, cols] > rows).all(axis=1)
    return x[match & visible], y[match & visible]


def add(layer, survey, root):
    """Run after earlier VPR1 passes. Never replace an occupied address."""
    base = Path(survey.sun.filename).parent
    bay, _ = _panels(base)
    sites, roads = _sites(root)
    parts = [
        _ground(bay, g, (12, 0, 0, 0) if i < len(ISLANDS) else (1, 0, 6, 0))
        for i, g in enumerate(sites)
    ]
    x, y = (np.concatenate(axis) for axis in zip(*parts))
    owner = np.repeat(np.arange(len(sites)), [len(a) for a, _ in parts])
    day, night = _prior(layer, x, y)
    index = (y + 1664) // 2 * 2880 + (x + 867) // 2
    flag = 1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2))
    free = (
        (day == 0)
        & (night == 0)
        & ((survey.sun[33 + 2 * index] & flag) != 0)
        & (survey.rise(x, y) == 0)
        & ~survey.faces(x, y).any(axis=1)
        & ~_canopy(base, x, y)
        & ~sh.intersects_xy(roads, x, y)
    )

    # Relative to district_ground 0xa6907d and 0x837573. Transfer half
    # the difference to preserve the local palette. Halve before the
    # renderer's channel clamp to keep more headroom at dusk. A signed
    # VPR1 record (bit 7, rise zero) retains grain and east lot striping.
    # No new relief, exposure at night, or changes to the parking brushes.
    cool = np.array([rgb for _, rgb in ISLANDS]) - (166, 144, 125)
    pale = np.array(list(LOTS.values())) - (131, 117, 115)
    tint = paint(128 + (np.vstack((cool, pale)) + 1) // 2)
    total = layer.add(x[free], y[free], tint[owner[free]], 0, coverage=255, rise=128)
    counts = np.bincount(owner[free], minlength=len(sites)).tolist()
    return {
        "total": total,
        "infields": counts[: len(ISLANDS)],
        "lots": dict(zip(LOTS, counts[len(ISLANDS) :])),
        "retained": int((~free).sum()),
    }
