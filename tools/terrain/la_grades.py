"""Offline Los Angeles grade matching. All coordinates in City Hall metres."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest, sha256
from pathlib import Path
from itertools import pairwise
from struct import pack, unpack_from
import re
import argparse
import os
import math
from tools.check_outer_pack import crc32c
import numpy as np
import shapely as sh

os.environ.setdefault("OSMIUM_USE_POOL_THREADS_FOR_PBF_PARSING", "false")
EDITION = "7f0305e2ebb6e1884f7afe2050da0a8dd00117bb25a8034b711b4b5cf129db62"
SOURCE = "451d2e4211704b0dfb1c96f32ff5644d058a50e24e2f447eec11bd0c3de0dd8f"
KEYS = ("highway", "bridge", "tunnel", "layer", "ref", "name")


def tagged(path):
    import osmium
    from pyproj import Transformer

    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != SOURCE:
            raise ValueError("Review new Southern California edition")
    pool = osmium.io.ThreadPool(1)
    ways = osmium.FileProcessor(str(path), osmium.osm.WAY, thread_pool=pool)
    # Restrict before building the node index. The source has millions
    # of ordinary roads that cannot be upper decks.
    ways = ways.with_filter(osmium.filter.KeyFilter("bridge"))
    picked = []
    ids = set()
    for w in ways:
        t = w.tags
        if "highway" not in t or t["bridge"] == "no":
            continue
        if len(w.nodes) < 2 or t.get("area") == "yes":
            continue
        nodes = [n.ref for n in w.nodes]
        ids.update(nodes)
        picked.append((w.id, {k: t[k] for k in KEYS if k in t}, nodes))

    nodes = osmium.FileProcessor(str(path), osmium.osm.NODE, thread_pool=pool)
    # Source IDs are sparse and can exceed ten billion. A dense bit
    # index here costs more than the complete road graph for this city.
    pos = {
        n.id: (n.lon, n.lat)
        for n in nodes
        if n.id in ids and -119.05 < n.lon < -117.44 and 33.46 < n.lat < 34.49
    }

    tx = Transformer.from_crs(4326, 32611, always_xy=True)
    for way, t, ns in picked:
        if not any(i in pos for i in ns):
            continue
        en = [tx.transform(*pos[i]) if i in pos else (0, 0) for i in ns]
        if not any(319800 <= x <= 448200 and 3711800 <= y <= 3808200 for x, y in en):
            continue
        yield (
            way,
            t,
            [
                (i, round(100 * (x - 385288)), round(100 * (y - 3768814)))
                for i, (x, y) in zip(ns, en)
                if i in pos
            ],
        )


REGIONAL = "1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7"
FREEWAY = "43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb"
LOCAL = "1c476e6e4d6938b27d0d8bd4fbbc278a67d025f358d27decda1851fb8d63b572"
ROUTES = [10, 405, 105, 210, 5, 605, 110, 118, 110, 710, 5, 5, 91, 60, 10]
HALF = [7.35, 8.6, 7.6, 3.2, 5.8, 3.85]
STREET_KEY = 8192


def check(folder, name, digest):
    path = folder / f"la-{name}.bin"
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Changed edition of {name}")
    return path


def xy(q):
    return complex(q[0], q[1])


def line(a, b):
    return sh.LineString([(a.real, a.imag), (b.real, b.imag)])


def axis(v):
    return v / abs(v)


def clamp(u):
    return max(0.0, min(1.0, u))


def project(z, a, b):
    return ((z - a) / (b - a)).real


def nearest(z, a, b):
    return a + clamp(project(z, a, b)) * (b - a)


class Map:
    def __init__(self, folder):
        roads = check(folder, "regional-roads", REGIONAL).read_bytes()
        flow = check(folder, "regional-traffic", FREEWAY).read_bytes()
        graph = check(folder, "graph", LOCAL)

        self.pts = np.memmap(graph, "<u4", "r", 7333828, (2090316, 5))
        self.tags = np.memmap(graph, "u1", "r", 49140148, (413802, 16))
        self.ways = self.tags.view("<u4")[:, 0]
        self.directory = np.frombuffer(roads, "<u4", 4609, 64)
        self.tier = np.repeat(
            np.tile(np.arange(6, dtype="i1"), 768), np.diff(self.directory)
        )

        self.xy = np.empty((883534, 4), dtype="i4")
        for t in range(768):
            low, high = map(int, self.directory[6 * t : 6 * t + 7 : 6])
            if high <= low:
                continue
            v = (
                np.frombuffer(roads, "<u2", 3 * (high - low), 18500 + 6 * low)
                .reshape((-1, 3))
                .astype("u8")
            )
            word = v[:, 0] + (v[:, 1] << 16) + (v[:, 2] << 32)
            for k in range(4):
                self.xy[low:high, k] = (((word >> (k * 11)) & 2047) * 2).astype(
                    "i4"
                ) + (t // 32 * 4000 - 56814 if k % 2 else t % 32 * 4000 - 65288)
        self.links = {}
        self.by_key = {}
        self.route = {}
        for i in range(30):
            first, end, total = unpack_from("<3I", flow, 64 + 32 * i)
            route = ROUTES[i // 2]
            path = []
            for j in range(first, end):
                val, hi = unpack_from("<2I", flow, 1024 + 8 * j)
                key = val & 1048575
                a, b = self.road(key)
                if val & 0x40000000:
                    a, b = b, a
                self.links[j] = (a, b, key, i)
                self.by_key[key] = j
                if path and abs(path[-1] - a) > 0.1:
                    raise ValueError(i, j, path[-1], a)
                if not path:
                    path.append(a)
                path.append(b)
            self.route[i] = route
        self.roadgroups = defaultdict(set)
        pts, attrs = self.pts, self.tags
        for start in range(0, len(pts), 65536):
            block = pts[start : start + 65536]
            ix = block[:, 4] & 0xFFFFFF
            hits = np.flatnonzero(
                ((attrs[ix, 12] & 4) != 0) & (block[:, 3] != 0xFFFFFFFF)
            )
            for j in hits:
                self.roadgroups[int(self.ways[ix[j]])].add(int(block[j, 3]) & 0x3FFFFF)

    def road(self, k):
        v = self.xy[k]
        return xy(v[:2]), xy(v[2:])

    def position(self, j):
        p = self.pts[j]
        return complex((int(p[0]) - 3852880) * 0.1, (int(p[1]) - 37688140) * 0.1)

    def road_range(self, x, y, margin):
        for j in range(
            max(0, int((y + 56814 - margin) // 4000)),
            min(24, int((y + 56814 + margin) // 4000) + 1),
        ):
            for i in range(
                max(0, int((x + 65288 - margin) // 4000)),
                min(32, int((x + 65288 + margin) // 4000) + 1),
            ):
                t = (j * 32 + i) * 6
                yield int(self.directory[t]), int(self.directory[t + 6])


@dataclass(frozen=True)
class Span:
    key: int
    way: int
    z: int
    tier: int
    a: complex
    b: complex
    half: float

    def info(self):
        return [
            self.key,
            self.way,
            self.z,
            self.tier,
            round(self.a.real, 2),
            round(self.a.imag, 2),
            round(self.b.real, 2),
            round(self.b.imag, 2),
            self.half,
        ]


def records(path):
    for w, t, pts in path:
        if len(pts) > 1:
            yield w, t, [complex(x * 0.01, y * 0.01) for n, x, y in pts]


# Match only crossable road decks. Respect the national inventory cuts already drawn
# on these records. They carry measured edge widths rather than a class estimate.
def deck_ways(path):
    for w, t, points in records(path):
        h = t.get("highway")
        if h not in (
            "motorway",
            "motorway_link",
            "trunk",
            "trunk_link",
            "primary",
            "primary_link",
            "secondary",
            "secondary_link",
            "tertiary",
            "tertiary_link",
            "unclassified",
            "residential",
            "living_street",
            "busway",
            "service",
        ):
            continue
        if (
            t.get("bridge", "no") in ("no", "proposed", "abandoned")
            or t.get("tunnel", "no") != "no"
        ):
            continue
        layer = t.get("layer", "1")
        if not re.fullmatch(r"[-+]?\d+", layer) or not 1 <= int(layer) <= 10:
            continue
        yield w, h, t, points, int(layer)


def preferred(h):
    if h == "motorway":
        return {0: 0}
    if h.endswith("_link"):
        return {3: 0, 4: 4, 5: 6}
    if h == "trunk":
        return {0: 0, 1: 1, 2: 3, 4: 4}
    if h in ("primary", "secondary", "tertiary", "busway"):
        return {1: 0, 2: 0, 4: 0, 5: 2}
    return {2: 2, 4: 1, 5: 0}


def candidates(m, point, h):
    modes = preferred(h)
    for a, b in m.road_range(point.real, point.imag, 165):
        x = m.xy[a:b]
        u, v = point.real, point.imag
        hit = (np.minimum(x[:, 0], x[:, 2]) <= u + 16) & (
            np.maximum(x[:, 0], x[:, 2]) >= u - 16
        )
        hit &= (np.minimum(x[:, 1], x[:, 3]) <= v + 16) & (
            np.maximum(x[:, 1], x[:, 3]) >= v - 16
        )
        for j in np.flatnonzero(hit):
            k = a + int(j)
            if int(m.tier[k]) in modes:
                yield k, modes[int(m.tier[k])]


def select(m, w, h, t, a, b):
    center = (a + b) * 0.5
    heading = axis(b - a)
    main = h == "motorway"
    indices = m.roadgroups.get(w, set())
    registered = [k for k in sorted(indices) if k < len(m.xy)]
    if indices and not registered:
        return None
    choices = [(k, 0) for k in registered] if registered else candidates(m, center, h)
    best = None
    refs = set(int(v) for v in re.findall("[0-9]+", t.get("ref", "")))
    for k, weight in choices:
        p, q = m.road(k)
        if p == q:
            continue
        ratio = heading / axis(q - p)
        if abs(ratio.imag) > (0.39 if registered else 0.30):
            continue
        if k in m.by_key:
            lo = m.by_key[k]
            u, v, _, i = m.links[lo]
            if not main or (refs and m.route[i] not in refs):
                continue
            if (heading / (v - u)).real < 0:
                continue
        dist = abs(center - nearest(center, p, q))
        perp = abs(((center - p) / axis(q - p)).imag)
        if perp > (14 if main else 12 if registered else 7) or dist > 16:
            continue
        outside = math.sqrt(max(0, dist * dist - perp * perp))
        cost = dist + 12 * abs(ratio.imag) + weight + outside * 1.8
        if k in m.by_key and m.route[i] in refs and dist <= 12 and outside <= 3:
            cost -= 8.0
        if outside > 5 or cost > (20 if main or registered else 12):
            continue
        candidate = cost, k
        if best is None or candidate < best:
            best = candidate
    return None if best is None else best[1]


def deck_match(m, path):
    groups = defaultdict(list)

    for w, h, t, points, z in deck_ways(path):
        for a, b in pairwise(points):
            if abs(a - b) < 0.1:
                continue
            n = max(1, math.ceil(abs(a - b) / 10))
            for j in range(n):
                u = a + (b - a) * j / n
                v = a + (b - a) * (j + 1) / n
                key = select(m, w, h, t, u, v)
                if key is None:
                    continue
                p, q = m.road(key)
                s, r = sorted((clamp(project(u, p, q)), clamp(project(v, p, q))))
                if (r - s) * abs(q - p) < 0.2:
                    continue
                groups[key, z].append((s * abs(q - p), r * abs(q - p), w))

    for (key, z), parts in sorted(groups.items()):
        tier = int(m.tier[key])
        a, b = m.road(key)
        unit = axis(b - a)
        lo = hi = -10.0
        way = 0
        for s, r, w in sorted(parts) + [(1e6, 1e6, 0)]:
            if s > hi + 3.0:
                if lo >= 0 and hi - lo >= 1.0:
                    if lo < 4.5:
                        lo = 0.0
                    if abs(b - a) - hi < 4.5:
                        hi = abs(b - a)
                    yield Span(
                        key, way, z, tier, a + lo * unit, a + hi * unit, HALF[tier]
                    )
                lo, hi, way = s, r, w
            else:
                hi = max(hi, r)


def decode(r):
    return Span(*r[:4], xy(r[4:6]), xy(r[6:8]), r[8])


# These spans have surveyed edges and a per-approach survey mask in
# la_regional_bridges. Never replace their dimensions with generic ink.
REGISTERED = {
    417533,
    417536,
    375913,
    375908,
    375775,
    375906,
    375888,
    491150,
    491411,
    492586,
    417933,
    417931,
    417925,
    417913,
    417907,
    417897,
    433542,
    433201,
}


@dataclass
class Approach:
    a: complex
    b: complex
    level: int
    key: int
    owner: int
    width: float


def approach(m, j):
    if j < STREET_KEY:
        if j not in m.links:
            return None
        a, b, k, r = m.links[j]
        return Approach(a, b, 0, k, r, HALF[0])
    p = j - STREET_KEY
    if not 0 <= p < len(m.pts) - 1:
        return None
    row = m.pts[p]
    pavement = int(row[3])
    if pavement == 0xFFFFFFFF:
        return None
    i = int(row[4]) & 0xFFFFFF
    f = int(m.tags[i, 12])
    if f & 8:
        return None
    grade = int(m.tags[i, 13])
    if grade > 127:
        grade -= 256
    if f & 4 and grade == 0:
        grade = 1
    a, b = m.position(p), m.position(p + 1)
    if abs(b - a) < 0.09:
        return None
    road = pavement & 0x3FFFFF
    radius = HALF[(pavement >> 22) & 7] if road < 1048576 else 10.0
    return Approach(a, b, grade, road, int(m.ways[i]), radius)


def nearby(m, tree):
    # The tree holds only matched overpasses. Bound memory even when
    # testing two million directed pavement samples against the survey.
    for start in range(0, len(m.pts) - 1, 40960):
        p = m.pts[start : start + 40961]
        keep = np.flatnonzero(p[:-1, 3] != 0xFFFFFFFF)
        xy = np.stack([p[keep, :2], p[keep + 1, :2]], 1).astype("i4")
        xy = (xy - [3852880, 37688140]) * 0.1
        ij = tree.query(sh.linestrings(xy), predicate="intersects")
        for i, s in ij.T:
            yield int(keep[i]) + start + STREET_KEY, int(s)
    direct = list(m.links)
    g = [line(a, b) for a, b, k, i in m.links.values()]
    for i, s in tree.query(g, predicate="intersects").T:
        yield direct[int(i)], int(s)


def crosspoint(d, s):
    q = (d.b - d.a) / (s.b - s.a)
    sine = abs(q.imag) / abs(q)
    if sine < 0.14:
        return None
    t = ((s.a - d.a) / (s.b - s.a)).imag / q.imag
    return d.a + clamp(t) * (d.b - d.a)


# Reserve only the part of a long line represented by a measured bridge.
# On Wilcox the signed paired slab already owns both roadway axes.
MEASURED_PARTS = {
    417533: 30968323,
    417536: 30968321,
    433201: 52120451,
    433205: 52120452,
}


def surveyed(s):
    if s.key in MEASURED_PARTS:
        return s.way == MEASURED_PARTS[s.key]
    return s.key in REGISTERED


def invalid_pair(m, j, d, s):
    if s.key == d.key:
        return True
    if j >= STREET_KEY:
        return s.way == d.owner
    # Two chords of one continuous path can meet at a sharp bend.
    if s.key in m.by_key and m.links[m.by_key[s.key]][3] == d.owner:
        return True
    # No registered normal/express ownership at these I-10/110 and
    # I-105/605 contacts. Check again against any replacement edition.
    if j in (2872, 3150) and s.key in (425334, 425336):
        return True
    if j in (1024, 1029) and s.key in (305090, 305102, 305103):
        return True
    return False


def bridge_links(path):
    # Treat adjacent, signed, same-direction spans as one owner where
    # the source nodes meet. Parallel carriageways never join by radius.
    at = defaultdict(list)
    ends = []
    ignored = set()
    for way, t, p in path:
        if len(p) < 2 or t.get("bridge", "no") == "no":
            continue
        ref = t.get("ref", "")
        if t.get("name") == "Harbor Transitway" or "EXPR" in ref:
            ignored.add(way)
        if t.get("highway") != "motorway" or not ref:
            continue
        q = [complex(e, n) for _, e, n in p]
        if q[1] == q[0] or q[-2] == q[-1]:
            continue
        group = (ref, t.get("layer", "1"))
        at[p[0][0], group].append((way, axis(q[1] - q[0])))
        ends.append((p[-1][0], group, way, axis(q[-1] - q[-2])))
    joined = defaultdict(set)
    for node, group, w, heading in ends:
        for z, d in at[node, group]:
            if (heading / d).real > 0.94:
                joined[w].add(z)
                joined[z].add(w)
    return joined, ignored


# These lower-link, regional-line, upper-way contacts are tied to the
# exact input editions above. Ignore only the contact, never the deck.
HELD_TIPS = {
    (213, 427194, 987420454),  # I-10 merge at node 1614922653
    (4234, 427292, 121941959),  # CA-60 merge at node 271054141
    (2870, 816776, 121786382),  # CA-118 fork at node 38441086
    (3416, 158421, 29274029),  # I-710 port, competing order and poor fit
    (1013082, 662404, 50655393),  # Glen Way, terminal at the same stroke
    (1013084, 662404, 50655393),
    (1447651, 382352, 23456569),  # Whittier Blvd, same terminal condition
}


def continuation(m, j, d, s, where):
    if (j, s.key, s.way) in HELD_TIPS:
        return True
    if j < STREET_KEY:
        return False

    # Each directed trip ends with a no-pavement sentinel. Either leg of
    # a bend can change way ID while continuing onto its own bridge.
    def name(index):
        attr = int(m.pts[index - STREET_KEY, 4]) & 0xFFFFFF
        return m.tags[attr, 4:8].tobytes()

    for step, tip in ((-1, d.a), (1, d.b)):
        if abs(tip - where) > 0.35 or abs(tip - nearest(tip, s.a, s.b)) > 0.35:
            continue
        if j + step < STREET_KEY:
            continue
        adj = approach(m, j + step)
        if adj is None or adj.key != s.key or (adj.b if step < 0 else adj.a) != tip:
            continue
        if (adj.b - adj.a).real * (d.b - d.a).real + (adj.b - adj.a).imag * (
            d.b - d.a
        ).imag <= 0:
            continue
        if name(j + step) == name(j) and (
            d.owner == adj.owner or (adj.owner == s.way and adj.level == s.z)
        ):
            return True
    return False


def overlap(m, spans, joined, ignored):
    tree = sh.STRtree([line(s.a, s.b) for s in spans])
    by_road = defaultdict(list)
    by_way = defaultdict(list)
    for i, s in enumerate(spans):
        if s.way in ignored and s.key in m.by_key:
            continue
        by_road[s.key].append(i)
        by_way[s.way].append(i)
    by_lower = defaultdict(set)
    rows = []
    skipped = Counter()
    for j, i in nearby(m, tree):
        s = spans[i]
        d = approach(m, j)
        if s.way in ignored and s.key in m.by_key:
            skipped["separate facility"] += 1
            continue
        if d is None or invalid_pair(m, j, d, s):
            continue
        where = crosspoint(d, s)
        if where is None:
            skipped["parallel"] += 1
            continue
        if continuation(m, j, d, s, where):
            skipped["joint"] += 1
            continue
        lower = d.level
        for k in by_road.get(d.key, ()):
            other = spans[k]
            if abs(nearest(where, other.a, other.b) - where) < 4:
                lower = max(lower, other.z)
        if lower >= s.z:
            skipped["height"] += 1
            continue
        if surveyed(s):
            skipped["survey"] += 1
            continue
        # Give a crossing one continuous cover through any road or map
        # split. Only search neighbours of the very same directed route.
        # The 28 m margin covers an articulated truck, displaced lights
        # and adjacent lanes at the smallest resolving scale.
        group = set(by_way[s.way])
        for w in joined.get(s.way, ()):
            group.update(by_way[w])
        for k in sorted(group):
            a = spans[k]
            if (
                a.z <= lower
                or abs(where - nearest(where, a.a, a.b)) > a.half + d.width + 28
            ):
                continue
            if surveyed(a) or invalid_pair(m, j, d, a):
                continue
            by_lower[j].add(k)
            for step in (-1, 1):
                n = j + step
                tip = d.a if step < 0 else d.b
                while True:
                    nxt = approach(m, n)
                    if (
                        nxt is None
                        or invalid_pair(m, n, nxt, a)
                        or nxt.level >= a.z
                        or tip != (nxt.b if step < 0 else nxt.a)
                        or (n < STREET_KEY and nxt.owner != d.owner)
                    ):
                        break
                    if abs(nearest(tip, a.a, a.b) - tip) > a.half + nxt.width + 28:
                        break
                    by_lower[n].add(k)
                    tip = nxt.a if step < 0 else nxt.b
                    n += step
        rows.append(
            [
                j,
                d.owner,
                d.key,
                lower,
                i,
                s.way,
                s.key,
                s.z,
                round(where.real, 2),
                round(where.imag, 2),
            ]
        )
    return by_lower, sorted(rows), skipped


# Caltrans 53 1210 is one continuous 85.6 by 54.5 m structure.
# Keep two streams on their existing axes, with no hole at the divider.
def join_long_beach(m, spans, by_lower):
    groups = {i for i, s in enumerate(spans) if s.way in (26967870, 160174798)}
    owners = {j for j, q in by_lower.items() if groups.intersection(q)}
    if owners != {3328, 3451} or {spans[i].key for i in groups} != {
        193080,
        193082,
        193084,
        193088,
    }:
        raise ValueError("Review Caltrans 53 1210 after any axis change")
    p = []
    bearing = 0j
    for k in (193082, 193088):
        s = next(s for s in spans if s.key == k)
        bearing += axis(s.b - s.a)
        for lower in sorted(owners):
            p.append(crosspoint(approach(m, lower), s))
    midpoint = sum(p) / 4
    u = axis(bearing)
    spacing = abs(((p[2] + p[3] - p[0] - p[1]) / u).imag) / 2

    if not 23.25 < spacing < 23.30:
        raise ValueError("Unexpected distance between I-405 axes")
    both = Span(193082, 26967870, 1, 0, midpoint - u * 42.8, midpoint + u * 42.8, 27.25)
    cuts = {j: set(v) for j, v in by_lower.items()}
    for j in owners:
        cuts[j].difference_update(groups)
        cuts[j].add(len(spans))
    return [*spans, both], cuts


def encode(spans, by_lower, crc):
    # Two-byte buckets make the common empty lookup constant time.
    # Reuse one copy of each projected deck for both traffic systems.
    for j, q in by_lower.items():
        if not 0 <= j < STREET_KEY + 2090316 or not 0 < len(q) <= 32:
            raise ValueError("Invalid lower assignment")
        if any(i < 0 or i >= len(spans) for i in q):
            raise ValueError("Unknown deck")
    if sum(map(len, by_lower.values())) >= 65535:
        raise ValueError("Incidences exceed edition")
    selected = sorted(
        set().union(*by_lower.values()), key=lambda i: (spans[i].z, spans[i].key, i)
    )
    if len(selected) >= 65535 or len(by_lower) >= 65535:
        raise ValueError("Index exceeds edition")
    loc = {i: k for k, i in enumerate(selected)}
    geom = bytearray()
    for i in selected:
        s = spans[i]
        profile = int(s.key == 193082 and s.half == 27.25)
        meta = s.key + (s.tier << 20) + (s.z << 23) + (profile << 27)
        geom += pack(
            "<5I",
            round((s.a.real + 70000) * 10),
            round((s.a.imag + 60000) * 10),
            round((s.b.real + 70000) * 10),
            round((s.b.imag + 60000) * 10),
            meta,
        )
    buckets = (STREET_KEY + 2090316 + 255) // 256
    index = bytearray()
    keys = bytearray()
    ids = bytearray()
    for j, q in sorted(by_lower.items()):
        while len(index) // 2 <= j >> 8:
            index += pack("<H", len(keys) // 4)
        keys += pack("<BBH", j & 255, len(q), len(ids) // 2)
        for s in sorted(q):
            ids += pack("<H", loc[s])
    while len(index) // 2 <= buckets:
        index += pack("<H", len(keys) // 4)
    key_start = 64 + len(index)
    id_start = key_start + len(keys)
    geom_start = id_start + len(ids)
    pad = b"\0" * (-geom_start % 4)
    geom_start += len(pad)
    blob = pack(
        "<4s15I",
        b"LGC1",
        1,
        geom_start + len(geom) + 4,
        0xFBB8594E,
        0xDEB92B8F,
        0xAAB1E4C3,
        len(selected),
        len(keys) // 4,
        len(ids) // 2,
        buckets,
        64,
        key_start,
        id_start,
        geom_start,
        20,
        STREET_KEY,
    )
    blob += index + keys + ids + pad + geom
    return blob + pack("<I", crc(blob))


def compile_table(model, ways):
    # Freeze deck endpoints to centimetres before intersection tests. The
    # screen renderer consumes the resulting decimetre representation.
    spans = [decode(s.info()) for s in deck_match(model, ways)]
    if not spans:
        raise ValueError("No bridge candidates")
    links, rows, held = overlap(model, spans, *bridge_links(ways))
    spans, links = join_long_beach(model, spans, links)
    blob = encode(spans, links, crc32c)
    return blob, rows, held


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--directory",
        type=Path,
        required=True,
        help="Matched LRS1, LST1 and LRT1 folder",
    )
    p.add_argument(
        "--osm", type=Path, required=True, help="Pinned Southern California PBF"
    )
    p.add_argument("--output", type=Path, required=True)
    p.add_argument(
        "--audit", type=Path, help="Optional local directional crossing table"
    )
    args = p.parse_args()
    for f in (args.output, args.audit):
        if f and (f.exists() or f.is_symlink()):
            p.error(f"Choose a new file for {f.name}")
    if args.audit == args.output:
        p.error("Choose two different output paths")
    model = Map(args.directory)
    data = list(tagged(args.osm))
    blob, rows, held = compile_table(model, data)
    digest = sha256(blob).hexdigest()
    if digest != EDITION:
        raise ValueError(f"Review grade match before adopting {digest}")
    with args.output.open("xb") as f:
        f.write(blob)
    if args.audit:
        with args.audit.open("x") as stream:
            print(
                "lower owner road lower_z deck way bridge upper_z e n".replace(
                    " ", "\t"
                ),
                file=stream,
            )
            for row in rows:
                print(*row, sep="\t", file=stream)
    print(digest, len(blob), "bytes")
    print(len(rows), "directed crossings", len({r[5] for r in rows}), "source ways")
    print("Excluded candidates", dict(sorted(held.items())))


if __name__ == "__main__":
    main()
