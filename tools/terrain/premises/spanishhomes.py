"""Recoat existing roofs in nine residential pockets inside Spanish Trail.

OSM contributors (ODbL), December 2026 Overture Buildings and 16 May 2024
USDA NAIP. A housing polygon alone cannot distinguish homes from the course.
No ground, new casters, walls or lamps.
"""

import re
from copy import copy
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district.grid import utm
from . import districts, districtsurvey, streetblocks, westblocks
from .aviation import _canopy
from .boulderhomes import _pavement
from .layers import city, project, tile
from .stallion import _lots

# Rounded point-on-surface relative to UTM 11N 650000, 3990000 and area
# in square metres. Resolve the actual street rings on the pinned panel.
BLOCKS = (
    (6656, 6319, 12066),  # Terra del Sol
    (5023, 6296, 16159),  # Heather Downs
    (4991, 6134, 23408),  # Crooked Stick
    (5731, 6122, 37230),  # Horseshoe Bend
    (6710, 5974, 15139),  # Southern Hills
    (6636, 5915, 18221),  # Turnberry
    (6005, 5959, 15027),  # Onion Creek
    (6392, 5938, 11251),  # Kapalua
    (5764, 5858, 14212),  # Round Hills
)


def _pin(p):
    c = p.representative_point()
    return round(c.x) - 650000, round(c.y) - 3990000, round(p.area)


def _plans(root, spec):
    ways = list(districtsurvey.read(root, "Buffalo-osm", spec["osm"]))
    streets = {
        uid: sh.LineString(points)
        for uid, _, tags, points in ways
        if streetblocks.street(tags)
    }
    e, n, w, h, scale = spec["region"]
    rings = streetblocks.enclosures(streets, sh.box(e, n, e + w * scale, n + h * scale))
    selected = [p for p in rings if _pin(p) in BLOCKS]
    if len(selected) != len(BLOCKS) or {_pin(p) for p in selected} != set(BLOCKS):
        raise ValueError("Spanish Trail street enclosures changed")
    residential = next(
        sh.Polygon(points)
        for uid, _, tags, points in ways
        if uid == 625044887 and tags.get("landuse") == "residential"
    )
    area = sh.intersection(residential, sh.union_all(selected))
    sh.prepare(area)
    houses, pools = [], []
    for uid, _, tags, points in ways:
        if len(points) < 4 or points[0] != points[-1]:
            continue
        if tags.get("leisure") == "swimming_pool" or tags.get("water"):
            pools.append((project(sh.Polygon(points)), 1))
        if tags.get("building") == "yes" and uid not in (136537212, 136537263):
            p = sh.Polygon(points)
            if p.is_valid and area.covers(p):
                houses.append((project(p), 1))
    # Crop the native masks to these blocks plus Geometry's lift margin.
    # The input registration and the source digests still use the whole sheet.
    a, b, c, d = area.bounds
    q = districtsurvey.Geometry("Buffalo", {"region": (a, b, c - a, d - b, 1)})
    q.spec = spec
    q.layout(root)
    # Both polygons must contain the same native centre.
    plans = q.burn(houses).astype(bool) & (q.roof > 0)
    labels = q.burn([(project(p), i + 1) for i, p in enumerate(selected)])
    q.reserved |= q.burn(pools, touch=True).astype(bool)
    return q, plans & (labels > 0), labels


