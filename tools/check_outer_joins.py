"""Exercise the offline recipe and a two-slot section consumer, no Blood build."""

import hashlib
import math
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outer_joins import (
    N,
    Table,
    origin,
    protected,
    provenance,
    run,
    share,
    short_edge,
    xy,
)

if not __debug__:
    raise RuntimeError("tests require assertions")


def synthetic():
    r = [
        ((0, 0), (512, 0), 74, 4, 8),
        ((0, 0), (0, -800), 90, 5, 8),
        ((512, 0), (1024, 0), 74, 4, 8),
    ]
    a = (1, (0, 0), 7, 90, 4, dict(name="A"))
    b = (0, (1024, 0), 7, 91, 4, dict(name="A"))
    assert provenance(r, 0, 2, [a, b]) == "through"
    assert provenance(r, 0, 2, [a, (0, b[1], 8, *b[3:])]) == "different-id"
    assert provenance(r, 0, 2, [a, b, (*b[:3], 92, *b[4:])]) == "degree"
    assert provenance(r, 0, 2, [a, (*b[:5], dict(name="B"))]) == "identity"
    assert provenance(r, 0, 2, [a, (0, (1023, 0), *b[2:])]) == "direction-or-edge"
    assert protected([a, b], [], {7}) == "via-node"
    assert protected([a, b], [(7, {"highway": "traffic_signals"})], set()) == "node-control"
    assert protected([a, (*b[:5], dict(name="A", lanes="3"))], [], set()) == "tag-transition"
    assert share(r[0], r[2]) and not share(r[2], r[0])
    for w, k, f in [(75, 4, 8), (74, 3, 8), (74, 4, 24), (74, 4, 9)]:
        assert not share(r[0], (*r[2][:2], w, k, f))
    assert short_edge((0, 0), (-8193, 5), False) == (-2731, 2)
    assert short_edge((0, 0), (-8193, 5), True) == (-5462, 3)


def need(condition):
    if not condition:
        raise ValueError("reject entire table")


def slots(blob, roads):
    # A validated archive pair is a precondition. Global table digest checked by caller.
    need(len(blob) % 6 == 0)
    plan = {}
    last = (-1, -1, -1)
    for i, j, k in struct.iter_unpack("<HHH", blob):
        need((i, j, k) > last and i < N and j != k and j + 1 != k)
        last = (i, j, k)
        section = plan.setdefault(i, [])
        need(len(section) < 2 and not any({j, k} & {u, v} for u, v in section))
        r = roads.tile(i)
        need(max(j, k) < len(r) and bool(share(r[j], r[k])))
        need(not (j + 1 < len(r) and share(r[j], r[j + 1])) and not (k and share(r[k - 1], r[k])))
        section.append((j, k))
    return plan


def metric(x, y, u, v):
    return (
        6.735696431046359 * x * u + 13.720109500699932 * y * v - 0.060998238240329 * (x * v + y * u)
    )


def span(r, base):
    # Independent scalar formula in section-local coordinates, like valley_road_span.
    x, y = xy((r[0][0] - base[0], r[0][1] - base[1]))
    dx, dy = xy((r[1][0] - r[0][0], r[1][1] - r[0][1]))
    inv = 1 / metric(dx, dy, dx, dy)
    h = r[2] / 20
    scale = math.sqrt(inv) / 0.104025233969
    a, b = sorted((abs(dx) * scale, abs(dy) * scale), reverse=True)
    e = (a + b) / 2
    radius = h + max(1.5, e)

    def alpha(xx, yy, head, tail):
        u, v = xx - x, yy - y
        if head and u * head[0] + v * head[1] <= 0:
            return 0
        if tail and (u - dx) * tail[0] + (v - dy) * tail[1] > 0:
            return 0
        t = max(0, min(1, metric(u, v, dx, dy) * inv))
        m, n = u - dx * t, v - dy * t
        d = math.sqrt(metric(m, n, m, n))
        if d >= radius:
            return 0
        s = h - d
        if h < 2.28 or (not head and t == 0) or (not tail and t == 1):
            return max(0, min(256, int(0.5 + (s + 1.5) * (256 / 3))))
        if abs(s) >= e:
            return 256 if s > 0 else 0
        if abs(s) <= (a - b) / 2:
            return int(128.5 + s * (256 / a))
        w = (e - abs(s)) ** 2 * (128 / (a * b))
        return int(0.5 + (256 - w if s > 0 else w))

    def bounds(q, d, factor):
        return range(
            math.ceil(min(q, q + d) - radius * factor),
            math.floor(max(q, q + d) + radius * factor) + 1,
        )

    return alpha, {(i, j) for i in bounds(x, dx, 0.386) for j in bounds(y, dy, 0.271)}


def bisect(a, b):
    if not share(a, b):
        return None

    def tang(r):
        x, y = xy((r[1][0] - r[0][0], r[1][1] - r[0][1]))
        length = math.sqrt(metric(x, y, x, y))
        return x / length, y / length

    x, y = tang(a)
    u, v = tang(b)
    return metric(1, 0, x + u, y + v), metric(0, 1, x + u, y + v)


def check(region, survey):
    synthetic()
    pairs, n, q, summary = run(region, survey)
    assert (n["compatible-all"], n["compatible-outside"], q["through"]) == (3985, 1894, 598)
    assert len(pairs) == 67 and (457, 156, 121) in pairs
    table = "".join(f"{i}\t{j}\t{k}\n" for i, j, k in pairs).encode()
    assert (
        hashlib.sha256(table).hexdigest()
        == "76433eb4feb29fe43bf0f1b7936ecaa0befaeaf34b5c6f201a53d276822c788b"
    )
    assert pairs == [tuple(map(int, line.split())) for line in table.splitlines()]
    blob = b"".join(struct.pack("<HHH", *r) for r in pairs)
    roads = Table(region, False)
    plan = slots(blob, roads)
    for bad in (
        blob[:-1],
        blob[:6] * 2,
        struct.pack("<HHH", N, 0, 3),
        struct.pack("<HHH", 457, 156, 999),
    ):
        try:
            slots(bad, roads)
        except ValueError:
            continue
        raise AssertionError("accepted malformed table")
    assert len(plan) == 64 and len(blob) == 402
    total = diff = 0
    classes = Counter()
    for i, entries in plan.items():
        r = roads.tile(i)
        for j, k in entries:
            a, b = r[j], r[k]
            classes[a[3]] += 1
            A, pa = span(a, origin(i))
            B, pb = span(b, origin(i))
            left = bisect(r[j - 1], a) if j else None
            right = bisect(b, r[k + 1]) if k + 1 < len(r) else None
            mid = bisect(a, b)
            changed = 0
            for x, y in pa | pb:
                total += 1
                old = A(x, y, left, None), B(x, y, None, right)
                new = A(x, y, left, mid), B(x, y, mid, right)
                assert max(old) == max(new) and not min(new)
                if old == new:
                    continue
                assert 0 <= x < 256 and 0 <= y < 256
                changed += int(sum(old) - old[0] * old[1] / 256 != sum(new))
            assert changed > 0
            diff += changed
    roads.file.close()
    assert diff == 339
    print("PASS scalar bounds", total, "affected taps", diff, "classes", dict(classes))
    print("Packed triples", len(blob), "bytes SHA256", hashlib.sha256(blob).hexdigest())


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path)
    parser.add_argument("survey", type=Path)
    args = parser.parse_args()
    check(args.region, args.survey)
