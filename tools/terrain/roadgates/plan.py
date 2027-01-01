"""Compile checked signal approaches into absolute-clock movement windows."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import ceil
from pathlib import Path
import argparse
import sys

import shapely as sh
sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey import Pathway, index, metres, paths

CYCLE = 95000


@dataclass
class Arm:
    path: Pathway
    slot: int
    mark: int
    key: int
    axis: int
    end: int
    line: sh.LineString

    def raised(self, dt):
        r = self.path
        return any(r.flags[r.locate(self.mark-500):r.locate(self.mark+dt+950)+1])

    @property
    def name(self):
        return self.path.owner+str(self.path.index)

    def crossing(self, pt):
        r = self.path
        pos = complex(pt.x, pt.y)
        i = min(range(r.locate(self.mark), r.locate(self.end)+1),
                key=lambda j: abs(pos-r.pos[j])+abs(pos-r.pos[j+1])-abs(r.pos[j+1]-r.pos[j]))
        d = r.pos[i+1]-r.pos[i]
        t = r.time[i] + (r.time[i+1]-r.time[i])*((pos-r.pos[i])/d).real
        return round(t-self.mark), d/abs(d)


def point(q):
    return (q.real, q.imag)


def arms(routes):
    for r in routes:
        for i, (slot, t, key, _, kind, axis) in enumerate(r.marks):
            if kind != 1:
                continue
            end = min(t+8500, r.marks[i+1][1] if i+1 < len(r.marks) else r.time[-1])
            if end <= t:
                continue
            line = [r.point(t), *r.pos[r.locate(t)+1:r.locate(end)+1], r.point(end)]
            yield Arm(r, slot, t, key, axis, end, sh.LineString(list(map(point, line))))


def contacts(streams, nodes, stats):
    """Require shared OSM topology and two independent upstream traffic marks."""
    controls, roads = {}, {}
    for node, x, y, key, crossing in nodes:
        p = metres((x, y))
        if crossing:
            roads[node] = p
        if key:
            controls[key] = p if key not in controls else None
    shared = list(roads)
    vertices = sh.STRtree([sh.Point(*point(p)) for p in roads.values()])
    lines = sh.STRtree([a.line for a in streams])
    for i, a in enumerate(streams):
        for j in sorted(int(k) for k in lines.query(a.line, predicate='intersects') if k > i):
            b = streams[j]
            if a.path is b.path:
                continue
            for p in sh.get_parts(a.line.intersection(b.line)):
                if p.geom_type != 'Point':
                    continue
                ta, u = a.crossing(p)
                tb, v = b.crossing(p)
                if abs((u/v).imag) < .45:
                    continue
                stats['transverse'] += 1
                q = complex(p.x, p.y)
                node = shared[vertices.nearest(p)]
                if abs(roads[node]-q) > 7 or a.raised(ta) or b.raised(tb):
                    stats['grade or geometry'] += 1
                    continue
                if any(controls.get(h.key) is None or abs(controls[h.key]-h.path.point(h.mark)) > 60
                       or abs(controls[h.key]-q) > 85 for h in (a,b)):
                    stats['unmatched signal'] += 1
                    continue
                yield i, j, node, q, ta, tb


def groups(edges):
    parent = {}
    def root(k):
        while k in parent:
            k = parent[k]
        return k
    for a, b, *_ in edges:
        i, j = root(a), root(b)
        if i != j:
            parent[max(i,j)] = min(i,j)
    result = defaultdict(list)
    for edge in edges:
        result[root(edge[0])].append(edge)
    return result.values()


def swept(a):
    """Check queue storage and the exit bend, stopping at any change of grade."""
    r = a.path
    first, stop = max(0, a.mark-3000), min(a.end, a.mark+6500)
    for j in range(r.locate(first), r.locate(a.mark)):
        if r.flags[j]:
            first = r.time[j+1]
    for j in range(r.locate(a.mark), r.locate(stop)+1):
        if r.flags[j]:
            stop = r.time[j]-1
            break
    times = sorted({first, a.mark, stop, *range(first, stop, 120),
                    *r.time[r.locate(first)+1:r.locate(stop)+1]})
    lines = [[] for _ in r.lanes[0]]
    for t in times:
        i = r.locate(t)
        direction = r.pos[i+1]-r.pos[i]
        normal = -.1j*direction/abs(direction)
        lo, hi = r.locate(t-1800), r.locate(t+1800)
        for lane, line in enumerate(lines):
            offset = r.lanes[lo][lane]
            for k in range(lo+1, hi+1):
                w = (t-r.time[k]+1800)/3600
                offset += (r.lanes[k][lane]-r.lanes[k-1][lane])*w*w*(3-2*w)
            line.append(point(r.point(t)+normal*offset))
    return [sh.LineString(line) for line in lines]


def partition(streams, group):
    """Colour the conflict graph. Opposite movements at a pinch need distinct windows."""
    ends, blocked = {}, set()
    for i, j, _, _, ta, tb in group:
        blocked.add((i,j))
        for k, t in ((i,ta), (j,tb)):
            ends[k] = max(t, ends.get(k,0))
    ids = sorted(ends)
    if len(ids) > 4 or len({id(streams[i].path) for i in ids}) < len(ids):
        return []
    for i, j in combinations(ids, 2):
        if (i,j) in blocked:
            continue
        a, b = streams[i], streams[j]
        u, v = (h.path.point(h.mark+ends[k])-h.path.point(h.mark) for h,k in ((a,i),(b,j)))
        dot = (u/v).real*abs(v)/abs(u)
        if abs(dot) < .78 or min(x.distance(y) for x in swept(a) for y in swept(b)) < 2.85:
            blocked.add((i,j))
    colours = []
    for i in sorted(ids, key=lambda k: -sum(k in edge for edge in blocked)):
        for colour in colours:
            if all(tuple(sorted((i,j))) not in blocked for j in colour):
                colour.append(i)
                break
        else:
            colours.append([i])
    return colours


def demand(a):
    r = a.path
    count = len(r.lanes[0])
    if any(len(set(row)) != count for row in r.lanes[r.locate(a.mark-1800):r.locate(a.end+1800)+1]):
        count = 1
    return ceil(r.peak/count)


def windows(streams, group, stats):
    ids = {i for edge in group for i in edge[:2]}
    if any(streams[i].path.dedicated for i in ids):
        stats['prior owner'] += 1
        return {}
    if any(abs(e[3]-f[3]) > 65 for e, f in combinations(group,2)):
        stats['long complex'] += 1
        return {}
    for i,j,_,q,ta,tb in group:
        for k,dt in ((i,ta),(j,tb)):
            h = streams[k]
            if (not 250 <= dt <= 6500 or (h.end != h.path.time[-1] and h.end-h.mark-dt < 850)
                    or abs(q-h.path.point(h.mark)) < 5):
                stats['clearance'] += 1
                return {}
    phases = partition(streams, group)
    if not phases:
        stats['ambiguous'] += 1
        return {}
    # Include the far crossing on a divided road, 730 ms peak relative
    # wave, the signal ramp and an allowance for the trailing body.
    far = max(max(e[-2:]) for e in group)
    clearance = max(8500 if len(phases) == 2 else 7500, ceil(far / 100)*100+2000)
    available = CYCLE-len(phases)*clearance
    sizes = [max(12500, 100+1900*(ceil(max(demand(streams[i]) for i in phase)*95/3600)-1))
             for phase in phases]
    if sum(sizes) > available:
        stats['capacity'] += 1
        return {}
    # Fill equally until a busier movement needs a larger protected share.
    free = available-sum(sizes)
    while free:
        i = sizes.index(min(sizes))
        step = min(free, 100)
        sizes[i] += step
        free -= step
    first = streams[phases[0][0]]
    start = (54000-first.key-47500*first.axis-1000)%CYCLE
    plan = {}
    for phase, width in zip(phases, sizes):
        red = CYCLE-width
        for i in phase:
            plan[i] = ((red-start)%CYCLE, red)
        start = (start+width+clearance)%CYCLE
    # At this west-side bend D792's stopped queue and the exit of D488
    # can touch upstream of the signal. Empty the queue first, then clear
    # D488 before D792 fills the last storage space again. See roadgate.blood.
    district = {streams[i].path.index: i for i in ids if streams[i].path.owner == 'D'}
    if 792 in district and streams[district[792]].mark == 103928:
        a, b = district[792], district[488]
        if (plan[a], plan[b]) != ((68731, 70800), (5431, 70800)):
            raise ValueError('recheck west approach phases')
        r = streams[a].path
        if r.time[34] != 100272 or any(r.flags[34:r.locate(103928)+1]):
            raise ValueError('recheck west queue storage')
        plan[a], plan[b] = plan[b], plan[a]
    if (len(phases) == 2 and far <= 4500
            and len({(streams[i].key+47500*streams[i].axis-bias) % CYCLE
                     for i, (bias, _) in plan.items()}) == 1):
        stats['already paired'] += 1
        return {}
    stats[f'{len(phases)} phases'] += 1
    return plan


def compile_plan(routes, nodes):
    streams = list(arms(routes))
    stats = Counter(signals=len(streams))
    edges = list(contacts(streams, nodes, stats))
    stats['checked contacts'] = len(edges)
    approved = []
    for group in groups(edges):
        plan = windows(streams, group, stats)
        if plan:
            approved.append((group,plan))
    return streams, approved, stats


def encoded(h, bias, hold):
    """Pack-relative mark number, guard, red in 100 ms steps and bias."""
    r = h.path
    at = r.at+12*h.slot
    addr = (at-10449996)//12 if r.owner == 'R' else (131072 if r.owner == 'C' else 524288)+at//4
    check = (r.key+37*h.key+191*h.mark+13*len(r.lanes[0])) % 131071
    if not (0 <= addr < (1 << 20) and 0 <= bias < CYCLE and 0 < hold < CYCLE and hold % 100 == 0):
        raise ValueError('unencodable gate')
    return (addr << 44) | (check << 27) | ((hold//100) << 17) | bias


def emit(streams, approved):
    for group, plan in approved:
        for i, j, _, _, ta, tb in group:
            for a, b, dt in ((i, j, ta), (j, i, tb)):
                offset, red = plan[a]
                other, hold = plan[b]
                gap = ((hold-other)-(red-offset)) % CYCLE-(CYCLE-red)
                if gap < max(7500, dt+2000):
                    raise ValueError('incompatible reservations')
    rows = sorted(encoded(streams[i], *window) for _, plan in approved for i, window in plan.items())
    if len(set(row >> 44 for row in rows)) != len(rows):
        raise ValueError('duplicate gate')
    out = ['namespace projector', '', '// Generated by tools/terrain/roadgates/plan.py. Timing only.',
           '// See docs/ROADGATES.md for registration, scope and reservations.',
           f'const ROADGATE_TIMES:[u64;{len(rows)}]=[']
    for i in range(0, len(rows), 4):
        out.append('    '+','.join(f'0x{row:016x}' for row in rows[i:i+4])+',')
    return '\n'.join([*out, ']', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packs', type=Path)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('--emit', action='store_true', help='print the timing table to stdout')
    args = parser.parse_args()
    registered = list(paths(args.packs))
    arms_by_id, selected, counts = compile_plan(registered, index(args.pbf, registered))
    source = emit(arms_by_id, selected)
    print(dict(counts), file=sys.stderr)
    print(len(selected), 'junctions,', sum(len(p) for _, p in selected), 'marks', file=sys.stderr)
    if args.emit:
        print(source, end='')
    elif source != (Path(__file__).resolve().parents[3]/'src/roadgatetimes.blood').read_text():
        raise SystemExit('roadgate timing table differs')
