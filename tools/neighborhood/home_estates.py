"""Private offline proposal. Limit both legs to the inside of a surveyed checkpoint.

The outside continuation identifies the mouth of the estate. No outside segment
is driven, even at a gate with a keypad. No change to network ports,
the original service, the turn table or the set of routable roads.
"""
import heapq
import json
from collections import defaultdict
from dataclasses import dataclass

from .home_graph import allowed, chain
from .home_paths import Unresolved, geometry, signal_control, timeline


@dataclass(frozen=True, slots=True)
class Mouth:
    out: int       # signed arm, arriving at the physical gate
    back: int      # signed arm, departing the physical gate
    roads: tuple   # external ways, evidence only
    scope: frozenset = frozenset()  # explicit resident-only component
    flow: tuple = ()                # verified one-way sequence, if applicable


def clear(net, k, gate=None, scope=()):
    b = net.blocks[abs(k)]
    if scope:
        if abs(k) not in scope or b.way not in net.restricted or not b.gated:
            return False
    elif b.way in net.restricted or b.gated != b.gate:
        return False
    if not b.local or b.way in net.controls[2] or b.gate != (gate is not None):
        return False
    for v in b.nodes:
        t = net.tags.get(v, {})
        if v != gate and (v in net.barrier or 'barrier' in t):
            return False
        if signal_control(t) or t.get('highway') == 'mini_roundabout':
            return False
    return True


def frontage(net, k, inbound, g):
    """Walk original sequence numbers *outside* g only to identify the street."""
    block = net.blocks[abs(k)]
    adjacent = net.incoming if inbound else net.outgoing
    step = 1 if (k > 0) != inbound else -1
    v = g
    visited = {g}
    while True:
        seq = block.seq + (len(block.nodes)-1 if step > 0 else 0)
        arms = []
        for j in adjacent.get(v, ()):
            b = net.blocks[abs(j)]
            if b.way != block.way or (j > 0) != (k > 0):
                continue
            if b.seq + (len(b.nodes)-1 if step < 0 else 0) == seq:
                arms.append(j)
        if len(arms) != 1:
            return
        j = arms[0]
        if v != g and not (net.permit(j, k) if inbound else net.permit(k, j)):
            return
        if not clear(net, j, g if v == g else None):
            return
        k, block = j, net.blocks[abs(j)]
        v = net.start(k) if inbound else net.end(k)
        if v in visited:
            return
        visited.add(v)
        if v in net.port:
            break
    for w, bits in net.port[v]:
        if w not in net.arterials or not bits & (1 if inbound else 2):
            continue
        a, b = (w, block.way) if inbound else (block.way, w)
        if allowed(net.controls, a, v, b):
            yield w


def checkpoint(net, g):
    t = net.tags.get(g, {})
    return (net.barrier.get(g) == 'gate' and g not in net.port and t.get('barrier') == 'gate'
            and not t.keys() - {'barrier', 'barrier:keypad', 'colour', 'material'})


def survey(net, db):
    """A unique, named, open residential approach and named public perimeter."""
    grouped = defaultdict(lambda: (set(), set()))
    if not net.access_checked or not net.windows:
        return ()
    for g in net.barrier:
        if not checkpoint(net, g):
            continue
        rows = list(db.execute(
            'SELECT w.id,w.tags FROM way_nodes v JOIN ways w ON w.id=v.way_id '
            'WHERE v.node_id=? AND w.rank>0', (g,)))
        if len(rows) != 1:
            continue
        w, raw = rows[0]
        tags = json.loads(raw)
        if tags.get('highway') != 'residential' or not tags.get('name'):
            continue
        for inbound, edges in enumerate((net.incoming, net.outgoing)):
            for k in edges.get(g, ()):
                h = net.blocks[abs(k)]
                v = net.end(k) if inbound else net.start(k)
                if (v in net.port or v in net.barrier or h.way != w or h.name != tags['name']
                        or not clear(net, k, g)):
                    continue
                for road in frontage(net, k, inbound, g):
                    row = db.execute('SELECT highway,tags FROM ways WHERE id=?', (road,)).fetchone()
                    if (row and row[0] in ('primary', 'secondary', 'tertiary')
                            and json.loads(row[1]).get('name')):
                        grouped[h.name, road][inbound].add(k)
    result = defaultdict(list)
    for (_, road), (out, back) in sorted(grouped.items()):
        if len(out) != 1 or len(back) != 1:
            continue
        a, b = next(iter(out)), next(iter(back))
        if a != -b and (net.end(a) == net.start(b) or net.blocks[abs(a)].dirs == 3
                        or net.blocks[abs(b)].dirs == 3):
            continue
        result[a, b].append(road)
    # One physical pair can touch two original ways of the same arterial.
    return tuple(Mouth(a, b, tuple(roads)) for (a, b), roads in sorted(result.items()))


def starts(net, m, interior):
    """Both gate arms must meet, or flank one actual two-way interior block."""
    u, v = net.end(m.back), net.start(m.out)
    if u == v:
        yield (m.out,), (m.back,)
        return
    cross = [k for k in net.outgoing.get(u, ()) if net.end(k) == v]
    if len(cross) != 1 or not interior(cross[0]):
        return
    j = cross[0]
    if net.permit(m.back, j):
        yield (m.out,), (m.back, j)
    if net.permit(j, m.out):
        yield (j, m.out), (m.back,)