def _course(x, y):
    """Only the original exclusion west of the clubhouse and practice range.

    Repeat spanish_cut's clamped segment projection with an extra 8 m.
    The live cut coordinates remain the single source for all three nines.
    """
    a, b = x + 823.9107853112, y - 2415.6879021932
    e = 1.87768864 * a - 2.57400046 * b
    n = -1.79164220 * a - 2.66357488 * b
    keep = (e > -1535) & (e < 500) & (n > -318) & (n < 519)
    source = Path(__file__).resolve().parents[3] / "src" / "spanishnines.blood"
    cuts = re.findall(
        r"spanish_cut\(mut f,left,top,\[([-\d,\s]+)\]\)", source.read_text()
    )
    if len(cuts) != 28:
        raise ValueError("Review Spanish Trail course registration")
    for cut in cuts:
        line = np.fromstring(cut, sep=",").reshape(-1, 3)
        for (u, v, r), (s, t, end) in pairwise(line):
            dx, dy = s - u, t - v
            z = np.clip(((e - u) * dx + (n - v) * dy) / (dx * dx + dy * dy), 0, 1)
            keep &= (e - u - z * dx) ** 2 + (n - v - z * dy) ** 2 > (
                r + (end - r) * z + 8
            ) ** 2
    return keep


def _prior(layer, x, y):
    # Restrict the lookup to city tiles in this small window.
    tiles = tile(x, y)
    lo, hi = tiles.min() * 65536, (tiles.max() + 1) * 65536
    pieces = [np.empty(0, "u4")]
    for part in layer.parts[0]:
        keys = part["key"]
        pieces.append(keys[(keys >= lo) & (keys < hi)])
    return np.unique(np.concatenate(pieces))


def _eligible(q, labels, survey, lift):
    grade = q.take
    dest = q.j - (lift + 1) // 2, q.i
    spans, feet = _lots(survey, q, np.zeros(q.shape, "u1"))
    blocked = q.road | q.aisle | q.reserved | q.lot | feet | (spans != 0)
    same = q.roof[grade] == q.roof[dest]
    foreign = ~same & (q.building[dest] | (q.roof[dest] != 0))
    return (
        (lift > 0)
        & q.visible
        & ~blocked[grade]
        & ~blocked[dest]
        & ~foreign
        & (labels[grade] == labels[dest])
    )


def add(layer, survey, root):
    specs, owners = westblocks.sheets()
    q, plans, labels = _plans(root, specs["Buffalo"])
    # Keep the panel masks and full roof interiors for districts.roofs.
    # Sample only the double-confirmed plans and their projected endpoints.
    q.j, q.i = q.take = np.nonzero(plans)
    if not len(q.i):
        raise ValueError("Missing Spanish Trail roof controls")
    q.x, q.y = q.i + q.origin[0], q.j + q.origin[1]
    q.e, q.n = utm(q.x, q.y)
    lift = survey.rise(q.x, q.y)
    lift = np.where((lift > 0) & (lift <= 12), lift, 0)
    dest = q.y - (lift + 1) // 2
    probe = copy(q)
    probe.x, probe.y = x, y = np.tile(q.x, 2), np.r_[q.y, dest]
    if not city(x, y).all():
        raise ValueError("Spanish Trail outside city survey")
    probe.e, probe.n = utm(x, y)
    edges = westblocks.ownership(probe.e, probe.n, q.spec, owners).reshape(2, -1)
    q.edge = edges.min(axis=0)
    q.visible = q.edge > 3
    keep = _eligible(q, labels, survey, lift)
    keys = _prior(layer, x, y)
    base = Path(survey.sun.filename).parent
    safe = _course(x, y) & ~districts.taken(keys, x, y)
    safe &= ~(_canopy(base, x, y) | _pavement(base, x, y))
    band = probe.spectrum(root)
    # Water has priority even where the pond has no mapped exterior.
    _, _, _, _, live, water, _, _, clear = band
    safe &= (water == 0) & (live <= 2) & (clear >= 7)
    keep &= safe.reshape(2, -1).all(0)
    # Reject ambiguous projection collisions instead of transferring a
    # neighbouring roof's height or relying on insertion order.
    _, index, count = np.unique(
        q.x + 16384 * dest, return_inverse=True, return_counts=True
    )
    keep &= count[index] == 1
    result = districts.roofs(layer, q, keys, survey, band[:, : len(q.x)], ~keep, lift)
    return {key: int(value) for key, value in result.items()}
