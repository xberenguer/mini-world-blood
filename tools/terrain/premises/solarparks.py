"""Muted daylight materials for mapped photovoltaic surfaces and sun shelters.

Run add(layer, survey, root) with root/nevada-latest.osm.pbf on the
registered Vegas edition. Geometry only from the pinned OpenStreetMap
snapshot (© OpenStreetMap contributors, ODbL 1.0). The palette is an
illustrative material, not measured albedo. No new heights or light sources.
"""

from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh

from tools.terrain.premises.layers import (
    HEIGHT,
    LEFT,
    TOP,
    WIDTH,
    city,
    paint,
    project,
    tile,
)
from tools.terrain.south_district.grid import PBF, XY, verified

FILTERS = (
    ("location", "roof"),
    ("location", "rooftop"),
    ("location", "roof;rooftop"),
    ("generator:place", "roof"),
    ("building", "roof"),
    ("building", "carport"),
    ("shelter_type", "sun_shelter"),
    ("man_made", "shade_sail"),
)
BOUNDS = sh.box(LEFT, TOP, LEFT + WIDTH - 1, TOP + HEIGHT - 1)


def category(t):
    """Require explicit structure evidence. Ignore utility fields and schemes."""
    if any(
        t.get(k, "no") not in ("no", "false", "0")
        for k in (
            "construction",
            "proposed",
            "disused",
            "abandoned",
            "demolished",
            "removed",
            "temporary",
            "indoor",
            "ruins",
        )
    ):
        return None
    if any(
        k in t
        for k in (
            "construction:power",
            "disused:power",
            "abandoned:power",
            "proposed:power",
            "demolished:power",
        )
    ):
        return None
    if t.get("location") in ("surface", "ground", "underground", "indoor"):
        return None
    if t.get("power") == "generator" and t.get("generator:source") == "solar":
        if (
            t.get("generator:method") != "photovoltaic"
            or t.get("generator:type") != "solar_photovoltaic_panel"
        ):
            return None
        if t.get("building") in ("roof", "carport"):
            return "canopy"
        if (
            t.get("location") in ("roof", "rooftop", "roof;rooftop")
            or t.get("generator:place") == "roof"
        ):
            return "roof"
    if t.get("shelter_type") == "sun_shelter" or t.get("man_made") == "shade_sail":
        return "shade"
    return None


def outline(outer, inner):
    """Reject broken or touching rings instead of approximating a footprint."""
    if not outer:
        return None
    parts = []
    for lines in (outer, inner):
        if not lines:
            parts.append(sh.Polygon())
            continue
        rings = sh.get_parts(sh.line_merge(sh.MultiLineString(lines)))
        if not all(g.is_ring for g in rings):
            return None
        poly = sh.MultiPolygon([sh.Polygon(g.coords) for g in rings])
        if not poly.is_valid:
            return None
        parts.append(poly)
    area, holes = parts
    if not holes.is_empty:
        if not sh.contains_properly(area, holes):
            return None
        area = area.difference(holes)
    return area


