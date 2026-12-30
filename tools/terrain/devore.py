"""Emit Devore's measured northbound registration. See docs/world/DEVORE.md."""
import argparse
import hashlib
import json
from math import dist
from pathlib import Path
from struct import unpack_from

from pyproj import Transformer

MAIN = (519424270, 35741501, 437693825, 437693826, 1526249060,
        11420090, 1066358059, 35741833, 618758726)
BYPASS = (618766387, 1413371173, 35741728, 437693827, 7022158,
          618786134, 618773161, 522047818, 522047820, 618773085)
PRE, POST = 1499804893, 35741834
# TRS1 passenger link and the shared I-15 carriageway after the I-215 join.
# Leave the crossways and the I-215 approach intact.
LINK = (111191, 111189, 111187, 111186, 111183, 111182, 111180,
        111178, 111173, 111165, 111163, 111662, 111660)
SHARED = (111610, 111862, 111855, 111831, 111828, 111825, 112174,
          112172, 112168, 112166, 112162, 112160, 112158, 112083,
          112080, 112076, 112073, 112072, 112383, 112381, 112380, 112377, 112375)
SHA = {
    'opposite.bin': '51816881557f0e04d6271df279627398b8ee37e7cd1438959a87ff83e12472d9',
    'i15-return.bin': 'bf4fc5c39a4e35ded75446a3869057083ddb85ada461d170ef7b6009b472e832',
    'i15-streets.bin': 'ee72d8e503c787f420993abccbf41370f1f60cf90948497c9babffcf8f5758df',
}
ELEMENTS = '27fb16f3d976de1a7c6d47487cff2cd010c00bcbdc0aceaefc56d67c36541707'
UTM = Transformer.from_crs(4326, 32611, always_xy=True)


def require(check, why):
    if not check:
        raise ValueError(why)


def read_checked(root, name):
    raw = (root / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SHA[name], name)
    return raw


def xy(p):
    return UTM.transform(p['lon'], p['lat'])


def path(ways, ids):
    first, last = 54316076, 54304980
    require(ways[PRE]['nodes'][-1] == first and ways[POST]['nodes'][0] == last,
            'split / join')
    points = []
    node = first
    for id_ in ids:
        way = ways[id_]
        tags = way['tags']
        require(way['nodes'][0] == node, f'gap at {node}')
        require(tags['oneway'] == 'yes' and tags['hgv'] == 'designated', id_)
        n = int(tags['lanes'])
        require(n == 2 if ids == BYPASS else n in (3, 5, 6), id_)
        points.extend((*xy(p), n) for p in way['geometry'][:-1])
        node = way['nodes'][-1]
    require(node == last, 'wrong join')
    points.append((*xy(ways[POST]['geometry'][0]), 5))
    length = sum(dist(a[:2], b[:2]) for a, b in zip(points, points[1:]))
    require(abs(length - (3146.228 if ids == BYPASS else 3074.950)) < 0.001, length)
    return points


def project(opposite, p, span):
    choices = []
    for i in span:
        s, x, y = opposite[i]
        t, u, v = opposite[i+1]
        dx, dy = u-x, v-y
        r = min(1., max(0., ((p[0]-x)*dx+(p[1]-y)*dy)/(dx*dx+dy*dy)))
        choices.append((dist((x+r*dx, y+r*dy), p[:2]), s+(t-s)*r))
    return min(choices)[1]


def register(points, split, join):
    steps = [dist(a[:2], b[:2]) for a, b in zip(points, points[1:])]
    u = 0.
    for (x, y, n), ds in zip(points, steps + [0.]):
        yield (split+(join-split)*(u / sum(steps)), x, y, n)
        u += ds


