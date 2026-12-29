"""Rebuild named-alley exclusions and verify the city replacements in LRS1.

Inputs stay offline. See LA_REGIONAL_TRAFFIC.md for public sources.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import re
import struct
import sys

import shapefile

if __package__:
    from .. import pack_la_regional_roads as regional
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import pack_la_regional_roads as regional

ROADS_SHA = '1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7'
CITY_SHA = '59397dc20d45af5416b256bf8fe32c2b1af093c7fcd41ad86179e757ee794f92'
CITY_FIXES = {1407, 1408, 1413, 1414, 6560, 6567, 6568}
ALLEY = re.compile(r'\b(aly|alley)\b', re.IGNORECASE)


def pinned(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Review new survey edition before using {path.name}')
    return raw


def alleys(src):
    data = json.loads(pinned(src, CITY_SHA))
    if (data.get('exceededTransferLimit') or len(data['features']) != 10756
            or data['spatialReference']['wkid'] != 32611):
        raise ValueError('Missing or misprojected City alleys')
    for feature in data['features']:
        fields = feature['attributes']
        for line in feature['geometry']['paths']:
            points = [(round(4*(x-385288)), round(4*(y-3768814))) for x, y in line]
            yield fields['OBJECTID'], fields['SURFACE'], points


def named_links(folder, roads):
    # Repeat the source transform, 1 m simplification, clipping and 2 m
    # rounding. Match only the exact six-byte record in the local tier.
    by_tile = {}
    ids, replaced = set(), set()
    for county, digest in regional.COUNTIES.items():
        path = folder / f'tl_2026_{county}_roads.zip'
        regional.pinned(path, digest, 20 << 20)
        with shapefile.Reader(str(path)) as dataset:
            for row in dataset.iterRecords(fields=['FULLNAME', 'MTFCC']):
                if row.MTFCC != 'S1400' or not ALLEY.search(row.FULLNAME):
                    continue
                shape = dataset.shape(row.oid)
                px, py = regional.GRID.transform(*zip(*shape.points))
                points = list(zip(map(round, px), map(round, py)))
                for a, b in pairwise([*shape.parts, len(points)]):
                    line = regional.simplified(points[a:b], 1)
                    for (x, y), (u, v) in pairwise(line):
                        for tile, packed in regional.tile_parts(x, y, u, v):
                            if tile not in by_tile:
                                lo, hi = struct.unpack_from('<II', roads, 84+tile*24)
                                by_tile[tile] = {
                                    roads[18500+6*i:18506+6*i]: i for i in range(lo, hi)
                                }
                            key = by_tile[tile].get(packed.to_bytes(6, 'little'))
                            if key is not None:
                                ids.add(key)
                                if row.FULLNAME == 'Unnamed Road-Alley':
                                    replaced.add(key)
    return sorted(ids), replaced


def numbers(text):
    return list(map(int, re.findall(r'-?\d+', text.replace('u32', '').replace('i32', ''))))


def check(folder, lrs, city):
    blood = Path(__file__).resolve().parents[2]/'src'/'laregionalroads.blood'
    source = blood.read_text()
    links, replaced = named_links(folder, pinned(lrs, ROADS_SHA))
    expected = source.split('fn la_street_alley(', 1)[1].split('let ids=[', 1)[1].split(']', 1)[0]
    if numbers(expected) != links or len(links) != 336:
        raise ValueError('Named alleys differ from the release')
    if {i for i in links if 430127 <= i <= 430233} != replaced or len(replaced) != 21:
        raise ValueError('A different local street would be replaced')

    city_lines = []
    for ident, material, points in alleys(city):
        if ident in CITY_FIXES:
            if material != 'AS':
                raise ValueError('Expected asphalt')
            city_lines.extend([*a, *b] for a, b in pairwise(points))
    segment_rows = source.split('fn la_street_realign(', 1)[1].split('let segments=[', 1)[1]
    saved = [numbers(row)[:4] for row in re.findall(r'\[([^\[\]]+)\]', segment_rows.split(']]', 1)[0]+']')]
    if city_lines != saved or len(city_lines) != 8:
        raise ValueError('Alley centerlines differ from the City survey')
    print(f'{len(links)} named alley links, including {len(replaced)} replaced by {len(city_lines)} City links')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('counties', type=Path)
    parser.add_argument('roads', type=Path)
    parser.add_argument('alleys', type=Path)
    args = parser.parse_args()
    check(args.counties, args.roads, args.alleys)
