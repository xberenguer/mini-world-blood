"""Keep one booked owner on directed streets in the registered city.

Read-only input. OSM Nevada geometry (ODbL). Never connect by proximity.
All distances, timestamps, queues and deck groups are built by city_traffic.
"""
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import pairwise
from types import SimpleNamespace
import json
import re

from .owner_packs import Pack, checked
from .owner_replay import city, net, track

TABLE = 'a1b69e31ecb9bd623878e96dd192418b40969eede3da9e8f11bf40f081ce46b1'
pack = city.pack


def rim_claims(traffic, table):
    """Same ordered Q64 edges as the native collector, including its halo."""
    rim = Pack(traffic, True)
    source = checked(table, TABLE, 65536).decode('ascii')
    spans = []
    for group in re.findall(r'rim_link_rows\(mut rows,data,\[([^]]+)\]', source):
        values = iter(map(int, group.replace('i32', '').split(',')))
        spans.extend(zip(values, values, values, strict=True))
    if len(spans) != 1069:
        raise ValueError('incomplete RIM link manifest')
    taken = set()
    for rid, a, b in spans:
        path = rim.path(rid)
        if not 0 <= a < b < len(path) or not 1 <= rim.route(rid).rank <= 5:
            raise ValueError('unregistered RIM span')
        for p, q in pairwise(path[a:b+1]):
            if p[4] & 1:
                raise ValueError('held RIM edge')
            taken.add((p[:2], q[:2]))
    return taken


def edges(leg):
    return set(pairwise(leg.path()))


def boundary(leg, start):
    return leg.entry if start else leg.exit


def before_rim(chain, rim):
    """Release a whole terminal run. Never split across a partial claim."""
    for i, leg in enumerate(chain):
        if edges(leg) & rim:
            if any(not edges(tail) <= rim for tail in chain[i:]):
                raise ValueError('nonterminal RIM conflict')
            return chain[:i]
    return chain


def alternatives(lines):
    """A signed lane splitting off and rejoining an existing path is not a new trip."""
    starts = defaultdict(list)
    for chain in lines:
        for j, leg in enumerate(chain):
            starts[leg.entry].append((chain, j))
    for chain in lines:
        first, last = chain[0], chain[-1]
        if not all(x.road.tags.get('placement') == 'transition' for x in (first, last)):
            continue
        for other, j in starts[first.entry]:
            if other is chain or first.road.key[1] != other[j].road.key[1]:
                continue
            if any(x.exit == last.exit for x in other[j:]):
                yield id(chain)
                break


