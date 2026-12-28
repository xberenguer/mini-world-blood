"""Select additional light positions outside the original city. Offline only.

Combine a pinned OSM street lamp observation with a street or freeway,
cross-checking the city inventory (including records not used for VLP1),
the regional surface, registered building spans and coarse night exposure.
No placement by interpolation. Edit timestamps do not date installation.

Sources © OpenStreetMap contributors, City of Las Vegas, Microsoft,
Overture, Earth Observation Group. See docs/REGIONALTRAFFIC.md.
"""

import hashlib
import math
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

import lamp_source as ls
from terrain.export import HOMES, SUPPLEMENTS, SURVEY, copy_checked

NEVADA = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
FREEWAYS = {"trunk", "trunk_link", "motorway", "motorway_link"}
Q = ls.Q


def high_mast(tags):
    return (
        tags.get("lamp_mount") == "high_mast"
        or tags.get("tower:type") == "lighting"
        or tags.get("description") == "freeway mast light"
    )


def is_post(tags):
    return (
        tags.get("lamp_mount") in ("straight_mast", "bent_arm", "bent_mast")
        or tags.get("support") == "pole"
    )


def unsupported(tags):
    return (
        tags.get("man_made", "") not in ("", "mast")
        or tags.get("lamp_mount") == "bollard"
        or tags.get("support") in ("ceiling", "pedestal")
        or any(
            k in tags
            for k in ("traffic_sign", "camera:type", "surveillance:type", "note", "maxspeed")
        )
    )


@dataclass(slots=True)
class Roadside:
    gap: float = math.inf
    unlit: float = math.inf
    hazard: float = math.inf
    highway: float = math.inf
    adjacent: int = 0
    masts: int = 0
    close: bool = False
    building: bool = False
    glow: bool = False
    dark: bool = False
    bright: bool = False


def feed(survey, tag):
    with (survey / (tag + "s.jsonl")).open("rb") as f:
        yield from ls.checked_lines(f, getattr(ls.REVIEWED, tag + "s"), tag)


def metadata(pbf, survey):
    """The road extract omits secondary assets, so check original node tags."""
    import osmium

    keep = {
        n: ls.Lamp(n, x, y, "OSM", "")
        for n, x, y, t in feed(survey, "node")
        if t.get("highway") == "street_lamp"
        and ls.inside(x, y, ls.OUTER)
        and not ls.inside(x, y, ls.SEAM)
    }
    h = hashlib.sha256()
    with pbf.open("rb") as f:
        while part := f.read(262144):
            h.update(part)
    if h.hexdigest() != NEVADA:
        raise ValueError("Different Nevada map")
    tags = {}
    for pt in osmium.FileProcessor(pbf, osmium.osm.NODE).with_filter(
        osmium.filter.TagFilter(("highway", "street_lamp"))
    ):
        if pt.id in keep:
            tags[pt.id] = dict(pt.tags)
    if len(keep) != 6490 or tags.keys() != keep.keys():
        raise ValueError("Missing lamp observations")
    return list(keep.values()), tags


def municipal(items, snapshot):
    grid = ls.build_grid(items)
    for _, g in ls.inventory(snapshot, ls.REVIEWED):
        if not g:
            continue
        x, y = ls.project(g["x"], g["y"])
        for p in ls.neighbors(grid, x, y, x, y):
            if abs(ls.metres(x - p.x, y - p.y)) <= 15:
                p.why = "municipal"


