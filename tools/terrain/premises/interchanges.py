"""Dry I-15 infields. Add after earlier premises, using gridyards as root.

Ground only. Classify registered USDA NAIP 2024 RGB/NIR samples, never copy
image brightness. OSM ways (OpenStreetMap contributors, ODbL) bound the
interiors. Overture Buildings, native structures and site-specific artwork win.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rasterio
import shapely as sh

from tools.terrain.premises import districts, fieldnotes, layers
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
    nearby = sh.dwithin(roads, main, 570)
    lines = sh.union_all([g for g, keep in zip(roads, nearby, strict=True) if keep])
    boundary = sh.union_all(ramps)
    faces = sh.get_parts(sh.polygonize(sh.get_parts(lines)))
    faces = faces[(sh.area(faces) >= 450) & (sh.area(faces) <= 210000)]
    faces = faces[sh.dwithin(faces, main, 310)]
    # Limit the complete enclosure, not just the nearest exit point.
    corridor = main.buffer(540)
    sh.prepare(corridor)
    faces = faces[sh.covers(corridor, faces)]
    # A freeway ramp must make a substantial side. A single exit touching
    # the corner of a city block or an isolated median is insufficient.
    edges = sh.boundary(faces)
    # Noding can put split segments infinitesimally off their parent line.
    # Three centimetres is solely for edge attribution, never a road setback.
    ramp = sh.length(sh.intersection(edges, boundary.buffer(0.03))) / sh.length(edges)
    freeway = sh.length(sh.intersection(edges, main.buffer(0.03))) / sh.length(edges)
    keep = (ramp >= 0.40) | ((ramp >= 0.14) & (freeway >= 0.12))
    # Short triangular insets by the bridge abutments.
    keep |= (ramp >= 0.25) & (sh.area(faces) < 6000) & sh.dwithin(faces, main, 25)
    keep |= (ramp >= 0.30) & (sh.area(faces) < 10000) & sh.dwithin(faces, main, 245)
    # Extend only substantial, ramp-bounded faces to the outer loops of
    # the beltway and Spaghetti Bowl. Do not pull in distant city blocks.
    core = sh.dwithin(faces, main, 155) & sh.covered_by(faces, main.buffer(340))
    return list(
        faces[
            keep
            & (
                core
                | ((ramp >= 0.46) & (sh.area(faces) < 110000) & (freeway < 0.10))
                | ((ramp >= 0.30) & (sh.area(faces) < 10000))
            )
        ]
    )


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
        or tags.get("landuse")
        in {"retail", "residential", "industrial", "commercial", "construction"}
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


def _guards(folder, name, spec, extent, margins=None):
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
            if margins is not None:
                links, parcels, spine = margins
                if tags.get("highway") == "motorway_link":
                    links.append(geom)
                if (
                    tags.get("landuse") in {"industrial", "commercial"}
                    and geom.area >= 500
                ):
                    parcels.append(geom)
                if (
                    tags.get("highway") == "motorway"
                    and tags.get("name") == "Las Vegas Freeway"
                ):
                    spine.append(geom)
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


def _opposed(points, links, parcels):
    # A narrow verge must actually lie between the ramp and the surveyed
    # parcel edge. Exclude same-side corners and loose proximity matches.
    def vectors(shapes):
        pick = sh.STRtree(shapes).nearest(points)
        segment = sh.shortest_line(points, np.asarray(shapes)[pick])
        offset = sh.get_coordinates(sh.get_point(segment, -1)) - sh.get_coordinates(
            points
        )
        return offset, np.linalg.norm(offset, axis=1)

    a, da = vectors(links)
    b, db = vectors(parcels)
    return (da + db < 42) & ((a * b).sum(axis=1) < -0.4 * da * db)


def _receivers(faces, x0, y0, guards, margins=None):
    protected, radii, lots, roads, widths = guards
    # A developed block is not an interchange even if ramps flank it.
    if lots and len(faces):
        conflict = sh.STRtree(lots).query(sh.buffer(faces, -8), predicate="intersects")
        faces = np.delete(np.asarray(faces), np.unique(conflict[0]))
    box = sh.box(x0, y0, x0 + gy.STEP, y0 + gy.STEP).buffer(4)
    islands = sh.union_all(faces).intersection(box)
    g = islands
    # A mixed face may include a real shoulder on the freeway side of a
    # commercial parcel. Admit only the bounded roadside sliver. Landuse
    # polygons, path margins and both sets of road guards still veto it.
    extra = None
    if margins and all(margins):
        links, parcels, spine = margins
        near = sh.union_all(links).intersection(box.buffer(45)).buffer(42)
        near = near.intersection(
            sh.union_all(spine).intersection(box.buffer(220)).buffer(215)
        )
        border = sh.union_all([p.intersection(box.buffer(50)) for p in parcels])
        extra = (
            near.intersection(border.buffer(42)).difference(border).intersection(box)
        )
        if not extra.is_empty:
            g = g.union(extra)
    if g.is_empty or not g.area:
        return None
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
    if extra is not None and not extra.is_empty and take.any():
        idx = np.flatnonzero(take & ~sh.contains_xy(islands, e, n))
        if len(idx):
            take[idx] &= _opposed(sh.points(e[idx], n[idx]), links, parcels)
    return x[take], y[take], e[take], n[take]


def _open_palette(rgb):
    # Some old decks extend beyond the current carriageway buffers.
    # Only replace warm open ground, never grey asphalt or painted lines.
    r, g, b = rgb.astype("i2").T
    return (r >= 135) & (r - b >= 24) & (r - g >= 7) & (g - b >= 4)


def _base_ground(survey, x, y):
    """Read only the candidate addresses on the original city day plates."""
    base = Path(survey.sun.filename).parent
    rgb = np.zeros((len(x), 3), "u1")
    east = (x >= -867) & ((x >= 3357) | (y >= 1536))
    north = ~east & (x >= -867) & ((x < -99) | (y < 0))
    south = ~east & (x >= -99) & (y >= 0)
    for mask, stem, magic, header, stride in (
        (north, "north", b"MWLN", (2, 4224, 1664, 768, 1536, layers.STAMP), 4),
        (south, "south", b"MWLV", (1, 3456, 1536, layers.STAMP), 4),
        (east, "valley", b"MWLE", (2, 1536, 3200, 5760, 1664, layers.STAMP), 3),
    ):
        if not mask.any():
            continue
        raw = np.memmap(base / (stem + ".bin"), "u1", "r")
        if (
            bytes(raw[:4]) != magic
            or tuple(raw[4 : 4 + 4 * len(header)].view("<u4")) != header
        ):
            raise ValueError(f"Unexpected {stem} registration")
        u, v = x[mask], y[mask]
        if stem == "north":
            i = np.where(v < 0, (v + 1664) * 4224, 1664 * 4224 + v * 768) + u + 867
        elif stem == "south":
            i = v * 3456 + u + 99
        else:
            i = np.where(
                v < 1536,
                (v + 1664) * 1536 + u - 3357,
                1536 * 3200 + (v - 1536) * 5760 + u + 867,
            )
        rgb[mask] = raw[32 + stride * i[:, None] + [2, 1, 0]]
    west = (x >= -3555) & (x < -867)
    if west.any():
        i = (y[west] + 1664) * 2688 + x[west] + 3555
        rgb[west] = survey.west[0][32 + 3 * i[:, None] + [2, 1, 0]]
    return _open_palette(rgb)


# Exact RGB and coverage before districts.grain, including only generic
# mineral and plant ground from districts.ground and parishlots.finishes.
# Last lines accept the previous infield pass for incremental upgrades.
SOILS = (
    (205, 170, 132, 176),
    (205, 181, 154, 192),
    (215, 196, 166, 188),
    (215, 203, 182, 190),
    (196, 157, 119, 190),
    (185, 145, 110, 188),
    (179, 137, 102, 175),
    (182, 169, 148, 188),
    (173, 162, 148, 192),
    (182, 151, 123, 155),
    (195, 172, 148, 161),
    (164, 126, 93, 204),
    (151, 126, 101, 207),
    (185, 160, 133, 211),
    (201, 164, 141, 220),
)
PLANTS = (
    (116, 122, 79, 197),
    (85, 108, 67, 218),
    (58, 87, 53, 224),
    (42, 77, 57, 224),
    (112, 116, 79, 158),
    (77, 101, 66, 181),
    (58, 84, 55, 185),
    (130, 121, 85, 211),
    (105, 110, 72, 224),
    (79, 94, 60, 225),
)


def _index(layer):
    # Plates are normally sorted. Retain draw order on duplicate keys,
    # even within an unsorted addition, without modifying the source.
    runs = []
    for parts in layer.parts:
        for part in parts:
            keys = part["key"]
            if len(keys):
                if np.any(keys[1:] < keys[:-1]):
                    part = part[np.argsort(keys, kind="stable")]
                runs.append(part)
    return runs


def _owners(runs, x, y):
    # 0 free, 1 generic soil, 2 generic planting, 3 protected. Search only
    # candidate addresses, never build a dense or city-wide lookup table.
    key = (layers.tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("<u4")
    owner = np.zeros(len(x), "u1")
    lo, hi = key.min(), key.max()
    grain = districts.grain(x, y).astype("i8") * 0x010101
    for rows in reversed(runs):
        keys = rows["key"]
        if keys[-1] < lo or keys[0] > hi:
            continue
        idx = np.flatnonzero((owner == 0) & (key >= keys[0]) & (key <= keys[-1]))
        if not len(idx):
            continue
        at = np.searchsorted(keys, key[idx], side="right") - 1
        hit = keys[at] == key[idx]
        idx, prev = idx[hit], rows[at[hit]]
        if not len(idx):
            continue
        owner[idx] = 3
        bare = prev["day"].astype("i8") - grain[idx]
        for code, palette in ((1, SOILS), (2, PLANTS)):
            colors = [(a << 24) | (r << 16) | (g << 8) | b for r, g, b, a in palette]
            match = (prev["night"] == 0) & np.isin(bare, colors)
            owner[idx[match]] = code
    return owner


def _available(survey, owners, x, y):
    vacant = (survey.rise(x, y) == 0) & (owners != 3)
    city = layers.city(x, y)
    if city.any():
        vacant[city] &= fieldnotes._city_free(survey, x[city], y[city])
        vacant[city] &= _base_ground(survey, x[city], y[city])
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
        (157, 118, 86),
        (173, 139, 108),
        (201, 177, 147),
        (213, 176, 160),
        (112, 110, 74),
        (82, 96, 63),
        (56, 80, 50),
    ],
    dtype="i2",
)
ALPHA = np.array([0, 219, 218, 222, 230, 221, 232, 236], dtype="u1")


def _material(samples, x=None, y=None):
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
    if x is not None and len(x):
        # A dark crown can fail the visible-band clear vote despite strong
        # infrared return. Require measured local support without expanding
        # a plant into any neighbour that lacks its own vegetation evidence.
        from scipy.ndimage import maximum_filter

        u, v = x - x.min(), y - y.min()
        measured = np.zeros((v.max() + 1, u.max() + 1), bool)
        measured[v, u] = plant
        near = maximum_filter(measured, size=3, mode="constant")[v, u]
        fringe = (
            near
            & (water == 0)
            & (live >= 1)
            & (f >= 115)
            & (g > b)
            & (100 * (f - r) > 6 * (f + r))
            & (clear >= 6)
        )
        dense = (
            near
            & (water == 0)
            & (live >= 1)
            & (f >= 124)
            & (g > b + 4)
            & (100 * (f - r) > 31 * (f + r))
        )
        kind[fringe & (kind < 5)] = 5
        kind[dense & (kind < 6)] = 6
        kind[dense & (f >= 150) & (f > 2 * r)] = 7
    return kind


def _panel(root, tile, name, faces, imagery, old, survey, runs):
    spec, a, b = tile
    bounds = sh.box(a, b, a + gy.STEP, b + gy.STEP)
    inside = [f for f in faces if f.intersects(bounds)]
    if not inside:
        return None
    margins = ([], [], [])
    guards = _guards(root / "gridvectors", name, spec, bounds.buffer(60), margins)
    coords = _receivers(inside, a, b, guards, margins)
    if coords is None or not len(coords[0]):
        return None
    x, y, e, n = coords
    owners = _owners(runs, x, y)
    free = _available(survey, owners, x, y)
    if not free.any():
        return None
    x, y, e, n = (p[free] for p in coords)
    material = _material(_samples(root, imagery, old, x, y, e, n), x, y)
    # A difference in acquisition or grid phase must never erase an
    # existing plant with a soil inference.
    prev = owners[free]
    select = (material > 0) & ((prev != 2) | (material >= 5))
    return x[select], y[select], material[select], int(np.count_nonzero(prev[select]))


def _emit(layer, x, y, kind, refined=0):
    # Low amplitude, non-directional mineral texture, no props or casts.
    rgb = PALETTE[kind] + districts.grain(x, y)[:, None]
    layer.add(x, y, layers.paint(rgb), 0, ALPHA[kind], 0)
    city = int(layers.city(x, y).sum())
    return {
        "city": city,
        "rim": len(x) - city,
        "total": len(x),
        "refined": refined,
        "new": len(x) - refined,
        **{MATERIALS[k]: int(n) for k, n in enumerate(np.bincount(kind)) if n},
    }


def add(layer, survey, root):
    """Append disjoint native ground records atomically. Return per-grid counts."""
    root = Path(root)
    tiles, imagery, old = _catalog(root)
    faces = _islands(*_lines(root / "gridvectors", tiles))
    if not faces:
        raise ValueError("Empty I-15 road network")
    runs = _index(layer)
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
