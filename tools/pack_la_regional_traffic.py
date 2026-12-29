"""Build LRT1 from matching, pinned Census centerlines and Caltrans counts.

Only LRS1 references, station distances and numerical count fields are
stored. See tools/terrain/LA_REGIONAL_TRAFFIC.md for sources and limitations.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from hashlib import sha256
from itertools import pairwise
from math import dist, hypot
from pathlib import Path
from struct import Struct, unpack_from

import openpyxl
import shapefile

from pack_la_regional_roads import (COLUMNS, COUNTIES, EDITION, GRID, SIZE, X0, Y0, pinned,
                                    simplified, tile_parts)
from rim_lights import crc32c


# 2024 AADT DATA sheet row, route, then the two Census LINEARIDs
# with their reviewed link slices. Negative reverses the source order
# before taking the half-open slice. Separate approaches exclude US 101.
RUNS = [
    (972, 10, (11013782474898, 24, 134), (-1106087425741, 0, 111)),
    (6872, 405, (1104481837986, 0, 351), (1104486658392, 0, 345)),
    (4714, 105, (1104493254199, 2, 112), (1101576649383, 0, 126)),
    (6165, 210, (1104492562263, 1, 352), (-11013782446651, 0, 365)),
    (550, 5, (-1104486441072, 0, 103), (1104486441073, 1, 99)),
    (7020, 605, (-1104493126563, 0, 183), (-1104493105024, 0, 180)),
    (4820, 110, (1108296282621, 0, 118), (1108311436931, 0, 126)),
    (4999, 118, (1108296282600, 0, 98), (1108296282217, 0, 97)),
    (4793, 110, (1104493001017, 0, 138), (-1104747998684, 0, 141)),
    (7114, 710, (1104485567591, 2, 245), (-1104493254561, 0, 240)),
    (598, 5, (1104485977251, 1, 41), (1104485977250, 0, 44)),
    (575, 5, (-1101576648078, 30, 207), (1105082278241, 24, 205)),
    (3680, 91, (-1108296282134, 28, 103), (1108296283103, 4, 85)),
    (2700, 60, (1108296282689, 2, 212), (1108296282733, 22, 216)),
    (1016, 10, (-11042973271873, 0, 166), (11015922199899, 40, 192)),
]
CENSUS = 'd118fd9cbbca0d7200b569a53bd6987f23584ddb4fab9c6b988a1eb3fc072363'
EXPECTED = '43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb'
HEADER, PATH, LINK = Struct('<16I'), Struct('<8I'), Struct('<II')


def references(roads):
    """Only the primary tier of the registered LRS1 edition is eligible."""
    result = {}
    for tile in range(768):
        first, end = unpack_from('<II', roads, 64+tile*24)
        for i in range(first, end):
            at = 18500+i*6
            result[tile, int.from_bytes(roads[at:at+6], 'little')] = i
    return result


def load_paths(path):
    pinned(path, COUNTIES['06037'], 20 << 20)
    needed = {str(abs(key)) for _, _, *pair in RUNS for key, _, _ in pair}
    paths = {}
    with shapefile.Reader(str(path)) as roads:
        for row in roads.iterShapeRecords(fields=['LINEARID', 'MTFCC']):
            key = row.record.LINEARID
            if key not in needed:
                continue
            if row.record.MTFCC != 'S1100' or len(row.shape.parts) != 1 or int(key) in paths:
                raise ValueError('expected one primary-road shape per request')
            x, y = GRID.transform(*zip(*row.shape.points))
            paths[int(key)] = simplified(list(zip(map(round, x), map(round, y))), 2)
    if len(paths) != len(needed):
        raise ValueError('missing Census lines')
    return paths


def census(path):
    pinned(path, CENSUS, 1 << 20)
    needed = {number: route for number, route, *_ in RUNS}
    found = {}
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook['2024 AADT DATA']
        for i, line in enumerate(sheet.iter_rows(values_only=True), 1):
            if i in needed:
                if int(line[1]) != needed[i] or line[3] != 'LA':
                    raise ValueError('wrong county or route in Caltrans snapshot')
                found[i] = int(line[13]), int(line[11])
    finally:
        workbook.close()
    return found


def directed(points, reverse, index):
    """Recover exact canonical LRS1 endpoints, in the direction of travel."""
    links = []
    for (x, y), (u, v) in pairwise(points):
        for tile, code in tile_parts(x, y, u, v):
            e, n = X0+SIZE*(tile % COLUMNS), Y0+SIZE*(tile//COLUMNS)
            a, b, c, d = [2*((code >> (11*i)) & 2047) for i in range(4)]
            p, q = (e+a, n+b), (e+c, n+d)
            backwards = ((u-x)*(c-a) + (v-y)*(d-b) < 0) != reverse
            if backwards:
                p, q = q, p
            key = index[tile, code] | (tile << 20) | (backwards << 30)
            links.append((p, q, key))
    return links[::-1] if reverse else links


def pin(links, end, s):
    i = bisect_right(end, s)
    (x, y), (u, v), _ = links[i]
    before = end[i-1] if i else 0
    k = (s-before)/(end[i]-before)
    return x+(u-x)*k, y+(v-y)*k


def check_side(links, peer):
    """Verify a right-hand pair at 25 m intervals outside both fade margins."""
    end = []
    for p, q, _ in links:
        end.append((end[-1] if end else 0) + dist(p, q))
    other = [(x, y, u-x, v-y, (u-x)**2+(v-y)**2) for (x, y), (u, v), _ in peer]
    samples = 0
    s = 50
    while s < end[-1]-50:
        px, py = pin(links, end, s)
        ax, ay = pin(links, end, s-15)
        bx, by = pin(links, end, s+15)
        dx, dy = bx-ax, by-ay
        best = 125**2
        side = 0
        for x, y, h, k, length in other:
            a, b = px-x, py-y
            t = max(0, min(1, (a*h+b*k)/length))
            de, dn = a-h*t, b-k*t
            gap = de*de + dn*dn
            if gap < best:
                best, side = gap, de*dy - dn*dx
        if side < 4*hypot(dx, dy) or best >= 125**2:
            raise ValueError(f'unresolved opposing carriageway near station {s}')
        samples += 1
        s += 25
    return samples


def build(roads, county, workbook):
    index = references(pinned(roads, EDITION, 6 << 20))
    lines = load_paths(county)
    counts = census(workbook)
    used = set()
    paths, links = bytearray(), bytearray()
    samples = 0
    for row, route, *pair in RUNS:
        daily, peak = counts[row]
        runs = [directed(lines[abs(key)], key < 0, index)[start:stop] for key, start, stop in pair]
        for i, path in enumerate(runs):
            start = len(links)//LINK.size
            station = 0
            previous = None
            for a, b, ref in path:
                if previous is not None and previous != a:
                    raise ValueError(f'gap on route {route}')
                if ref & 0xfffff in used:
                    raise ValueError('duplicate road reference')
                used.add(ref & 0xfffff)
                previous = b
                station += dist(a, b)
                links.extend(LINK.pack(ref, round(100*station)))
            if not 5000 < station < 80000:
                raise ValueError('path outside replay duration bounds')
            paths.extend(PATH.pack(start, len(links)//LINK.size, round(100*station), daily, peak, route, row, 0))
            samples += check_side(path, runs[1-i])
    header = HEADER.pack(int.from_bytes(b'LRT1', 'little'), 0xfbb8594e, 2024, len(paths)//PATH.size,
                         len(links)//LINK.size, HEADER.size, HEADER.size+len(paths), PATH.size, LINK.size,
                         100, 0, 0, 0, 0, 0, 0)
    raw = header + paths + links
    if sha256(raw).hexdigest() != EXPECTED or samples != 41676:
        raise ValueError('corridor registration drift')
    return raw


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('roads', 'county', 'workbook', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    data = build(args.roads, args.county, args.workbook)
    print(HEADER.unpack_from(data))
    print(f'{len(data)} bytes, CRC32C {crc32c(data):08x}, SHA256 {sha256(data).hexdigest()}')
    with args.output.open('xb') as output:
        output.write(data)
