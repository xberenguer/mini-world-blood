"""Mojave HS. Day-only material for existing BSN1 roofs and campus hardscape.

Run beside mojave.add against the same gridyards root. Coordinates for small
features are in the registered 542 x 598 reference frame. No imagery is read.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh

from tools.terrain.premises import districts, layers, yardlinks
from tools.terrain.premises import districtsurvey as ds
from tools.terrain.premises import gridyards as gy

if __package__:
    from . import mojave as site
else:
    import mojave as site

# Exact OSM ways and their existing BSN1 rise at the base. Do not transfer
# heights to walls, parking shelters, stadium stands or nearby outbuildings.
MAIN, EAST, SOUTH = 1344405931, 1344405927, 1344405928
ROOFS = {MAIN: ("main", 3), EAST: ("east", 4), SOUTH: ("south", 4)}
PAVING = ("", "south_lot", "aisle", "dark_strip", "north_lot", "walk", "east_apron")
PAVEMENT = np.array(
    [
        (0, 0, 0),
        (132, 137, 136),
        (111, 119, 121),
        (81, 94, 103),
        (128, 134, 135),
        (162, 161, 150),
        (143, 145, 138),
    ],
    dtype="i2",
)


def _uv(x, y):
    e, n = ds.utm(x, y)
    e, n = e - site.CENTER[0], n - site.CENTER[1]
    return 406 + 0.76783512 * e + 0.01553614 * n, 386 + 0.01553614 * e - 0.76783512 * n


def _geometry(root):
    folder = Path(root) / "gridvectors"
    bounds = sh.box(667145, 4013740, 667586, 4014170)
    mapped, reserve, aisles, buildings = {}, [], [], []
    for key, _, tags, points in ds.read(folder, site.GRID + "-osm", site.OSM):
        if key == site.SCHOOL or key in ROOFS:
            mapped[key] = sh.Polygon(points)
        if len(points) >= 3 and (
            "building" in tags or "building:part" in tags or key in site.BASEBALL
        ):
            geom = sh.Polygon(points)
            if bounds.intersects(geom):
                reserve.append(layers.project(geom).buffer(0.35))
        if "highway" in tags and len(points) >= 2:
            geom = sh.LineString(points)
            if not bounds.intersects(geom):
                continue
            road = layers.project(geom)
            if tags["highway"] == "service" and tags.get("service") == "parking_aisle":
                aisles.append(road.buffer(ds.pavement(tags)))
            else:
                reserve.append(road.buffer(ds.pavement(tags) + 0.25))
    for _, _, _, raw in ds.read(folder, site.GRID + "-overture", site.OVERTURE):
        geom = sh.from_wkb(raw)
        if bounds.intersects(geom):
            buildings.append(geom)
            reserve.append(layers.project(geom).buffer(0.35))
    # Pin the registered outlines as well as the source hashes. The two
    # inventories may share provenance and are not independent height data.
    for key in ROOFS:
        geom = mapped[key]
        if not mapped[site.SCHOOL].covers(geom) or not any(
            geom.symmetric_difference(b).area < 0.01 * geom.area for b in buildings
        ):
            raise ValueError("Unmatched Mojave school roof")
    return (
        {k: layers.project(v) for k, v in mapped.items()},
        sh.union_all(reserve),
        sh.union_all(aisles),
    )


def _roof_color(key, u, v, edge):
    # Pale membrane, cooler inset panels and the measured setback joints.
    # Never turn dark sides of the image into directional shading.
    color = np.empty((len(u), 3), "i2")
    if key == MAIN:
        color[:] = (206, 213, 211)
        color[(v < 270) | (u > 265)] = (199, 207, 207)
        color[(u >= 239) & (u <= 264) & (abs(v - 276) < 1.8)] = (153, 163, 163)
        color[(u > 202) & (u < 207) & (v > 310) & (v < 333)] = (188, 198, 195)
        for cx, cy in ((211, 284), (218, 315), (218, 320), (210, 354), (220, 354)):
            color[(abs(u - cx) < 2) & (abs(v - cy) < 2.5)] = (166, 175, 173)
    elif key == EAST:
        # The apparent white disc is a stepped footprint. Keep the central
        # rectangular sheet distinct from its smaller north/east/south wings.
        color[:] = (190, 200, 201)
        color[(u < 330) & (v >= 297) & (v < 339)] = (209, 217, 218)
        color[(v >= 340) & (u >= 303)] = (202, 211, 210)
        color[(abs(u - 330) < 1) & (v >= 297) & (v <= 339)] = (176, 187, 189)
        color[
            ((u < 330) & (abs(v - 295) < 1.6)) | ((u >= 330) & (abs(v - 310) < 1.3))
        ] = (144, 157, 160)
    else:
        color[:] = (202, 210, 209)
        color[(u < 273) & ((abs(v - 346) < 1.6) | (abs(v - 360) < 1.6))] = (
            149,
            160,
            163,
        )
    color[edge] -= 15
    return color


def _paving(u, v, aisle):
    # Restrict hardscape to the visible bands. Do not fill the tan east yard,
    # planted courtyard, island by the west entrance, or SW service compound.
    k = np.zeros(u.shape, "u1")
    lot = (u >= 170) & (u <= 337) & (v >= 393) & (v <= 450)
    lot &= ~((u < 232) & (v > 420) & (v < 440))
    north = (u >= 170) & (u <= 293) & (v >= 237) & (v <= 261)
    k[lot] = 1
    k[north] = 4
    k[(lot | north) & aisle] = 2
    # A continuous dark material band is visible. No assumption of a roof,
    # height, parked cars, or individual stalls from the occluded row.
    k[lot & (v >= 404) & (v <= 414) & (u < 334)] = 3
    walk = (u >= 169) & (u <= 174) & (v > 261) & (v <= 381)
    walk |= (u >= 241) & (u <= 247) & (v >= 339) & (v <= 384)
    walk |= (u >= 289) & (u <= 294) & (v >= 286) & (v <= 351)
    walk |= (u >= 248) & (u <= 285) & (v >= 331) & (v <= 338)
    walk |= (u >= 278) & (u <= 302) & (v >= 373) & (v <= 383)
    k[walk] = 5
    k[(u >= 368) & (u <= 453) & (v >= 267) & (v <= 281)] = 6
    return k


def add(layer, survey, root):
    """Append unique VPR1 rim records only, with the same grid report as mojave."""
    shapes, guard, aisles = _geometry(root)
    x, y, taps = layers.cells(shapes[site.SCHOOL])
    win = SimpleNamespace(
        origin=(int(x.min()), int(y.min())),
        shape=(int(np.ptp(y)) + 1, int(np.ptp(x)) + 1),
    )
    runs = yardlinks._index(SimpleNamespace(parts=[layer.parts[1]]))
    used = yardlinks._window(runs, win)
    staged = layers.Layer()
    stats = {}
    for key, (name, expected) in ROOFS.items():
        bx, by, coverage = layers.cells(shapes[key])
        h = survey.rise(bx, by).astype("i4")
        dest = by - (h + 1) // 2
        ok = (h == expected) & (survey.kind(bx, dest) == 3)
        ok &= ~districts.taken(used, bx, dest) & ~districts.taken(used, bx, by)
        bx, by, dest, cov = bx[ok], by[ok], dest[ok], coverage[ok]
        edge = ~sh.contains_xy(shapes[key].buffer(-0.8), bx, by)
        rgb = (
            _roof_color(key, *_uv(bx, by), edge) + districts.grain(bx, by)[:, None] // 2
        )
        stats[name] = staged.add(bx, dest, layers.paint(rgb), 0, 58 * cov, h[ok])

    ok = (taps == 4) & (survey.rise(x, y) == 0)
    ok &= np.isin(survey.kind(x, y), (0, 1, 4)) & ~districts.taken(used, x, y)
    x, y = x[ok], y[ok]
    k = _paving(*_uv(x, y), sh.contains_xy(aisles, x, y))
    sh.prepare(guard)
    ok = (k > 0) & ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    x, y, k = x[ok], y[ok], k[ok]
    rgb = PAVEMENT[k] + districts.grain(x, y)[:, None]
    staged.add(x, y, layers.paint(rgb), 0, 217, 0)
    stats.update({PAVING[i]: int(n) for i, n in enumerate(np.bincount(k)) if n})

    count = sum(stats.values())
    if not count:
        return {}
    parts = staged.parts[1]
    if staged.parts[0] or sum(map(len, layer.parts[1])) + count > gy.LIMIT:
        raise ValueError("Mojave campus exceeds rim plate bounds or budget")
    if len(np.unique(np.concatenate([p["key"] for p in parts]))) != count:
        raise ValueError("Mojave campus receivers overlap")
    layer.parts[1].extend(parts)
    return {site.GRID: dict(total=count, rim=count, city=0, **stats)}
