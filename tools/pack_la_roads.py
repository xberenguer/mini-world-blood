"""Compile the measured LA Civic Center road and street-light layers offline.

Road geometry © OpenStreetMap contributors, ODbL 1.0. Light positions from
the City of Los Angeles Bureau of Street Lighting. See tools/terrain/LA_ROADS.md.
"""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
import json
from math import dist
from pathlib import Path
import re
from struct import Struct

from pyproj import Transformer

from rim_lights import crc32c


FILES = {
    'roads.json': '41c8fc3285671998fb286ab156c0dc4bc42bf99790ebcee2afe30a4209bf199b',
    'light-0.json': '03ccb7a86bee57f22e36555b6df28f77ec5a8c92b3d455bdc5262dfbe4accba5',
    'light-4000.json': '0923f189710f861e8ceb60dd3a470ebde1039c9f69404cc3cee8c9a80f2cf6dc',
    'light-8000.json': 'aefef9e366c7cca693782bb9cee60d5c353452ebffd4e661bc4c81f82d1945ac',
}
GRID = Transformer.from_crs(4326, 32611, always_xy=True)
ORIGIN = (385288, 3768814)
LIMIT = 2000
CLASSES = {'service': 1, 'residential': 2, 'unclassified': 2, 'tertiary': 3,
           'tertiary_link': 3, 'secondary': 4, 'secondary_link': 4, 'primary': 5,
           'primary_link': 5, 'busway': 6, 'motorway_link': 7, 'motorway': 8}
POLES = re.compile(r'^CD[0-9]|^UM [0-9]|^MARB [0-9]|^Cal Type |[Pp]ole|Davit|Bridge - |Little Tokyo|Wilshire Special')
HEADER, ROAD, LIGHT = Struct('<24I'), Struct('<hhhhBBbBBBH'), Struct('<hhBB')
BRIDGE, TUNNEL, ONE, LIT, CONCRETE, LANES, COVER, UNLIT = (1 << i for i in range(8))


def read(folder, name):
    with (folder/name).open('rb') as f:
        data = f.read(10 << 20)
    if sha256(data).hexdigest() != FILES[name]:
        raise ValueError(f'expected pinned downtown LA extract {name}')
    return json.loads(data)


def local(point):
    pos = GRID.transform(point['lon'], point['lat'], errcheck=True)
    return tuple(round(256*(x-base)) for x, base in zip(pos, ORIGIN))


def clip(a, b):
    """Intersect a Q8 line with the district, then round once to Q4."""
    bound = LIMIT * 256
    if max(map(abs, a+b)) <= bound:
        return tuple(round(p/16) for p in a+b)
    lo, hi = 0, 1
    for start, end in zip(a, b):
        if min(start, end) > bound or max(start, end) < -bound:
            return None
        if start == end:
            continue
        first, last = sorted(Fraction(x-start, end-start) for x in (-bound, bound))
        lo, hi = max(lo, first), min(hi, last)
        if hi <= lo:
            return None
    return tuple(round((u+t*(v-u))/16) for t in (lo, hi) for u, v in zip(a, b))


def section(tags):
    kind = tags['highway']
    code = CLASSES.get(kind)
    if not code or tags.get('access') in ('no', 'private', 'customers') or tags.get('area') == 'yes':
        return None
    if code == 1 and tags.get('service') != 'alley' and (not tags.get('name') or
            tags.get('service') in ('driveway', 'parking_aisle', 'drive-through')):
        return None
    one = tags.get('oneway') == 'yes'
    defaults = (0, 1, 2, 2, 4, 4, 2, 1, 4)
    lanes = int(tags.get('lanes', 0)) or (1 if kind.endswith('_link') or code == 1
                                         else 2 if one else defaults[code])
    # Street widths are estimates unless an explicit surveyed width exists.
    lane, extra = {1: (0, 4.5), 2: (3.05, 1.7), 6: (3.5, 0),
                   7: (3.66, 1.8), 8: (3.66, 3.6)}.get(code, (3.15, 1.0))
    width = 35*0.3048 if tags.get('width') == '35\'0"' else lane*lanes+extra
    bridge = tags.get('bridge') == 'yes'
    tunnel = tags.get('tunnel') in ('yes', 'building_passage')
    grade = int(tags.get('layer', int(bridge)-int(tunnel)))
    flags = (BRIDGE*bridge | TUNNEL*tunnel | ONE*one | LIT*(tags.get('lit') in ('yes', '24/7')) |
             CONCRETE*tags.get('surface', '').startswith('concrete') | LANES*('lanes' in tags) |
             COVER*(tags.get('covered') == 'yes') | UNLIT*(tags.get('lit') == 'no'))
    return min(255, round(width*8)), code, grade, flags, lanes


