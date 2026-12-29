"""Check SX calls and the two Blue Willow approaches against pinned local files.

RTC Southern Nevada, August 2026_20261103. Geometry © OpenStreetMap contributors,
ODbL 1.0. No downloads. See docs/WILLOWSX.md.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import file_digest
from math import dist
from pathlib import Path
import re
from zipfile import ZipFile

from check_rio202 import local, seconds
from check_sands import crossing_data
from make_deuce import ARCHIVE, dates, records


# Direction, previous stop, next stop and minimum approach seconds for a hold.
CALLS = {'6506': ('1', '6315', '6507', 81), '6510': ('0', '6509', '6312', 90)}


def offset(lon, lat):
    # Inverse of the shared registration at (-3737.55, 2327.84).
    e, n = local(float(lon), float(lat))
    return e + 13247.316711, n - 3353.069465


def timetable(path):
    with path.open('rb') as data:
        if file_digest(data, 'sha256').hexdigest() != ARCHIVE:
            raise ValueError('expected RTC August 2026_20261103')
    clock = (Path(__file__).resolve().parents[1] / 'src/willowclock.blood').read_text()
    tables = [[int(x) for x in values.replace('i32', '').split(',')]
              for values in re.findall(r'willow_slot\(start,phase,\[([^]]+)\]', clock)]
    if len(tables) != 6:
        raise ValueError('expected three pairs of SX schedules')

    with ZipFile(path) as feed:
        stops = {r['stop_id']: offset(r['stop_lon'], r['stop_lat'])
                 for r in records(feed, 'stops.txt') if r['stop_id'] in CALLS}
        trips = {r['trip_id']: r for r in records(feed, 'trips.txt') if r['route_id'] == '4771'}
        runs = defaultdict(list)
        for row in records(feed, 'stop_times.txt'):
            if row['trip_id'] in trips:
                runs[row['trip_id']].append(row)
        calls = defaultdict(list)
        shapes = {}
        for trip, rows in runs.items():
            rows.sort(key=lambda r: int(r['stop_sequence']))
            for i, row in enumerate(rows):
                stop = row['stop_id']
                if stop not in CALLS:
                    continue
                direction, prior, after, threshold = CALLS[stop]
                if (trips[trip]['direction_id'] != direction or row['timepoint'] != '0' or
                        row['arrival_time'] != row['departure_time'] or not 0 < i < len(rows)-1 or
                        rows[i-1]['stop_id'] != prior or rows[i+1]['stop_id'] != after):
                    raise ValueError(f'changed SX trip {trip}')
                due = seconds(row['arrival_time'])
                slow = due - seconds(rows[i-1]['departure_time']) >= threshold
                calls[trips[trip]['service_id'], stop].append(-due if slow else due)
                shapes[trips[trip]['shape_id']] = direction
        axes = defaultdict(list)
        for r in records(feed, 'shapes.txt'):
            if r['shape_id'] in shapes:
                x, y = offset(r['shape_pt_lon'], r['shape_pt_lat'])
                if abs(x) < 420 and abs(y) < 100:
                    axes[r['shape_id']].append((int(r['shape_pt_sequence']), x, y))
        for shape, direction in shapes.items():
            points = sorted(axes[shape], reverse=direction == '1')
            if (len(points) != 2 or abs(points[0][1]) > 2 or abs(points[1][1]-408) > 2 or
                    any(abs(y) > 2 for _, _, y in points)):
                raise ValueError(f'changed common route axis {shape}')
        services = sorted({key for key, _ in calls})
        active = defaultdict(list)
        for value in dates(feed, {key: i for i, key in enumerate(services)}):
            active[value // 10].append(services[value % 10])

    if len(shapes) != 13 or sum(map(len, calls.values())) != 398:
        raise ValueError('changed SX coverage')
    counts = Counter()
    total = held = order = 0
    for i, (day, ids) in enumerate(sorted(active.items()), 1):
        service, = set(ids).intersection(('1', '2', '3'))
        counts[service] += 1
        order += i * int(service)
        for j, stop in enumerate(CALLS):
            expected = sorted((v for key in ids for v in calls[key, stop]), key=abs)
            if expected != tables[2*(int(service)-1)+j]:
                raise ValueError(f'clock differs at {stop} on {day}')
            total += len(expected)
            held += sum(t < 0 for t in expected)
    if counts != {'1': 249, '2': 58, '3': 57} or order != 97041:
        raise ValueError('unexpected calendar')
    print(f'{len(active)} service days, {total} estimated calls, {held} modelled holds')
    return stops


def survey(path, stops):
    # Five-lane approach, signal, near crossing, exit, far crossing and platform.
    arms = {
        '6506': (1043416344, 2742901828, 12072498204, 903993795, 12072498205, 13124285268),
        '6510': (1043455570, 6006801457, 12072498215, 1041103547, 12072498203, 13124285193),
    }
    ways, pts = crossing_data(path, {v[i] for v in arms.values() for i in (0, 3)},
                              extra=[v[5] for v in arms.values()],
                              project=lambda node: offset(node.location.lon, node.location.lat))
    for stop, (road, light, near, exit_id, far, pole) in arms.items():
        approach, nodes = ways[road]
        beyond, out = ways[exit_id]
        sign = -1 if stop == '6506' else 1
        if (approach['turn:lanes'] != 'left|none|none|none|right' or
                nodes[-3:-1] != [light, near] or out[1] != far or
                beyond['lanes'] != '3' or beyond['placement'] != 'right_of:2' or
                any(t['oneway'] != 'yes' or t['maxspeed'] != '45 mph' for t in [approach, beyond]) or
                pts[light][0]['highway'] != 'traffic_signals' or
                any(pts[node][0]['crossing:markings'] != 'zebra' for node in [near, far])):
            raise ValueError(f'changed carriageway at {stop}')
        if not -20 < sign*pts[light][1][0] < sign*pts[near][1][0] < 0 < sign*pts[far][1][0] < 17:
            raise ValueError(f'check stop-line or far crossing clearance at {stop}')
        tags, pos = pts[pole]
        door = (-56, 12.9) if sign < 0 else (48, -13.448)
        if (tags['ref'] != stop or tags['route_ref'] != 'SX' or
                dist(door, stops[stop]) > 1.1 or dist(door, pos) > 2.8):
            raise ValueError(f'check door placement at {stop}')
        print(f'{stop} door to RTC {dist(door, stops[stop]):.2f} m, to OSM platform {dist(door, pos):.2f} m')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('gtfs', type=Path)
    parser.add_argument('nevada', type=Path)
    args = parser.parse_args()
    survey(args.nevada, timetable(args.gtfs))
