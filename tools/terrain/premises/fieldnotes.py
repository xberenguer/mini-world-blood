"""Muted, ground-only court markings on individually mapped outdoor pitches.

Read one pinned Nevada extract (© OpenStreetMap contributors, ODbL 1.0).
The boundary, sport, long axis and aspect come from the same closed way.
The internal marks and tones are illustration estimates. Like westparks.py,
retain only painted features that can affect this native sampling density.
Measured tennis ways include both 11 x 24 m playing outlines and individual
18 x 36 m slabs. The latter receive only one central playing rectangle.
No inferred second courts, floodlights, raised nets, fixed shade or night ink.
"""

import hashlib
import mmap
from array import array
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh

from ..camino.masks import pavement
from ..south_district.grid import PBF, XY, utm
from .layers import HEIGHT, LEFT, TOP, WIDTH, city, paint, project, tile

SPORTS = ("tennis", "basketball", "pickleball", "volleyball", "beachvolleyball")
SCHOOLS = {"school", "kindergarten", "college", "university", "place_of_worship"}
CITY_LIMIT = 249_999


def _location(geom):
    return sh.transform(geom, XY, interleaved=False)


def _read(source):
    """Use one location index and one pass. No node files or area reread."""
    import osmium as o

    raw, reserves, members = [], [], set()
    roads, radii = [], array("f")
    stream = (
        o.FileProcessor(source, thread_pool=o.io.ThreadPool(1, 2))
        .with_locations("sparse_mem_array")
        .with_filter(o.filter.EntityFilter(o.osm.WAY | o.osm.RELATION))
        .with_filter(
            o.filter.KeyFilter(
                "leisure",
                "sport",
                "highway",
                "area:highway",
                "railway",
                "amenity",
                "landuse",
                "aeroway",
                "golf",
                "type",
            )
        )
    )
    factory = o.geom.WKBFactory()
    for w in stream:
        t = w.tags
        if w.is_relation():
            if t.get("type") == "multipolygon":
                members.update(m.ref for m in w.members if m.type == "w")
            continue
        if len(w.nodes) < 2:
            continue
        road = (
            "highway" in t
            or "railway" in t
            or t.get("aeroway") in ("taxiway", "runway")
        )
        if not road and not w.is_closed():
            continue
        leisure, sport = t.get("leisure"), t.get("sport")
        pitch = leisure == "pitch"
        protect = (
            t.get("amenity") in SCHOOLS
            or t.get("landuse") in {"education", "religious"}
            or leisure in {"swimming_pool", "track", "playground"}
            or t.get("golf") in {"tee", "green", "bunker", "fairway"}
            or "area:highway" in t
        )
        if not (road or pitch or protect):
            continue
        try:
            line = bytes.fromhex(factory.create_linestring(w.nodes))
        except (RuntimeError, ValueError):
            continue
        if road:
            radius = pavement(t)
            if t.get("highway") == "motorway" or "aeroway" in t:
                radius = max(radius, 5.0)
            roads.append(line)
            radii.append(radius)
        if w.is_closed() and (pitch or protect) and len(w.nodes) >= 4:
            ring = sh.from_wkb(line)
            if len(ring.coords) < 4:
                continue
            g = sh.Polygon(ring)
            if g.is_empty:
                continue
            if pitch and sport in SPORTS:
                raw.append((w.id, w.version, dict(t), g))
            if protect or (pitch and sport not in SPORTS):
                reserves.append(g if g.is_valid else g.envelope)
    return raw, reserves, members, roads, radii


def _survey(root):
    path = Path(root) / "nevada-latest.osm.pbf"
    with (
        path.open("rb") as src,
        mmap.mmap(src.fileno(), 0, access=mmap.ACCESS_READ) as buf,
    ):
        if hashlib.sha256(buf).hexdigest() != PBF:
            raise ValueError("Unregistered Nevada extract")
        import osmium as o

        return _read(o.io.FileBuffer(buf, "pbf"))


