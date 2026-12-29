"""Check the four signal approaches and three bridge spans in the pinned Nevada survey.

Geometry © OpenStreetMap contributors, ODbL 1.0. See docs/SANDS.md.
"""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path

import osmium

from valley_roads import Q, SHA, xy


# In the same order as sands_arm. Each signal lies on the approach
# immediately before the junction. The missing northbound turn tag is
# intentional. It is not evidence for prohibiting a turn.
ARMS = (
    (1030272602, 13060955054, 6, 'left|left|none|none|none|none', (93, 238)),
    (1197093736, 13060955053, 4, None, (-96, -237)),
    (674621857, 13060955055, 5, 'left|left|||', (220, -132)),
    (1101647967, 13060955056, 7, 'left|left|none|none|none|none|right', (-238, 95)),
)
SPANS = {111380640: (570, 183), 155133287: (562, 224), 155133670: (607, 198)}


def crossing_data(path, ids, *, extra=(), project=xy):
    with path.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != SHA:
            raise ValueError('expected the 2026-12-26 Nevada extract')

    def read(kind, ids):
        objects = osmium.FileProcessor(path, kind, thread_pool=osmium.io.ThreadPool(1))
        return objects.with_filter(osmium.filter.IdFilter(list(ids)))

    ways = {w.id: (dict(w.tags), [n.ref for n in w.nodes]) for w in read(osmium.osm.WAY, ids)}
    refs = {ref for _, names in ways.values() for ref in names}.union(extra)
    points = {n.id: (dict(n.tags), project(n)) for n in read(osmium.osm.NODE, refs)}
    return ways, points


def survey(path):
    ways, points = crossing_data(path, set(SPANS) | {road for road, *_ in ARMS})
    for road, signal, count, turns, (dx, dy) in ARMS:
        tags, line = ways[road]
        light, (x, y) = points[signal]
        if (tags.get('oneway') != 'yes' or tags.get('lanes') != str(count) or
                tags.get('turn:lanes') != turns or line[-2] != signal or
                light.get('highway') != 'traffic_signals' or
                light.get('traffic_signals:direction') != 'forward'):
            raise ValueError(f'changed approach {road}')
        x1, y1 = points[line[-1]][1]
        if dx * (x1 - x) + dy * (y1 - y) <= 0 or (x - 582*Q)**2 + (y - 209*Q)**2 > (12*Q)**2:
            raise ValueError(f'wrong direction or junction for signal {signal}')
        print(f'{tags["name"]} {signal} at {x/Q:.2f}, {y/Q:.2f} · {count} lanes')
    for way, (x, y) in SPANS.items():
        tags, line = ways[way]
        if tags.get('highway') != 'footway' or tags.get('bridge') != 'yes' or tags.get('layer') not in ('1', '2'):
            raise ValueError(f'missing pedestrian bridge {way}')
        xs, ys = zip(*(points[ref][1] for ref in line))
        if not (min(xs) <= x*Q <= max(xs) and min(ys) <= y*Q <= max(ys)):
            raise ValueError(f'unexpected span bounds {way}')
        print(f'Footbridge {way} · layer {tags["layer"]}')


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('pbf', type=Path)
    survey(args.parse_args().pbf)
