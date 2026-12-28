"""Find same-road joins in the registered open-road surveys.

The primary and local strokes retain their original order. At a split between
two nonadjacent records, require two incident source edges, a shared OSM node,
no conflicting controls or road properties and matching width and level.
Exclude any sample that changes peak coverage or overlaps unrelated ink.
Compare duplicated end caps against the union of both surveyed strokes.

© OpenStreetMap contributors, ODbL 1.0. Python 3.10+ with no downloads.
"""

import hashlib
import itertools
import json
import math
import struct
from collections import Counter, defaultdict
from pathlib import Path

Q = 64
UNIT = 256 * Q
N = 128 * 84
PIN = (
    "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13",
    "009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59",
)
EDITION = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"


def origin(i):
    return ((i % 128 - 74) * UNIT, (i // 128 - 42) * UNIT)


def city(p):
    return -6243 * Q <= p[0] < 4893 * Q and -1664 * Q <= p[1] < 3200 * Q


def xy(p):
    return (p[0] / Q, p[1] / Q)


def ground(x, y):
    return complex(-0.195327 * x + 0.267761 * y, 0.277079 * y + 0.186376 * x) / (-0.104025233969)


def vec(a, b):
    return ground((b[0] - a[0]) / Q, (b[1] - a[1]) / Q)


def dot(a, b):
    return (a.conjugate() * b).real


class Table:
    def __init__(self, region, local):
        path = region / ("mountain-streets.bin" if local else "mountain-roads.bin")
        f = self.file = path.open("rb")
        h = hashlib.sha256()
        while buf := f.read(16384):
            h.update(buf)
        if h.hexdigest() != PIN[local]:
            raise ValueError("unreviewed archive")
        f.seek(16 if local else 0)
        if struct.unpack("<4s7I", f.read(32))[:7] != (
            b"VRD1",
            1798320081,
            18944,
            10752,
            128,
            84,
            256,
        ):
            raise ValueError("bad road header")
        self.index = f.read(4 * (N + 1))
        self.base = f.tell()

    def tile(self, i):
        lo, hi = struct.unpack_from("<II", self.index, 4 * i)
        if lo == hi:
            return []
        assert 0 < hi - lo <= 1024
        self.file.seek(self.base + 12 * lo)
        x, y = origin(i)
        return [
            ((x + a, y + b), (x + c, y + d), w, k, h)
            for a, b, c, d, w, k, h in struct.iter_unpack("<4hHBB", self.file.read(12 * (hi - lo)))
        ]


def share(a, b):
    if a[1] != b[0] or a[2:] != b[2:] or a[3] < 4 or a[4] != 8:
        return 0j
    x, y = vec(*a[:2]), vec(*b[:2])
    s = min(abs(x), abs(y))
    short = s < a[2] / 10 + 3
    if short and (s < 8 or a[2:4] not in ((74, 4), (92, 6))):
        return 0j
    if dot(x, y) < (0.966 if short else 0.85) * abs(x) * abs(y):
        return 0j
    return x / abs(x) + y / abs(y)


def find(roads, streets, counts, reverse):
    # Count once in the section containing the pivot, in native drawing order.
    for i in range(N):
        rows = roads.tile(i)
        if not rows:
            continue
        x, y = origin(i)
        contacts = defaultdict(list)
        for j, r in enumerate(rows):
            for end, p in enumerate(r[:2]):
                if x <= p[0] < x + UNIT and y <= p[1] < y + UNIT:
                    contacts[p].append((j, end))
        local = Counter(p for r in streets.tile(i) for p in r[:2])
        for p, hit in contacts.items():
            if len(hit) < 2:
                continue
            pair = []
            for (j, e), (k, f) in itertools.combinations(hit, 2):
                a, b = rows[j], rows[k]
                if max(a[3], b[3]) < 4:
                    continue
                if e == f:
                    if not city(p) and share(
                        (a if e else (a[1], a[0], *a[2:])), ((b[1], b[0], *b[2:]) if f else b)
                    ):
                        counts["same-end-compatible"] += 1
                        if len(hit) == 2 and not local[p]:
                            reverse[p] = (i, j, k, e)
                    continue
                if not e:
                    j, k, a, b = k, j, b, a
                if k == j + 1:
                    continue
                if not city(p):
                    counts["q64-only-directed"] += 1
                if share(a, b):
                    pair.append((j, k))
            if not pair:
                continue
            counts["compatible-all"] += len(pair)
            if city(p):
                counts["hidden-city"] += len(pair)
                continue
            counts["compatible-outside-pivots"] += 1
            counts["compatible-outside"] += len(pair)
            if len(hit) != 2 or local[p]:
                counts["extra-vrd" if len(hit) > 2 else "extra-vst"] += len(pair)
                continue
            assert len(pair) == 1
            yield p, (i, *pair[0])


def short_edge(a, b, end):
    # Exact terminal Q64 chord after the original integer subdivision.
    n = (max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 4095) // 4096
    if not n:
        return a
    i = n - 1 if end else 1
    return tuple(u + ((v - u) * i + n // 2) // n for u, v in zip(a, b))


def metadata(survey, points):
    e = json.loads((survey / "edition.json").read_text())
    if (e["clock"], e["sha256"]) != (1798320081, EDITION):
        raise ValueError("edition mismatch")
    incident = defaultdict(list)
    names = set()
    for key, digest in {
        "ways": "8c48fb2faed91a86b0dffb7b13468d92ab86e5fa4e565f747bf72e69ea61618c",
        "nodes": "d4df1e4f9d05a1b862595ff07893927f85ecf075f94e3c86055a394e661599f6",
        "turns": "4a80b480858a354a90e9eacbd9e559e1fbcb5ecfe4476c10232e097429d7a282",
    }.items():
        h = hashlib.sha256()
        with (survey / (key + ".jsonl")).open("rb") as f:
            while buf := f.read(32768):
                h.update(buf)
        if h.hexdigest() != digest:
            raise ValueError("Unrecognized source " + key)
    total = Counter()
    with (survey / "ways.jsonl").open("rb") as f:
        for line in f:
            way, k, t, ns = json.loads(line)
            total["ways"] += 1
            total["nodes"] += len(ns)
            for q, (node, x, y) in enumerate(ns):
                p = x, y
                if p not in points:
                    continue
                names.add(node)
                for end in (0, 1):
                    j = q - 1 if end else q + 1
                    if 0 <= j < len(ns):
                        a, b = tuple(ns[j][1:]), p
                        if not end:
                            a, b = b, a
                        incident[p].append((end, short_edge(a, b, end), node, way, k, t))
    controls = defaultdict(list)
    with (survey / "nodes.jsonl").open("rb") as f:
        for line in f:
            n, x, y, t = json.loads(line)
            total["tags"] += 1
            if (x, y) in points:
                controls[x, y].append((n, t))
    vias = set()
    with (survey / "turns.jsonl").open("rb") as f:
        for line in f:
            _, _, members = json.loads(line)
            total["restrictions"] += 1
            vias.update(n for r, h, n in members if h == "n" and r == "via" and n in names)
    if any(total[k] != e["totals"][k] for k in total) or len(total) != 4:
        raise ValueError("incomplete evidence")
    return incident, controls, vias


def same_road(a, b):
    if a[3] == b[3]:
        return True
    t, u = a[-1], b[-1]
    return any(t.get(k) and t.get(k) == u.get(k) for k in ("name", "ref")) and not any(
        t.get(k) and u.get(k) and t[k] != u[k] for k in ("name", "ref")
    )


def provenance(rows, j, k, hit):
    if not hit:
        return "missing"
    if len({h[2] for h in hit}) > 1:
        return "different-id"
    if len(hit) != 2:
        return "degree"
    a, b = sorted(hit, key=lambda h: -h[0])
    if (
        a[:2] != (1, rows[j][0])
        or b[:2] != (0, rows[k][1])
        or a[4] != rows[j][3]
        or b[4] != rows[k][3]
    ):
        return "direction-or-edge"
    if not same_road(a, b):
        return "identity"
    return "through"


def protected(hit, controls, vias):
    a, b = hit
    if a[2] in vias:
        return "via-node"
    if any(
        n != a[2]
        or set(t) - {"traffic_sign", "maxspeed", "direction"}
        or not ("traffic_sign" in t or "maxspeed" in t)
        for n, t in controls
    ):
        return "node-control"
    t, u = a[-1], b[-1]
    if any(k in t or k in u for k in ("junction", "ford", "construction", "disused", "temporary")):
        return "special-way"
    if any(
        t.get(k) != u.get(k)
        for k in set(t) | set(u)
        if k.split(":")[0]
        in (
            "oneway",
            "access",
            "vehicle",
            "motor_vehicle",
            "motorcar",
            "lanes",
            "ref",
            "width",
            "turn",
            "change",
            "surface",
            "shoulder",
            "hgv",
            "bus",
        )
    ):
        return "tag-transition"
    return ""


def segment(r, p):
    a, b = vec(p, r[0]), vec(p, r[1])
    d = vec(*r[:2])
    length = abs(d)
    u, v = sorted(abs(x - y) / (Q * 0.104025233969 * length) for x, y in zip(*r[:2]))
    return a, b, d / length, length, r[2] / 20, (u + v) / 2, (v - u) / 2, u, v


def distance(s, z):
    a, b, d, length = s[:4]
    t = dot(z - a, d)
    if t <= 0:
        return abs(z - a)
    if t >= length:
        return abs(z - b)
    return abs(((z - a) * d.conjugate()).imag)


def paint(s, z, head, tail):
    a, b, d, length, h, e, f, u, v = s
    if head and dot(z - a, head) <= 0 or tail and dot(z - b, tail) > 0:
        return 0
    shift = h - distance(s, z)
    if h >= 2.28 and length >= 8 and (head or dot(z - a, d) > 0) and (tail or dot(z - b, d) < 0):
        if abs(shift) >= e:
            return 256 if shift > 0 else 0
        if abs(shift) <= f:
            return int(128.5 + 256 * shift / v)
        edge = 128 * (e - abs(shift)) ** 2 / (u * v)
        return int(0.5 + (256 - edge if shift > 0 else edge))
    return min(256, max(0, int(0.5 + (shift + 1.5) * 256 / 3)))


def offsets(n):
    return [ground((x + 0.5) / n - 0.5, (y + 0.5) / n - 0.5) for x in range(n) for y in range(n)]


OFFSETS = (offsets(12), offsets(24), offsets(48))


def quality(p, i, j, k, rows, local):
    # Both true endpoint caps lie within R. A bisector can also remove an
    # interior sliver, at most R/cos(theta/2), below 1.05R for accepted angles.
    a, b = rows[j], rows[k]
    s, t = segment(a, p), segment(b, p)
    seam = share(a, b)
    assert seam and not (j + 1 == k)
    head = share(rows[j - 1], a) if j else 0j
    tail = share(b, rows[k + 1]) if k + 1 < len(rows) else 0j
    r = 1.05 * (s[4] + 2.27)
    x, y = xy(p)
    ox, oy = xy(origin(i))
    x0, x1 = math.ceil(x - 0.386 * r), math.floor(x + 0.386 * r)
    y0, y1 = math.ceil(y - 0.271 * r), math.floor(y + 0.271 * r)
    if x0 < ox or x1 >= ox + 256 or y0 < oy or y1 >= oy + 256:
        return "tile-edge", []
    taps = []
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            z = ground(xx - x, yy - y)
            old = (paint(s, z, head, 0), paint(t, z, 0, tail))
            new = (paint(s, z, head, seam), paint(t, z, seam, tail))
            if old == new:
                continue
            if city((xx * Q, yy * Q)):
                return "city-edge", []
            if min(new) != 0 or max(old) != max(new):
                return "peak-alpha", []
            taps.append((z, sum(old) - old[0] * old[1] / 256, sum(new)))
    if not any(u != v for z, u, v in taps):
        return "unchanged", []
    for q, h in enumerate(itertools.chain(rows, local)):
        if q in (j, k):
            continue
        # Conservative exclusion, even where a neighbouring layer would
        # subsequently hide the change. Never infer priority from proximity.
        pad = h[2] / 20 + 2.27
        if any(
            min(h[0][d], h[1][d]) - p[d] > Q * m * (r + pad)
            or p[d] - max(h[0][d], h[1][d]) > Q * m * (r + pad)
            for d, m in enumerate((0.386, 0.271))
        ):
            continue
        other = segment(h, p)
        if any(distance(other, z) <= pad for z, u, v in taps):
            return "overlap", []
    errors = []
    for z, u, v in taps:
        if u == v:
            continue
        for samples in OFFSETS:
            ref = (
                256
                * sum(distance(s, z + d) <= s[4] or distance(t, z + d) <= t[4] for d in samples)
                / len(samples)
            )
            if abs(v - ref) >= abs(u - ref):
                return "regressed-or-tied", []
        errors.append((abs(u - ref), abs(v - ref)))
    return "approved", errors


def run(region, survey):
    if not __debug__:
        raise RuntimeError("validation requires assertions")
    roads, streets = Table(region, False), Table(region, True)
    counts = Counter()
    reverse = {}
    points = dict(find(roads, streets, counts, reverse))
    hit, controls, vias = metadata(survey, points.keys() | reverse.keys())
    counts["same-end-degree2"] = len(reverse)
    for p, (i, j, k, e) in reverse.items():
        h = hit[p]
        rows = roads.tile(i)
        if (
            len(h) == 2
            and h[0][2] == h[1][2]
            and same_road(*h)
            and Counter(edge[:2] for edge in h)
            == Counter([(e, rows[j][1 - e]), (e, rows[k][1 - e])])
        ):
            counts["same-end-source"] += 1
            if any(edge[-1].get("oneway") not in ("no", None) for edge in h):
                counts["same-end-oneway"] += 1
    stats = Counter()
    proof = Counter()
    approved = []
    changes = []
    for p, (i, j, k) in sorted(points.items(), key=lambda item: item[1]):
        rows = roads.tile(i)
        links = hit[p]
        reason = provenance(rows, j, k, links)
        proof[reason] += 1
        if reason != "through":
            continue
        a, b = links
        counts["equal-name"] += bool(a[-1].get("name") and a[-1].get("name") == b[-1].get("name"))
        counts["equal-way"] += a[3] == b[3]
        reason = protected(links, controls.get(p, ()), vias)
        if not reason:
            reason, samples = quality(p, i, j, k, rows, streets.tile(i))
            if reason == "approved":
                approved.append((i, j, k))
                changes.extend(samples)
        stats[reason] += 1
    roads.file.close()
    streets.file.close()
    by = Counter(i for i, j, k in approved)
    touched = Counter((i, x) for i, j, k in approved for x in (j, k))
    assert (
        len(set((i, j) for i, j, k in approved))
        == len(approved)
        == len(set((i, k) for i, j, k in approved))
    )
    # A two-ended override needs an explicit interaction audit. Do not emit one by accident.
    if max(touched.values(), default=0) > 1:
        raise ValueError("reused record")
    print("Candidate pairs", dict(sorted(counts.items())))
    print("Degree two", len(points), dict(sorted(proof.items())))
    print("Decision, first exclusion only", dict(sorted(stats.items())))
    print(
        "Sections",
        len(by),
        "peak per section",
        max(by.values()),
        "max joins per record",
        max(touched.values()),
    )
    print(
        "Changed samples",
        len(changes),
        "mean absolute alpha errors",
        *(round(sum(e[d] for e in changes) / len(changes), 4) for d in (0, 1)),
    )
    text = "".join(f"{i}\t{j}\t{k}\n" for i, j, k in approved)
    print("TSV SHA256", hashlib.sha256(text.encode()).hexdigest())
    roads.file.close()
    streets.file.close()
    if (
        max(by.values(), default=0) > 2
        or hashlib.sha256(text.encode()).hexdigest()
        != "76433eb4feb29fe43bf0f1b7936ecaa0befaeaf34b5c6f201a53d276822c788b"
    ):
        raise ValueError("Review the changed list of road joins before exporting")
    return approved, counts, proof, stats


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path)
    parser.add_argument("survey", type=Path)
    args = parser.parse_args()
    run(args.region, args.survey)