class Network:
    def __init__(self, db):
        self.db = db
        self.arms = lru_cache(maxsize=8192)(self._arms)
        self.rules = net.restrictions(None)
        self.via, self.unclear = set(), set()
        for _, tags, members in net.records(None, 'turns'):
            via = {n for role, kind, n in members if role == 'via' and kind == 'n'}
            self.via.update(via)
            if 'except' in tags or any('conditional' in k for k in tags):
                self.unclear.update(via)

    def _arms(self, n):
        """Count incident chords, not the number of way records or nearby strokes."""
        z = self.db.execute('SELECT x64,y64,tags FROM nodes WHERE id=?', (n,)).fetchone()
        rows = self.db.execute('''SELECT way_id,seq,node_count,rank,access,dirs,tags
            FROM way_nodes JOIN ways ON way_id=ways.id WHERE node_id=?''', (n,))
        arms = []
        for w, i, size, rank, access, dirs, raw in rows:
            tags = json.loads(raw)
            for d in (-1, 1):
                if not 0 <= i+d < size:
                    continue
                pt = self.db.execute('SELECT x64,y64 FROM vertices WHERE way_id=? AND seq=?',
                                     (w, i+d)).fetchone()
                if pt != z[:2]:
                    arms.append((w, d, net.bearing(pt[0]-z[0], pt[1]-z[1]), rank,
                                 dirs if access == 'open' else 0,
                                 '' if tags.get('highway') == 'service' else net.keys(tags)[1]))
        return json.loads(z[2]), arms

    def inside(self, leg, start):
        """A local street need not split the arterial graph. Cut only at a shared node."""
        road = leg.road
        points = track(self.db, leg.way)
        size = len(road.points)//2
        matches = [points[i:i+size] for i, (n, _, _) in enumerate(points)
                   if n == road.a and i+size <= len(points) and points[i+size-1][0] == road.b]
        if len(matches) != 1:
            return None
        path, = matches
        if any((x,y) != tuple(road.points[2*i:2*i+2]) for i, (_,x,y) in enumerate(path)):
            return None
        front = (leg.d > 0) == start
        for i in range(1, size-1) if front else range(size-2, 0, -1):
            n, x, y = path[i]
            tags, arms = self.arms(n)
            if len(arms) < 3 or n in self.via or tags.get('barrier'):
                continue
            if front:
                axis = net.bearing(path[i+1][1]-x, path[i+1][2]-y)
                cut = replace(road, a=n, points=road.points[2*i:], first=axis, first_marker=tags)
            else:
                axis = net.bearing(x-path[i-1][1], y-path[i-1][2])
                cut = replace(road, b=n, points=road.points[:2*i+2], last=axis, last_marker=tags)
            part = next(net.strands(cut, (leg.d,)), None)
            if part and city.free(cut.points) and self.exits(part, start):
                return replace(part, speed=leg.speed, offsets=leg.offsets)
        return None

    def mid(self, leg, start):
        n = boundary(leg, start)
        tags, arms = self.arms(n)
        if len(arms) != 2 or n in self.via or tags.get('barrier') or tags.get('junction'):
            return False
        if net.control(tags, 1) or net.control(tags, -1) or tags.get('highway') in (
                'motorway_junction', 'turning_loop', 'turning_circle'):
            return False
        if not all(r in (3, 4, 5) and dirs and name == leg.road.key[1]
                   for _, _, _, r, dirs, name in arms):
            return False
        axis = -leg.source if start else leg.target
        return any(dirs & (1 if (d < 0) == start else 2) and (axis.conjugate()*v).real > .80
                   for _, d, v, _, dirs, _ in arms)

    def exits(self, leg, start):
        """Signed public side roads for a cut. Never author a turn there."""
        n = boundary(leg, start)
        tags, arms = self.arms(n)
        if n in self.unclear or net.closed_node(tags) or tags.get('railway'):
            return set()
        result = set()
        for w, d, v, rank, dirs, name in arms:
            if not rank or not name or name == leg.road.key[1] or not dirs & (1 if (d < 0) == start else 2):
                continue
            before, after = (w, leg.way) if start else (leg.way, w)
            if w == leg.way or not net.permits(self.rules, before, n, after):
                continue
            cross = (leg.target.conjugate()*v).imag
            if start or abs(cross) >= .35:
                result.add('left' if cross > 0 else 'right')
        return result


def approach(part, d, terminal=False, prefer=None):
    """Only sourced, direction-compatible lanes on an unowned approach."""
    t = part.tags
    if not city.eligible(part) or city.decks.grade(t) != 0 or d not in net.directions(t):
        return None
    school = t.get('maxspeed:conditional') == '15 mph @ children_present'
    # Keep the actual tags. Apply the lower bound throughout on a verified
    # through lane, without inferring school activity.
    probe = replace(part, tags={k: v for k, v in t.items() if k != 'maxspeed:conditional'}) if school else part
    leg = next(net.strands(probe, (d,)), None)
    if leg and city.through(leg):
        if school:
            leg = replace(leg, road=part, speed=min(leg.speed, 67))
        return leg, frozenset()
    # An off-centre divider needs both explicit directions. The ordinary
    # city selector assumes equal halves. Never squeeze a car onto a kerb.
    one = city.fit.sense(t)
    side = 'forward' if d > 0 else 'backward'
    other = 'backward' if d > 0 else 'forward'
    total = net.number(t, 'lanes', -1)
    shared = net.number(t, 'lanes:both_ways', -1) if 'lanes:both_ways' in t else 0
    back = net.number(t, 'lanes:'+other, 0 if one else -1)
    n = net.number(t, 'lanes:'+side, total if one else -1)
    if one is None or n <= 0 or min(shared, back) < 0 or n+back+shared != total:
        return None
    if any(k.startswith(('bus:', 'psv:', 'hov:', 'vehicle:', 'access:', 'motorcar:',
                         'motor_vehicle:', 'lanes:bus', 'maxspeed:conditional')) for k in t):
        return None
    raw = t.get('turn:lanes:'+side, t.get('turn:lanes') if one else None)
    if not raw or len(raw.split('|')) != n:
        return None
    half = city.width(t, part.rank)[0]/20
    width = 35 if part.rank >= 4 else 32
    choices = []
    for j, arrows in enumerate(raw.split('|')):
        kinds = frozenset(arrows.split(';'))
        if not kinds <= {'', 'none', 'through', 'left', 'right', 'slight_left', 'slight_right'}:
            return None
        turn = not kinds.intersection(('', 'none', 'through'))
        if turn and (not terminal or leg or not kinds <= {'left', 'right'} or
                     (prefer and prefer not in kinds)):
            continue
        offset = round(width*(j+(total-n)-.5*(total-1)))
        if abs(offset)/10 <= half-1.025 and (one or offset >= 11):
            choices.append((abs(offset), j, offset, kinds if turn else frozenset()))
    if not choices:
        return None
    _, _, offset, turns = min(choices)
    if not leg:
        if not turns:
            return None
        # Terminal pocket only. No through move, no invented turning arc.
        leg = net.Direction(part, d, (), net.speed(t, d, part.rank),
                            part.a if d > 0 else part.b, part.b if d > 0 else part.a,
                            part.first if d > 0 else -part.last, part.last if d > 0 else -part.first,
                            net.control(part.last_marker if d > 0 else part.first_marker, d))
    return replace(leg, offsets=(offset,)), turns


