"""Six daylight envelopes along Silverado Ranch and Bermuda.

Pinned Silverado group 11 (Overture Maps Buildings, December 2026), OSM
ways (© OpenStreetMap contributors, ODbL), 2024 NAIP material boundaries
and local ground-relative USGS NV_ClarkCo_2_B22 profiles. The stepped
pitches, crest positions and wall finishes are estimates. Coordinates
are UTM 11N metres from (650000, 3990000). No inferred subdivision,
road, lamp or cast shadow. Bake with the ordinary city relief collector.
"""

from itertools import pairwise
from types import SimpleNamespace

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import districtsurvey as ds
from .districts import grain
from .layers import cells, project
from .siteplate import Plate
from .southranch import ORIGIN, _free, _keep, _world
from .southwest import ink
from .stallion import _lots

# Exact count of native cells touched at grade by each survey ring.
GRADE = {17119: 161, 16729: 135, 16789: 118, 17078: 81, 18878: 121, 18877: 23}
RISE = 0.55


def _sources(root):
    plans = {
        row: translate(sh.from_wkb(raw), -ORIGIN[0], -ORIGIN[1])
        for group, row, _, raw in ds.read(root, "Silverado-overture")
        if group == 11 and row in GRADE
    }
    if plans.keys() != GRADE.keys():
        raise ValueError("Missing Silverado footprint")
    buildings = translate(sh.union_all(list(plans.values())), *ORIGIN)
    sh.prepare(buildings)
    near = buildings.buffer(30)
    sh.prepare(near)
    roads = []
    for _, _, tags, pts in ds.read(root, "Silverado-osm"):
        if "highway" not in tags and "railway" not in tags:
            continue
        line = sh.LineString(pts)
        if not sh.intersects(near, line):
            continue
        if sh.intersects(buildings, line):
            raise ValueError("Road crosses a Silverado footprint")
        roads.append(project(line).buffer(ds.pavement(tags) + 0.08, quad_segs=5))
    if not roads:
        raise ValueError("Missing Silverado road registration")
    guard = sh.union_all(roads)
    sh.prepare(guard)
    return plans, guard


def _top(p, plan, metres, color, caster=False):
    for g in sh.get_parts(plan):
        if g.geom_type != "Polygon" or g.area < 0.01:
            continue
        ring = list(g.exterior.coords)[:-1]
        p.roof(ring, RISE * metres, color)
        if caster:
            p.casters.append((p._xy(ring), RISE * metres))


def _slope(p, section, eave, peak, material, cap, gable=None):
    # Sample successive contours at sub-pixel spacing. Only crossings
    # of a rounded height boundary need a new ground caster.
    steps = int(np.ceil((peak - eave) * 8))
    last = eave
    for t in np.linspace(0, 1, steps + 1):
        shape = section(t)
        level = eave + t * (peak - eave)
        if gable is not None and t > 0:
            # Close the exposed ends down to the previous contour.
            # Interior contour edges are continuous roof, never walls.
            boundary, finish = gable
            for part in sh.get_parts(boundary.intersection(shape)):
                if part.geom_type == "LineString":
                    for a, b in pairwise(part.coords):
                        p.wall(a, b, last * RISE, level * RISE, finish)
        _top(p, shape, level, cap if t > 0.93 else material)
        last = level
    for h in range(round(RISE * eave) + 1, round(RISE * peak) + 1):
        t = ((h - 0.5) / RISE - eave) / (peak - eave)
        for g in sh.get_parts(section(t)):
            if g.geom_type == "Polygon" and g.area > 0.01:
                p.casters.append((p._xy(g.exterior.coords), h))


def _creek(p, plans):
    # 9708 Gilespie, north bar of Silver Creek Office Park. The four
    # eastern bars have independent native relief and retain it.
    g = plans[17119]
    roof = ink("dedac4")
    p.building(g, 4.55 * RISE, roof, ink("b9a488"))
    p.rim(list(g.exterior.coords)[:-1], 0.75, 4.55 * RISE, ink("c6b99f"))
    _slope(
        p,
        lambda t: g.buffer(-0.38 - 10.1 * t, join_style="mitre"),
        4.55,
        7.85,
        roof,
        ink("e8e3cd"),
    )