# Bespoke Echo Trail, Meyer and UNLV courts, plus Spring Valley High.
# Church courts use a measured window because they have no pitch ways.
OWNED = frozenset(
    {
        1072948783,
        1560298584,
        1560298585,
        *range(549851662, 549851674),
        238463140,
        238463141,
        238463142,
        238463143,
        *range(238463144, 238463154),
    }
)
# May 16, 2024 USDA NAIP (126220/223/224/251/254), checked against
# the December 2026 ways. One slab contains several small colour patches,
# and two have no clear older play surface. Defer all three. Use only a
# broad green pigment for the independently visible green courts below.
# No imagery, illumination or per-pixel colours enter the material data.
UNCERTAIN = {1008718208, 1560302517, 1560302518}
GREEN = {
    1432656173,
    1432656174,
    608755522,
    609035487,
    533396987,
    1432657246,
    1432657247,
    608755519,
    608755534,
    997769875,
}
WINDOWS = (
    (-379, 2020, -331, 2054),  # churchcourts.py
    (54, 1884, 175, 1980),  # St John
    (1341, 0, 1789, 320),  # UNLV surveyed panel
)


def _outdoor(tags):
    return (
        tags.get("leisure") == "pitch"
        and tags.get("sport") in SPORTS
        and tags.get("area") != "no"
        and tags.get("location", "outdoor") in {"outdoor", "surface", "ground"}
        and all(
            tags.get(k, "no") in {"no", "0"}
            for k in (
                "indoor",
                "covered",
                "building",
                "building:part",
                "layer",
                "level",
                "abandoned",
                "construction",
                "disused",
                "demolished",
                "ruins",
            )
        )
        and not any(k in tags for k in ("highway", "railway", "note", "description"))
        and tags.get("hoops", "2") == "2"
    )


def _profile(tags, width, length):
    """Admit one plausible playing rectangle. Never divide a bank of courts."""
    sport, surface = tags["sport"], tags.get("surface")
    ratio = length / width
    if sport in ("beachvolleyball", "volleyball"):
        return (
            surface == "sand"
            and 7.4 <= width <= 10.8
            and 15 <= length <= 21
            and 1.7 <= ratio <= 2.35
        )
    if surface not in {
        None,
        "asphalt",
        "concrete",
        "paved",
        "acrylic",
        "clay",
        "artificial_turf",
    }:
        return False
    if sport == "tennis":
        # Painted rectangle or an individual slab with runoff. A long
        # rectangle twice the width of the marked court is ambiguous.
        return 1.76 <= ratio <= 2.42 and (
            (9.9 <= width <= 12.8 and 22 <= length <= 26.6)
            or (14 <= width <= 19.7 and 30 <= length <= 38.4)
        )
    if sport == "basketball":
        return (
            12.6 <= width <= 17.6
            and 21.5 <= length <= 31.3
            and 1.43 <= ratio <= 2.06
            and surface not in {"clay", "artificial_turf"}
        )
    return (
        sport == "pickleball"
        and 5.6 <= width <= 7.3
        and 12.3 <= length <= 15.5
        and 1.88 <= ratio <= 2.45
    )


def _frame(g):
    """Long and short unit vectors in UTM. Keep the original ring as clip."""
    if g.geom_type != "Polygon" or g.is_empty or not g.is_valid or g.interiors:
        return None
    # Recentre first. Rotated envelopes lose precision near UTM northing 4e6.
    origin = np.array(g.exterior.coords[0])
    box = sh.Polygon(sh.get_coordinates(g) - origin).minimum_rotated_rectangle
    if g.area < 55 or g.area < box.area * 0.94:
        return None
    d = np.diff(sh.get_coordinates(box)[:3], axis=0)
    size = np.linalg.norm(d, axis=1)
    long = int(size.argmax())
    width, length = size[1 - long], size[long]
    axes = (d / size[:, None])[[1 - long, long]]
    return origin + box.centroid.coords[0], axes, float(width), float(length)


def _road_guards(polygons, roads, radii):
    """Cheap geographic rejection then actual projected brush distance.

    Search through one cell diagonal and curb rounding. Keep the road
    brush for each affected polygon, including the unindexed city core.
    """
    hits = {}
    if not len(polygons):
        return hits
    index = sh.STRtree(polygons)
    shapes = project(_location(np.asarray(polygons, object)))
    for start in range(0, len(roads), 4096):
        lines = sh.from_wkb(np.asarray(roads[start : start + 4096], dtype=object))
        guard = np.asarray(radii[start : start + 4096], float) + 0.16
        # The smallest singular value of strip_xy exceeds 21k samples
        # per degree. This broad search includes path caps and long links.
        i, j = index.query(lines, predicate="dwithin", distance=(guard + 1.42) / 21000)
        if len(i):
            nearby = project(_location(lines[i]))
            d = sh.distance(shapes[j], nearby)
            for k in np.flatnonzero(d <= guard[i] + 1.42):
                hits.setdefault(int(j[k]), []).append((nearby[k], guard[i[k]]))
    return hits


