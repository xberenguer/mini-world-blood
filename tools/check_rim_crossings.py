"""Reproduce shared crosswalk pairs with the original VFO1 stop builder."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from check_outer_pack import HEAD, KNOT, MARK, ROUTE, WEEK, need
from outer_network import control
from outer_pack import clock_key, delta, interpolate, stopping


# Route, key, exit marker, signal, last shared node, exit crosswalk,
# opposite crossing, footway, road, approach direction, weekly tickets.
ARMS = [
    # Carey at North Las Vegas Boulevard. East, west, northeast, southwest.
    (31614, 700048092, 1845, 13468821437, 13468821443, 13368724223, 13368724223, 1457666549, 600689678, 1, 33425),
    (35134, 1253167986, 2505, 13468821439, 13468821442, 13368724221, 13368724222, 1457666545, 600691010, -1, 29050),
    (33614, 38454978, 2077, 13468821440, 13468821443, 6332126181, 6332126180, 1457666546, 228919677, 1, 60200),
    (37261, 1611870736, 2932, 13468821438, 13468821441, 6332126183, 6332126182, 1457666547, 650732322, 1, 59850),
    # Eastbound Deer Springs at Decatur and northbound Water at Boulder.
    (27139, 12359033, 939, 13148113272, 13148113270, 4819391742, 4819391729, 1457430693, 489722570, -1, 9800),
    (24512, 1749591853, 744, 9090427290, 13379194123, 13505907008, 13505907009, 1471872772, 983133734, 1, 34712),
]

# Opposing approach, then both routes on the other road.
OTHERS = {
    31614: (35134, 33614, 37261), 35134: (31614, 33614, 37261),
    33614: (37261, 31614, 35134), 37261: (33614, 31614, 35134),
    27139: (29176, 22580, 34742), 24512: (34770, 36670, 41234),
}
SIGNALS = {arm[0]: arm[3] for arm in ARMS} | {29176: 5723605085, 34770: 9090411786}


def survey(path):
    import osmium
    from valley_roads import SHA, xy

    digest = sha256()
    with path.open('rb') as source:
        while chunk := source.read(1 << 20):
            digest.update(chunk)
    need(digest.hexdigest() == SHA, 'expected the pinned 2026-12-26 Nevada PBF')

    def lookup(kind, columns):
        ids = {r[i] for r in ARMS for i in columns}
        if kind == osmium.osm.NODE:
            ids.update(SIGNALS.values())
        reader = osmium.FileProcessor(path, kind, thread_pool=osmium.io.ThreadPool(1))
        data = {}
        for item in reader.with_filter(osmium.filter.IdFilter(list(ids))):
            geom = xy(item) if kind == osmium.osm.NODE else [n.ref for n in item.nodes]
            data[item.id] = dict(item.tags), geom
        need(data.keys() == ids, 'incomplete crossing survey')
        return data

    nodes = lookup(osmium.osm.NODE, range(3, 7))
    ways = lookup(osmium.osm.WAY, (7, 8))
    for _, _, _, signal, far, exit_node, opposite, foot, road, sign, _ in ARMS:
        tag = nodes[signal][0]
        need(tag.get('highway') == 'traffic_signals' and control(tag, sign) == 'traffic_signals'
             and not control(tag, -sign), 'wrong approach direction')
        for node in (exit_node, opposite):
            tag = nodes[node][0]
            need(tag.get('highway') == 'crossing' and tag.get('crossing:signals') == 'yes'
                 and control(tag, 1) == 'traffic_signals', 'missing signalized pedestrian crossing')
        tag, refs = ways[foot]
        need(tag.get('footway') == 'crossing' and tag.get('crossing:markings') == 'zebra'
             and {exit_node, opposite}.issubset(refs), 'missing crosswalk connection')
        refs = ways[road][1]
        need((far, exit_node) in zip(refs, refs[1:]), 'intervening road node')
    return {n: loc for n, (_, loc) in nodes.items()}


def verify(path, pbf=None):
    with path.open('rb') as source:
        data = source.read((11 << 20) + 1)
    need(sha256(data).hexdigest() == 'bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004',
         'unregistered VFO1 pack')
    coords = survey(pbf) if pbf else {}
    routes, points, marks, lanes, weeks = HEAD.unpack_from(data)[11:16]
    occurrences = Counter(MARK.unpack_from(data, k)[1] for k in range(marks, lanes, MARK.size))

    def path_for(route_id):
        start, _, _, _, _, length, *_ = ROUTE.unpack_from(data, routes+route_id*ROUTE.size)
        return [KNOT.unpack_from(data, points+j*KNOT.size) for j in range(start, start+length)]

    for idx, key, ordinal, signal, far, exit_node, opposite, _, _, _, tickets in ARMS:
        _, m, _, _, route, size, n, row, streams, _, _ = ROUTE.unpack_from(data, routes+idx*ROUTE.size)
        need(route == key and streams == 1 and m < ordinal < m+n, 'unexpected route or control')
        need((ordinal == m+n-1) == (idx in (27139, 24512)), 'downstream control changed')
        axis = 0 if idx == 24512 else 1
        pair = [MARK.unpack_from(data, marks+j*MARK.size) for j in (ordinal-1, ordinal)]
        for event, node in zip(pair, (signal, exit_node)):
            need(event[1] == clock_key(node, 0, 0) and event[3:] == (1, axis)
                 and occurrences[event[1]] == 1, 'unexpected vehicle mark')
        knots = path_for(idx)
        times = [k[2] for k in knots]
        dist = [0.]
        for a, b in zip(knots, knots[1:]):
            dist.append(dist[-1]+abs(delta(a, b)))
        # Recover both original nodes 10 m past their nominal stop positions.
        positions = [i for i, d in enumerate(dist)
                     if interpolate(d-10, dist, times) in (pair[0][0], pair[1][0])]
        need(len(positions) == 2, 'ambiguous signal or crossing')
        src, dst = positions
        need(dst > src+1 and not any(k[4] for k in knots[src:dst+1]), 'hidden or elevated crossing')
        peer, a, b = OTHERS[idx]
        roads = [{k[:2] for k in path_for(i) if not k[4]} for i in (a, b)]
        shared = {k[:2] for k in knots[src+1:dst]}
        need(all(shared & road for road in roads) and any(knots[dst-1][:2] in road for road in roads),
             'missing road crossing')
        if coords:
            need([knots[i][:2] for i in (src, dst-1, dst)] == [coords[i] for i in (signal, far, exit_node)],
                 'survey and pack disagree')
            opposing = [k[:2] for k in path_for(peer)]
            need((coords[SIGNALS[peer]], coords[opposite]) in zip(opposing, opposing[1:]),
                 'crosswalk misses opposite approach')
        signs = [(j, 1, event[1], axis) for j, event in zip((src, dst), pair)]
        speeds = [0.] * size
        speeds[src], speeds[dst] = (event[2]/10 for event in pair)
        replay = [MARK.unpack(raw) for raw in stopping(signs, times, dist, speeds)]
        need(replay == pair, 'stop builder no longer reproduces both controls')
        need(sum(WEEK.unpack_from(data, weeks+row*WEEK.size)) == tickets, 'changed admission count')
        print(f'{idx}  signal to crossing {dist[dst]-dist[src]:.2f} m  '
              f'exit hold past last shared knot {dist[dst]-dist[dst-1]-10:.2f} m')
    print('Six approach signals and six exit markers verified.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path)
    parser.add_argument('--pbf', type=Path, help='also verify the registered OSM nodes and ways')
    args = parser.parse_args()
    verify(args.pack, args.pbf)
