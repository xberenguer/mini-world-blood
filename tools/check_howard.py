"""Reproduce the East Flamingo station and crossing coordinates in howard.blood.

Geometry © OpenStreetMap contributors, ODbL 1.0. See docs/HOWARD.md.
"""
from argparse import ArgumentParser
from math import hypot
from pathlib import Path

from check_sands import crossing_data
from valley_roads import Q


# Road, lane count, incoming signal, shared walk node, junction, zebra way.
ARMS = (
    (1021902194, 6, 6548334185, 13179723396, 13478307519, 1433970527),
    (1022205721, 5, 13478307515, 13179723399, 13478307521, 1433970524),
    (1055647322, 4, 13478307514, 13178102093, 13478307520, 1433970522),
    (272840855, 4, 13478307518, 13178102065, 13478307522, 1433970526),
)


def survey(path):
    ways, points = crossing_data(path, {way for arm in ARMS for way in (arm[0], arm[-1])})
    nodes = []
    walks = []
    for road, lanes, signal, shared, junction, crossing in ARMS:
        tags, line = ways[road]
        light, _ = points[signal]
        if (tags.get('oneway') != 'yes' or tags.get('lanes') != str(lanes)
                or line[-3:] != [signal, shared, junction] or light.get('highway') != 'traffic_signals'
                or light.get('traffic_signals:direction') != 'forward'):
            raise ValueError(f'unexpected signal order on {road}')
        walk, refs = ways[crossing]
        if (walk.get('footway') != 'crossing' or walk.get('crossing:markings') != 'zebra'
                or walk.get('crossing:signals') != 'yes' or shared not in refs):
            raise ValueError(f'unexpected crossing {crossing}')
        nodes.append(points[junction][1])
        walks.append((points[refs[0]][1], points[refs[-1]][1]))
    x, y = (sum(axis) / (Q * len(nodes)) for axis in zip(*nodes))
    if (round(x * 2), round(y * 2)) != (2335, 559):
        raise ValueError('station moved')
    print(f'Junction {x:.2f}, {y:.2f} in source samples')
    print('Zebra origin relative to (1167,279), unit vector and length in 1/256 samples')
    for (a, b), (c, d) in walks:
        length = hypot(c - a, d - b)
        print(round(256 * (a / Q - 1167)), round(256 * (b / Q - 279)),
              round(256 * (c - a) / length), round(256 * (d - b) / length),
              round(256 * length / Q))


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('pbf', type=Path)
    survey(args.parse_args().pbf)
