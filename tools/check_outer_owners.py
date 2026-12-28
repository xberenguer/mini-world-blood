"""Read-only checks for the approved offline owner profiles."""
import argparse
from collections import Counter
from copy import deepcopy
import json
import re
import sys

import outer_network as net
import outer_owner_manifest as rules
import outer_owners as adapter


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def rejects(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError(f"{func.__name__} accepted a bad input")


def knots(text):
    # Read existing authored decimetre offsets in memory. No map fixtures.
    text = re.sub(r"//.*", "", text)
    for group in re.findall(r"south_survey\(mut [\w.]+,\s*\[([^]]+)\]", text):
        values = list(map(int, re.findall(r"-?\d+", group.replace("i32", ""))))
        require(len(values) % 3 == 0 and values[0] == 0, "bad authored knots")
        yield [(s, complex(e, n) / 10) for s, e, n in zip(*[iter(values)] * 3)]


def authored(src, college, rows, profile):
    # Re-derive station cuts independently of the manifest using strip_xy.
    expr = (src / "mapdata.blood").read_text(encoding="utf8")
    origin = re.search(r"MapPin\{x:([\d.]+)[+-].*?,y:([\d.]+)[+-]", expr)
    ox, oy = map(float, origin.groups())

    def position(pin):
        return net.ground((pin[1] / net.Q - ox, pin[2] / net.Q - oy))

    arms = list(knots((src / "cliff215map.blood").read_text(encoding="utf8")))
    legs = list(knots(college))
    require(len(arms) == 2 and len(legs) == (3 if profile == "v2" else 2),
            "profile and authored fork disagree")
    errors = []
    for chain, bounds, arm in zip(rules.BELT + rules.COLLEGE, rules.BOUNDS, arms + legs[:2], strict=True):
        for w, bound, (_, point) in zip((chain[0], chain[-1]), bounds, (arm[0], arm[-1])):
            track = rows[w][2]
            i = int(rules.station(track, bound))
            start, end = map(position, track[i:i+2])
            v = end - start
            u = point - start
            fraction = (u / v).real
            require(0 < fraction < 1 and abs(fraction - bound[2]) < 1e-10, "cut mismatch")
            errors.append(abs(u - fraction * v))
    require(max(errors) < .09, "off-axis endpoint")
    print("Eight cuts, largest residual %.4f m" % max(errors))
    if profile == "v2":
        a, b = (rows[w][2] for w in rules.EXIT20)
        path = list(map(position, a + b[1:]))
        fork = int(re.search(r"COLLEGE_FORK:f64=(\d+)\.0", college)[1])
        require((fork, legs[2][0][1]) in legs[0], "wrong authored fork")
        require(len(path) == 12 and legs[2][-1][0] == 564, "ramp bounds")
        errors = [abs(p - q) for p, (_, q) in zip(path, legs[2], strict=True)]
        require(max(errors) < .12, "ramp knot mismatch")
        print("Twelve fork knots, largest residual %.4f m, length %.3f m" %
              (max(errors), sum(abs(q-p) for p, q in zip(path, path[1:]))))


def fork_fits(rows, edges, profile):
    # Exercise the real fitter and registration hook on the two links only.
    # This is a local geometry test, independent of the full routing graph.
    sample = [(w, *rows[w]) for w in rules.EXIT20]
    original = net.records
    try:
        net.records = lambda directory, stem: iter(sample if stem == "ways" else ())
        for curved in (False, True):
            mask = adapter.Owners(edges)
            seen = set()
            for part, dirs in net.pieces(None, Counter(), curved, owners=mask):
                for leg in net.strands(part, dirs):
                    seen.add((leg.way, leg.d))
                    end = len(part.points) // 2 - 1
                    family = 4 if profile == "v2" else 0
                    intervals = [(w.family, w.lo, w.hi) for w in mask.intervals(leg)]
                    require(intervals == [(family, 0, end)], "unwanted gap on fitted fork")
                    for i, t in [(0, 0), (end-1, 1)]:
                        require(mask.reserved(leg, i, t) == family, "uncovered end")
            require(seen == {(w, 1) for w in rules.EXIT20}, "missing ramp direction")
    finally:
        net.records = original


def verify(directory, profile, reference=None, src=None, college_stdin=False):
    edition = json.loads((directory / "edition.json").read_bytes())
    rows = rules.select(net.records(directory, "ways"), profile)
    data = rules.encode(edition, rows, profile)
    require(data == rules.encode(edition, dict(reversed(rows.items())), profile), "unstable order")
    if profile == "v2":
        old = {w: row for w, row in rows.items() if w not in rules.EXIT20}
        plain = json.loads(data)
        plain["ways"] = [row for row in plain["ways"] if row[0] not in rules.EXIT20]
        require(plain == json.loads(rules.encode(edition, old, "v1")), "original ownership changed")
    if reference:
        require(data == reference.read_bytes(), "byte mismatch")
    other = "v1" if profile == "v2" else "v2"
    rejects(rules.encode, edition, rows, other)
    rejects(rules.encode, dict(edition, clock=0), rows, profile)
    rejects(rules.select, (), profile)
    first = next(iter(rows))
    rejects(rules.select, [(first, *rows[first])] * 2, profile)
    shifted = deepcopy(rows)
    shifted[first][2][0][1] += 1
    rejects(rules.encode, edition, shifted, profile)
    damaged = deepcopy(rows)
    damaged[700848479][1]["oneway"] = "-1"
    rejects(rules.encode, edition, damaged, profile)
    if profile == "v2":
        broken = deepcopy(rows)
        broken[14279357][2][-1][0] += 1
        rejects(rules.encode, edition, broken, profile)
    if src:
        college = sys.stdin.read() if college_stdin else (src / "valleycollege.blood").read_text(encoding="utf8")
        authored(src, college, rows, profile)
    if hasattr(adapter, "reviewed"):
        rejects(adapter.reviewed, data, other)
        rejects(adapter.reviewed, data[:-1], profile)
        doc = adapter.reviewed(data, profile)
    else:
        require(profile == "v1", "apply the fork adapter before v2")
        doc = json.loads(data)
    links = {}
    def observed():
        for row in net.records(directory, "ways"):
            if row[0] in rules.EXIT20:
                links[row[0]] = row[1:]
            yield row
    edges = adapter.resolve(doc, observed())
    fork_fits(links, edges, profile)
    counts = Counter(e[0] for way in edges.values() for e in way.values())
    require(counts == {1: 26, 2: 79, 4: 84 if profile == "v2" else 73}, "owner counts")
    require(sum(lo > 0 or hi < 1 for way in edges.values()
                for _, lo, hi, *_ in way.values()) == 8, "partial edge count")
    require(not edges.keys() & {386462782, 632693594, 27696748, 208669475, 27631326, 488751541},
            "claimed an outgoing turn or crossing")
    for w, n in zip(rules.EXIT20, (5, 6)):
        expected = {i: (4, 0, 1) for i in range(n)} if profile == "v2" else {}
        require({i: v[:3] for i, v in edges.get(w, {}).items()} == expected, "fork claim")
    if profile == "v2":
        # Test ID changes, an unambiguous re-split and an overlapping copy.
        w = rules.EXIT20[0]
        rank, tags, road = rows[w]
        rest = [(k, *v) for k, v in rows.items() if k != w]
        split = [(-1, rank, tags, road[:3]), (-2, rank, tags, road[2:])]
        remapped = adapter.resolve(doc, rest + split)
        require(len(remapped[-1]) == 2 and len(remapped[-2]) == 3, "split lost edges")
        rejects(adapter.resolve, doc, rest + split[:1])
        rejects(adapter.resolve, doc, rest + split + [(w, *rows[w])])
    print(profile, len(data), "bytes,", len(edges), "ways,", sum(counts.values()), "edges, OK")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=rules.relative)
    cli.add_argument("--profile", choices=rules.DIGEST, required=True)
    cli.add_argument("--reference", type=rules.relative)
    cli.add_argument("--src", type=rules.relative)
    cli.add_argument("--college-stdin", action="store_true")
    args = cli.parse_args()
    if args.college_stdin and not args.src:
        cli.error("--college-stdin needs --src")
    verify(**vars(args))
