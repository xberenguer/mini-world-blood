"""Check the four illustrated Route 202 curbs on Flamingo without a network request.

Geometry © OpenStreetMap contributors, ODbL 1.0. Timetable by RTC Southern Nevada.
"""
from argparse import ArgumentParser
from hashlib import file_digest
from math import hypot
from pathlib import Path
import re
from zipfile import ZipFile

from check_sands import crossing_data
from make_deuce import ARCHIVE, records


# Stop, road, two consecutive road nodes, platform, right offset and change per metre.
CURBS = (
    (950, 823876709, 13179721376, 137525924, 13081249105, 5.95, -0.07),
    (957, 157020536, 14275902148, 1306193449, 3331474790, 3.40, 0.0),
    (958, 1021864476, 13060798867, 5511138191, 4420815062, 3.65, 0.0),
    (996, 600282823, 14165046629, 1690208578, 13081249103, 5.40, 0.01),
)


def local(lon, lat):
    return (lon + 115.1728) * 90000, (lat - 36.1142) * 111000


def screen(e, n):
    return 830.8245 + 0.277079 * e - 0.267761 * n, 513.8031 - 0.186376 * e - 0.195327 * n


def seconds(clock):
    h, m, s = map(int, clock.split(':'))
    return 3600 * h + 60 * m + s


def timetable(path):
    with path.open('rb') as data:
        if file_digest(data, 'sha256').hexdigest() != ARCHIVE:
            raise ValueError('expected RTC August 2026_20261103')
    station_ids = {str(stop) for stop, *_ in CURBS}
    with ZipFile(path) as feed:
        stops = {int(r['stop_id']): local(float(r['stop_lon']), float(r['stop_lat']))
                 for r in records(feed, 'stops.txt') if r['stop_id'] in station_ids}
        trips = {r['trip_id']: r for r in records(feed, 'trips.txt')
                 if r['route_id'] == '4769' and r['shape_id'] in {'15166', '15167', '15168', '15176'}}
        # Compare each included curb time against its existing six-field clock record.
        clock = (Path(__file__).resolve().parents[1] / 'src/rtc202clock.blood').read_text().replace('i32', '')
        pattern = r'(\d+),(\d+),\d+,\d+,(\d{9}),(\d{5})'
        # At Las Vegas Boulevard the leg duration identifies the exact
        # offset. A span of 103 s occurs in both directions.
        source = (Path(__file__).resolve().parents[1] / 'src/rtc202strip.blood').read_text()
        offsets = {(int(dt) < 0, int(span)): int(dt)
                   for span, dt in re.findall(r'if span==(\d+) \{return (-?\d+)\}', source)}
        expected = {}
        for begin, end, trip, shape in re.findall(pattern, clock):
            west = shape == '15176'
            at = int(begin if west else end)
            central = at + offsets[west, int(end) - int(begin)]
            if trips[trip]['shape_id'] != shape or central % 60:
                raise ValueError(f'unexpected trip or timepoint for {trip}')
            expected[trip, '950' if west else '996'] = at, '0'
            expected[trip, '958' if west else '957'] = central, '1'
        if len(expected) != 960 or sum(stop == '958' for _, stop in expected) != 238:
            raise ValueError('unexpected RTC 202 clock')
        templates = {trip for trip, _ in expected}
        for call in records(feed, 'stop_times.txt'):
            trip, stop = call['trip_id'], call['stop_id']
            if trip not in templates or stop not in station_ids:
                continue
            observed = seconds(call['departure_time']), call['timepoint']
            if (expected.pop((trip, stop), None) != observed
                    or call['arrival_time'] != call['departure_time']):
                raise ValueError(f'unexpected curb time for {trip} at {stop}')
        if expected:
            raise ValueError('missing RTC 202 call')
        print('Checked two calls on each of 238 westbound and 242 eastbound trip templates')
    return stops


def survey(pbf, gtfs):
    stops = timetable(gtfs)
    ways, nodes = crossing_data(pbf, {r[1] for r in CURBS}, extra={r[4] for r in CURBS},
                                project=lambda n: local(n.lon, n.lat))
    for stop, road, a, b, platform, right, slope in CURBS:
        tags, refs = ways[road]
        shelter, (x, y) = nodes[platform]
        lanes = '3' if stop in (957, 958) else '4'
        placement = None if stop == 958 else 'middle_of:2'
        if (tags.get('lanes') != lanes or tags.get('oneway') != 'yes'
                or tags.get('placement') != placement or refs.index(b) != refs.index(a) + 1
                or shelter.get('ref') != str(stop) or shelter.get('shelter') != 'yes'
                or '202' not in shelter.get('route_ref', '').split(';')
                or (stop in (957, 996) and nodes[a][0].get('ref') != str(stop))):
            raise ValueError(f'unexpected geometry for {stop}')
        e, n = nodes[a][1]
        dx, dy = nodes[b][1][0] - e, nodes[b][1][1] - n
        length = hypot(dx, dy)
        dx, dy = dx / length, dy / length
        cx, cy = stops[stop] if stop == 958 else (x, y)
        station = (cx - e) * dx + (cy - n) * dy if stop in (950, 958) else 0
        if not 0 <= station < length:
            raise ValueError('outside road edge')
        p, q = screen(e + station * dx + right * dy, n + station * dy - right * dx)
        u, v = screen(dx + slope * dy, dy - slope * dx)
        distance = hypot(stops[stop][0] - x, stops[stop][1] - y)
        print(f'{stop} · RTC to platform {distance:.2f} m · curb at {p:.9f}, {q:.9f} · '
              f'per m {u - 830.8245:.9f}, {v - 513.8031:.9f}')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('gtfs', type=Path)
    args = parser.parse_args()
    survey(args.pbf, args.gtfs)