def roadside(items, tags, survey):
    """Measure nearby alternatives too, including ramps and both carriageways."""
    controls = {
        n
        for n, x, y, t in feed(survey, "node")
        if t.get("barrier", "no") not in ls.OFF | {"kerb", "entrance"}
        or any(t.get(k, "yes") not in ls.OK for k in ls.ACCESS)
    }
    grid = ls.build_grid(items)
    checks = {p.oid: Roadside() for p in items}

    def nearby(x, y, u, v, r):
        dx = math.ceil(Q * r * math.hypot(ls.A, ls.B))
        dy = math.ceil(Q * r * math.hypot(ls.C, ls.D))
        start, end = min(x, u) - dx, max(x, u) + dx
        top, base = min(y, v) - dy, max(y, v) + dy
        for i in range(start // ls.GRID, end // ls.GRID + 1):
            for j in range(top // ls.GRID, base // ls.GRID + 1):
                for pole in grid.get((i, j), ()):
                    if start <= pole.x <= end and top <= pole.y <= base:
                        yield pole

    for p in items:
        site = checks[p.oid]
        for q in nearby(p.x, p.y, p.x, p.y, 160):
            if p.oid == q.oid:
                continue
            d = abs(ls.metres(p.x - q.x, p.y - q.y))
            if d < 9:
                site.close = True
            if d <= 160:
                site.adjacent += 1
                site.masts += int(high_mast(tags[q.oid]) and not unsupported(tags[q.oid]))
    for _, rank, t, nodes in feed(survey, "way"):
        off = t.get("lit") in ls.OFF
        # Apply the structure/access checks to every class. A lighting tower
        # may stand beside the freeway even where there is no surface street.
        width = ls.corridor(t, rank)[0]
        hazard = (
            ls.hold(dict(t, highway="primary", name="check"))
            or t.get("location") in ("underground", "indoor", "underwater")
            or any(n in controls for n, x, y in nodes)
        )
        for (_, x, y), (_, u, v) in zip(nodes, nodes[1:]):
            if x == u and y == v:
                continue
            vec = ls.metres(u - x, v - y)
            for p in nearby(x, y, u, v, 64):
                delta = ls.metres(p.x - x, p.y - y)
                distance = abs(delta - vec * min(1, max(0, (delta / vec).real)))
                if distance > 64:
                    continue
                site = checks[p.oid]
                gap = distance - width / 2
                site.gap = min(gap, site.gap)
                if off:
                    site.unlit = min(gap, site.unlit)
                elif hazard:
                    site.hazard = min(gap, site.hazard)
                elif t["highway"] in FREEWAYS:
                    site.highway = min(gap, site.highway)
    return checks


def exclusions(items, checks, region):
    """Read only the relevant BSN1 blocks and VLT1 spans. Test the entire
    3x3 source neighborhood, including a roof lifted from the next tile.
    A night code, even a bright one, never supplies a position.
    """
    for name, size, pin in (*SURVEY, *SUPPLEMENTS, HOMES):
        if name in ("season.bin", "basin.bin", "mountain-lamps.bin") or (name, size, pin) == HOMES:
            with (region / name).open("rb") as f:
                copy_checked(f, size, pin)
    with (region / "basin.bin").open("rb") as basin, (region / "season.bin").open("rb") as season:
        basin.seek(4160)
        palette = struct.unpack("<1024I", basin.read(4096))
        directory = basin.read(10752 * 4)

        @lru_cache(maxsize=512)
        def light(x, y):
            a, b = x // 64, y // 64
            season.seek((b * 513 + a) * 24)
            p = season.read(48)
            season.seek(((b + 1) * 513 + a) * 24)
            q = season.read(48)
            u, v = x % 64, y % 64
            return (
                (p[4] * (64 - u) + p[28] * u) * (64 - v) + (q[4] * (64 - u) + q[28] * u) * v + 2048
            ) // 4096

        @lru_cache(maxsize=32)
        def tile(i):
            at = struct.unpack_from("<I", directory, i * 4)[0]
            if not at:
                return None
            basin.seek(at)
            head = basin.read(2056)
            elevated = struct.unpack_from("<H", head)[0] != 0
            return at + 3152 + 16384 * int(elevated), head

        @lru_cache(maxsize=128)
        def block(x, y):
            cell = tile((y // 32) * 128 + x // 32)
            if not cell:
                return None
            offset, head = cell
            index = struct.unpack_from("<H", head, 8 + 2 * (y % 32 * 32 + x % 32))[0]
            if not index:
                return None
            basin.seek(offset + 192 * (index - 1))
            return basin.read(192)

        spans = defaultdict(list)
        for p in sorted(items, key=lambda a: (a.y // 16384, a.x)):
            x = (p.x + 32) // 64 + 18944
            y = (p.y + 32) // 64 + 10752
            r = checks[p.oid]
            if not (6 <= x < 32762 and 6 <= y < 21498):
                r.dark = True
                continue
            u, v = x % 4, y % 2
            base = x - u
            top = y - v
            code = sum(
                light(base + i, top + j) * (4 - abs(u - i)) * (2 - abs(v - j))
                for i in (0, 4)
                for j in (0, 2)
            )
            r.dark = (code + 4) // 8 <= 40
            for i in range(x - 1, x + 2):
                for j in range(y - 1, y + 2):
                    row = block(i // 8, j // 8)
                    if not row:
                        continue
                    at = 3 * (j % 8 * 8 + i % 8)
                    pixel = int.from_bytes(row[at : at + 3], "little")
                    surface = pixel >> 20
                    r.building |= surface in (2, 3)
                    r.glow |= surface == 4
                    r.bright |= bool(palette[(pixel >> 10) & 1023] & 0x808080)
            for a in range(max(0, (x - 200) // 256), min(128, (x + 1) // 256 + 1)):
                for b in range((y - 1) // 256, min(84, (y + 14) // 256 + 1)):
                    spans[b * 128 + a].append((x, y, r))

    with (region / "lots.bin").open("rb") as lots:
        lots.seek(32)
        index = lots.read(10753 * 4)
        for i, points in sorted(spans.items()):
            start, end = struct.unpack_from("<II", index, i * 4)
            if start == end:
                continue
            lots.seek(32 + len(index) + 8 * start)
            rows = defaultdict(list)
            for x, y, r in points:
                for u in range(y - 1, y + 15):
                    rows[u].append((x, y, r))
            for u, v, width, _, height, _, _, _ in struct.iter_unpack(
                "<8B", lots.read(8 * (end - start))
            ):
                yy = 256 * (i // 128) + v
                xx = 256 * (i % 128) + u
                for x, y, r in rows.get(yy, ()):
                    if xx - 1 <= x <= xx + width and yy - (height + 1) // 3 <= y + 1:
                        r.building = True


def choose(p, t, r):
    if p.why or p.close or p.blocked or r.close:
        return "conflict"
    if unsupported(t):
        return "mixed"
    if r.unlit <= 16 or r.hazard <= 13 or r.gap < 1.5:
        return "road"
    if r.building or r.dark:
        return "terrain"
    if r.glow or r.bright:
        return "existing"
    if high_mast(t):
        if r.highway > 24 or r.masts == 0:
            return "isolated"
        # A lighting tower with no height class gets the small pool.
        return "mast" if t.get("lamp_mount") == "high_mast" else "tower"
    if ls.decision(p) == "accept":
        return "street"
    if is_post(t) and r.gap <= 9 and r.adjacent >= 2:
        return "post"
    return "other"


def select(pbf, region, survey, snapshot):
    points, tags = metadata(pbf, survey)
    municipal(points, snapshot)
    ls.match(points, feed(survey, "node"), feed(survey, "way"))
    checks = roadside(points, tags, survey)
    exclusions(points, checks, region)
    output = []
    seen = Counter()
    for p in points:
        kind = choose(p, tags[p.oid], checks[p.oid])
        seen[kind] += 1
        if kind in ("mast", "street", "post", "tower"):
            output.append((p.x, p.y, int(kind == "mast")))
    print("Lamp review", dict(sorted(seen.items())))
    return output
