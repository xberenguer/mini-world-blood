"""Prepare a private, deterministic Las Vegas VLF1 traffic edition.

The geography and restrictions come from the verified highway census.
The extra journeys, lane offsets, dwell and signal timings are estimates.
Keep the census, packet, logs and review tables out of source control.
Road geometry © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing, contextmanager
import csv
import hashlib
import json
from math import ceil, floor, hypot
from pathlib import Path
import sqlite3
import struct
from types import SimpleNamespace

from .. import valley_roads as roads
from ..outer_curves import ground, project
from .owner_replay import net, survey, track

PERIOD = 120_000
STAMP = 1798320081
Q = 64
TILE = 256
COLS, ROWS = 128, 84
LEFT, TOP, RIGHT, BOTTOM = net.OUTER
HEADER = struct.Struct('<4s15I')
# bounding rect, first vertex, count, slots, class, first timing, identity,
# first simulated departure relative to cycle, endpoints and closure flags
RUN = struct.Struct('<4iIHBBIIiI')
POINT = struct.Struct('<iiI')
SLOT = struct.Struct('<III')
SIGNAL, STOP, GIVE, RAIL = 'traffic_signals', 'stop', 'give_way', 'rail'


def mix(a):
    # Stateless visual variation. Independent of dictionary and hash order.
    a = (a ^ (a >> 16)) * 0x45d9f3b & 0xffffffff
    a = (a ^ (a >> 16)) * 0x45d9f3b & 0xffffffff
    return a ^ (a >> 16)


def connectors(ways, gates, withheld):
    # Do not invent an entrance from two lines that only overlap on
    # screen. A public service route must have an inbound and outbound
    # path to the street network. Neither path may go through a gate.
    entries, exits = defaultdict(list), defaultdict(list)
    anchors = set()
    for wid, rank, t, path in ways:
        if t['highway'] != 'service':
            anchors.update(n for n,_,_ in path if n not in gates)
            continue
        for d in net.directions(t):
            a = path[::d]
            for (x,_,_), (y,_,_) in zip(a,a[1:]):
                if x in gates or y in gates:
                    continue
                entries[x].append(y)
                exits[y].append(x)

    def visit(graph):
        found, q = anchors.copy(), list(anchors)
        while q:
            for v in graph.get(q.pop(), ()):
                if v not in found:
                    q.append(v)
                    found.add(v)
        return found

    live = visit(entries) & visit(exits)
    keep = []
    for row in ways:
        wid, rank, t, path = row
        if t['highway'] == 'service' and not all(n in live for n,_,_ in path):
            withheld[wid] = 'unverified access or egress'
        else:
            keep.append(row)
    return keep


def source(db, stats, withheld):
    check = dict(db.execute('SELECT key,value FROM meta'))
    if (check.get('sha256'), check.get('verified'), check.get('q'), check.get('stamp')) != (
            roads.SHA, '1', '64', '2026-12-26T21:21:21Z'):
        raise ValueError('Expected the verified Nevada highway census, 26 December 2026')
    if tuple(json.loads(check['valley'])) != net.OUTER:
        raise ValueError('World coordinate mismatch')
    gates = {row[0] for row in db.execute('SELECT node_id FROM passage')}
    sql = ('SELECT id,tags,access,rank,dirs FROM ways '
           'WHERE rank>0 AND valley_m>0 ORDER BY id')
    ways = []
    for wid, raw, access, rank, dirs in db.execute(sql):
        t = json.loads(raw)
        if access not in ('open', 'permissive', 'destination') or not dirs:
            withheld[wid] = access
            continue
        if t['highway'] == 'service':
            # Keep the access test intact while permitting a mapped open
            # parking aisle as its own slow movement, never as a shortcut.
            if t.get('service') not in (None, 'access', 'parking_aisle', 'alley') or (
                    t.get('location') in ('underground','indoor','underwater') or
                    t.get('parking') in ('underground', 'multi-storey') or
                    t.get('military') or t.get('level') not in (None,'0')):
                withheld[wid] = 'nonpublic or covered service'
                continue
            if t.get('service') in ('parking_aisle', 'alley'):
                t['service'] = 'local_access'
        elif not survey.selected(SimpleNamespace(id=wid, tags=t)):
            withheld[wid] = 'off surface or private access'
            continue
        ds = net.directions(t)
        if not ds or any(not dirs & (1 if d > 0 else 2) for d in ds):
            withheld[wid] = 'vehicle restriction'
            continue
        if not any(net.lanes(t, d, len(ds) == 1, rank)[1] for d in ds):
            withheld[wid] = 'turn only or reserved lanes'
            continue
        if any(t.get(k) not in (None, 'no', 'false', '0') for k in
               ('indoor', 'tunnel', 'covered', 'area', 'proposed', 'busway:only')):
            withheld[wid] = 'covered or unmapped'
            continue
        path = track(db, wid)
        ways.append((wid, rank, survey.useful(t.items()), path))
        stats['eligible ways'] += 1
    nodes = []
    for n, x, y, raw in db.execute('SELECT id,x64,y64,tags FROM tagged_nodes ORDER BY id'):
        tags = survey.useful(json.loads(raw).items())
        if n in gates:
            tags['access'] = 'no'
        if net.control(tags, 1) or net.control(tags, -1) or net.closed_node(tags) or (
                tags.get('highway') in ('motorway_junction', 'turning_circle', 'turning_loop')):
            nodes.append((n, x, y, tags))
    restrictions = []
    for k, raw, members in db.execute('SELECT id,tags,members FROM turns ORDER BY id'):
        t = json.loads(raw)
        if t.get('type', '').startswith('restriction'):
            restrictions.append((k, t, json.loads(members)))
    return dict(ways=connectors(ways, gates, withheld), nodes=nodes, turns=restrictions)


@contextmanager
def full_extent(rows):
    # Like district_links, feed the original road solver without the city cut.
    old = net.records, net.subject
    net.records = lambda _, name: iter(rows[name])
    net.subject = lambda _: True
    try:
        yield
    finally:
        net.records, net.subject = old


def network(db, stats, withheld):
    rows = source(db, stats, withheld)
    pieces, held = [], set()
    with full_extent(rows):
        limits = net.restrictions(None)
        for part, directions in net.pieces(None, stats, False):
            if part.first_gate or part.last_gate:
                # No approach may be routed through an access barrier.
                held.add(part.way)
                stats['held gate approaches'] += 1
                continue
            strands = list(net.strands(part, directions))
            if not strands:
                held.add(part.way)
            pieces.extend(strands)
    rows.clear()
    ids = {p.way for p in pieces}
    for k in held - ids:
        withheld[k] = 'no ungated approach'
    net.link(pieces, limits, stats)
    stats['directions'] = len(pieces)
    stats['ways with at least one approach'] = len(ids)
    stats['directions with control'] = sum(bool(p.end) for p in pieces)
    return pieces


# The 26 Dec 2026 survey splits Casino Center at Fremont. Both halves
# of each divided carriageway and the two undivided ends are in scope.
_NYE_CASINO_CENTER = frozenset((
    14324403, 1427207954, 1427207957, 1427207955, 1427207956, 14298867,
))
# The county order includes both Flamingo entrances. These point to
# Los Angeles or use destination:ref only, so matching exit names misses them.
_NYE_FLAMINGO_ON = frozenset((
    396508081, 14291239, 1001690189,  # SB
    1509237378, 1509237377, 1509237376, 27831425, 843128990, 310264449,  # NB
))


# Main NB, Carson to Ogden, pinned Dec 26 survey. The extra left
# pocket at Ogden is turn-only and is absent from the through offsets.
_NYE_MAIN_NB = frozenset((
    999044602, 1249454939, 1053837093, 226002336, 1032837700,
    1020817622, 1032835328, 1026378986,
))


def approach_flags(edge, lane=None):
    """Dated windows for affected *approaches*, in addition to existing owners.

    Boundary checks are in nominal local east/north metres, not screen axes.
    Keep through I-15 and the unrestricted parts of each road available.
    """
    if edge.way in _NYE_CASINO_CENTER:
        return 16
    if edge.way in _NYE_FLAMINGO_ON:
        return 8
    # NB exit before the split. Only the right-hand lane is signed
    # exclusively to Tropicana. The left also serves Frank Sinatra.
    if (edge.way in (1452953901, 619151828) and edge.d == 1 and
            edge.offsets == (-18, 18) and lane == 1):
        return 8
    name = edge.road.key[1]
    p = edge.road.points
    a, b = [ground((p[i]/Q - 830.8245, p[i+1]/Q - 513.8031)) for i in (0, -2)]
    x = (a.real + b.real) * .5
    y = (a.imag + b.imag) * .5
    if name == 'las vegas boulevard' and -2080 < y < 1280 and -230 < x < 435:
        return 4
    if name in ('flamingo road', 'tropicana avenue') and -1580 < x < 130 and edge.source.real > 0:
        return 8
    if name == 'flamingo road' and -255 < x < 415:
        return 4
    if edge.road.rank == 2 and -1510 < x < -400 and (
            -1820 < y < -860 or -830 < y < 710):
        dest = str(edge.road.tags.get('destination', '')).lower()
        if 'flamingo' in dest or 'harmon' in dest or 'tropicana' in dest:
            return 8
    if name in ('hotel rio drive', 'rio drive') and -1370 < x < -720:
        return 8
    if name == 'main street' and edge.d == 1 and lane in (0, 1):
        if edge.way in _NYE_MAIN_NB:
            return 16 if lane == 1 else 32  # east curb vs modeled Plaza hold
        # Begin the through hold at the Carson signal, before the junction.
        if lane == 0 and edge.way == 999044603 and edge.entry in (13468648021, 13475897974):
            return 32
    if name in ('fourth street', '4th street') and edge.source.imag > 0 and (
            5300 < y < 6600 and 2080 < x < 3500):
        return 16
    return 0


def channel_runs(chain):
    """Only turn where the shared-node and signed movement solver joined us.

    Carry the median through lane across changes in lane count. Outer lanes
    independently appear at their public upstream taps and drain at merges.
    """
    for lane in range(max(len(p.offsets) for p in chain)):
        run = []
        for e in chain:
            if lane < len(e.offsets):
                run.append(e)
            elif run:
                yield lane, run
                run = []
        if run:
            yield lane, run


def lateral(points, widths):
    """Offset by physical right-hand normals before projection, in metres."""
    prior = None
    for i, here in enumerate(points):
        before = here - points[i-1] if i else 0j
        after = points[i+1] - here if i+1 < len(points) else 0j
        u = before/abs(before) if before else after/abs(after)
        v = after/abs(after) if after else u
        tangent = u+v
        if abs(tangent) < .65:
            tangent = u
        unit = tangent/abs(tangent)
        scale = max(.82, (unit.conjugate()*u).real)
        dx, dy = project(here - 1j*unit*widths[i]/scale)
        q = (round(Q*dx), round(Q*dy))
        if q == prior:
            raise ValueError('Collapsed lateral chord')
        yield q
        prior = q


def controller(edge, pin):
    if edge.end != SIGNAL:
        return (edge.end, 0)
    # Common axis for opposing approaches. A split carriageway can have
    # several successive signal nodes. Group those before deriving phases.
    x, y = pin
    q = ground((x/Q, y/Q))
    axis = int(abs(edge.target.imag) > abs(edge.target.real))
    key = ((round(q.real / 160)+10000)*20000 + round(q.imag/160)+10000)
    return (SIGNAL, (mix(key)%PERIOD + axis*(PERIOD//2))%PERIOD)


def trace(run, lane):
    centres, side, rates, owners, flags = [], [], [], [], []
    cuts = {}
    for edge in run:
        part = list(edge.path())
        if centres and part[0] != centres[-1]:
            raise ValueError('Unconnected route')
        offset = edge.offsets[lane]*.1
        speed = min(edge.speed/10, (0, 9, 11, 12, 15, 16, 21, 28)[edge.road.rank])
        if edge.road.tags['highway'] == 'service':
            speed = min(speed, 3.6 if edge.road.tags.get('service') == 'local_access' else 5.0)
        if edge.road.tags['highway'] == 'living_street':
            speed = min(speed, 4.5)
        flag = approach_flags(edge, lane)
        if not centres:
            centres.append(part[0])
            side.append(offset)
        else:
            side[-1] = (side[-1] + offset) * .5
        for p in part[1:]:
            if p == centres[-1]:
                continue
            centres.append(p)
            side.append(offset)
            owners.append(edge.way)
            flags.append(flag)
            rates.append(speed)
        if edge.end:
            # Two sides of a divided intersection share one reservation.
            prev = next(reversed(cuts), 0)
            if edge.end == SIGNAL and prev and cuts[prev][0] == SIGNAL:
                p, q = centres[prev], centres[-1]
                if abs(ground(((p[0]-q[0])/Q, (p[1]-q[1])/Q))) < 63:
                    continue
            cuts[len(centres)-1] = controller(edge, centres[-1])
    ground_pts = [ground((x/Q, y/Q)) for x, y in centres]
    try:
        aligned = list(lateral(ground_pts, side))
    except ValueError:
        # Keep a sub-decimetre vertex at its own source if the two lateral
        # projections round to one location. No new junction is created.
        aligned = centres
    distances = []
    for j, (x, y) in enumerate(aligned[1:]):
        u, v = aligned[j]
        distances.append(abs(ground(((x-u)/Q, (y-v)/Q))))
    return aligned, distances, rates, owners, flags, cuts


def lengths(path, distances, rates, owners, flags, cuts, speed_factor):
    """Break long roads for culling. Tile boundaries never change timing."""
    elapsed, metres = 0, 0.
    points, ways = [(*path[0], 0)], set()
    for j, (dst, length, rate, flag) in enumerate(zip(path[1:], distances, rates, flags)):
        dt = max(1, round(1000 * length / (max(1.4, rate) * speed_factor)))
        ways.add(owners[j])
        metres += length
        elapsed += dt
        points.append((*dst, elapsed))
        last = j+1 == len(distances)
        split = elapsed >= 70000 or metres >= 485
        if split:
            # Keep upstream storage with the signal when a spatial cut
            # would otherwise isolate only its final few metres.
            ahead = min((k for k in cuts if k > j+1), default=0)
            if ahead and cuts[ahead][0] == SIGNAL and sum(distances[j+1:ahead]) < 175:
                split = False
        if not (last or j+1 in cuts or split or flags[j+1] != flag):
            continue
        yield points, metres, cuts.get(j+1, ('', 0)), flag, ways
        points = [(*dst, 0)]
        elapsed, metres = 0, 0.
        ways = set()


def headways(key, n):
    """A reproducible, irregular set of free arrivals with safe headways."""
    mean = PERIOD//n
    jitter = min(mean*38//100, (mean-2220)//2)
    return [i*PERIOD//n + mix(key*61+i)%(jitter*2+1)-jitter for i in range(n)]


def discharge(times, duration, stop, metres):
    """Periodic, causal lane service with no overtaking. All values in ms."""
    kind, offset = stop
    if not kind:
        return [t + duration for t in times], [0]*len(times)
    headway = 1950
    exits = []
    rank = []
    previous, ahead = -20*PERIOD, 0
    dwell = {SIGNAL: 0, STOP: 1850, GIVE: 380, RAIL: 0}[kind]
    # Warm the queue across the wrap. 26 * 1950 < the 54 s release.
    for shift in (-2*PERIOD, -PERIOD, 0):
        for t in times:
            earliest = t + shift + duration
            at = max(earliest+dwell, previous+headway)
            if kind == SIGNAL:
                phase = (at-offset) % PERIOD
                if phase >= 54000:
                    at += PERIOD-phase
            ahead = ahead+1 if at == previous+headway else 1
            if shift == 0:
                exits.append(at)
                # Stop a car length before the intersection. A later car
                # waits farther upstream, then moves up behind the leader.
                back = 0
                if at > earliest+80:
                    back = min(duration*4//5, round(duration*6.8*ahead/max(.2, metres)))
                rank.append(back)
            previous = at
    if exits[-1] >= exits[0]+PERIOD:
        raise ValueError('Lane cannot clear in one cycle')
    return exits, rank


def buckets(rect):
    l,t,r,b = rect
    for y in range(max(0, (t-TOP)//TILE), min(ROWS, (b-TOP)//TILE+1)):
        for x in range(max(0, (l-LEFT)//TILE), min(COLS, (r-LEFT)//TILE+1)):
            yield y*COLS+x


def activity(edge):
    if edge.road.tags['highway'] != 'service':
        return 0
    p = edge.road.points
    pt = ground((p[0]/Q-830.8245,p[1]/Q-513.8031))
    # Operational envelope around the Strip, convention district and
    # airport hotels. Occupancy is an estimate, never a measured rate.
    resorts = -800 < pt.real < 1730 and -4440 < pt.imag < 3500
    return 1 + int(edge.road.tags.get('service') == 'local_access') + 2*int(resorts)


def density(rank, length, key, local):
    # One hundred percent means peak visual demand before hourly attendance.
    # These are scenario assumptions, deliberately separate from counters.
    low, high = ((1,1), (6,13), (14,21), (15,22), (19,25), (22,26),
                 (22,26), (22,26))[rank]
    if rank == 1 and length < 45:
        low, high = 4, 8
    if local:
        low, high = ((0,0), (2,4), (1,2), (13,18), (4,8))[local]
    return low + mix(key) % (1+high-low)


class Packet:
    def __init__(self, observe=None):
        self.observe = observe
        self.tiles = [[] for _ in range(ROWS*COLS)]
        self.runs = bytearray()
        self.points = bytearray()
        self.slots = bytearray()
        self.counts = Counter()
        self.cover = Counter()
        self.lanes = 0

    def lane(self, edges, lane):
        self.lanes += 1
        key = mix(1798320081+self.lanes)
        rank = max(p.road.rank for p in edges)
        data = trace(edges, lane)
        size = sum(data[1])
        local = activity(edges[0])
        count = density(rank, size, key, local)
        # The daily schedule thins the same lane-owned identities by time
        # of departure. It never respawns a new fleet on the hour.
        speed = .72 + (mix(key+33)%241)*.001
        if rank == 7:
            speed = .84 + (mix(key+17)%135)*.001
        sections = list(lengths(*data, speed))
        # A pocket with room for only three queued cars should never
        # receive a dozen stopped vehicles in the same position.
        storage = min((m for _,m,ctl,_,_ in sections[1:] if ctl[0] == SIGNAL), default=1000.)
        if storage < 165:
            count = min(count, max(1, int(storage/6.8)))
        times = [t+mix(key+93)%PERIOD for t in headways(key, count)]
        first, distance, signal, _, _ = sections[0]
        if signal[0] == SIGNAL and distance < 6.8*count:
            # A lane starting immediately before a junction has no
            # upstream queue storage. Admit only the released platoon.
            gap = 53600//count
            drift = (gap-1950)//2
            times = [signal[1]+j*gap+mix(key+j)%(1+2*drift)-first[-1][2] for j in range(count)]
        emitted = [] if self.observe is not None else None
        start = 0
        for i, (pts, length, ctl, closure, ids) in enumerate(sections):
            flags = int(i == 0) | (int(i+1 == len(sections)) << 1) | closure
            x, y, duration = zip(*pts)
            span = duration[-1]
            exit_at, queue = discharge(times, span, ctl, length)
            box = (min(x)//Q, min(y)//Q, ceil(max(x)/Q), ceil(max(y)/Q))
            cells = list(buckets(box))
            if cells:
                self.append(pts, times, exit_at, queue, flags, rank, box, cells, ids)
                if emitted is not None:
                    emitted.append((start, start + len(pts) - 1, len(self.runs)//RUN.size - 1))
                self.counts[ctl[0] or 'uncontrolled'] += 1
                self.counts['waits'] += sum(bool(x) for x in queue)
            # Count chords, since adjacent sections share their end knot.
            start += len(pts) - 1
            times = exit_at
        if emitted is not None:
            self.observe(edges, self.lanes, emitted)

    def append(self, pts, times, exits, gap, flags, rank, box, cells, ids):
        seq = len(self.runs)//RUN.size
        # The low bits address a run. A common key for every section of
        # the same lane keeps a distant sample stable through a junction.
        if seq >= 1 << 18:
            raise ValueError("Run index exceeds the VLF1 tile format")
        slot = (mix(self.lanes+7447) & 16383) << 18
        for cell in cells:
            self.tiles[cell].append(slot | seq)
        self.cover.update(ids)
        self.runs += RUN.pack(*box, len(self.points)//POINT.size, len(pts),
                              len(times), rank, len(self.slots)//SLOT.size,
                              self.lanes, times[0], flags)
        for p in pts:
            self.points += POINT.pack(*p)
        for entry, end, wait in zip(times, exits, gap):
            if end < entry+pts[-1][2] or entry-times[0] >= PERIOD or wait > pts[-1][2]:
                raise ValueError('Invalid passage')
            self.slots += SLOT.pack(entry-times[0], end-entry, wait)

    def bytes(self):
        index = bytearray()
        ids = bytearray()
        for cell in self.tiles:
            index += struct.pack('<I', len(ids)//4)
            ids += struct.pack('<%dI' % len(cell), *sorted(cell))
        index += struct.pack('<I', len(ids)//4)
        a = HEADER.size + len(index)
        b = a + len(ids)
        c = b + len(self.runs)
        d = c + len(self.points)
        end = d + len(self.slots)
        return b''.join((HEADER.pack(b'VLF1', STAMP, PERIOD, ROWS, COLS, a,b,c,d,end,
                                    RUN.size,POINT.size,SLOT.size,self.lanes,
                                    len(self.runs)//RUN.size,len(self.cover)),
                         index, ids, self.runs, self.points, self.slots))


def build(db, *, partial=None, observe=None):
    stats = Counter()
    withheld = {}
    pieces = network(db, stats, withheld)
    packet = Packet(observe)
    for chain, loop in net.successive(pieces, stats):
        for lane, seq in channel_runs(chain):
            start = 0
            # Service roads and parking bays cannot act as extensions
            # of through lanes, even when their names agree.
            for j in range(1, len(seq)+1):
                if j == len(seq) or activity(seq[j]) != activity(seq[j-1]):
                    packet.lane(seq[start:j], lane)
                    start = j
    open_ways = {p.way for p in pieces}
    lost = open_ways - packet.cover.keys()
    if lost:
        raise ValueError(f'Lost {len(lost)} drivable ways')
    if partial is not None:
        # Original links, lane IDs and schedules have already been assigned.
        # Only previously admitted roads can witness an arrival or departure.
        # Preserve every full-way decision, including partially served ways.
        from .public_approach import runs
        del pieces
        api = SimpleNamespace(trace=trace, activity=activity, approach_flags=approach_flags)
        for group in runs(db, open_ways, withheld, stats, api):
            packet.lane([row[0] for row in group], 0)
            stats['isolated service lanes'] += 1
            for edge, i, j, metres, enter, leave in group:
                partial.append((edge.way, i, j, edge.d, edge.entry, edge.exit, packet.lanes,
                                round(metres, 3), json.dumps(enter), json.dumps(leave),
                                withheld[edge.way]))
    return packet, stats, withheld


def checksum(data):
    try:
        from google_crc32c import value
    except ImportError:
        return roads.crc32c(data)
    return value(data)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('census', type=Path)
    args.add_argument('out', type=Path)
    args.add_argument('--compare', action='store_true')
    args.add_argument('--public-fragments', action='store_true',
                      help='append independently checked, gate-free service sections')
    o = args.parse_args()
    partial = [] if o.public_fragments else None
    dburl = o.census.resolve(strict=True).as_uri() + '?mode=ro&immutable=1'
    with closing(sqlite3.connect(dburl, uri=True)) as db:
        p, stats, held = build(db, partial=partial)
    data = p.bytes()
    print(stats, p.counts)
    print('withheld', Counter(held.values()))
    print('lanes', p.lanes, 'ways',len(p.cover),'runs',len(p.runs)//RUN.size,
          'points',len(p.points)//POINT.size,'slots',len(p.slots)//SLOT.size)
    print('bytes', len(data), 'crc', hex(checksum(data)), 'sha256', hashlib.sha256(data).hexdigest())
    path = o.out / 'valley-flow.bin'
    if o.compare:
        if path.read_bytes() != data:
            raise ValueError('Different VLF1 edition')
        return
    o.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (o.out/'way-review.csv').open('x',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(('way', 'sections', 'decision'))
        for way in sorted(set(held) | p.cover.keys()):
            # This ledger describes whole ways only, as before.
            writer.writerow((way, 0 if way in held else p.cover[way], held.get(way,'passage')))
    if partial is not None:
        with (o.out/'public-fragments.csv').open('x', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(('way','first_seq','last_seq','direction','entry_node','exit_node',
                             'lane_id','metres','arrival_edges','departure_edges','original_decision'))
            writer.writerows(partial)
    with path.open('xb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