def extend(network, choices, chain, start, occupied, prefer=None):
    """Walk a single unambiguous continuation until an actual cross street."""
    leg = chain[0] if start else chain[-1]
    points = {x.entry for x in chain} | {chain[-1].exit}
    extra, pocket = [], None
    while True:
        n = boundary(leg, start)
        options = []
        for other, arrows in choices.get((n, start), ()):
            if prefer and arrows and prefer not in arrows:
                revised = approach(other.road, other.d, terminal=True, prefer=prefer)
                if not revised:
                    continue
                other, arrows = revised
            a, b = (other, leg) if start else (leg, other)
            if (a.end == 'rail' or n in network.unclear or not net.priority(a, b, network.rules)
                    or a.road.key[1] != b.road.key[1]):
                continue
            if (a.target.conjugate()*b.source).real < .80 or boundary(other, start) in points:
                continue
            options.append((other, arrows))
        if len(options) != 1:
            return []
        leg, arrows = options[0]
        if edges(leg) & occupied or (pocket and not pocket.intersection(arrows)):
            return []
        if arrows:
            pocket = pocket.intersection(arrows) if pocket else arrows
        extra.append(leg)
        n = boundary(leg, start)
        points.add(n)
        exits = network.exits(leg, start)
        if exits:
            if pocket and not pocket.intersection(exits):
                if prefer is None and len(exits) == 1:
                    return extend(network, choices, chain, start, occupied, next(iter(exits)))
                return []
            return list(reversed(extra)) if start else extra
        if n in network.via or len([a for a in network.arms(n)[1] if a[4]]) != 2:
            return []


def joinable(left, right, network):
    """Same through alignment and legal continuation. Do not carry a turn pocket."""
    if (left.end == 'rail' or left.road.key != right.road.key or left.exit in network.unclear
            or not net.priority(left, right, network.rules)
            or (left.target.conjugate()*right.source).real <= .80):
        return False
    through = approach(left.road, left.d)
    return through is not None and through[0].offsets == left.offsets


def shift_anchor(old, xy, times, same_start):
    """Keep the booking epoch fixed on the common interior of both tracks."""
    if same_start:
        return old[3]
    before = {p[:2]: p[2] for p in city.POINT.iter_unpack(old[7])}
    common = [(abs(before[p]-old[3]), t-before[p]) for p, t in zip(xy, times, strict=True) if p in before]
    if not common:
        raise ValueError('missing common clock station')
    return old[3] + min(common)[1]