def _trend(p, plans):
    # Two independent long apartment roofs flanking the interior drives.
    # The adjacent 16755 touches earlier relief and is deliberately absent.
    for i, (row, a, b, eave, peak) in enumerate(
        (
            (16729, (15579.3, -2759), (15581.1, -2821), 6.8, 9.05),
            (16789, (15703.9, -2822), (15749, -2786.2), 6.35, 8.15),
        )
    ):
        p.group = i
        g = plans[row]
        line = sh.LineString([a, b])
        roof = ink("bdbcb4")
        p.building(g, eave * RISE, roof, ink("b39e86"))

        def contour(t, axis=line, plan=g):
            return plan.intersection(axis.buffer(9.7 - 9.35 * t, cap_style="flat"))

        _slope(p, contour, eave, peak, roof, ink("cdcac0"), (g.boundary, ink("b39e86")))
    # The stepped pale structure southwest of the pool has a higher
    # central strip parallel to the western wall. Leave the water alone.
    p.group = 2
    g = plans[17078]
    p.building(g, 4.35 * RISE, ink("dedbd2"), ink("b5a58e"))
    central = sh.LineString([(15674.4, -2890), (15679.6, -2924)]).buffer(
        5.1, cap_style="flat"
    )
    p.building(
        g.intersection(central),
        6.9 * RISE,
        ink("e6e3d9"),
        ink("b9b2a5"),
        lo=4.35 * RISE,
    )


def _bermuda(p, plans):
    # 10265 Bermuda. The pale crossbar, red entrance and return,
    # and the high southeast corner are distinct in the aerial survey.
    g = plans[18878]
    red = ink("a45150")
    p.building(g, 3.8 * RISE, red, ink("b39d87"))
    high = g.difference(sh.box(16230, -4109, 16243, -4100))
    p.building(high, 4.9 * RISE, ink("dbd7c9"), ink("bbab96"), lo=3.8 * RISE)
    _top(p, g.intersection(sh.box(16239, -4094, 16258, -4089)), 4.9, red)
    _top(p, g.intersection(sh.box(16254, -4091, 16258, -4077)), 4.9, red)

    def southeast(t):
        return g.intersection(
            sh.box(16250.5 + 16.5 * t, -4125, 16271, -4104.5 - 15 * t)
        )

    _slope(p, southeast, 4.9, 10.25, red, red, (g.boundary, ink("b39d87")))
    # Only the southern of the two blue parking shades has a pinned
    # outline. Open below, no invented posts or enclosed walls.
    p.group = 1
    _top(p, plans[18877], 3.1, ink("526f80"), caster=True)


def _emit(layer, survey, plans, guard, window, groups, draw):
    left, top, width, height = window
    q = SimpleNamespace(origin=(left, top), shape=(height, width))
    # Reuse the registered span reader. Zero ownership marks *all*
    # VLT1, VLB1 and VIB1 surfaces as protected, including projections.
    upper, base = _lots(survey, q, np.zeros(q.shape, "u1"))
    occupied = (upper != 0) | base
    for row in groups:
        x, y, _ = cells(_world(plans[row]))
        if (
            len(x) != GRADE[row]
            or not _free(survey, x, y).all()
            or occupied[y - top, x - left].any()
        ):
            raise ValueError(f"Changed Silverado registration at {row}")
    p = Plate(ORIGIN, window, groups=tuple(map(str, groups)), scale=8)
    draw(p, plans)
    y, x = np.mgrid[top : top + height, left : left + width]
    rgb = p.rgb.reshape(height, p.scale, width, p.scale, 6)
    variation = np.rint(grain(x, y) * 0.5).astype("i2")[:, None, :, None, None]
    # Plate.emit divides the sum by covered samples. Keep every open
    # subsample at zero, including partially occupied edge cells.
    valid = (p.z >= 0).reshape(height, p.scale, width, p.scale, 1)
    rgb[..., :3] = np.where(valid, rgb[..., :3].astype("i2") + variation, 0)

    def allow(x, y, h):
        free = _free(survey, x, y) & ~occupied[y - top, x - left]
        free &= ~_keep(layer, x, y, np.zeros(len(x), bool))
        return free & ~sh.intersects_xy(guard, x, y)

    return p.emit(layer, mask=allow)


def add(layer, survey, root):
    """Call after the city ground passes, with the shared SUN1 collector."""
    plans, guard = _sources(root)
    sites = (
        ("silver_creek", (4066, 2524, 32, 28), (17119,), _creek),
        ("trend", (4008, 2448, 88, 54), (16729, 16789, 17078), _trend),
        ("bermuda", (4540, 2609, 34, 25), (18878, 18877), _bermuda),
    )
    return {
        name: _emit(layer, survey, plans, guard, window, groups, draw)
        for name, window, groups, draw in sites
    }
