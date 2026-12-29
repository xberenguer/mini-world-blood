"""Build the LA regional road index offline from pinned Census and Caltrans files.

See tools/terrain/LA_REGIONAL_ROADS.md for source dates and assumptions.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
from struct import Struct
from urllib.parse import urlencode

from pyproj import Transformer
import shapefile

from rim_lights import crc32c


# Numeric subdivision from local extracts, with attribution in the guide.
COUNTIES = {
    '06037': 'ad60fa2d60de84a5f51625f14980f985764550442089c0d052701c0a89beb9d1',
    '06059': '6b234826237616ce4c98149f8a2ca3d702ed9089439b3e6eb7b7fc2ecb9331e3',
    '06065': '21b0d53b299097ba68a4d0ca9126ada0918117ed7724b8065e18ea1ce320980b',
    '06071': '94146a6655fceda2f0352125f9380f53de3ddbe1022fac56fcc5d36ea4c6c135',
    '06111': '543baf84fcea14a6352c07b964faecbca3100d5b2182e1374c7e865e2f6bcf7d',
}
CALTRANS = [
    (114064, 163189, '5b797b898014859bfcf4e24b3bd01dbf81ab6280e8d3df91d85f85f559aeea2f'),
    (163190, 175069, '0675231f45205ee45f807f02122d5c831535095e9deec792b6aabf351096e6c2'),
    (175091, 183374, '30891a2374ea24bec21e916bd091d27a74277367660398b22837bc09de145532'),
    (183375, 191031, 'e7abf064298f0764ab5a55fbfb482ec15cd78f6ec4e3d4062fa42d1d2ec7cca2'),
    (191037, 197218, 'f2462bb353041ec83cd968f307651329f91f41f6379e54df5b49d7cb92530cca'),
    (197219, 210351, '30c27137a55a78eb8e2c55ed04629b395b1590dc1c42f0094e8b30eb397e5361'),
    (210356, 225764, 'db4a2cf26d865f86ca2337c9d509b6ff2829c77bf42e1b29e542b95f95f7c531'),
    (225770, 253787, '8a4db305b9c14397391fb8e1ffb71013e5aaf31cb59a6acdf8b53781b634fa68'),
    (253795, 324997, 'e889fef82a82cc1424fe0117784e4657f5f875c5919d094d36911313d32bb667'),
    (324998, 473395, '9d149965f1837c453f3a10e63525c4bfccecd5ec9a0d8a43a286c9a167487224'),
    (473396, 779745, '8925501bae1fa0a13b2cffb08d33a7fc0fc446c8e4ad5fd44cf1266ed996ec06'),
]
SOURCE = 'https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/CRS_Functional_Classification/FeatureServer/0/query'
EDITION = '1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7'
BBOX = X0, Y0, X1, Y1 = 320000, 3712000, 448000, 3808000
SIZE, NCLASS = 4000, 6
COLUMNS, ROWS = (X1-X0)//SIZE, (Y1-Y0)//SIZE
DETAIL = ((385288, 3768814), (383788, 3771064), (382538, 3766064))
TIGER = {'S1100': 0, 'S1200': 1, 'S1630': 3, 'S1640': 3, 'S1400': 5}
# The NAD83 to WGS84 (1) transformation uses the same geographic
# coordinates. Pin this coarse transformation across PROJ installations.
GRID = Transformer.from_crs(4326, 32611, always_xy=True)
HEADER, U32 = Struct('<16I'), Struct('<I')
BUCKET = 1280  # decimetres
RANGE = 120


def sources():
    """Report URLs for the pinned snapshot. No network activity."""
    for county in COUNTIES:
        name = f'tl_2026_{county}_roads.zip'
        print(name, f'https://www2.census.gov/geo/tiger/TIGER2026/ROADS/{name}')
    for i, (first, last, _) in enumerate(CALTRANS):
        params = dict(geometryType='esriGeometryEnvelope', geometry=','.join(map(str, BBOX)),
                      inSR=32611, spatialRel='esriSpatialRelIntersects', outSR=32611,
                      where=f'F_System IN (3,4,5) AND OBJECTID BETWEEN {first} AND {last}',
                      outFields='OBJECTID,F_System', returnGeometry='true', maxAllowableOffset=1,
                      geometryPrecision=1, orderByFields='OBJECTID ASC', f='json')
        print(f'fc-{1000*i}.json', SOURCE + '?' + urlencode(params))


def pinned(path, digest, limit):
    with path.open('rb') as source:
        raw = source.read(limit+1)
    if len(raw) > limit or sha256(raw).hexdigest() != digest:
        raise ValueError(f'expected the pinned source {path.name}')
    return raw


def corridors(folder):
    """Index projected Caltrans segments with a 12 m envelope."""
    cells = defaultdict(list)
    previous = 0
    counts = Counter()
    for i, (first, last, digest) in enumerate(CALTRANS):
        page = json.loads(pinned(folder/f'fc-{1000*i}.json', digest, 2 << 20))
        if page.get('exceededTransferLimit') or page['spatialReference']['wkid'] != 32611:
            raise ValueError('partial or misprojected Caltrans survey')
        for feature in page['features']:
            attrs = feature['attributes']
            if not first <= attrs['OBJECTID'] <= last or attrs['OBJECTID'] <= previous:
                raise ValueError('unordered or duplicate Caltrans record')
            previous = attrs['OBJECTID']
            usage = attrs['F_System']
            counts[usage] += 1
            level = {3: 1, 4: 2, 5: 4}[usage]
            for part in feature['geometry']['paths']:
                for (x, y), (u, v) in pairwise(part):
                    if (min(x, u) > X1+12 or min(y, v) > Y1+12 or
                            max(x, u) < X0-12 or max(y, v) < Y0-12):
                        continue
                    a, b, c, d = (round(m*10) for m in (x, y, u, v))
                    dx, dy = c-a, d-b
                    length = dx*dx + dy*dy
                    if not length:
                        continue
                    row = (a, b, dx, dy, length, level)
                    for e in range((min(a, c)-RANGE)//BUCKET, (max(a, c)+RANGE)//BUCKET+1):
                        for n in range((min(b, d)-RANGE)//BUCKET, (max(b, d)+RANGE)//BUCKET+1):
                            cells[e, n].append(row)
    if counts != {3: 2133, 4: 3151, 5: 5225}:
        raise ValueError('missing Caltrans class records')
    return cells


def select(cells, x, y, u, v):
    """Promote local geometry only near a nearly parallel classified road."""
    # Midpoint and Caltrans coordinates in integer decimetres.
    e, n = (x+u)*5, (y+v)*5
    dx, dy = u-x, v-y
    length = dx*dx + dy*dy
    winner = 5
    limit = RANGE**2
    for a, b, h, k, q, level in cells.get((e//BUCKET, n//BUCKET), ()):
        if level >= winner or (h*dx + k*dy)**2*100 < 90*q*length:
            continue
        de, dn = e-a, n-b
        t = de*h + dn*k
        if t < 0:
            inside = de*de + dn*dn <= limit
        elif t > q:
            inside = (de-h)**2 + (dn-k)**2 <= limit
        else:
            inside = (de*k - dn*h)**2 <= q*limit
        if inside:
            winner = level
    return winner


def simplified(points, tolerance):
    """Integer Douglas-Peucker, preserving endpoints even on closed loops."""
    if len(points) <= 2:
        return points
    keep = [0, len(points)-1]
    todo = [(0, len(points)-1)]
    while todo:
        i, k = todo.pop()
        if k <= i+1:
            continue
        x, y = points[i]
        a, b = points[k]
        dx, dy = a-x, b-y
        q = dx*dx + dy*dy
        score = tolerance*tolerance*max(q, 1)
        cut = 0
        for j in range(i+1, k):
            u, v = points[j]
            e, n = u-x, v-y
            dot = e*dx + n*dy
            if dot <= 0:
                distance = (e*e + n*n)*max(q, 1)
            elif dot >= q:
                distance = ((u-a)**2 + (v-b)**2)*q
            else:
                distance = (e*dy - n*dx)**2
            if distance > score:
                score, cut = distance, j
        if cut:
            keep.append(cut)
            todo.extend(((i, cut), (cut, k)))
    return [points[j] for j in sorted(keep)]


def tile_parts(x, y, u, v):
    """Clip to 4 km tiles and all three detailed windows before rounding."""
    dx, dy = u-x, v-y
    cuts = [0., 1.]
    for lo, hi, base, delta in ((min(x, u), max(x, u), x, dx), (min(y, v), max(y, v), y, dy)):
        for cross in range((lo//SIZE+1)*SIZE, hi, SIZE):
            cuts.append((cross-base)/delta)
    if max(x, u) >= 380538 and min(x, u) <= 387288 and max(y, v) >= 3764064 and min(y, v) <= 3773064:
        for e, n in DETAIL:
            for step in (-2000, 2000):
                if dx and min(x, u) < e+step < max(x, u):
                    t = (e+step-x)/dx
                    if abs(y+t*dy-n) <= 2000:
                        cuts.append(t)
                if dy and min(y, v) < n+step < max(y, v):
                    t = (n+step-y)/dy
                    if abs(x+t*dx-e) <= 2000:
                        cuts.append(t)
    for t, r in pairwise(sorted(cuts)):
        if r <= t:
            continue
        middle = (t+r)*0.5
        e, n = x+middle*dx, y+middle*dy
        col, row = int((e-X0)//SIZE), int((n-Y0)//SIZE)
        if not 0 <= col < COLUMNS or not 0 <= row < ROWS:
            continue
        base_e, base_n = X0+col*SIZE, Y0+row*SIZE
        a, b = round((x+t*dx-base_e)/2), round((y+t*dy-base_n)/2)
        c, d = round((x+r*dx-base_e)/2), round((y+r*dy-base_n)/2)
        if (a, b) == (c, d):
            continue
        if (a, b) > (c, d):
            a, b, c, d = c, d, a, b
        mask = sum(1 << i for i, (de, dn) in enumerate(DETAIL)
                   if abs(e-de) <= 2000 and abs(n-dn) <= 2000)
        yield row*COLUMNS+col, a | (b << 11) | (c << 22) | (d << 33) | (mask << 44)


def network(folder, cells):
    layers = [defaultdict(set) for _ in range(NCLASS)]
    west, south, east, north = GRID.transform_bounds(*BBOX, direction='INVERSE')
    query = west-.02, south-.02, east+.02, north+.02
    for county, digest in COUNTIES.items():
        path = folder/f'tl_2026_{county}_roads.zip'
        pinned(path, digest, 20 << 20)
        with shapefile.Reader(str(path)) as dataset:
            for item in dataset.iterShapeRecords(bbox=query):
                tier = TIGER.get(item.record.MTFCC)
                if tier is None:
                    continue
                shape = item.shape
                px, py = GRID.transform(*zip(*shape.points))
                points = list(zip(map(round, px), map(round, py)))
                for a, b in pairwise([*shape.parts, len(points)]):
                    line = simplified(points[a:b], 2 if tier in (0, 1, 3) else 1)
                    for (x, y), (u, v) in pairwise(line):
                        if min(x, u) >= X1 or min(y, v) >= Y1 or max(x, u) < X0 or max(y, v) < Y0:
                            continue
                        k = select(cells, x, y, u, v) if tier == 5 else tier
                        for tile, packed in tile_parts(x, y, u, v):
                            layers[k][tile].add(packed)
    return layers


def pack(layers):
    """The first class owns coincident lines, including TIGER route aliases."""
    offsets = []
    records = bytearray()
    for tile in range(COLUMNS*ROWS):
        seen = set()
        for group in layers:
            offsets.append(len(records)//6)
            lines = group.get(tile, set())
            for code in sorted(lines-seen):
                records.extend(code.to_bytes(6, 'little'))
            seen.update(lines)
    offsets.append(len(records)//6)
    start = HEADER.size + len(offsets)*4
    header = HEADER.pack(int.from_bytes(b'LRS1', 'little'), 32611, 2026, *BBOX, SIZE, COLUMNS, ROWS,
                         NCLASS, 6, 2, len(records)//6, start, 20240703)
    return header + b''.join(map(U32.pack, offsets)) + records


def build(folder):
    data = pack(network(folder, corridors(folder)))
    if sha256(data).hexdigest() != EDITION:
        raise ValueError('projected road index differs from the reviewed edition')
    return data


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='?', type=Path)
    parser.add_argument('output', nargs='?', type=Path)
    parser.add_argument('--sources', action='store_true', help='print the source URLs without fetching')
    args = parser.parse_args()
    if args.sources:
        if args.inputs or args.output:
            parser.error('--sources takes no paths')
        sources()
        raise SystemExit
    if not args.inputs or not args.output:
        parser.error('an input directory and new output file are required')
    data = build(args.inputs)
    print(HEADER.unpack_from(data))
    print(f'{len(data)} bytes, CRC32C {crc32c(data):08x}, SHA256 {sha256(data).hexdigest()}')
    with args.output.open('xb') as output:
        output.write(data)
