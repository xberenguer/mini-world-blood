"""Compile pinned Los Angeles road and street-light layers offline.

Road geometry © OpenStreetMap contributors, ODbL 1.0. Light positions from
the City of Los Angeles Bureau of Street Lighting. See tools/terrain/LA_ROADS.md.
"""
from argparse import ArgumentParser
from collections import defaultdict
from datetime import datetime
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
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
ECHO_FILES = {
    'roads.json': '2f90b9dfdf1c4c760409a29cdbd5c90fde3734a142b2b5744ba3183255382a7c',
    'light-0.json': '5b149e234225052cac2538786b1e332a093d950d4c37aee0e358c70793b45775',
    'light-4000.json': '7364d9011a02b6f7e7c048a8d0a3eef02b0bca37176c640424ab4d13c169644a',
}
SOUTH_FILES = {
    'roads.json': '4a0ecadc08c3fbbacb2d3b277d1a7f05022f19e91856ad4810891d80b1ffcaa9',
    'light-0.json': 'b3b6bc6303212dbea49854a2bee1c27fc80e8ec62c7d4589a18ccafc42ddcacd',
    'light-4000.json': '36d7b365e465752cca4e14beba5af7dd8c1647a6c8a2c29f4101ddfbbdd4cbb3',
    'light-8000.json': 'be76e969a6ea1009ab7ed7bd3a67322018b90d5501578c01ac59b991d53ff2b7',
}
GRID = Transformer.from_crs(4326, 32611, always_xy=True)
ORIGIN = (385288, 3768814)
ECHO = (383788, 3771064)
SOUTH = (382538, 3766064)
# Append new windows in ownership order. Pin the input digests, the
# lighting snapshot date and the exact packet, without changing older rows.
DISTRICTS = {
    ORIGIN: (FILES, 20261229, 'fb4eebbd3cf34488b7f269287561e7a05a5ccd303bd4b9e22a129fa7fbdea58d'),
    ECHO: (ECHO_FILES, 20261229, '0f22d077bd859db7851e4a2296e60b828810df35e3008c970b7184bea6f43ced'),
    SOUTH: (SOUTH_FILES, 20261229, '76db0dc4e44c8bf37dc5f13c8cfa1793f072ee14ab13a136695293fa73afc6a9'),
}
LIMIT = 2000
CLASSES = {'service': 1, 'residential': 2, 'unclassified': 2, 'tertiary': 3,
           'tertiary_link': 3, 'secondary': 4, 'secondary_link': 4, 'primary': 5,
           'primary_link': 5, 'busway': 6, 'motorway_link': 7, 'motorway': 8}
POLES = re.compile(r'^CD[0-9]|^UM [0-9]|^MARB [0-9]|^Cal Type |[Pp]ole|Davit|Bridge - |Little Tokyo|Wilshire Special')
HEADER, ROAD, LIGHT = Struct('<24I'), Struct('<hhhhBBbBBBH'), Struct('<hhBB')
BRIDGE, TUNNEL, ONE, LIT, CONCRETE, LANES, COVER, UNLIT = (1 << i for i in range(8))


@cache
def earlier(origin):
    """All earlier 4 km windows that touch this one, including a shared edge."""
    owners = []
    for center in DISTRICTS:
        if center == origin:
            break
        if all(abs(x-y) <= 2*LIMIT for x, y in zip(center, origin)):
            owners.append(center)
    return tuple(owners)


def plan(east, north):
    """Describe the two public requests offline, before accepting a new district."""
    e, n = center = ORIGIN[0]+east, ORIGIN[1]+north
    m = LIMIT+150
    corners = [GRID.transform(e+x, n+y, direction='INVERSE', errcheck=True)
               for x, y in product((-m, m), repeat=2)]
    lon, lat = zip(*corners)
    box = ','.join(f'{v:.7f}' for v in (min(lat), min(lon), max(lat), max(lon)))
    print(f'UTM 11N {center}, earlier windows {earlier(center)}')
    print(f'[out:json][timeout:60];way["highway"]({box});out body geom;')
    print(f'geometry={e-LIMIT},{n-LIMIT},{e+LIMIT},{n+LIMIT}')


