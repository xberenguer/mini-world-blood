"""Prepare private old-city pole positions from the two reviewed local inputs.

Requires Python 3.11+ and pyosmium. No retrieval, image data or runtime dependency.
City of Las Vegas and © OpenStreetMap contributors. See docs/CITYNIGHT.md.
"""
import argparse
from collections import Counter
import hashlib
from itertools import chain
from pathlib import Path
import struct

import osmium

import lamp_source as ls

PBF = '9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25'
PACK = '98706a4d2dadbef4f80a8630c65e4807f834f0c3351a62d95d60c2e7684eb3d2'
LEFT, TOP, RIGHT, BOTTOM = ls.CITY
# Include neighbours beyond the cut when rejecting ambiguous matches. Hold
# the last six samples inside the city so no pool needs a regional receiver.
EXTENT = (LEFT-16, TOP-16, RIGHT+16, BOTTOM+16)
INTERIOR = (LEFT+6, TOP+6, RIGHT-6, BOTTOM-6)
RANK = {'motorway': 7, 'trunk': 6, 'primary': 5, 'secondary': 4, 'tertiary': 3}


def decision(p):
    """The existing reviewed road gate with old-city ownership instead."""
    if not ls.inside(p.x, p.y, INTERIOR):
        return 'margin'
    if p.why:
        return p.why
    if p.close:
        return 'near_record'
    if p.blocked:
        return 'near_control'
    a = p.best
    if not a:
        return 'beyond_24m'
    _, _, width, _, reason, _, _ = a.info
    if reason:
        return reason
    if a.fraction in (0, 1):
        return 'vertex'
    if p.second-a.distance < 3:
        return 'ambiguous'
    if p.on_road or a.distance < max(2, width/2):
        return 'inside_road'
    return 'far' if a.distance > min(17, width/2+6) else 'accept'


def overlaps(points):
    # Never drop a long segment just because neither end is in the city.
    l, t, r, b = EXTENT
    return not (all(x < l*ls.Q for _, x, y in points) or
                all(x >= r*ls.Q for _, x, y in points) or
                all(y < t*ls.Q for _, x, y in points) or
                all(y >= b*ls.Q for _, x, y in points))


def graph(pbf, nodes):
    with pbf.open('rb') as f:
        ls.require(hashlib.file_digest(f, 'sha256').hexdigest() == PBF, 'Unexpected Nevada PBF')
    reader = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY,
                                  thread_pool=osmium.io.ThreadPool(1))
    ls.require(reader.header.get('osmosis_replication_timestamp') == '2026-12-26T21:21:21Z',
               'Unexpected Nevada edition')
    reader.with_locations('sparse_mem_array').with_filter(
        osmium.filter.KeyFilter('highway', 'barrier', 'railway', *ls.ACCESS))
    for o in reader:
        if o.is_node():
            if o.location.valid():
                x, y = ls.project(o.lon, o.lat)
                if ls.inside(x, y, EXTENT):
                    nodes.append((o.id, x, y, dict(o.tags)))
            continue
        h = o.tags.get('highway')
        if not h or len(o.nodes) < 2:
            continue
        points = [(n.ref, *ls.project(n.lon, n.lat)) for n in o.nodes]
        if not overlaps(points):
            continue
        # Even service roads, paths and other ineligible competitors can
        # veto a position. Treat indoor and area ways as structure holds.
        tags = dict(o.tags)
        if (tags.get('area', 'no') not in ls.OFF or tags.get('indoor', 'no') not in ls.OFF or
                tags.get('location', 'surface') != 'surface'):
            tags['covered'] = 'yes'
        yield o.id, RANK.get(h, 2 if h.endswith('_link') else 1), tags, points


def prepare(snapshot, pbf):
    items = []
    for a, g in ls.inventory(snapshot, ls.REVIEWED):
        if not g:
            continue
        x, y = ls.project(g['x'], g['y'])
        if ls.inside(x, y, EXTENT):
            items.append(ls.Lamp(a['OBJECTID'], x, y, a['JDICTION'], ls.eligibility(a)))
    # The pinned PBF has all control nodes before its first matching way.
    nodes = []
    ways = graph(pbf, nodes)
    first = next(ways)
    count = len(nodes)
    ls.match(items, nodes, chain([first], ways))
    ls.require(len(nodes) == count, 'Expected nodes before ways')
    accept = sorted((p for p in items if decision(p) == 'accept'), key=lambda p: (p.y, p.x))
    data = struct.pack('<4sIII', b'CLP1', 1798320081, 20261228, len(accept))
    data += b''.join(struct.pack('<II', p.x-LEFT*ls.Q, p.y-TOP*ls.Q) for p in accept)
    ls.require(hashlib.sha256(data).hexdigest() == PACK, 'Old-city positions differ from reviewed set')
    print(Counter(decision(p) for p in items))
    print(Counter(p.jurisdiction for p in accept), Counter(p.best.info[1] for p in accept))
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    payload = prepare(args.snapshot, args.pbf)
    with args.output.open('xb') as dest:
        dest.write(payload)