def geometry(ways):
    roads = []
    index = 0
    for way in sorted(ways, key=lambda w: w['id']):
        profile = section(way['tags'])
        if not profile:
            continue
        chain = 0.0
        count = len(roads)
        for a, b in pairwise(map(local, way['geometry'])):
            q = clip(a, b)
            if q and q[:2] != q[2:]:
                start = dist(a, (16*q[0], 16*q[1])) / 256
                phase = round(4*(chain+start)) % 256
                roads.append((*q, *profile, phase, index))
            chain += dist(a, b)/256
        index += len(roads) != count
    return sorted(roads, key=lambda r: (r[6], r[5]))


def roadside(segments):
    # Index only the measured surface lines. Quantized units everywhere
    # below are sixteenths of a metre, including the half-width.
    grid = defaultdict(list)
    for x, y, u, v, radius, _, _, flags, *_ in segments:
        if flags & (TUNNEL | COVER):
            continue
        pad = radius + 6*16
        for i in range((min(x, u)-pad)//1024, (max(x, u)+pad)//1024+1):
            for j in range((min(y, v)-pad)//1024, (max(y, v)+pad)//1024+1):
                grid[i, j].append((x, y, u-x, v-y, pad))
    return grid


def near(grid, x, y):
    for u, v, dx, dy, radius in grid.get((x//1024, y//1024), ()):
        a, b = x-u, y-v
        length = dx*dx + dy*dy
        t = min(length, max(0, a*dx+b*dy))
        if (a*length-t*dx)**2 + (b*length-t*dy)**2 <= (radius*length)**2:
            return True
    return False


def lights(features, segments):
    grid = roadside(segments)
    found = set()
    for feature in features:
        t, pos = feature['attributes'], feature['geometry']
        if t['STATUS'] not in ('AsBuilt', 'Energized') or not POLES.search(t['POSTDESC'] or ''):
            continue
        source = re.fullmatch(r'(\d+)W (LED|HPS|FLU|MH|MV|INC)', t['LAMPA'])
        if not source:
            continue
        x, y = (round(16*(pos[k]-v)) for k, v in zip('xy', ORIGIN))
        if max(abs(x), abs(y)) <= LIMIT*16 and near(grid, x, y):
            kind = {'LED': 1, 'HPS': 2}.get(source[2], 3)
            found.add((x, y, kind, min(255, int(source[1]))))
    return sorted(found)


def pack(roads, lamps):
    bounds = [sum(r[6] < grade for r in roads) for grade in range(-3, 5)]
    if not roads or bounds[0] != 0 or bounds[-1] != len(roads):
        raise ValueError('missing network or invalid grade')
    header = HEADER.pack(int.from_bytes(b'LAR1', 'little'), 32611, *ORIGIN, LIMIT, 16, 8,
                         1798490168, 20261229, len({r[10] for r in roads}), len(roads), len(lamps),
                         sum(bool(r[7] & BRIDGE) for r in roads), sum(bool(r[7] & TUNNEL) for r in roads),
                         ROAD.size, LIGHT.size, *bounds)
    return header + b''.join(ROAD.pack(*r) for r in roads) + b''.join(LIGHT.pack(*l) for l in lamps)


def build(folder):
    roads = geometry(read(folder, 'roads.json')['elements'])
    points = [f for offset in (0, 4000, 8000) for f in read(folder, f'light-{offset}.json')['features']]
    return pack(roads, lights(points, roads))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = build(args.inputs)
    print(HEADER.unpack_from(data))
    print(f'{len(data)} bytes, CRC32C {crc32c(data):08x}, SHA256 {sha256(data).hexdigest()}')
    with args.output.open('xb') as output:
        output.write(data)