def _eligible(data):
    raw, reserves, members, roads, radii = data
    reserved = sh.STRtree(reserves)
    all_pitches = sh.STRtree([row[3] for row in raw])
    holds, found = Counter(), Counter()
    candidates, rings = [], []
    for uid, version, tags, ring in sorted(raw, key=lambda row: row[0]):
        g = _location(ring)
        drawn = project(g)
        a, b, c, d = drawn.bounds
        if a < LEFT or b < TOP or c >= LEFT + WIDTH or d >= TOP + HEIGHT:
            continue
        found[tags["sport"]] += 1
        if uid in OWNED or any(
            a < r and c > l and b < bottom and d > top for l, top, r, bottom in WINDOWS
        ):
            holds["registered_site"] += 1
            continue
        if uid in UNCERTAIN:
            holds["uncertain_survey"] += 1
            continue
        if uid in members or not _outdoor(tags):
            holds["tags_or_relation"] += 1
            continue
        frame = _frame(g)
        if frame is None or not _profile(tags, frame[2], frame[3]):
            holds["unresolved_shape"] += 1
            continue
        if len(reserved.query(ring, predicate="intersects")):
            holds["school_worship_or_other_surface"] += 1
            continue
        # Even an oversized rejected way can contradict a smaller court.
        # Keep measured singles in a same-sport complex, never a tennis
        # rectangle inside basketball paint or another shared-use pad.
        if any(
            raw[j][2]["sport"] != tags["sport"]
            and (not raw[j][3].is_valid or ring.relate_pattern(raw[j][3], "T********"))
            for j in all_pitches.query(ring)
        ):
            holds["mixed_use"] += 1
            continue
        candidates.append((uid, version, tags, drawn, frame))
        rings.append(ring)

    # Reject both owners on overlapping interiors. A shared boundary
    # between two single courts will be integrated once per sample.
    tree = sh.STRtree(rings)
    conflicts = set()
    for k, ring in enumerate(rings):
        for j in tree.query(ring):
            if j < k and ring.relate_pattern(rings[j], "T********"):
                conflicts.update((k, int(j)))
    guards = _road_guards(rings, roads, radii)
    holds["overlap"] = len(conflicts)
    safe = [
        (*c, guards.get(i, ())) for i, c in enumerate(candidates) if i not in conflicts
    ]
    return safe, found, holds


# Court and paint colours are broad daylight material estimates. Service
# lines are widened like westparks._courts so they survive the native taps.
LINE = (181, 193, 177)
PIGMENT = {
    "clay": (151, 116, 95),
    "artificial_turf": (91, 129, 93),
    "acrylic": (73, 117, 141),
    "asphalt": (111, 116, 116),
    "concrete": (146, 143, 132),
    "sand": (182, 163, 131),
}


def _tones(tags, x, y, width, length, green=False):
    """x,y are unsigned metres from the measured minor and major axes."""
    sport = tags["sport"]
    hoop = sport == "basketball"
    base = PIGMENT.get(tags.get("surface"), (131, 128, 117) if hoop else (76, 116, 126))
    if green:
        base = (101, 133, 107)
    half_w, half_l = width / 2, length / 2
    if sport == "tennis" and length >= 30:
        half_w, half_l = 5.485, 11.885
    inside = (x <= half_w) & (y <= half_l)
    rgb = np.where(inside[:, None], base, (102, 135, 108))
    stripe = ((half_w - x < 0.54) | (half_l - y < 0.54)) & inside
    if hoop:
        # One opposing pair only. Avoid estimating a second half court
        # behind one-hoop tags, or painting arcs through adjacent games.
        key = (x < 2.3) & (half_l - y < 5.5)
        rgb[key] = (104, 117, 118)
        stripe |= (y < 0.33) | ((x < 2.3) & (abs(half_l - y - 5.5) < 0.24))
        if length >= 25:
            stripe |= abs(np.hypot(x, y) - 1.82) < 0.24
    elif sport == "tennis":
        stripe |= inside & (
            ((abs(y - 6.4) < 0.29) & (x <= 4.1)) | ((x < 0.25) & (y < 6.4))
        )
        if half_w >= 5.15:
            stripe |= inside & (abs(x - 4.1) < 0.21)
    else:
        # A typical pickleball court occupies only 8–9 native cells.
        # Make a single quiet blue-green field with a narrow edge.
        stripe = inside & ((half_w - x < 0.33) | (half_l - y < 0.33))
    rgb[stripe] = LINE
    if not hoop and sport != "pickleball" and length * width >= 100:
        rgb[(y < 0.45) & inside] = (
            (66, 86, 82) if sport == "tennis" else (126, 121, 106)
        )
    return rgb