def plans(path):
    """Read only the selected ways and their nodes, including multipolygon
    members. No statewide node cache or generated files.
    """
    import osmium as osm

    verified(path, pins={"nevada-latest.osm.pbf": PBF})
    pool = osm.io.ThreadPool(1)

    def rows(entity, selector):
        return osm.FileProcessor(path, entity, thread_pool=pool).with_filter(selector)

    members, groups, direct, ways = set(), [], [], {}
    for rel in rows(osm.osm.RELATION, osm.filter.TagFilter(*FILTERS)):
        family = category(rel.tags)
        if not family or rel.tags.get("type") != "multipolygon":
            continue
        edges = [
            (m.ref, m.role)
            for m in rel.members
            if m.type == "w" and m.role in ("outer", "inner")
        ]
        if len(edges) != len(rel.members) or not edges:
            continue
        members.update(i for i, _ in edges)
        groups.append((f"r{rel.id}v{rel.version}", family, edges))
    for way in rows(osm.osm.WAY, osm.filter.TagFilter(*FILTERS)):
        family = category(way.tags)
        if not family or way.id in members or not way.is_closed() or len(way.nodes) < 4:
            continue
        ways[way.id] = [n.ref for n in way.nodes]
        direct.append((f"w{way.id}v{way.version}", family, [(way.id, "outer")]))
    if members:
        for way in rows(osm.osm.WAY, osm.filter.IdFilter(members)):
            ways[way.id] = [n.ref for n in way.nodes]
    need = {n for refs in ways.values() for n in refs}
    if not need:
        return
    # libosmium's sparse ID bitmap can reserve hundreds of MiB for this
    # handful of scattered node ranges. A streaming set lookup stays small.
    points = {
        n.id: (n.location.lon, n.location.lat)
        for n in osm.FileProcessor(path, osm.osm.NODE, thread_pool=pool)
        if n.id in need
    }
    lon, lat = np.array(list(points.values())).T
    east, north = XY(lon, lat)
    coords = dict(zip(points, zip(east, north, strict=True), strict=True))
    for oid, family, edges in direct + groups:
        if not all(
            w in ways and len(ways[w]) >= 2 and all(n in coords for n in ways[w])
            for w, _ in edges
        ):
            continue
        rings = [
            [[coords[n] for n in ways[w]] for w, kind in edges if kind == role]
            for role in ("outer", "inner")
        ]
        area = outline(*rings)
        if area is None or area.is_empty or not 2 <= area.area <= 60000:
            continue
        projected = project(area)
        if not projected.is_valid or not BOUNDS.covers(projected):
            continue
        for index, part in enumerate(sh.get_parts(projected)):
            x0, y0, x1, y1 = part.bounds
            if part.area >= 0.18 and max(x1 - x0, y1 - y0) < 220:
                yield f"{oid}/{index}", family, part


LIMITS = (200_000, 1_000_000)


def taps(p):
    """Four area probes per native half-tap. The rim is strictly inboard."""
    a, b, c, d = p.bounds
    v, u = np.mgrid[
        int(np.floor(2 * b)) : int(np.ceil(2 * d)) + 2,
        int(np.floor(2 * a)) : int(np.ceil(2 * c)) + 2,
    ].reshape(2, -1)
    x = u[:, None] * 0.5 - 0.25 + np.array([-0.125, 0.125, -0.125, 0.125])
    y = v[:, None] * 0.5 - 0.25 + np.array([-0.125, -0.125, 0.125, 0.125])
    sh.prepare(p)
    cover = sh.contains_xy(p, x, y).sum(1)
    keep = cover != 0
    # The only edge treatment follows each mapped perimeter and opening.
    # No module spacing, invented rows or light-facing gradient.
    inset = p.buffer(-0.12)
    sh.prepare(inset)
    body = sh.contains_xy(inset, x[keep], y[keep]).sum(1)
    return u[keep], v[keep], cover[keep], np.minimum(body, cover[keep])


