"""Private VUC1 build from the Dec 26 Nevada ledger and 2025 count controls.
Only named public surface arterials carrying a fitted counter pair qualify.
Uses the same geometry, access checks, turn restrictions, metre clock and
hourly analogue rules as outer_pack. Never adds an uncounted route.
"""
from bisect import bisect_right
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
import argparse
import csv
import hashlib
import json
import os
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outer_curves import ground, project
import outer_decks as decks
import outer_network as net
import outer_pack as pack
import prepare_demand as demand
import regional_demand
import station_fit as fit
from valley_roads import crc32c, width

STAMP = 1798320081
HEADER = struct.Struct('<4s23I')
RECORD = struct.Struct('<4i6I2H2BH')
POINT = struct.Struct('<iiIhH')
INPUTS = (
    'f9623e44d76b1bc8a4e919fa6c57b8e1a1b6902ae75449753e34d0984a5cb410',
    '8dcfb126e4ef4eaed64b75e1cedab14ceebc47a54e8bb0fce4ec6d15e0a97ce4',
    '4a80b480858a354a90e9eacbd9e559e1fbcb5ecfe4476c10232e097429d7a282',
    '601c0bbb442fce36efc420d955bd07c7112cee5e1409e57ea892b50b258b4bda',
    '87ab7cb0f5915170ccaf48383b9eaa01fad6d0574e26f307ecf40f366fc3fab4',
)

# Hold the entire name where a dedicated owner already runs. Include
# its opposite direction, split links and local aliases. Keep the
# original plate and side strips clear at the centre of the survey.
OWNED = frozenset((
    'las vegas boulevard', 'main street', '4th street', 'fourth street',
    'casino center boulevard', 'washington avenue', 'rancho drive',
    'durango drive', 'alexander road', 'russell road', 'hacienda avenue',
    'university center drive', 'paradise road', 'tropicana avenue',
    'frank sinatra drive', 'koval lane', 'dean martin drive',
))


# Washington's existing turn reserves this entire receiving stretch.
TURN_EXIT = frozenset((1386920091, 1424820666, 1390842039))


def reaches_city(x, y):
    l, t, r, b = net.CITY
    return l+42 <= x < r-42 and t+42 <= y < b-42


def free(p):
    l, t, r, b = net.bounds(p)
    return (reaches_city(l, t) and reaches_city(r, b) and
            (l > 1404 or r < -124 or t > 849 or b < -22))


@contextmanager
def city(directory):
    # The quiet ledger includes all street classes, with an extra column
    # identifying city and outer membership. Adapt just this offline call.
    records, subject, expansion, stream = net.records, net.subject, fit.expansion, fit.stream
    streets = []
    upper = []
    for w, tile, rank, tags, path in records(directory, 'ways'):
        if not tile & 1 or not rank:
            continue
        if decks.grade(tags):
            upper.append((w, rank, tags, path))
        if rank in (3, 4, 5) and tags.get('name'):
            streets.append((w, rank, tags, path))
    net.records = lambda root, key: iter(streets) if key == 'ways' else records(root, key)
    net.subject = free
    fit.expansion = lambda e, n: reaches_city(*fit.screen(e, n))
    fit.stream = lambda path: iter(streets)
    try:
        yield streets, upper
    finally:
        net.records, net.subject, fit.expansion, fit.stream = records, subject, expansion, stream