def _samples(item):
    """Sample the *original* ring, in the same ground frame as VPR1."""
    uid, _, tags, g, (origin, axes, width, length), guards = item
    left, top, right, bottom = g.bounds
    y, x = np.mgrid[round(top) : round(bottom) + 1, round(left) : round(right) + 1]
    inside = (x >= LEFT) & (x < LEFT + WIDTH) & (y >= TOP) & (y < TOP + HEIGHT)
    x, y = x[inside], y[inside]
    if guards:
        footprint = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
        keep = np.ones(len(x), bool)
        for path, radius in guards:
            keep &= ~sh.dwithin(footprint, path, radius)
        x, y = x[keep], y[keep]
    # 8 x 8 integration avoids a bright staircase on diagonal lines.
    a, b = np.mgrid[0:8, 0:8].reshape(2, -1)
    u, v = x[:, None] + (a - 3.5) / 8, y[:, None] + (b - 3.5) / 8
    sh.prepare(g)
    i, j = np.nonzero(sh.contains_xy(g, u, v))
    if not len(i):
        return x[:0], y[:0], np.empty((0, 3)), x[:0]
    q = np.column_stack(utm(u[i, j], v[i, j]))
    across, along = np.abs((q - origin) @ axes.T).T
    rgb = _tones(tags, across, along, width, length, uid in GREEN)
    counts = np.bincount(i, minlength=len(x))
    sums = np.column_stack([np.bincount(i, channel, len(x)) for channel in rgb.T])
    keep = counts >= 5
    return x[keep], y[keep], sums[keep], counts[keep]


def _occupied(parts, x, y):
    """Veto any existing VPR sample, including unsigned daylight-only coats."""
    address = (tile(x, y) * 65536 + y % 256 * 256 + x % 256).astype("u4")
    used = np.zeros(len(x), bool)
    if not len(x):
        return used
    order = np.argsort(address)
    sorted_keys = address[order]
    for part in parts:
        keys = part["key"]
        if not len(keys):
            continue
        # The base plate is sorted. Small appended modules may be unordered.
        if len(keys) > len(x) and np.all(keys[1:] >= keys[:-1]):
            at = np.minimum(np.searchsorted(keys, address), len(keys) - 1)
            used |= keys[at] == address
        else:
            at = np.minimum(np.searchsorted(sorted_keys, keys), len(x) - 1)
            used[order[at[sorted_keys[at] == keys]]] = True
    # Repeat the decision for every source touching a shared boundary.
    return np.isin(address, address[used]) if used.any() else used


def _ground(survey, x, y):
    """Only open SUN1, west and Summerlin receivers. Inputs are city-only."""
    ok = np.zeros(len(x), bool)
    for l, r, src, offset in (
        (-867, 4893, survey.sun, 33),
        (-3555, -867, survey.west[0], 33 + 6 * 2688 * 4864),
        (-6243, -3555, survey.west[1], 33 + 6 * 2688 * 4864),
    ):
        m = (x >= l) & (x < r)
        u, v = x[m] - l, y[m] + 1664
        addr = v // 2 * ((r - l) // 2) + u // 2
        bit = 1 << (u % 2 + 2 * (v % 2))
        ok[m] = (src[offset + 2 * addr] & bit) != 0
    return ok