def address(x, y):
    return (tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("u4")


def claimed(layer, keys):
    """Include earlier contributors in this bake, even unsorted or signed.
    Limit each temporary lookup to a small fraction of a plate.
    """
    if not len(keys):
        return np.zeros(0, bool)
    test, inverse = np.unique(keys, return_inverse=True)
    ordered = np.append(test, np.uint32(0xFFFFFFFF))
    occupied = np.zeros(len(ordered), bool)
    for parts in layer.parts:
        for part in parts:
            for begin in range(0, len(part), 65536):
                q = part["key"][begin : begin + 65536]
                i = ordered.searchsorted(q)
                occupied[i[q == ordered[i]]] = True
    return occupied[inverse]


def reserved(x, y):
    # Those fine plans have their own surveyed surfaces, including the
    # convention-centre arrays. Do not tint their older underlying receivers.
    from tools.terrain.pecos.sources import BLOCK
    from tools.terrain.south_district.grid import BAY, SILVER

    # The illustrated Strip and both wings replace these survey pixels.
    # Reserve them at every zoom, including ordinary signed corrections.
    held = (x >= -99) & (x < 1380) & (y >= 0) & (y < 832)
    for left, top, w, h in (BAY, SILVER, BLOCK):
        held |= (x >= left) & (x < left + w) & (y >= top) & (y < top + h)
    return held


def exposed(survey, x, y, h):
    """Require an existing native raised roof. A coarse caster is insufficient.

    All four RFS1 taps must be clear at the exact projected height. At
    the rim require BSN1's existing roof material at the display address
    and a bright cap, not its darker vertical return. MWLW alone does
    not distinguish cap from facade, so those addresses stay untouched.
    """
    from tools.terrain.premises.freight import _finish

    core = city(x, y)
    ok = np.zeros(len(x), bool)
    rgb = np.full((len(x), 3), [198.0, 183.0, 168.0])
    fine = core & (x >= -867)
    if fine.any():
        face = survey.faces(x[fine], y[fine])
        ok[fine] = (face == h[fine, None]).all(1)
    if (~core).any():
        k, day = _finish(survey, x[~core], y[~core])
        ok[~core] = (k == 3) & (day.min(1) >= 140)
        rgb[~core] = day
    return ok, rgb


def ground_clear(survey, x, y):
    """Reserve pavement, tree and car brushes as well as ground-level roads."""
    from tools.terrain.premises.aviation import _canopy
    from tools.terrain.premises.boulderhomes import _pavement

    good = np.zeros(len(x), bool)
    core = city(x, y)
    if core.any():
        base = Path(survey.sun.filename).parent
        a, b = x[core], y[core]
        good[core] = ~(_pavement(base, a, b) | _canopy(base, a, b))
    if (~core).any():
        good[~core] = survey.kind(x[~core], y[~core]) == 3
    return good


def guard(layer, survey, u, v):
    """Translate a ground half-row once. Odd heights swap upper/lower taps."""
    x, base = u // 2, v // 2
    inside = (x >= LEFT) & (x < LEFT + WIDTH) & (base >= TOP) & (base < TOP + HEIGHT)
    h = np.zeros(len(x), "i4")
    h[inside] = survey.rise(x[inside], base[inside])
    y = (v - h) // 2
    safe = (
        inside
        & (h >= 1)
        & (h <= 12)
        & (y >= TOP)
        & (city(x, y) == city(x, base))
        & ~reserved(x, base)
        & ~reserved(x, y)
    )
    # A site cannot authorize a different panel merely because the
    # neighboring roof's caster protrudes into its plan.
    chosen = np.flatnonzero(safe)
    raw = np.full((len(x), 3), 0.0, dtype="f4")
    if len(chosen):
        a, b, c = x[chosen], base[chosen], y[chosen]
        clear, rgb = exposed(survey, a, c, h[chosen])
        raw[chosen] = rgb
        mask = np.flatnonzero(clear)
        if len(mask):
            both = np.r_[address(a[mask], c[mask]), address(a[mask], b[mask])]
            occupied = claimed(layer, both).reshape(2, -1).any(0)
            clear[mask] &= ~occupied
        mask = np.flatnonzero(clear)
        if len(mask):
            points = np.unique(
                np.column_stack((np.tile(a[mask], 2), np.r_[b[mask], c[mask]])),
                axis=0,
                return_inverse=True,
            )
            unique, index = points
            allowed = ground_clear(survey, *unique.T)
            clear[mask] &= allowed[index].reshape(2, -1).all(0)
        safe[chosen] &= clear
    return x, y, h, raw, safe


def material(base, shade, area, body):
    """Signed daylight-only deltas. Never brighten an existing bright roof."""
    interior = body / np.maximum(1, area)
    # Retain the grain and local differences of the underlying roof.
    # Keep the tint on the blue-grey side of local concrete even where the
    # original roof starts warm. A brighter substrate retains a lighter cap.
    local = np.clip((base.mean(1, keepdims=True) - 180.0) * 0.48, -9.0, 21.0)
    cool = np.clip((np.array([127.0, 139.0, 153.0]) + local - base) * 1.25, -121, 0)
    cloth = np.clip((np.array([150.0, 140.0, 119.0]) - base) * 0.64, -48, 0)
    delta = np.where(shade[:, None], cloth, cool)
    delta *= (0.74 + 0.26 * interior)[:, None]
    alpha = np.rint(194 * np.sqrt(area / 16.0)).astype(int)
    return paint(128 + delta), alpha


def resolve(u, v, owner, cover, body, x, y, h, visible):
    """Keep one owner per tap, no double darkening or mixed heights."""
    at = np.flatnonzero(visible)
    if not len(at):
        return at, at, at
    key = address(x[at], y[at]).astype("i8")
    tap = 4 * key + (u[at] % 2) + 2 * ((v[at] - h[at]) % 2)
    order = np.lexsort((owner[at], -cover[at], tap))
    subset = order[np.r_[True, np.diff(tap[order]) != 0]]
    i = at[subset]
    # Reduce the four native taps, retaining actual coverage.
    start = np.flatnonzero(np.r_[True, np.diff(key[subset]) != 0])
    area = np.add.reduceat(cover[i], start)
    matte = np.add.reduceat(body[i], start)
    clear = (area >= 4) & (
        np.minimum.reduceat(h[i], start) == np.maximum.reduceat(h[i], start)
    )
    return i[start[clear]], area[clear], matte[clear]


def apply(layer, survey, parts):
    if not parts:
        return {"city": 0, "rim": 0, "components": 0, "exposed": 0}
    samples = [taps(p) for _, _, p in parts]
    owner = np.repeat(np.arange(len(parts)), [len(s[0]) for s in samples])
    u, v, cover, body = (np.concatenate(c) for c in zip(*samples, strict=True))
    del samples
    x, y, h, rgb, good = guard(layer, survey, u, v)
    # A partial overlap between independent surfaces is not a registration.
    total = np.bincount(owner, weights=cover, minlength=len(parts))
    hit = np.bincount(owner[good], weights=cover[good], minlength=len(parts))
    reliable = (hit >= 0.45 * total) & (hit >= 5)
    good &= reliable[owner]
    i, area, matte = resolve(u, v, owner, cover, body, x, y, h, good)
    families = np.array([f for _, f, _ in parts])
    ids = owner[i]
    a, b = x[i], y[i]
    day, alpha = material(rgb[i], families[ids] == "shade", area, matte)
    core = city(a, b)
    counts = int(core.sum()), int((~core).sum())
    if any(count >= limit for count, limit in zip(counts, LIMITS, strict=True)):
        raise ValueError("Solar material budget exceeded")
    if len(i):
        layer.add(a, b, day, 0, alpha, 128 + h[i])
    seen, density = np.unique(ids, return_counts=True)
    # The largest exposed component in each family on each sheet gives
    # a reproducible ordinary-camera probe without naming any household.
    probes = []
    for sheet, mask in (("city", core), ("rim", ~core)):
        for family in ("roof", "canopy", "shade"):
            matching = np.isin(seen, ids[mask]) & (families[seen] == family)
            if not matching.any():
                continue
            item = seen[matching][density[matching].argmax()]
            chosen = mask & (ids == item)
            probes.append(
                {
                    "sheet": sheet,
                    "family": family,
                    "source": parts[item][0],
                    "samples": int(chosen.sum()),
                    "camera": [
                        round(2 * float(a[chosen].mean()) - 1280),
                        round(2 * float(b[chosen].mean()) - 832),
                    ],
                }
            )
    return {
        "city": counts[0],
        "rim": counts[1],
        "components": len(parts),
        "exposed": len(seen),
        "osm_objects": len({n.split("/")[0] for n, _, _ in parts}),
        "visible_objects": len({parts[j][0].split("/")[0] for j in seen}),
        "probes": probes,
        "plans": dict(Counter(families.tolist())),
        "visible": dict(Counter(families[seen].tolist())),
        "samples": dict(Counter(families[ids].tolist())),
    }


def add(layer, survey, root):
    return apply(layer, survey, list(plans(Path(root) / "nevada-latest.osm.pbf")))