def competing(net, m, interior):
    """Hold the pocket when another gate touches either side of the inner junction."""
    terminals = {abs(m.out), abs(m.back)}
    seen = {net.start(m.out), net.end(m.back)}
    queue = list(seen)
    while queue:
        v = queue.pop()
        for k in (*net.incoming.get(v, ()), *net.outgoing.get(v, ())):
            if abs(k) not in terminals and net.blocks[abs(k)].gate:
                return True
            if not interior(k):
                continue
            u = net.end(k) if net.start(k) == v else net.start(k)
            if u not in seen:
                seen.add(u)
                queue.append(u)
    return False


def candidates(net, mouths, claimed, used):
    """Reverse only two-way interior streets with legal turns in both directions."""
    choices = {}
    ambiguous = set()
    for m in mouths:
        def interior(k):
            i = abs(k)
            return (i not in claimed and i not in used and net.blocks[i].dirs == 3
                    and clear(net, i, scope=m.scope) and net.start(k) not in net.port
                    and net.end(k) not in net.port)

        if any(i in claimed or i in used for i in m.scope):
            continue
        if m.flow:
            for pos, k in enumerate(m.flow):
                i = abs(k)
                h = net.blocks[i]
                if round(h.units * 1000) and round(h.population * 1000):
                    if i in choices:
                        ambiguous.add(i)
                    choices[i] = m, 0, m.flow[pos:], m.flow[:pos+1]
            continue
        if competing(net, m, interior):
            continue
        for leave, enter in starts(net, m, interior):
            root = leave[0]
            cost = {root: 0}
            links = {root: 0}
            queue = [(0, root)]
            while queue:
                d, k = heapq.heappop(queue)
                if d != cost[k]:
                    continue
                v = net.start(k)
                for j in net.incoming.get(v, ()):
                    if (not interior(j) or abs(j) in (abs(root), abs(enter[-1]))
                            or not net.permit(j, k)
                            or not net.permit(enter[-1] if k == root else -k, -j)):
                        continue
                    distance = d + net.blocks[abs(j)].length
                    if distance < cost.get(j, float('inf')):
                        cost[j], links[j] = distance, k
                        heapq.heappush(queue, (distance, j))
            for k in links:
                i = abs(k)
                h = net.blocks[i]
                if k == root or not round(h.units * 1000) or not round(h.population * 1000):
                    continue
                if i in choices and choices[i][0] != m:
                    ambiguous.add(i)
                    continue
                p = chain(links, k)[:-1]
                a = p + leave
                b = enter + tuple(-t for t in reversed(p))
                if i not in choices or (cost[k], a, b) < choices[i][1:]:
                    choices[i] = m, cost[k], a, b
    # Keep both pre-existing batches unchanged, even in household order.
    for i in sorted(choices.keys() - ambiguous, key=lambda j: (bool(choices[j][0].scope), j)):
        m, _, a, b = choices[i]
        yield i, a, b, m


def inside_pair(net, i, a, b, m, hazard):
    """No alternate search. No crossing. The two movements are independent legs."""
    if (not a or not b or abs(a[0]) != i or a[-1] != m.out or b[0] != m.back
            or m not in net.checkpoints):
        raise ValueError('unmatched checkpoint legs')
    if m.flow:
        if b[-1] != a[0] or b[:-1] + a != m.flow:
            raise ValueError('unmatched one-way legs')
    elif min(len(a), len(b)) < 2 or b[-1] != -a[0] or not any(a[-len(x):] == x and b[:len(y)] == y
               and b[len(y):] == tuple(-j for j in reversed(a[:-len(x)]))
               for x, y in starts(net, m, lambda j: True)):
        raise ValueError('unmatched interior journey')
    lines = []
    gates = {net.end(a[-1]), net.start(b[0])}
    if not all(checkpoint(net, g) for g in gates):
        raise ValueError('missing gate')
    for path, outward in ((a, True), (b, False)):
        nodes = [net.start(path[0])]
        for k in path:
            h = net.blocks[abs(k)]
            near = net.end(m.out) if k == m.out else net.start(m.back) if k == m.back else None
            if (not h.dirs & (1 if k > 0 else 2) or not clear(net, k, near, m.scope)
                    or (h.dirs == 3 if m.flow else near is None and h.dirs != 3)):
                raise ValueError('invalid checkpoint street')
            nodes.extend(h.nodes[1:] if k > 0 else h.nodes[-2::-1])
        if any(v in net.barrier for v in nodes[1:-1]):
            raise ValueError('checkpoint as an intermediate node')
        if len(nodes) != len(set(nodes)) or any(v in net.port for v in nodes):
            raise Unresolved('checkpoint loop or public handoff')
        if any(not net.permit(k, j) for k, j in zip(path, path[1:])):
            raise ValueError('invalid checkpoint turn')
        line = geometry(net, path, outward)
        for g in gates:
            for x, y in zip(line, line[1:]):
                u, d = x.p - net.xy[g], y.p - x.p
                f = min(1, max(0, -(u / d).real)) if d else 0
                if abs(u + f * d) < 4:
                    raise Unresolved('short gate setback')
        points = timeline(line)
        hazard(points)
        lines.append(points)
    return tuple(lines)