def roads(streets, opposite):
    # Only consume proven original pieces. The two additional chains are
    # traversed in reverse TRS1 order, independently checked at each tile.
    parents = [unpack_from('<I', opposite, 64688+4*i)[0] & 262143
               for i in range(321, 389)]
    require(parents[0] == 110932 and parents[-1] == 112372, 'OPP registration')
    ids = set(parents + list(LINK + SHARED))
    require(len(ids) == len(parents) + len(LINK + SHARED), 'duplicate ID')
    pieces = {}
    for row in range(42, 52):
        for col in range(153, 163):
            tile, = unpack_from('<H', streets, 64+2*(576*row+col))
            if not tile:
                continue
            a, b = unpack_from('<II', streets, 553024+4*(tile-1))
            for key in range(a, b):
                if key not in ids:
                    continue
                x, y, u, v = unpack_from('<4H', streets, 581108+8*key)
                require(x >> 13 == (2 if key in LINK else 4), key)
                pieces[key] = ((5120*col+(x & 8191), 5120*row+y),
                               (5120*col+u, 5120*row+v))
    require(ids == set(pieces), 'missing TRS1 record')
    for chain in (LINK, SHARED):
        for i, j in zip(chain, chain[1:]):
            require(pieces[i][0] == pieces[j][1], (i, j))
    return sorted(ids)


def emit(tag, rows):
    print(f'const DEVORE_{tag}:[(f64,f64,f64,i32);{len(rows)}]=[')
    print(',\n'.join(f'    ({m:.3f},{x:.3f},{y:.3f},{n})' for m, x, y, n in rows))
    print(']\n')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('drive', type=Path)
    cli.add_argument('osm', type=Path)
    args = cli.parse_args()
    elements = json.loads(args.osm.read_bytes())['elements']
    canon = json.dumps(elements, sort_keys=True, separators=(',', ':')).encode()
    require(hashlib.sha256(canon).hexdigest() == ELEMENTS, 'unexpected dated OSM extract')
    ways = {r['id']: r for r in elements if r['type'] == 'way'}
    for r in elements:
        if r['type'] == 'relation':
            require(not any(m['ref'] in MAIN + BYPASS + (PRE, POST)
                            for m in r['members']), 'inspect turn restriction')
    for upper, lower in [(437693825, (123904440, 437693824)),
                         (437693827, (35741739, 35741743, 437693824))]:
        t = ways[upper]['tags']
        require(t['bridge'] == 'yes' and all(
            int(t['layer']) > int(ways[i]['tags'].get('layer', 0)) for i in lower), upper)
    main = path(ways, MAIN)
    bypass = path(ways, BYPASS)
    source = read_checked(args.drive, 'i15-return.bin')
    require(len(main) == 34, 'unexpected I15N length')
    for i, (x, y, _) in enumerate(main, 944):
        ex, ny = unpack_from('<II', source, 68+12*i)
        require(dist((x, y), (ex*.01, ny*.01)) < .0071, f'I15N point {i}')
    raw = read_checked(args.drive, 'opposite.bin')
    opposite = {}
    for i in range(265, 325):
        q, e, n = unpack_from('<III', raw, 256+16*i)
        opposite[i] = (q*.001, 380928+e*.001, 3763200+n*.001)
    start = xy(ways[PRE]['geometry'][0])
    approach = project(opposite, start, range(265, 270))
    split = project(opposite, main[0], range(268, 274))
    join = project(opposite, main[-1], range(321, 324))
    ids = roads(read_checked(args.drive, 'i15-streets.bin'), raw)
    print('namespace projector\n')
    print('// Generated by tools/terrain/devore.py. OSM contributors, ODbL 1.0,')
    print('// 2026-12-29 and 2026 Census TRS1. See docs/world/DEVORE.md.')
    print('// OPP station, UTM 11N east and north in metres, outgoing lane count.')
    emit('MAIN', [(*opposite[265], 3), (approach, *start, 4),
                  *register(main, split, join), (*opposite[324], 5)])
    emit('TRUCK', list(register(bypass, split, join)))
    print(f'const DEVORE_ROADS:[u64;{len(ids)}]=[')
    print(',\n'.join('    '+','.join(map(str, ids[k:k+10])) for k in range(0, len(ids), 10)))
    print(']')


if __name__ == '__main__':
    main()