def read(folder, name, files):
    with (folder/name).open('rb') as f:
        data = f.read((10 << 20)+1)
    if len(data) > 10 << 20 or sha256(data).hexdigest() != files[name]:
        raise ValueError(f'expected pinned LA extract {name}')
    return json.loads(data)


def local(point):
    pos = GRID.transform(point['lon'], point['lat'], errcheck=True)
    return tuple(round(256*(x-base)) for x, base in zip(pos, ORIGIN))


def interval(a, b):
    bound = LIMIT * 256
    if max(map(abs, a+b)) <= bound:
        return (0, 1)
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
    return lo, hi


def pieces(a, b, origin):
    """Clip Q8 geometry and subtract earlier windows before rounding to Q4."""
    shift = tuple((x-y)*256 for x, y in zip(origin, ORIGIN))
    u = tuple(x-y for x, y in zip(a, shift))
    v = tuple(x-y for x, y in zip(b, shift))
    span = interval(u, v)
    if not span:
        return
    cuts = [span]
    for center in earlier(origin):
        de, dn = ((x-y)*256 for x, y in zip(center, ORIGIN))
        common = interval((a[0]-de, a[1]-dn), (b[0]-de, b[1]-dn))
        if common:
            lo, hi = common
            cuts = [(u, v) for left, right in cuts
                    for u, v in ((left, min(right, lo)), (max(left, hi), right)) if u < v]
    for start, end in cuts:
        if start < end:
            q = tuple(round((x+t*(y-x))/16) for t in (start, end) for x, y in zip(u, v))
            if q[:2] != q[2:]:
                yield q, dist(u, (16*q[0], 16*q[1])) / 256


def clip(a, b):
    return next((q for q, _ in pieces(a, b, ORIGIN)), None)


def section(tags):
    kind = tags['highway']
    code = CLASSES.get(kind)
    if not code or tags.get('access') in ('no', 'private', 'customers') or tags.get('area') == 'yes':
        return None
    if code == 1 and tags.get('service') != 'alley' and (not tags.get('name') or
            tags.get('service') in ('driveway', 'parking_aisle', 'drive-through')):
        return None
    one = tags.get('oneway') in ('yes', '-1')
    defaults = (0, 1, 2, 2, 4, 4, 2, 1, 4)
    lanes = int(tags.get('lanes', 0)) or (1 if kind.endswith('_link') or code == 1
                                         else 2 if one else defaults[code])
    # Street widths are estimates unless an explicit surveyed width exists.
    lane, extra = {1: (0, 4.5), 2: (3.05, 1.7), 6: (3.5, 0),
                   7: (3.66, 1.8), 8: (3.66, 3.6)}.get(code, (3.15, 1.0))
    feet = re.fullmatch(r"(\d+)'(\d+)\"", tags.get('width', ''))
    width = (int(feet[1])+int(feet[2])/12)*0.3048 if feet else lane*lanes+extra
    bridge = tags.get('bridge') == 'yes'
    tunnel = tags.get('tunnel') in ('yes', 'building_passage')
    grade = int(tags.get('layer', int(bridge)-int(tunnel)))
    flags = (BRIDGE*bridge | TUNNEL*tunnel | ONE*one | LIT*(tags.get('lit') in ('yes', '24/7')) |
             CONCRETE*tags.get('surface', '').startswith('concrete') | LANES*('lanes' in tags) |
             COVER*(tags.get('covered') == 'yes') | UNLIT*(tags.get('lit') == 'no'))
    return min(255, round(width*8)), code, grade, flags, lanes


def geometry(ways, origin=ORIGIN):
    roads = []
    index = 0
    for way in sorted(ways, key=lambda w: w['id']):
        profile = section(way['tags'])
        if not profile:
            continue
        chain = 0.0
        count = len(roads)
        points = way['geometry']
        if way['tags'].get('oneway') == '-1':
            points = reversed(points)
        for a, b in pairwise(map(local, points)):
            for q, start in pieces(a, b, origin):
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


