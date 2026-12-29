"""Reproduce the Flamingo through track, ramp walks and distinct I-15 signal locations.

Geometry © OpenStreetMap contributors, ODbL 1.0. See docs/FLAMINGORAMPS.md.
"""
from argparse import ArgumentParser
from math import hypot
from pathlib import Path

from check_sands import crossing_data
from valley_roads import Q


# Walk, roadway, shared crossing node. Keep the islands between legs.
WALKS = (
    (1436311008, 27831420, 3008573839),
    (1436311010, 1024142094, 3008554658),
    (1436311012, 27831419, 3008554659),
    (1436311013, 27831425, 305572651),
    (1436311015, 843128990, 3008577934),
)


# Eastbound order. The two left turn lanes at the I-15 bridge mean
# that the middle through lane there is the fourth from the left.
EAST = (
    157019815, 27831414, 1021066402, 27831408, 1003877693, 27831407, 1428896521,
    1003521151, 27831412, 27831405, 1024142094, 108132905, 1426772140, 27831417,
)


def east_track(ways, points):
    print('Eastbound axis nodes on the bend, x y in source samples')
    last = None
    for road in EAST:
        tags, refs = ways[road]
        left = road in (27831412, 27831405)
        if (tags.get('name') != 'West Flamingo Road' or tags.get('oneway') != 'yes'
                or (last and refs[0] != last)
                or tags.get('placement') != ('middle_of:4' if left else 'middle_of:2')
                or (left and tags.get('turn:lanes') != 'left|left|||')):
            raise ValueError(f'unexpected through lane on way {road}')
        last = refs[-1]
        for node in refs[:-1]:
            x, y = points[node][1]
            if 552 * Q <= x < 689 * Q:
                print(f'{node} {x/Q:.3f} {y/Q:.3f}')


def survey(pbf):
    ids = {way for walk, road, _ in WALKS for way in (walk, road)}
    ways, points = crossing_data(pbf, ids | set(EAST) | {674621866})
    east_track(ways, points)
    # Follow each approach up to its junction with the same ramp.
    ramp = ways[674621866]
    if (ramp[0].get('highway') != 'motorway_link' or ramp[0].get('junction:ref') != '38'
            or ramp[1] != [13253239292, 13253239293]
            or ways[27831405][1] != [305572635, 13253239292]
            or ways[27831412][0].get('bridge') != 'yes'):
        raise ValueError('unexpected exit 38 or bridge geometry')
    for road, signal, last, lanes in ((27831412, 259857186, 305572635, '5'),
                                      (27831419, 1690217833, 13253239293, '3')):
        tags, refs = ways[road]
        lamp, (x, y) = points[signal]
        if (tags.get('name') != 'West Flamingo Road' or tags.get('oneway') != 'yes'
                or tags.get('lanes') != lanes or refs[1] != signal or refs[-1] != last
                or lamp.get('highway') != 'traffic_signals' or lamp.get('traffic_signals') != 'traffic_lights'):
            raise ValueError(f'unexpected through signal on {road}')
        print(f'{road} · {lanes} lanes · signal {signal} at {x/Q:.2f}, {y/Q:.2f}')
    if ways[27831425][1][0] != 5851475572 or points[5851475572][0].get('traffic_signals') != 'ramp_meter':
        raise ValueError('recheck the separate ramp meter')
    print('Walk origin relative to (645,622), unit vector and length in 1/256 samples')
    for walk, road, shared in WALKS:
        tags, refs = ways[walk]
        if (tags.get('footway') != 'crossing' or tags.get('crossing:markings') != 'zebra'
                or tags.get('crossing:signals') != 'yes' or len(refs) != 3
                or refs[1] != shared or shared not in ways[road][1]):
            raise ValueError(f'unexpected walk {walk}')
        (x, y), (u, v), (a, b) = (points[ref][1] for ref in refs)
        length = hypot(a - x, b - y)
        if abs((u - x)*(b - y) - (v - y)*(a - x)) > 0.4 * Q * length:
            raise ValueError(f'walk {walk} needs another segment')
        print(walk, round(256 * (x/Q - 645)), round(256 * (y/Q - 622)),
              round(256 * (a-x) / length), round(256 * (b-y) / length), round(256 * length/Q))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    survey(parser.parse_args().pbf)
