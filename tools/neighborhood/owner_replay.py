"""Replay the project's network selection and fit, using only the verified census."""
from array import array
from collections import Counter, defaultdict
from itertools import combinations
import json
import sys
from types import SimpleNamespace

from .census import CITY, Q, VALLEY, compact
from .owner_geometry import delta, inside, regions

# city_traffic is the existing, script-compatible entry to the regional tools.
# It sets a search path while loading its dependencies. Do not retain it.
_original = sys.path[:]
try:
    from ..terrain import city_traffic as city
    from .. import outer_survey as survey
finally:
    sys.path[:] = _original
    del _original

net = city.net
TARGET = ("residential", "living_street", "unclassified")


def track(db, way):
    sql = "SELECT seq,node_id,x64,y64 FROM vertices WHERE way_id=? ORDER BY seq"
    points = []
    for seq, node, x, y in db.execute(sql, (way,)):
        if seq != len(points):
            raise ValueError("nonconsecutive census sequence")
        points.append((node, x, y))
    return points


def survey_inputs(db, root):
    """Create temporary inputs in the exact schema consumed by outer_network."""
    stats = Counter()

    def emit(out, row):
        out.write(compact(row) + "\n")

    with (root / "ways.jsonl").open("x", encoding="utf-8") as out:
        sql = "SELECT id,tags FROM ways NOT INDEXED WHERE rank>0 AND node_count>=2 ORDER BY id"
        for wid, raw in db.execute(sql):
            t = json.loads(raw)
            rank = survey.selected(SimpleNamespace(id=wid, tags=t))
            if not rank:
                continue
            path = track(db, wid)
            if not any(survey.overlaps(a, b, x, y) for (_, a, b), (_, x, y) in zip(path, path[1:])):
                continue
            emit(out, [wid, rank, survey.useful(t.items()), path])
            stats["ways"] += 1

    with (root / "nodes.jsonl").open("x", encoding="utf-8") as out:
        for n, x, y, raw in db.execute("SELECT id,x64,y64,tags FROM tagged_nodes ORDER BY id"):
            if not survey.overlaps(x, y, x, y):
                continue
            tags = survey.useful(json.loads(raw).items())
            if (net.control(tags, 1) or net.control(tags, -1) or net.closed_node(tags)
                    or tags.get("highway") in ("motorway_junction", "turning_loop", "turning_circle")):
                emit(out, [n, x, y, tags])

    with (root / "turns.jsonl").open("x", encoding="utf-8") as out:
        for tid, raw, members in db.execute("SELECT id,tags,members FROM turns ORDER BY id"):
            t = json.loads(raw)
            if t.get("type", "").startswith("restriction"):
                roles = [r for r in json.loads(members) if r[0] in ("from", "via", "to")]
                emit(out, [tid, survey.useful(t.items()), roles])
    return stats


class Pins:
    """Capture original seq boundaries from the outer_network.pieces callback."""

    def __init__(self):
        self.edges = self
        self.by_part = {}

    def __contains__(self, wid):
        return True

    def register(self, part, track, start, end, line, anchors):
        if part.tags["highway"] not in TARGET:
            return
        indices = array("I")
        last = None
        j = -1
        for x, y in line[anchors[start]:anchors[end] + 1]:
            pt = round(Q*x), round(Q*y)
            if pt != last:
                j += 1
                if tuple(part.points[2*j:2*j+2]) != pt:
                    raise ValueError("fitted knot mismatch")
                last = pt
            indices.append(j)
        mapped = array("I", (indices[v - anchors[start]] for v in anchors[start:end+1]))
        self.by_part[id(part)] = start, mapped


def replay(db, root, pack, fringe, short):
    """Require the direction key and the entire directed polyline to agree."""
    stats = survey_inputs(db, root)
    pins = Pins()
    legs = [leg for part, dirs in net.pieces(root, stats, True, owners=pins)
            for leg in net.strands(part, dirs)]
    net.link(legs, net.restrictions(root), stats)
    keys = {pack.route(i).key: i for i in range(pack.count)}
    if len(keys) != pack.count:
        raise ValueError("ambiguous pack keys")

    for chain, _ in net.successive(legs, stats):
        if not any(leg.road.tags["highway"] in TARGET for leg in chain):
            continue
        first = chain[0]
        rid = keys.get(city.pack.clock_key(first.way, first.entry, first.d))
        path = [p for leg in chain for j, p in enumerate(leg.path()) if j or leg is first]
        if (rid is None or pack.route(rid).count != len(path)
                or any(p != q[:2] for p, q in zip(path, pack.path(rid)))):
            length = sum(abs(delta(a, b)) for a, b in zip(path, path[1:]))
            # outer_pack.Store.add drops chains shorter than ten metres.
            for leg in chain:
                if leg.road.tags["highway"] not in TARGET:
                    continue
                start, indices = pins.by_part[id(leg.road)]
                seq = range(start, start + len(indices) - 1)
                if length < 10:
                    short.update((leg.way, i, leg.d) for i in seq)
                elif any(inside(p, VALLEY) and not inside(p, CITY) for p in path):
                    fringe[leg.way, leg.d].update(seq)
            continue
        offset = 0
        for leg in chain:
            n = len(leg.road.points) // 2 - 1
            if leg.road.tags["highway"] in TARGET:
                start, indices = pins.by_part[id(leg.road)]
                for j, (lo, hi) in enumerate(zip(indices, indices[1:])):
                    if leg.d < 0:
                        lo, hi = n - hi, n - lo
                    yield leg.way, start+j, leg.d, rid, offset+lo, offset+hi
            offset += n