def rebuild(old, chain, heads, groups):
    if not chain:
        return None
    knots, dist, caps, states, signs, matches, _ = pack.linework(chain, SimpleNamespace(edges={}), {}, groups)
    if dist[-1] < 150:
        return None
    xy, arc, speed, flags, marks, _ = city.track(knots, dist, caps, states, signs, matches, list(city.limits(chain)))
    times = pack.pace(xy, arc, speed)
    signals = [(i, typ, heads.get(k, k) if typ == 1 else k, axis) for i, typ, k, axis in marks]
    gates = list(pack.stopping(signals, times, arc, speed))
    if len(gates) > 48 or times[-1]+len(gates)*90000 > 7000000:
        raise ValueError('unsafe booking horizon')
    pos = shift_anchor(old, xy, times, chain[0] is old[1][0])
    xs, ys = zip(*xy)
    box = (min(xs)//64-10, min(ys)//64-10, max(xs)//64+11, max(ys)//64+11)
    coords = b''.join(city.POINT.pack(x, y, t, 0, f) for (x, y), t, f in zip(xy, times, flags, strict=True))
    if not 0 <= pos <= 7000000:
        raise ValueError('unrepresentable booking epoch')
    return (old[0], chain, box, pos, times, gates, old[6], coords, old[8], arc[-1]), pos


def continuations(network, borders, names):
    # A whole way can fail the inset while its near end reaches a named
    # street on our side. Check the retained slice against the SAME mask.
    saved = net.subject
    net.subject = lambda points: True
    try:
        for part, dirs in net.pieces(None, defaultdict(int), False):
            if part.key[1] not in names:
                continue
            for d in dirs:
                for start in (False, True):
                    option = approach(part, d, terminal=not start)
                    if option:
                        leg, turns = option
                        if not city.free(part.points):
                            if boundary(leg, not start) not in borders:
                                continue
                            leg = network.inside(leg, start)
                        if leg:
                            yield (boundary(leg, not start), start), (leg, turns)
    finally:
        net.subject = saved


def resolve(db, original, known, heads, groups, traffic, table):
    """Use within district.streets. Never re-key a retained profile after a cut."""
    network = Network(db)
    rim = rim_claims(traffic, table)
    lines = known + [row[1] for row in original]
    nested = set(alternatives(lines))
    protected = set(rim)
    for chain in lines:
        for leg in chain:
            protected.update(edges(leg))
    borders = {n for c in lines[len(known):] for n in (c[0].entry, c[-1].exit)}
    names = {c[0].road.key[1] for c in lines[len(known):]
             if network.mid(c[0], True) or network.mid(c[-1], False)}
    choices = defaultdict(list)
    for position, option in continuations(network, borders, names):
        choices[position].append(option)
    seen = set(rim)
    for chain in known:
        for leg in chain:
            if seen & edges(leg):
                raise ValueError('VUC1 ownership collision')
            seen.update(edges(leg))
    # Fix starts first. A trimmed approach can then carry the upstream
    # booking to the same junction. Never reserve that piece twice.
    plans = {}
    for old in original:
        key, base = old[:2]
        chain, reasons = base, []
        if id(base) in nested:
            chain, reasons = [], ['parent']
        prefix = before_rim(chain, rim)
        if len(prefix) < len(chain):
            chain = prefix
            if not chain or not network.exits(chain[-1], False):
                raise ValueError('no RIM junction')
            reasons.append('rim')
        plans[key] = [chain, reasons, old]
    for start in (True, False):
        for plan in plans.values():
            chain, reasons, old = plan
            if not chain or not network.mid(chain[0] if start else chain[-1], start):
                continue
            extra = extend(network, choices, chain, start, protected)
            if extra:
                plan[0] = extra + chain if start else chain + extra
                reasons.append('extend-start' if start else 'extend-end')
                for leg in extra:
                    protected.update(edges(leg))
            else:
                while chain and not network.exits(chain[0] if start else chain[-1], start):
                    leg = chain[0] if start else chain[-1]
                    cut = network.inside(leg, start)
                    if start:
                        protected.difference_update(edges(leg) - (edges(cut) if cut else set()))
                    if cut:
                        chain = [cut] + chain[1:] if start else chain[:-1] + [cut]
                        break
                    chain = chain[1:] if start else chain[:-1]
                plan[0] = chain
                reasons.append('trim-start' if start else 'trim-end')
    # Stitch only a recovered split with an identical 168-hour budget.
    # Other pairs end at their shared junction on independent profiles.
    for plan in plans.values():
        chain, reasons, old = plan
        if not chain or 'extend-end' not in reasons:
            continue
        last = chain[-1]
        peers = [p for p in plans.values() if p[0] and p is not plan
                 and p[0][0].entry == last.exit and joinable(last, p[0][0], network)]
        if len(peers) == 1 and peers[0][2][6] == old[6]:
            peer, = peers
            if {x.entry for x in chain}.intersection(x.exit for x in peer[0]):
                continue
            plan[0] = chain + peer[0]
            reasons.append('carry-' + str(peer[2][0]))
            peer[0] = []
            peer[1].append('carried-by-' + str(old[0]))
    output, notes = [], []
    for chain, changes, old in plans.values():
        key = old[0]
        if not changes:
            row, desired = old, old[3]
        else:
            updated = rebuild(old, chain, heads, groups)
            if not updated:
                notes.append((key, 'hold', '+'.join(changes), old[3], '', '', '', '', ''))
                continue
            row, desired = updated
            notes.append((key, 'keep', '+'.join(changes), old[3], desired, row[3],
                          chain[0].entry, chain[-1].exit, round(row[-1], 2)))
        for leg in chain:
            part = edges(leg)
            if part & seen or len(part) != len(leg.road.points)//2-1:
                raise ValueError('duplicate directional pavement')
            seen.update(part)
        output.append(row)
    return output, notes
