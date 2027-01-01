"""Reproduce the two Sunset Road admission tables offline with pdftotext.

Use the approved VUC1 and both NDOT 0031572 PDFs, newest first. The 2025
report is served under HourlyTrina/2023. No map or report is written.
"""
import re
import struct
import subprocess
import sys
from argparse import ArgumentParser
from datetime import date, timedelta
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_outer_pack import KNOT, WEEK, crc32c, need
from outer_curves import ground
from outer_pack import per_week

CITY = 'ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af'
LATEST = 'db31a2f257fd61bb2a53507f9ba44c1c26ab5ffc32b789cd7cc492302805f73d'
EARLIER = '4c6867b7eb13e97c15466fbf5acb6f523050b81fcd1ddc3a2cc55be043bf80ad'
# West, east. TRINA 2025 daily volume 28,200 across four tagged lanes.
# Keep one of two positions per direction. 17 departures in the shortest
# reserved 32.3 s window at 1.9 s spacing per 95 s cycle (see roadgates).
BUDGET = 7 * 28200 // 2
LIMIT = 17 * 3600 // 95
SOURCE = Path(__file__).resolve().parents[2] / 'src' / 'measuredsunset.blood'


def pinned(path, digest):
    with path.open('rb') as f:
        data = f.read((1 << 20) + 1)
    need(sha256(data).hexdigest() == digest, 'unexpected survey or report edition')
    return data


def report(pdf, start, first_hour):
    """Read two Sunday-first sheets spanning exactly seven days."""
    proc = subprocess.run(['pdftotext', '-layout', '-', '-'], input=pdf,
                          stdout=subprocess.PIPE, check=True)
    pages = [p for p in proc.stdout.decode().split('\f') if p.strip()]
    need(len(pages) == 2, 'expected both sheets')
    stop = start + timedelta(days=7)
    first = (start.weekday() + 1) % 7
    week = {}
    for page, text in enumerate(pages):
        flat = ' '.join(text.split())
        need('0031572,Sunset Rd' in flat and '360ft E of Polaris Ave' in flat and
             f'{start:%m/%d/%Y} through {stop:%m/%d/%Y}' in flat, 'wrong station or dates')
        need('Road W E ' * 7 in flat, 'unexpected directions')
        if start.year == 2025:
            need('ROAD AADT 28,176 W AADT 15,329 E AADT 12,847' in flat, 'wrong annual split')
        days = range(first + 1) if page else range(first, 7)
        totals = {d: [0, 0, 0] for d in days}
        for row in text.splitlines():
            if not re.match(r'^\s*\d\d:00\s', row):
                continue
            stamp, *cells = row.replace(',', '').split()
            hour = int(stamp[:2])
            columns = [d for d in days if d != first or (hour < first_hour) == bool(page)]
            need(0 <= hour < 24 and len(cells) == 3 * len(columns), 'missing or shifted cell')
            for i, day in enumerate(columns):
                road, west, east = map(int, cells[3*i:3*i+3])
                key = 24 * day + hour
                need(road == west + east and key not in week, 'bad hourly sum or duplicate')
                week[key] = west, east
                for j, value in enumerate((road, west, east)):
                    totals[day][j] += value
        expected = next(row.split()[1:] for row in text.replace(',', '').splitlines()
                        if row.strip().startswith('Total '))
        need(list(map(int, expected)) == [n for d in days for n in totals[d]], 'bad date total')
    need(len(week) == 168, 'incomplete station week')
    return tuple(zip(*(week[i] for i in range(168))))


def routes(raw):
    """Check the sign and location of both packed free-flow anchors."""
    station = complex((-115.18442 + 115.1728) * 90000, (36.07132 - 36.1142) * 111000)
    for i, key, signature, sign in [(79, 1649471478, 0xafeca79e, -1),
                                    (62, 1234888272, 0xd5b86941, 1)]:
        first, marks, week, route, at = struct.unpack_from('<5I', raw, 96 + 48*i + 16)
        need(route == key and crc32c(raw[week:week+336]) == signature, 'wrong analogue')
        line = list(KNOT.iter_unpack(raw[first:marks]))
        a, b = next((p, q) for p, q in pairwise(line) if p[2] <= at < q[2])
        p, q = (ground((x/64 - 830.8245, y/64 - 513.8031)) for x, y, *_ in (a, b))
        pos = p + (q - p) * ((at - a[2]) / (b[2] - a[2]))
        need(sign * (q-p).real > 0.95 * abs(q-p) and abs(pos-station) < 10, 'wrong cut')
        yield WEEK.unpack_from(raw, week)


def schedule(primary, older, annual):
    target = round(BUDGET * annual / 28176)
    recent = per_week(target, primary)
    previous = per_week(target, older)
    # Saturday 4 October 2025 had a nearby stadium show and a 23:00 surge.
    # Guard the parking-open hour through the following midnight hour.
    # A local October 2022 comparison may only lower these eight slots.
    return tuple(min(n, LIMIT, previous[i] if i == 0 or i >= 161 else n)
                 for i, n in enumerate(recent))


def main():
    ap = ArgumentParser(description=__doc__)
    for name in ('city', 'pdf2025', 'pdf2022'):
        ap.add_argument(name, type=Path)
    ap.add_argument('--emit', action='store_true', help='print Blood constants instead of comparing')
    args = ap.parse_args()
    original = tuple(routes(pinned(args.city, CITY)))
    latest = report(pinned(args.pdf2025, LATEST), date(2025, 9, 29), 8)
    earlier = report(pinned(args.pdf2022, EARLIER), date(2022, 10, 18), 6)
    need(tuple(map(sum, latest)) == (108705, 91095) and
         tuple(map(sum, earlier)) == (104512, 79631), 'wrong direction or week')
    need(sum(map(sum, original)) == BUDGET, 'unexpected through budget')
    for side, name in enumerate(('WEST', 'EAST')):
        values = schedule(latest[side], earlier[side], (15329, 12847)[side])
        need(0 < min(values) <= max(values) <= LIMIT, 'out of bounds')
        title = f'const MEASURED_{name}:[u16;168]=['
        if args.emit:
            print(title)
            for i in range(0, 168, 24):
                print('    ' + ','.join(map(str, values[i:i+24])) + (',' if i < 144 else ''))
            print(']')
        else:
            body = SOURCE.read_text(encoding='utf8').split(title)[1].split(']')[0]
            need(tuple(map(int, body.split(','))) == values, 'stale Blood table')
            print(name, sum(original[side]), '->', sum(values), 'peak', max(values),
                  'CRC32C', f'{crc32c(WEEK.pack(*values)):08x}')


if __name__ == '__main__':
    main()