def _city_free(survey, x, y):
    from .aviation import _canopy
    from .boulderhomes import _pavement

    base = Path(survey.sun.filename).parent
    return (
        _ground(survey, x, y)
        & ~survey.faces(x, y).any(axis=1)
        & ~_canopy(base, x, y)
        & ~_pavement(base, x, y)
    )


def _clearance(layer, survey, x, y):
    core = city(x, y)
    prior = np.zeros(len(x), bool)
    visible = survey.rise(x, y) == 0
    for index, take in enumerate((core, ~core)):
        if take.any():
            u, v = x[take], y[take]
            prior[take] = _occupied(layer.parts[index], u, v)
            # Only finished BSN1 ground. Roads, trees, light sources,
            # roofs, missing packets and unregistered ground stay intact.
            visible[take] &= (
                _city_free(survey, u, v) if index == 0 else survey.kind(u, v) == 1
            )
    return prior, visible


def _coalesce(x, y, sums, taps):
    """Adjacent court margins may share a pixel but never a covered tap."""
    key = (y - TOP) * WIDTH + x - LEFT
    _, first, inverse = np.unique(key, return_index=True, return_inverse=True)
    area = np.bincount(inverse, weights=taps)
    if np.any(area > 64):
        raise ValueError("Overlapping court coverage")
    rgb = np.column_stack([np.bincount(inverse, weights=s) for s in sums.T])
    alpha = np.rint(230 * area / 64).astype("i4")
    return x[first], y[first], paint(rgb / area[:, None]), alpha


def _summary(rows):
    """Pick representative groups using actual accepted paint, no named waypoints."""
    result = {}
    for sheet in ("city", "rim"):
        for sport in SPORTS:
            group = [p for p in rows if p[:2] == (sheet, sport)]
            if not group:
                continue
            points = np.array([p[2:4] for p in group])
            best = -1
            for i, point in enumerate(points):
                near = (np.abs(points - point) < (100, 70)).all(axis=1)
                score = int(near.sum())
                if score > best:
                    best, choice = score, i
            _, _, u, v, way, version = group[choice]
            result[sheet + "_" + sport] = {
                "courts": len(group),
                "way": way,
                "version": version,
                "pan": [round(2 * u - 1280), round(2 * v - 832)],
                "nearby_including_self": best,
            }
    return result


def _render(layer, survey, candidates, found, holds):
    holds = Counter(holds)
    rows = []
    count = c = tagged = 0
    if candidates:
        samples = [_samples(item) for item in candidates]
        x, y, rgb, taps = (np.concatenate(col) for col in zip(*samples, strict=True))
        owner = np.repeat(np.arange(len(samples)), [len(s[0]) for s in samples])
        old, visible = _clearance(layer, survey, x, y)
        # If an earlier artist has started on this court, leave it alone.
        # A small road, roof or tree edge can clip coverage but never
        # acquire paint. Avoid a recognisably truncated playing surface.
        n = len(candidates)
        claimed = np.bincount(owner, weights=old, minlength=n) > 0
        covered = np.bincount(owner, weights=taps * visible, minlength=n)
        area = np.array([item[3].area for item in candidates])
        keep = ~claimed & (covered >= 0.80 * 64 * area)
        holds["earlier_art"] = int(claimed.sum())
        holds["edge_or_obstruction"] = int((~claimed & ~keep).sum())
        for k in np.flatnonzero(keep):
            uid, version, tags, shape, _, _ = candidates[k]
            u, v = shape.centroid.coords[0]
            sheet = "city" if city(u, v) else "rim"
            rows.append((sheet, tags["sport"], u, v, uid, version))
            tagged += int("surface" in tags)
        valid = visible & keep[owner]
        if valid.any():
            x, y, day, alpha = _coalesce(x[valid], y[valid], rgb[valid], taps[valid])
            c = int(city(x, y).sum())
            if c > CITY_LIMIT:
                raise ValueError("Court additions exceed city budget")
            count = layer.add(x, y, day, 0, alpha, 0)
    return {
        "ways": dict(found),
        "held": dict(holds),
        "courts": len(rows),
        "surface_tagged": tagged,
        "samples": count,
        "city": c,
        "rim": count - c,
        "examples": _summary(rows),
    }


def add(layer, survey, root):
    """Append once after the existing VPR1 sections. Use no relief or night words."""
    return _render(layer, survey, *_eligible(_survey(root)))
