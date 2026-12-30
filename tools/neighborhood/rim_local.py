"""Offline proof for the additional city-side VFO1 directions.

Use the signed source replay and original block ledger. Never claim a street
by proximity. All inputs stay offline. © OpenStreetMap contributors, ODbL.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
import csv
from functools import lru_cache
from hashlib import file_digest, sha256
from itertools import pairwise
import json
from pathlib import Path
import re
from struct import pack, unpack_from
from tempfile import TemporaryDirectory

from ..outer_curves import project
from . import compile_routes as homes, district, district_links, home_graph as graph
from . import home_paths, owner_checks, owner_packs as packs, owner_replay
from .owner_geometry import delta, overlap
from .census import CITY, Q

SRC = Path(__file__).resolve().parents[2] / 'src'
OLD = '7a9685716f2a29810bad3f64b5a28c987bea06282c3b09815800ad75e8d06f04'
VNH = '03a0aeab046a967778575d09624562e31e9945bcfb1b5c0f10cf9c587e1fabda'
VUD = '3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2'
BLOCKS = 'a5d8683b340bc48845850d0e7a1825a0793c04922d622ff578d0c629402ebc3c'
ROUTES = '7b854dbb585166441242440e72e0f4cde443324efce0a7c0a98ecb5035bc166e'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def manifest(f):
    text = packs.checked(SRC/'rimlinktable.blood', district_links.TABLE, 65536).decode('ascii')
    proof = (SRC/'rimlinkproof.blood').read_text()
    body = proof.split('fn rim_local_key(', 1)[1].split('_=>0', 1)[0]
    keys = {int(i): int(k) for i, k in re.findall(r'(\d+)=>(\d+)', body)}
    require(len(keys) == len(set(keys.values())) == 96, 'direction keys')
    old, new = [], {}
    last = (-1, -1)
    for line in text.splitlines():
        for match in re.findall(r'(\d+)(?:i32)?,(\d+),(\d+)', line):
            i, a, b = map(int, match)
            require((i, a) >= last and 0 <= a < b < f.route(i).count, 'order or span')
            last = i, b
            if i in keys:
                require((a, b, keys[i]) == (0, f.route(i).count - 1, f.route(i).key), 'whole key')
                new[i] = f.path(i)
            else:
                old.append((i, a, b))
    digest = sha256(b''.join(pack('<3I', *t) for t in old)).hexdigest()
    require(len(old) == 973 and len({i for i, _, _ in old}) == 966 and digest == OLD, 'legacy spans')
    require(new.keys() == keys.keys() and 'RIM_LINK_COUNT:u64=1069' in text, 'edition')
    return {(i, k) for i, a, b in old for k in range(a, b)}, new


def blocks(build):
    """Recount all signed VNH1 legs, including blocks with no origin."""
    def ledger(name, digest):
        text = packs.checked(build/name, digest, 4 << 20).decode('ascii')
        return csv.DictReader(text.splitlines(), delimiter='\t')

    used = Counter()
    for row in ledger('routes.tsv', ROUTES):
        if row['reason'] == 'ok':
            for side in ('ways_out', 'ways_in'):
                used.update(abs(int(i)) for i in row[side].split(','))
    gaps, owners = {}, {}
    for row in ledger('blocks.tsv', BLOCKS):
        i = int(row['block'])
        require(used[i] == int(row['uses']), 'block totals')
        if used[i]:
            continue
        way, a, b, dirs = map(int, (row['way_id'], row['seq'], row['end'], row['directions']))
        gaps[i] = {(way, k, d) for k in range(a, b) for d, bit in ((1, 1), (-1, 2)) if dirs & bit}
        for edge in gaps[i]:
            require(edge not in owners, 'duplicate block edge')
            owners[edge] = i
    require((len(used), len(gaps)) == (51234, 9142), 'VNH1 denominator')
    return gaps, owners


def sources(db, root, build, f, old, new):
    """Replay exact direction keys and full curves before the survey cut."""
    gaps, owners = blocks(build)
    previous, added, matched = defaultdict(set), defaultdict(set), defaultdict(dict)
    replay = owner_replay.replay(db, root, f, defaultdict(set), set())
    for way, k, d, i, a, b in replay:
        edge = way, k, d
        block = owners.get(edge)
        if i in new:
            require(block and b == a+1 and a not in matched[i], 'missing or occupied source')
            matched[i][a] = edge
            added[block].add(edge)
        elif block and any((i, j) in old and not f.path(i)[j][4] & 3 for j in range(a, b)):
            previous[block].add(edge)
    require(len(previous) == 101 and len(added) == 59 and not previous.keys() & added.keys(), 'footprint')
    require(all(gaps[i] == edges for i, edges in (*previous.items(), *added.items())), 'partial block')
    require(all(set(matched[i]) == set(range(len(path)-1)) for i, path in new.items()), 'missing knot')
    sides = Counter()
    classes = Counter()
    for i in added:
        way, first, _ = min(gaps[i])
        kind, = db.execute("SELECT highway FROM ways WHERE id=?", (way,)).fetchone()
        classes[kind] += 1
        _, x, y = owner_replay.track(db, way)[first]
        distances = (x-CITY[0], y-CITY[1], CITY[2]-x, CITY[3]-y)
        sides[('west', 'north', 'east', 'south')[distances.index(min(distances))]] += 1
    print('Blocks by nearest side at first knot', dict(sides), dict(classes))
    return matched


def public(tags):
    """Restrict the review to ordinary open, paved local streets."""
    return (tags.get('surface', 'paved') in graph.PAVED and
            not any('conditional' in key or key.startswith((
                'private', 'barrier', 'locked', 'ford', 'opening_hours', 'reversible',
                'construction', 'service', 'toll', 'maxweight', 'access:')) for key in tags) and
            all(tags.get(k, 'yes') in ('public', 'yes', 'designated')
                for k in ('access', 'vehicle', 'motorcar', 'motor_vehicle')))


def way_proof(db, new, matched):
    """Require reciprocal source paths or a supported one-way at both ends."""
    rules = graph.controls(db)

    @lru_cache(None)
    def way(w):
        kind, access, dirs, raw = db.execute(
            'SELECT highway,access,dirs,tags FROM ways WHERE id=?', (w,)).fetchone()
        tags = json.loads(raw)
        usable = (kind in graph.LOCAL + graph.PERIMETER and access == 'open' and
                  w not in rules[2] and public(tags))
        if kind in graph.LOCAL and any(k.startswith(('turn:', 'junction')) for k in tags):
            usable = False
        return kind, dirs if usable else 0, tags

    @lru_cache(None)
    def node(n):
        x, y, tags, barrier = db.execute(
            'SELECT x64,y64,tags,kind FROM nodes LEFT JOIN passage ON id=node_id WHERE id=?',
            (n,)).fetchone()
        return (x, y), json.loads(tags), barrier

    @lru_cache(None)
    def arms(n):
        return tuple(w for w, in db.execute(
            'SELECT way_id FROM way_nodes JOIN ways ON id=way_id WHERE node_id=? AND rank>0', (n,)))

    @lru_cache(None)
    def track(w):
        return tuple(n for n, x, y in owner_replay.track(db, w))

    def turn(w, v, u, n, z):
        if u == z or not graph.allowed(rules, w, n, v) or len(rules[1].get((w, n), ())) > 1:
            return False
        a, b, c = (node(i)[0] for i in (u, n, z))
        x, y = delta(a, b), delta(b, c)
        return (x.conjugate()*y).real > -.79*abs(x)*abs(y)

    def contact(w, u, v, inbound, avoid):
        # Signed public connectivity only. No feeder or turn enters the span.
        queue = deque([(w, u, v, 0)])
        seen = set()
        while queue:
            prev, a, n, depth = queue.popleft()
            if depth > 120 or (prev, a, n) in seen:
                continue
            seen.add((prev, a, n))
            via = arms(n)
            main = any(way(i)[0] in graph.PERIMETER + ('motorway',) or
                       way(i)[0].endswith('_link') for i in via)
            for road in via:
                kind, dirs, _ = way(road)
                if not dirs or (main and kind not in graph.PERIMETER):
                    continue
                points = track(road)
                if points.count(n) != 1:
                    continue
                k = points.index(n)
                for d in (-1, 1):
                    if not 0 <= k+d < len(points) or (road, min(k, k+d)) in avoid:
                        continue
                    z = points[k+d]
                    bit = 1 if (d > 0) != inbound else 2
                    if not dirs & bit or node(z)[2] or not public(node(z)[1]):
                        continue
                    if not (turn(road, prev, z, n, a) if inbound else turn(prev, road, a, n, z)):
                        continue
                    if kind in graph.PERIMETER:
                        return True
                    queue.append((road, n, z, depth+1))
        return False

    records = {}
    for i, path in new.items():
        parts = [matched[i][j] for j in range(len(path)-1)]
        w, first, d = parts[0]
        kind, dirs, tags = way(w)
        require(kind in graph.LOCAL and dirs & (1 if d > 0 else 2) and
                not graph.usable(w, 'open', dirs, tags, rules[2]), f'access {i}')
        require(parts == [(w, first+j*d, d) for j in range(len(parts))], 'broken chain')
        ns = [track(w)[first+(d < 0)+j*d] for j in range(len(path))]
        require(len(set(ns)) == len(ns) and all(node(n)[0] == p[:2] for n, p in zip(ns, path)),
                f'original consecutive coordinates {i}')
        for j, n in enumerate(ns):
            _, t, barrier = node(n)
            require(not barrier and public(t) and not home_paths.signal_control(t) and
                    t.get('highway') in (None, 'turning_circle', 'crossing') and
                    t.get('crossing') in (None, 'unmarked') and 'traffic_sign' not in t, f'control {i}')
            if 0 < j < len(ns)-1:
                require(turn(w, w, ns[j-1], n, ns[j+1]) and
                        all(way(z)[0] not in graph.PERIMETER + ('motorway',) and
                            not way(z)[0].endswith('_link') for z in arms(n)), f'interior turn {i}')
        avoid = {(w, k) for _, k, _ in parts}
        entry = contact(w, ns[1], ns[0], True, avoid)
        leave = contact(w, ns[-2], ns[-1], False, avoid)
        require(entry or leave, f'no public contact {i}')
        records[tuple(ns)] = (entry, leave, dirs, i)
    require(len(records) == len(new), 'duplicate path')
    for ns, (entry, leave, dirs, i) in records.items():
        if dirs == 3:
            reverse = records.get(ns[::-1])
            require(reverse and ((entry and reverse[1]) or (leave and reverse[0])), f'return {i}')
        else:
            require(entry and leave, f'one-way {i}')
    print('Public contacts (in, out)', Counter((a, b) for a, b, _, _ in records.values()))
    return {i: dirs for _, _, dirs, i in records.values()}


def check_lane(p, q, offset):
    """Both ends suffice for a constant slot along a linear Q64 chord."""
    line = delta(p, q)
    require(abs(line) > .01 and p[2] < q[2] and p[4] == 0, 'grade, hold or clock')
    dx, dy = project(-.1j*line*offset/abs(line))
    left, top, right, bottom = CITY
    # Both endpoints and both lane centres must share a reachable side.
    depths = []
    for x, y, *_ in (p, q):
        for a, b in ((x, y), (x+dx*Q, y+dy*Q)):
            require(left <= a < right and top <= b < bottom, 'outside city')
            depths.append((a-left, b-top, right-a, bottom-b))
    require(any(max(side) < 440*Q for side in zip(*depths)), 'out of collector reach')
    return abs(line)


def profiles(f, new, dirs):
    weekdays = weekend = 0
    metres = {}
    for i, path in new.items():
        r = f.route(i)
        fields = packs.REGION.unpack_from(f.data, f.header[11]+32*i)
        require((r.rank, r.streams, r.flags, fields[6]) == (1, 1, 8, 0) and
                path[0][2] == 0 < fields[3] < path[-1][2], f'profile {i}')
        week = unpack_from('<168H', f.data, r.week)
        weekday, rest = sum(week[24:144]), sum(week[:24]+week[144:])
        require(weekday and rest and week[12], f'dormant {i}')
        weekdays += weekday
        weekend += rest
        for p, q in pairwise(path):
            offset, = unpack_from('<h', f.data, f.header[14]+16*p[3])
            require(offset == (15 if dirs[i] == 3 else 0), 'lane')
            require((p[:2], q[:2]) not in metres, 'duplicate directed chord')
            metres[p[:2], q[:2]] = check_lane(p, q, offset)
    length = sum(m for (a, b), m in metres.items() if a < b or (b, a) not in metres)
    require(Counter(dirs.values()) == {3: 90, 1: 6}, 'signed lane counts')
    require((len(metres), weekdays, weekend) == (250, 18410, 7070), 'schedule or footprint')
    print(f'{len(new)} directions, {len(metres)} chords, {length:.3f} m, '
          f'{sum(metres.values()):.3f} directed m, week estimates {weekdays} + {weekend}')


def conflicts(scene, f, new, vud):
    # Only the exact source chord and its registered reverse may coincide.
    grid = defaultdict(list)
    for i, path in new.items():
        for p, q in pairwise(path):
            for cell in packs.cells(p, q, 200):  # ceil(8 m * .39 samples/m * 64)
                grid[cell].append((i, p[:2], q[:2]))

    def check(path, label, rid, radius=8, limit=.01):
        for a, b in pairwise(path):
            for cell in packs.cells(a, b, 0):
                for i, p, q in grid.get(cell, ()):
                    if label == 'VFO1' and rid in new and (a[:2], b[:2]) in ((p, q), (q, p)):
                        continue
                    hit = overlap(p, q, a[:2], b[:2], radius)
                    require(not hit or hit.metres <= limit, f'parallel {i} / {label} {rid}')

    u = packs.Pack(scene/'city-traffic.bin', False)
    for label, source in (('VFO1', f), ('VUC1', u)):
        for rid in range(source.count):
            check(source.path(rid), label, rid)
    for rid in range(packs.HEADER.unpack_from(vud)[2]):
        row = packs.CITY.unpack_from(vud, packs.HEADER.size + rid*packs.CITY.size)
        check(list(packs.POINT.iter_unpack(vud[row[4]:row[4]+16*row[10]])), 'VUD1', rid)
    raw = packs.checked(scene/'neighborhood-trips.bin', VNH, 50 << 20)
    h = homes.HEADER.unpack_from(raw)
    for rid in range(h[1]):
        start, mid, end, x, y, u, v, *_ = homes.RECORD.unpack_from(raw, 32+40*rid)
        if not any(cell in grid for cell in packs.cells((x, y), (u, v), 0)):
            continue
        for a, b in ((start, mid), (mid, end)):
            check(homes.KNOT.iter_unpack(memoryview(raw)[h[3]+12*a:h[3]+12*b]), 'VNH1', rid, 4, .7)
    print('No parallel conflict in VFO1, VUC1, VUD1 or VNH1')


def check(args):
    f = packs.Pack(args.scene/'mountain-traffic.bin', True)
    vud = packs.checked(args.scene/'district-traffic.bin', VUD, 2 << 20)
    old, new = manifest(f)
    print('Table SHA-256', district_links.TABLE)
    inactive, visits = packs.registrations(SRC, f)
    overrides = set(map(int, re.findall(r'(\d+)=>\d+', (SRC/'rimpercent.blood').read_text())))
    require(new.keys().isdisjoint(inactive | visits | overrides), 'dedicated or adjusted')
    require(not args.output.exists(), 'use a fresh output folder')
    with owner_checks.database(args.database) as db, TemporaryDirectory(dir=args.output.parent) as tmp:
        matched = sources(db, Path(tmp), args.build, f, old, new)
        edges = {(w, k) for parts in matched.values() for w, k, d in parts.values()}
        with args.owners.open('rb') as stream:
            require(file_digest(stream, 'sha256').hexdigest() == owner_checks.EXPECTED, 'owner ledger')
        require(edges.isdisjoint(graph.ownership(args.owners)), 'reserved or held')
        dirs = way_proof(db, new, matched)
        profiles(f, new, dirs)
        conflicts(args.scene, f, new, vud)
        district.projection(db, args.scene/'city-traffic.bin', args.output,
                            rim_table=SRC/'rimlinktable.blood')
        require((args.output/'district.bin').read_bytes() == vud, 'VUD1 changed')
    print('973 spans / 966 directions -> 1069 / 1062. VUD1 byte-identical.')
    print('VNH1 51234 + prior 101 + added 59 = 51394 / 60376. Remaining 8982.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('database', 'owners', 'build', 'scene', 'output'):
        parser.add_argument('--'+key, type=Path, required=True)
    check(parser.parse_args())
