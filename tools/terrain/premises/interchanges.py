"""Dry I-15 infields. Add after earlier premises, using gridyards as root.

Ground only. Classify registered USDA NAIP 2024 RGB/NIR samples, never copy
image brightness. OSM ways (OpenStreetMap contributors, ODbL) bound the
interiors. Overture Buildings, the native plates and earlier artwork win.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rasterio
import shapely as sh

from tools.terrain.premises import districts, fieldnotes, layers, yardlinks
from tools.terrain.premises import districtsurvey as ds
from tools.terrain.premises import gridyards as gy
from tools.terrain.premises.spectrum import spectrum

# Search windows, not fill shapes. The exact freeway name and motorway tag
# must both agree. The last reach has only the west edge of the Craig panel.
SEARCH = (
    (662000, 3982000, 666000, 4004000),
    (664000, 4004000, 668000, 4008000),
    (668000, 4010000, 672000, 4014000),
)
SAHARA = "Grid664000_4000000"
MAJOR = {"motorway", "trunk", "primary", "secondary", "tertiary"}
FINE = ("Silverado", "AirportIndustry", "Chinatown", "Craig")


def _catalog(root):
    for filename, sha in gy.PINS.items():
        ds.checked(root / filename, sha)
    specs = json.loads((root / "gridvectors/manifest.json").read_bytes())
    panels = ds.panels(root / "older")
    old = {}
    for name in FINE:
        x, y, w, h, step = panels[name]["region"]
        # Full nine-tap support inside each earlier, finer source.
        old[name] = (
            panels[name],
            sh.box(x + 4, y + 4, x + w * step - 4, y + h * step - 4),
        )
    tiles = {}
    for name, spec in specs.items():
        x, y = gy._origin(name, spec)
        if any(a <= x < c and b <= y < d for a, b, c, d in SEARCH):
            tiles[name] = (spec, x, y)
    if SAHARA not in tiles:
        raise ValueError("Missing Sahara road survey")
    return tiles, gy._sources(root), old


def _lines(folder, tiles):
    # Node whole ways once. Never close a loop against an arbitrary panel
    # boundary. Crossings at different levels only divide land masks.
    seen = set()
    roads, ramps, spine = [], [], []
    for name, (spec, _, _) in tiles.items():
        for key, _, tags, points in ds.read(folder, name + "-osm", spec["osm"]):
            road = tags.get("highway", "")
            if key in seen or road.removesuffix("_link") not in MAJOR:
                continue
            seen.add(key)
            line = sh.LineString(points)
            roads.append(line)
            if road == "motorway_link":
                ramps.append(line)
            if road == "motorway" and tags.get("name") == "Las Vegas Freeway":
                spine.append(line)
    return roads, ramps, spine


def _islands(roads, ramps, spine):
    if not spine or not ramps:
        return []
    main = sh.union_all(spine)
    nearby = sh.dwithin(roads, main, 385)
    lines = sh.union_all([g for g, keep in zip(roads, nearby, strict=True) if keep])
    boundary = sh.union_all(ramps)
    faces = sh.get_parts(sh.polygonize(sh.get_parts(lines)))
    faces = faces[(sh.area(faces) >= 450) & (sh.area(faces) <= 210000)]
    faces = faces[sh.dwithin(faces, main, 155)]
    # Limit the complete enclosure, not just the nearest exit point.
    corridor = main.buffer(340)
    sh.prepare(corridor)
    faces = faces[sh.covers(corridor, faces)]
    # A freeway ramp must make a substantial side. A single exit touching
    # the corner of a city block or an isolated median is insufficient.
    edges = sh.boundary(faces)
    ramp = sh.length(sh.intersection(edges, boundary)) / sh.length(edges)
    freeway = sh.length(sh.intersection(edges, main)) / sh.length(edges)
    keep = (ramp >= 0.40) | ((ramp >= 0.14) & (freeway >= 0.12))
    # Short triangular insets by the bridge abutments.
    keep |= (ramp >= 0.25) & (sh.area(faces) < 6000) & sh.dwithin(faces, main, 25)
    return list(faces[keep])


def _clearance(tags):
    # Ground metres. Also reserve the exact native projected width below.
    # Width is absent on most clips. Fallbacks are guards, not lane counts.
    k = tags.get("highway", "")
    road = 3.12 * (ds.pavement(tags) + 0.15)
    if k == "motorway" or k.endswith("_link"):
        count = tags.get("lanes", "")
        lanes = int(count) if str(count).isdigit() else 0
        if k == "motorway":
            return max(road, 1.9 * (lanes or 6) + 5.0)
        return max(road, 1.9 * (lanes or 2) + 4.0)
    return max(road, 3.0)


def _reserve(tags, pts):
    """Return footprint, stand-off in metres and developed parcel flag."""
    if len(pts) < 2:
        return None
    closed = len(pts) >= 4 and pts[0] == pts[-1]
    if closed and ("area:highway" in tags or tags.get("area") == "yes"):
        return sh.make_valid(sh.Polygon(pts)), 3.0, False
    if "highway" in tags or "railway" in tags:
        return sh.LineString(pts), _clearance(tags), False
    urban = (
        "building" in tags
        or "building:part" in tags
        or "parking" in tags
        or tags.get("amenity") == "parking"
        or tags.get("landuse") in {"retail", "residential", "industrial", "commercial"}
    )
    if closed and (
        urban
        or tags.get("man_made") == "bridge"
        or any(
            k in tags
            for k in (
                "leisure",
                "natural",
                "water",
                "waterway",
                "aeroway",
                "area:highway",
                "sport",
                "golf",
                "amenity",
            )
        )
    ):
        return sh.make_valid(sh.Polygon(pts)), 3.0, urban
    if any(k in tags for k in ("barrier", "waterway", "man_made", "traffic_sign")):
        return sh.LineString(pts), 3.0, False
    return None


def _guards(folder, name, spec, extent):
    protected, radii, lots = [], [], []
    roads, widths = [], []
    sh.prepare(extent)
    for _, _, tags, pts in ds.read(folder, name + "-osm", spec["osm"]):
        item = _reserve(tags, pts)
        if item is None:
            continue
        geom, radius, urban = item
        if extent.intersects(geom):
            protected.append(geom)
            radii.append(radius)
            if urban:
                lots.append(geom)
            if "highway" in tags or "railway" in tags:
                roads.append(layers.project(geom))
                widths.append(ds.pavement(tags) + 0.15)
    for _, _, _, wkb in ds.read(folder, name + "-overture", spec["overture"]):
        geom = sh.from_wkb(wkb)
        if extent.intersects(geom):
            if not geom.is_valid:
                geom = sh.make_valid(geom)
            protected.append(geom)
            radii.append(3.0)
            if geom.area >= 40:
                lots.append(geom)
    return protected, radii, lots, roads, widths


def _receivers(faces, x0, y0, guards):
    protected, radii, lots, roads, widths = guards
    # A developed block is not an interchange even if ramps flank it.
    if lots:
        conflict = sh.STRtree(lots).query(sh.buffer(faces, -8), predicate="intersects")
        faces = np.delete(np.asarray(faces), np.unique(conflict[0]))
    if not len(faces):
        return None
    box = sh.box(x0, y0, x0 + gy.STEP, y0 + gy.STEP)
    g = sh.union_all(faces).intersection(box.buffer(4))
    x, y, taps = layers.cells(layers.project(g))
    e, n = ds.utm(x, y)
    take = (taps == 4) & (e >= x0) & (e < x0 + gy.STEP) & (n >= y0) & (n < y0 + gy.STEP)
    for u, v, shapes, margin in ((e, n, protected, radii), (x, y, roads, widths)):
        if not shapes or not take.any():
            continue
        idx = np.flatnonzero(take)
        tree = sh.STRtree(sh.points(u[idx], v[idx]))
        _, hits = tree.query(shapes, predicate="dwithin", distance=margin)
        take[idx[hits]] = False
    return x[take], y[take], e[take], n[take]


def _available(survey, runs, x, y):
    win = SimpleNamespace(
        origin=(int(x.min()), int(y.min())),
        shape=(int(np.ptp(y)) + 1, int(np.ptp(x)) + 1),
    )
    keys = yardlinks._window(runs, win)
    vacant = (survey.rise(x, y) == 0) & ~districts.taken(keys, x, y)
    city = layers.city(x, y)
    if city.any():
        vacant[city] &= fieldnotes._city_free(survey, x[city], y[city])
    if (~city).any():
        vacant[~city] &= survey.kind(x[~city], y[~city]) == 0
    return vacant


def _samples(root, imagery, old, x, y, e, n):
    out = np.zeros((9, len(x)), dtype="i2")
    used = np.zeros(len(x), bool)
    for name, (spec, bounds) in old.items():
        use = ~used & sh.contains_xy(bounds, e, n)
        if use.any():
            geo = SimpleNamespace(
                x=x[use], y=y[use], e=e[use], n=n[use], spec=spec, name=name
            )
            out[:, use] = spectrum(geo, root / "older")
            used |= use
    i = ~used
    if i.any():
        geo = SimpleNamespace(x=x[i], y=y[i], e=e[i], n=n[i])
        out[:, i] = gy._measure(geo, imagery)
    return out


# Inferred surface families, not species, individual stones or a slope survey.
# The two light finishes follow the measured warm shoulder and rose bank
# boundaries. Do not draw speculative expansion joints across the banks.
MATERIALS = ("skip", "ochre", "stone", "sand", "rose", "fringe", "sage", "leaf")
PALETTE = np.array(
    [
        (0, 0, 0),
        (164, 126, 93),
        (151, 126, 101),
        (185, 160, 133),
        (201, 164, 141),
        (130, 121, 85),
        (105, 110, 72),
        (79, 94, 60),
    ],
    dtype="i2",
)
ALPHA = np.array([0, 204, 207, 211, 220, 211, 224, 225], dtype="u1")


def _material(samples):
    # Nine observations per receiver. Use ratios, never a luminance ramp.
    # Reject unsupported neutral pavement, water, occlusion and missing taps.
    r, g, b, f, live, water, neutral, warm, clear = samples.astype("i4")
    valid = (clear >= 7) & (water == 0) & (f > 0) & (r + g + b > 151)
    spread = r - b
    soil = (
        valid
        & (warm >= 5)
        & (neutral <= 3)
        & (r > g)
        & (g >= b)
        & (100 * spread >= 16 * r)
        & (100 * spread <= 55 * r)
    )
    pale = soil & (100 * spread <= 28 * r) & (f <= r)
    kind = np.zeros(len(r), "u1")
    kind[soil] = 2
    kind[soil & (100 * spread >= 36 * r)] = 1
    kind[pale] = 3
    kind[pale & (100 * (r - g) >= 55 * spread)] = 4
    plant = valid & (live >= 2) & (f > r) & (g >= b)
    kind[plant] = 5
    kind[plant & (live >= 4)] = 6
    kind[plant & (live >= 6) & (100 * (f - r) > 32 * (f + r))] = 7
    return kind


def _panel(root, tile, name, faces, imagery, old, survey, runs):
    spec, a, b = tile
    bounds = sh.box(a, b, a + gy.STEP, b + gy.STEP)
    inside = [f for f in faces if f.intersects(bounds)]
    if not inside:
        return None
    guards = _guards(root / "gridvectors", name, spec, bounds.buffer(60))
    coords = _receivers(inside, a, b, guards)
    if coords is None or not len(coords[0]):
        return None
    x, y, e, n = coords
    free = _available(survey, runs, x, y)
    if not free.any():
        return None
    x, y, e, n = (p[free] for p in coords)
    material = _material(_samples(root, imagery, old, x, y, e, n))
    select = material > 0
    return x[select], y[select], material[select]


def _emit(layer, x, y, kind):
    # Low amplitude, non-directional mineral texture, no props or casts.
    rgb = PALETTE[kind] + districts.grain(x, y)[:, None]
    layer.add(x, y, layers.paint(rgb), 0, ALPHA[kind], 0)
    city = int(layers.city(x, y).sum())
    return {
        "city": city,
        "rim": len(x) - city,
        "total": len(x),
        **{MATERIALS[k]: int(n) for k, n in enumerate(np.bincount(kind)) if n},
    }


def add(layer, survey, root):
    """Append disjoint native ground records atomically. Return per-grid counts."""
    root = Path(root)
    tiles, imagery, old = _catalog(root)
    faces = _islands(*_lines(root / "gridvectors", tiles))
    if not faces:
        raise ValueError("Empty I-15 road network")
    runs = yardlinks._index(layer)
    staged = layers.Layer()
    report = {}
    with rasterio.Env(GDAL_CACHEMAX=8 * 1024**2, GDAL_NUM_THREADS="1"):
        for name, tile in tiles.items():
            result = _panel(root, tile, name, faces, imagery, old, survey, runs)
            if result is not None and len(result[0]):
                report[name] = _emit(staged, *result)
    for before, extra in zip(layer.parts, staged.parts, strict=True):
        if sum(map(len, before)) + sum(map(len, extra)) > gy.LIMIT:
            raise ValueError("I-15 survey exceeds the gridyards plate budget")
    for before, extra in zip(layer.parts, staged.parts, strict=True):
        before.extend(extra)
    return report