def shared_locks(db, wid, tr):
    """Protect contacts even on a way clipped at the survey fringe."""
    sql = """SELECT w.id,w.tags FROM way_nodes AS wn JOIN ways AS w ON w.id=wn.way_id
             WHERE wn.node_id=? AND w.id<>? ORDER BY w.id"""
    return {i for i, (n, _, _) in enumerate(tr) if any(
        survey.selected(SimpleNamespace(id=other, tags=json.loads(raw)))
        for other, raw in db.execute(sql, (n, wid)))}


def edge_proof(index, tr, sign, shared):
    """The survey halo extends beyond the census. Require exact subpaths at its edge."""
    if len(tr) > 64:
        return {}
    marks = defaultdict(dict)
    for i, (_, x, y) in enumerate(tr):
        for rid, k in index.knots((x, y)):
            marks[rid].setdefault(i, set()).add(k)
    hits = defaultdict(set)
    src = [(x/Q, y/Q) for _, x, y in tr]
    for rid, points in sorted(marks.items()):
        if len(points) < 2 or any(len(v) != 1 for v in points.values()):
            continue
        pins = sorted(points)
        at = [next(iter(points[i])) for i in pins]
        if any((v-u)*sign <= 0 for u, v in zip(at, at[1:])):
            continue
        first, last = pins[0], pins[-1]
        pts = [p[:2] for p in index.vfo.path(rid)[min(at):max(at)+1]][::sign]
        raw = [q[1:] for q in tr[first:last+1]]
        alignments = set()
        if pts == raw:
            alignments.add(tuple(range(len(raw))))
        else:
            # Try a bounded set of locks at observed vertices only. An
            # alternative must reproduce every knot AND the same boundaries.
            bounds = {0, len(tr)-1, first, last}
            bounds.update(i for i in pins if not inside(tr[i][1:], VALLEY))
            bounds.difference_update(shared)
            if len(bounds) > 10:
                continue
            for k in range(min(3, len(bounds)) + 1):
                for locks in combinations(sorted(bounds), k):
                    trial, idx = net.fit_way(src, shared.union(locks))
                    start, stop = idx[first], idx[last]
                    if stop-start+1 != len(pts):
                        continue
                    if all((round(Q*x), round(Q*y)) == p
                           for (x, y), p in zip(trial[start:stop+1], pts)):
                        alignments.add(tuple(j-start for j in idx[first:last+1]))
        if len(alignments) != 1:
            continue
        stations = [at[0] + sign*k for k in alignments.pop()]
        for j, (lo, hi) in enumerate(zip(stations, stations[1:]), first):
            if lo != hi:
                hits[j].add((rid, min(lo, hi), max(lo, hi)))
    return {i: next(iter(v)) for i, v in hits.items() if len(v) == 1}


def assignments(db, root, index):
    assigned = defaultdict(dict)
    fringe = defaultdict(set)
    short = set()
    for wid, i, sign, rid, lo, hi in replay(db, root, index.vfo, fringe, short):
        if (i, sign) in assigned[wid]:
            raise ValueError("double registration")
        assigned[wid][i, sign] = (rid, lo, hi, "")
    for (wid, sign), seq in sorted(fringe.items()):
        tr = track(db, wid)
        recovered = edge_proof(index, tr, sign, shared_locks(db, wid, tr))
        for i in sorted(seq):
            if (i, sign) in assigned[wid]:
                raise ValueError("double registration at edge")
            if i in recovered:
                assigned[wid][i, sign] = (*recovered[i], "edgefit")
            elif any(zone == "rim" for zone, _, _ in regions(tr[i][1:], tr[i+1][1:])):
                assigned[wid][i, sign] = None
    return assigned, short
