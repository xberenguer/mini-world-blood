"""Check the Route 202 calls at Valley View and Hotel Rio without a network request.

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
    with ZipFile(path) as feed:
        stops = {int(r['stop_id']): local(float(r['stop_lon']), float(r['stop_lat']))
                 for r in records(feed, 'stops.txt') if r['stop_id'] in {'950', '996'}}
        trips = {r['trip_id']: r for r in records(feed, 'trips.txt')
                 if r['route_id'] == '4769' and r['shape_id'] in {'15166', '15167', '15168', '15176'}}
        # Compare each included curb time against its existing six-field clock record.
        clock = (Path(__file__).resolve().parents[1] / 'src/rtc202clock.blood').read_text().replace('i32', '')
        pattern = r'(\d+),(\d+),\d+,\d+,(\d{9}),(\d{5})'
        rows = {trip: (shape, int(begin if shape == '15176' else end))
                for begin, end, trip, shape in re.findall(pattern, clock)}
        if len(rows) != 480 or sum(shape == '15176' for shape, _ in rows.values()) != 238:
            raise ValueError('unexpected RTC 202 clock')
        seen = set()
        for call in records(feed, 'stop_times.txt'):
            trip = call['trip_id']
            if trip not in rows or call['stop_id'] not in {'950', '996'}:
                continue
            shape, at = rows[trip]
            if (trip in seen or trips[trip]['shape_id'] != shape
                    or (call['stop_id'] == '950') != (shape == '15176')
                    or call['timepoint'] != '0' or call['arrival_time'] != call['departure_time']
                    or seconds(call['departure_time']) != at):
                raise ValueError(f'unexpected curb time for {trip}')
            seen.add(trip)
        if seen != rows.keys():
            raise ValueError('missing RTC 202 call')
        print('Checked 238 westbound and 242 eastbound trip templates')
    return stops


def survey(pbf, gtfs):
    stops = timetable(gtfs)
    ways, nodes = crossing_data(pbf, {r[1] for r in CURBS}, extra={r[4] for r in CURBS},
                                project=lambda n: local(n.lon, n.lat))
    for stop, road, a, b, platform, right, slope in CURBS:
        tags, refs = ways[road]
        shelter, (x, y) = nodes[platform]
        if (tags.get('lanes') != '4' or tags.get('oneway') != 'yes'
                or tags.get('placement') != 'middle_of:2' or refs.index(b) != refs.index(a) + 1
                or shelter.get('ref') != str(stop) or shelter.get('shelter') != 'yes'
                or shelter.get('route_ref') != '202' or (stop == 996 and nodes[a][0].get('ref') != '996')):
            raise ValueError(f'unexpected geometry for {stop}')
        e, n = nodes[a][1]
        dx, dy = nodes[b][1][0] - e, nodes[b][1][1] - n
        length = hypot(dx, dy)
        dx, dy = dx / length, dy / length
        station = (x - e) * dx + (y - n) * dy if stop == 950 else 0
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