def lights(features, segments, origin=ORIGIN):
    grid = roadside(segments)
    found = set()
    for feature in features:
        t, pos = feature['attributes'], feature['geometry']
        if t['STATUS'] not in ('AsBuilt', 'Energized') or not POLES.search(t['POSTDESC'] or ''):
            continue
        source = re.fullmatch(r'(\d+)W (LED|HPS|FLU|MH|MV|INC)', t['LAMPA'])
        if not source:
            continue
        x, y = (round(16*(pos[k]-v)) for k, v in zip('xy', origin))
        if any(abs(x+16*(origin[0]-e)) <= LIMIT*16 and abs(y+16*(origin[1]-n)) <= LIMIT*16
               for e, n in earlier(origin)):
            continue
        if max(abs(x), abs(y)) <= LIMIT*16 and near(grid, x, y):
            kind = {'LED': 1, 'HPS': 2}.get(source[2], 3)
            found.add((x, y, kind, min(255, int(source[1]))))
    return sorted(found)


def pack(roads, lamps, origin=ORIGIN, osm_epoch=1798490168, light_date=20261229):
    bounds = [sum(r[6] < grade for r in roads) for grade in range(-3, 5)]
    if not roads or bounds[0] != 0 or bounds[-1] != len(roads):
        raise ValueError('missing network or invalid grade')
    header = HEADER.pack(int.from_bytes(b'LAR1', 'little'), 32611, *origin, LIMIT, 16, 8,
                         osm_epoch, light_date, len({r[10] for r in roads}), len(roads), len(lamps),
                         sum(bool(r[7] & BRIDGE) for r in roads), sum(bool(r[7] & TUNNEL) for r in roads),
                         ROAD.size, LIGHT.size, *bounds)
    return header + b''.join(ROAD.pack(*r) for r in roads) + b''.join(LIGHT.pack(*l) for l in lamps)


def build(folder, origin=ORIGIN):
    files, date, expected = DISTRICTS[origin]
    snapshot = read(folder, 'roads.json', files)
    epoch = int(datetime.fromisoformat(snapshot['osm3s']['timestamp_osm_base']).timestamp())
    roads = geometry(snapshot['elements'], origin)
    points = []
    for name in (key for key in files if key.startswith('light-')):
        page = read(folder, name, files)
        if int(name[6:-5]) != len(points):
            raise ValueError('non-contiguous lighting pages')
        points.extend(page['features'])
    if not points or page.get('exceededTransferLimit') or len({f['attributes']['OBJECTID'] for f in points}) != len(points):
        raise ValueError('partial lighting survey or duplicate source IDs')
    data = pack(roads, lights(points, roads, origin), origin, epoch, date)
    if sha256(data).hexdigest() != expected:
        raise ValueError('projection or road record drift')
    return data


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='?', type=Path)
    parser.add_argument('output', nargs='?', type=Path)
    district = parser.add_mutually_exclusive_group()
    district.add_argument('--echo', dest='origin', action='store_const', const=ECHO)
    district.add_argument('--south', dest='origin', action='store_const', const=SOUTH)
    district.add_argument('--plan', type=int, nargs=2, metavar=('EAST', 'NORTH'),
                          help='print the query and envelope for a City Hall offset in metres')
    args = parser.parse_args()
    if args.plan:
        if args.inputs or args.output:
            parser.error('--plan takes only two local coordinates')
        plan(*args.plan)
        raise SystemExit
    if not args.inputs or not args.output:
        parser.error('an input directory and new output file are required')
    data = build(args.inputs, args.origin or ORIGIN)
    print(HEADER.unpack_from(data))
    print(f'{len(data)} bytes, CRC32C {crc32c(data):08x}, SHA256 {sha256(data).hexdigest()}')
    with args.output.open('xb') as output:
        output.write(data)
