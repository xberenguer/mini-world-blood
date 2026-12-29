"""Trace the East Desert Inn turn lanes, stop, crossing and three VFO1 clocks."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from check_outer_pack import HEAD, KNOT, LANE, MARK, ROUTE, WEEK, need
from outer_curves import ground

JOIN = (246495, -138532)
CENTER = (252548, -142633)
# Route, key, station, time, offsets (dm), upstream controls, weekly tickets, peak hour.
CUTS = (
    (35090, 109433474, JOIN, 186163, (-18, 18), 2, 38850, 448),
    (34351, 700121984, CENTER, 652161, (16,), 8, 58507, 674),
    (28944, 23462707, CENTER, 210003, (18,), 0, 59793, 747),
)


def verify_routes(path):
    with path.open('rb') as source:
        raw = source.read((11 << 20) + 1)
    need(sha256(raw).hexdigest() == 'bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004',
         'expected the registered VFO1 pack')
    routes, points, marks, profiles, weeks = HEAD.unpack_from(raw)[11:16]
    keys = Counter(ROUTE.unpack_from(raw, j)[4] for j in range(routes, points, ROUTE.size))
    for idx, key, xy, clock, offsets, controls, tickets, peak in CUTS:
        a, b, _, _, tag, size, stops, w, streams, _, _ = ROUTE.unpack_from(raw, routes + idx*ROUTE.size)
        need(key == tag and keys[key] == 1 and len(offsets) == streams, 'unexpected route or streams')
        knots = [KNOT.unpack_from(raw, points + i*KNOT.size) for i in range(a, a+size)]
        hits = [i for i, k in enumerate(knots) if k[:2] == xy]
        need(len(hits) == 1 and knots[hits[0]][2] == clock, 'unexpected crossing time')

        def slots(i):
            return LANE.unpack_from(raw, profiles + knots[i][3]*LANE.size)[:streams]

        need(slots(hits[0]) == offsets and not knots[hits[0]][4], 'wrong offset or hidden crossing')
        if xy == JOIN:
            need(hits[0] == size-1 and knots[-2][:2] == (246059, -138185), 'wrong final heading')
            need(slots(-5) == (0, 0) and all(slots(i) == offsets for i in range(-4, 0))
                 and knots[-4][2] == 182100, 'wrong merge time')
        else:
            x, y = knots[hits[0]+1][:2]
            north = ground((x-xy[0], y-xy[1])).imag > 0
            need(north == (idx == 28944), 'wrong Hollywood direction')
        holds = [MARK.unpack_from(raw, marks + i*MARK.size) for i in range(b, b+stops)]
        need(sum(m[0] < clock for m in holds) == controls, 'unexpected upstream holds')
        counts = WEEK.unpack_from(raw, weeks + w*WEEK.size)
        need(sum(counts) == tickets and max(counts) == peak, 'unexpected hourly or weekly budget')
        print(f'{idx}  {clock} ms  {controls} controls upstream  {tickets} weekly tickets  peak {peak}')


def verify_survey(path):
    import osmium
    from outer_network import directions, lanes
    from outer_pack import delta
    from valley_roads import SHA, xy

    digest = sha256()
    with path.open('rb') as source:
        while part := source.read(1 << 20):
            digest.update(part)
    need(digest.hexdigest() == SHA, 'expected the pinned 2026-12-26 Nevada PBF')
    ids = [10978328530, 13027626918, 13027626923, 11666693176, 10978328531, 439762901]
    nodes, ways = {}, {}
    wanted = [1417647967, 1182180285]
    stream = osmium.FileProcessor(path, osmium.osm.NODE | osmium.osm.WAY, thread_pool=osmium.io.ThreadPool(1))
    for obj in stream.with_filter(osmium.filter.IdFilter(ids + wanted)):
        if obj.is_node() and obj.id in ids:
            nodes[obj.id] = (dict(obj.tags), xy(obj))
        elif obj.is_way() and obj.id in wanted:
            ways[obj.id] = (dict(obj.tags), [n.ref for n in obj.nodes])
    need(len(nodes) == len(ids) and len(ways) == 2, 'incomplete survey')
    for way, refs in zip(wanted, (ids[:3], ids[2:])):
        t, chain = ways[way]
        need(chain == refs and t.get('name') == 'East Desert Inn Road' and t.get('maxspeed') == '35 mph',
             'approach geometry or speed changed')
        need(directions(t) == (1,) and t.get('turn:lanes') == 'left|right' and not lanes(t, 1, True, 4)[0],
             'expected two turn-only lanes and no through stream')
    stop, cross = (nodes[i][0] for i in ids[3:5])
    need(stop.get('highway') == 'stop' and stop.get('direction') == 'forward', 'wrong stop approach')
    need(cross.get('highway') == 'crossing' and cross.get('crossing') == 'uncontrolled', 'wrong crossing')
    chain = [nodes[i][1] for i in ids]
    need(chain[0] == JOIN and chain[-1] == CENTER, 'survey does not meet the registered roads')
    lengths = [abs(delta(a, b)) for a, b in zip(chain, chain[1:])]
    print(f'Approach {sum(lengths):.2f} m   stop to crossing {lengths[-2]:.2f} m   '
          f'crossing to Hollywood {lengths[-1]:.2f} m')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path)
    parser.add_argument('--pbf', type=Path, help='also check the December Nevada extract with pyosmium')
    args = parser.parse_args()
    verify_routes(args.pack)
    if args.pbf:
        verify_survey(args.pbf)