def sites(ndot, rates):
    items = fit.targets(ndot)
    fit.collect(items.values(), None)
    rows = {s: (o, fit.main_fit(o)) for s, o in items.items() if o.s.role == 'main'}
    fit.conflicts(rows)
    found = []
    auth = {s: o.a for s, o in items.items()}
    for s, (o, pair) in sorted(rows.items()):
        meta = demand.resolve(o, pair, rates.sources, auth, ('', ''))
        if meta['basis'] != 'tmas_analogue_simulation':
            continue
        # A measured cut must support a slot in each direction. Do not
        # use an untagged or guessed lane count to scale a counter.
        anchors = []
        for ref in meta['anchors']:
            h, = (a for a in pair.picks if a.wid == ref['way'])
            t = h.t
            count = net.number(t, 'lanes', 0)
            if not count or ref['sign'] not in net.directions(t):
                break
            divided = bool(h.travel)
            lanes, offsets = net.lanes(t, ref['sign'], divided, h.rank)
            if not lanes:
                break
            # All tagged lanes, even turn pockets, enter the divisor.
            # On a shared road split only the directional lanes.
            d = 'forward' if ref['sign'] == 1 else 'backward'
            total = count if divided else net.number(t, 'lanes:'+d, (count+1)//2)
            if total <= 0:
                break
            anchors.append(dict(ref, station=s, east_m=h.e, north_m=h.n, divisor=total))
        if len(anchors) == 2:
            rates.stations[s] = meta
            found.extend(anchors)
    return pack.site_guess(found)


def eligible(part):
    t = part.tags
    if part.way in TURN_EXIT or part.key[1] in OWNED or not fit.allowed(t):
        return False
    if part.first_gate or part.last_gate or t.get('junction') == 'roundabout':
        return False
    if any(k.endswith(':conditional') and k.startswith(
            ('motor_vehicle', 'motorcar', 'access', 'vehicle', 'oneway', 'turn', 'lanes', 'bus', 'psv', 'hov')) for k in t):
        return False
    if any(t.get(key, 'yes') not in ('yes', 'designated', 'permissive', 'public', 'official')
           for key in ('motorcar', 'motor_vehicle', 'vehicle', 'access')):
        return False
    return decks.grade(t) is not None


def through(leg):
    # net.lanes intentionally tolerates malformed arrays on the general
    # network. Here a tag conflict can place the sole car in a turn lane.
    t, d = leg.road.tags, leg.d
    divided = t.get('oneway') in ('true', 'yes', '1', '-1', 'reverse')
    side = 'forward' if d > 0 else 'backward'
    other = 'backward' if d > 0 else 'forward'
    total = net.number(t, 'lanes', -1)
    both = net.number(t, 'lanes:both_ways', 0)
    reverse = net.number(t, 'lanes:'+other, -1)
    n = net.number(t, 'lanes:'+side, total if divided else
                   (total-both)//2 if reverse < 0 else total-both-reverse)
    lanes, offsets = net.lanes(t, d, divided, leg.road.rank)
    if not lanes or (not divided and min(offsets) <= 0):
        return False
    if divided and total >= 0 and n != total:
        return False
    # Choose a certified through position that fits the pavement as
    # actually baked, including narrower class-width pieces. Reserve about a
    # metre each side. On a two-way road use the inner through position.
    half = width(t, leg.road.rank)[0]/20
    slots = [(abs(o), i, o) for i, o in zip(lanes, offsets) if abs(o)/10 <= half-1]
    if not slots:
        return False
    _, j, offset = min(slots)
    leg.offsets = (offset,)
    for tag in ('turn', 'bus', 'psv', 'hov', 'motorcar', 'motor_vehicle', 'vehicle', 'access'):
        key = tag+':lanes'
        if not divided and key in t:
            return False
        raw = t.get(key+':'+side, t.get(key))
        if raw is None:
            continue
        values = raw.split('|')
        if len(values) != n or j >= n:
            return False
        if tag in ('bus', 'psv', 'hov') and values[j] in ('designated', 'only'):
            return False
    if 'maxspeed:conditional' in t:
        if t['maxspeed:conditional'] != '15 mph @ flashing':
            return False
        leg.speed = min(leg.speed, 67)  # lower bound, no flashing state inferred
    return True


def paths(directory, stats):
    directions = [p for part, ds in net.pieces(directory, stats, False)
                  if eligible(part) for p in net.strands(part, ds) if through(p)]
    net.link(directions, net.restrictions(directory), stats)
    for chain, loop in net.successive(directions, stats):
        if loop:
            continue
        # Even an almost straight turn into a different road needs
        # evidence. Keep only the same named road through shared nodes.
        begin = 0
        for i in range(1, len(chain)):
            a, b = chain[i-1], chain[i]
            if (a.end == 'rail' or a.road.key[1] != b.road.key[1]
                    or (a.target.conjugate()*b.source).real < .70):
                yield chain[begin:i]
                begin = i
        yield chain[begin:]


def limits(chain):
    for leg in chain:
        t = leg.road.tags
        half = width(t, leg.road.rank)[0]/20
        low = 1.025 if not fit.sense(t) else 1.025-half
        for _ in range(len(leg.road.points)//2-1):
            yield low, half-1.025


def track(knots, dist, caps, states, signs, matches, edges):
    """One continuous through track. Average only lateral vectors over
    40 m of road. Keep every surveyed vertex, signal and bridge boundary.
    Use the resulting real arc length for pacing, queue pitch and cuts.
    """
    assert len(edges) == len(states)
    normals, offsets = [], []
    sums = [0j]
    pts = [ground((x/64, y/64)) for x, y in knots]
    for i, (lanes, code) in enumerate(states):
        delta = pts[i+1]-pts[i]
        right = -1j*delta/abs(delta)
        normals.append(right)
        offsets.append(right*lanes[0]/10)
        sums.append(sums[-1]+offsets[-1]*(dist[i+1]-dist[i]))

    def index(x):
        return max(0, min(len(offsets)-1, bisect_right(dist, x)-1))

    def integral(x):
        i = index(x)
        return sums[i]+(x-dist[i])*offsets[i]

    # Do not spread a lane change along an entire long straightaway.
    add = set()
    for i in range(1, len(offsets)):
        if abs(offsets[i]-offsets[i-1]) < .15:
            continue
        for x in (dist[i]-20, dist[i]+20):
            j = index(x)
            if dist[j]+1 < x < dist[j+1]-1:
                add.add(x)
    inserts = []
    for p in sorted(add):
        if not inserts or p-inserts[-1] >= 1:
            inserts.append(p)
    samples = sorted(set(dist) | set(inserts))
    line, speeds, flags, arc = [], [], [], [0.]
    previous = None
    for x in samples:
        j = index(x)
        w = (x-dist[j])/(dist[j+1]-dist[j])
        p = pts[j]+w*(pts[j+1]-pts[j])
        shift = (integral(x+20)-integral(x-20))/40
        # A narrowing or divided-road split can straddle the averaging
        # window. Keep the shared vertex inside BOTH adjacent road widths
        # and on the right side of each two-way approach.
        adjacent = (j-1, j) if j and x == dist[j] else (j,)
        for _ in range(4):
            for k in adjacent:
                lo, hi = edges[k]
                m = (normals[k].conjugate()*shift).real
                shift += normals[k]*(max(lo, min(hi, m))-m)
        xy = tuple(round(64*v) for v in project(p+shift))
        actual = ground((xy[0]/64, xy[1]/64))-p
        for k in adjacent:
            lo, hi = edges[k]
            m = (normals[k].conjugate()*actual).real
            if not lo-.05 <= m <= hi+.05:
                raise ValueError('position outside pavement')

        if line:
            step = pack.delta(line[-1], xy)
            if (step.conjugate()*(p-previous)).real <= 0:
                raise ValueError('reversed or degenerate through chord')
            arc.append(arc[-1]+abs(step))
        line.append(xy)
        previous = p
        speeds.append(caps[j]+w*(caps[j+1]-caps[j]))
        flags.append(states[j][1])
    order = {x: i for i, x in enumerate(samples)}
    assert len(order) == len(line)
    signals = [(order[dist[i]], *other) for i, *other in signs]
    positions = {}
    for site, (x, way, sign) in matches.items():
        i = min(len(samples)-2, max(0, bisect_right(samples, x)-1))
        w = (x-samples[i])/(samples[i+1]-samples[i])
        positions[site] = (arc[i]+w*(arc[i+1]-arc[i]), way, sign)
    return line, arc, speeds, flags, signals, positions


def shared_heads(chains):
    # The same 52 m duplicate-head rule as outer_pack.stopping. Require
    # adjacency ALONG one continuous road, never proximity in projection.
    parent = {}

    def root(key):
        while key in parent:
            key = parent[key]
        return key

    for chain in chains:
        last, gap = None, 0.
        for leg in chain:
            path = list(leg.path())
            gap += sum(abs(pack.delta(a, b)) for a, b in zip(path, path[1:]))
            if leg.end != 'traffic_signals':
                continue
            key = pack.controls(leg)[1]
            if last is not None and gap < 52:
                a, b = root(last), root(key)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            last, gap = key, 0.
    return {k: root(k) for k in parent}


def rows(directory, rates, stations, groups, stats):
    empty = SimpleNamespace(edges={})
    chains = list(paths(directory, stats))
    heads = shared_heads(chains)
    stats['linked heads'] = len(heads)
    for chain in chains:
        if not any((p.way, p.d) in stations for p in chain):
            continue
        knots, dist, caps, states, signs, matches, _ = pack.linework(chain, empty, stations, groups)
        if not matches or dist[-1] < 180:
            continue
        knots, dist, caps, flags, signs, matches = track(
            knots, dist, caps, states, signs, matches, list(limits(chain)))
        times = pack.pace(knots, dist, caps)
        signs = [(i, tag, heads.get(k, k) if tag == 1 else k, axis) for i, tag, k, axis in signs]
        gates = list(pack.stopping(signs, times, dist, caps))
        if len(gates) > 48 or times[-1]+len(gates)*90000 > 7000000:
            stats['held long'] += 1
            continue
        profiles = {}
        for s, (position, way, sign) in matches.items():
            anchor, = (r for r in stations[way, sign] if r['station'] == s)
            meta = rates.stations[s]
            share = meta['aadt'] * 7 / anchor['divisor']
            weights = rates.weights(s, way, sign)
            profiles[s] = tuple(share * q for q in weights)
        # One conservative through position. Multiple counters constrain
        # the same clock. Neither a new lane nor a junction books a car.
        values = tuple(map(min, zip(*profiles.values())))
        if max(values) > 950:
            stats['held peak'] += 1
            continue
        table = pack.per_week(round(sum(values)), values)
        if not max(table):
            continue
        ref = min(profiles, key=lambda k: (sum(profiles[k]), k))
        pos = pack.interpolate(matches[ref][0], dist, times)
        key = pack.clock_key(chain[0].way, chain[0].entry, chain[0].d)
        boxes = list(zip(*knots))
        box = [min(c)//64-10 for c in boxes] + [max(c)//64+11 for c in boxes]
        coords = bytearray()
        for (x, y), tick, code in zip(knots, times, flags):
            coords += POINT.pack(x, y, tick, 0, code)
        yield (key, chain, box, pos, times, gates, table, coords, matches, ref, dist[-1])


def build(directory, ndot, source):
    files = [directory/(k+'.jsonl') for k in ('ways', 'nodes', 'turns')]+[ndot, source]
    for file, sha in zip(files, INPUTS):
        with file.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError('unreviewed input '+file.name)
    rates = regional_demand.Demand(source)
    stats = Counter()
    with city(directory) as (streets, upper):
        index = sites(ndot, rates)
        groups = decks.Groups(decks.find(decks.index(iter(upper), width), iter(streets)))
        data = sorted(rows(directory, rates, index, groups, stats), key=lambda v: v[0])
    assert len(data) == len({row[0] for row in data})
    # Keep only paired directional cuts actually retained on both sides.
    log = []
    while True:
        counts = Counter(s for row in data for s in row[8])
        if all(n == 2 for n in counts.values()):
            break
        data = [row for row in data if all(counts[s] == 2 for s in row[8])]
    for site in counts:
        hits = {(w, d) for row in data for s, (_, w, d) in row[8].items() if s == site}
        expected = {(a['way'], a['sign']) for a in rates.stations[site]['anchors']}
        if hits != expected or len(hits) != 2:
            raise ValueError('ambiguous counter pair '+site)
    seen = set()
    for _, chain, *_ in data:
        for leg in chain:
            path = list(leg.path())
            for a, b in zip(path, path[1:]):
                if (a, b) in seen:
                    raise ValueError('duplicate directed pavement')
                seen.add((a, b))
    print('distinct directed chords', len(seen))
    start = HEADER.size+len(data)*RECORD.size
    body = bytearray()
    directory = bytearray()
    for key, chain, box, pos, times, gates, table, coords, matches, ref, metres in data:
        first = start+len(body)
        body += coords
        controls = start+len(body)
        body.extend(b''.join(gates))
        week = start+len(body)
        body.extend(pack.ROW.pack(*table))
        directory.extend(RECORD.pack(*box, first, controls, week, key, pos, times[-1],
                                     len(times), len(gates), 1, chain[0].road.rank, 0))
        log.append([key, chain[0].road.key[1], round(metres), *box, len(times), len(gates),
                    sum(table), max(table), table[47], ref, rates.stations[ref]['source'],
                    ','.join(sorted(matches)), ','.join(str(p) for p in dict.fromkeys((leg.way*leg.d for leg in chain)))])
    extra = groups.payload()
    payload = directory+body+extra
    head = HEADER.pack(b'VUC1', STAMP, len(data), HEADER.size+len(payload), crc32c(payload),
                       *([0]*18), len(extra))
    print('routes', len(data), 'counter sites', len({s for row in data for s in row[8]}),
          'deck groups', len(groups.ids)-1, 'bytes', len(payload)+len(head), 'crc', crc32c(payload))
    print('checks', stats)
    return head+payload, log


def main():
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ('directory', 'ndot', 'source', 'output', 'audit'):
        ap.add_argument(key, type=Path)
    args = ap.parse_args()
    packet, entries = build(args.directory, args.ndot, args.source)
    with args.output.open('xb') as f:
        f.write(packet)
    with args.audit.open('x', newline='', encoding='utf8') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow('key road metres x0 y0 x1 y1 points stops week peak mon23 cut shape stations signed_ways'.split())
        out.writerows(entries)
    print('sha256', hashlib.sha256(packet).hexdigest())


if __name__ == '__main__':
    main()
