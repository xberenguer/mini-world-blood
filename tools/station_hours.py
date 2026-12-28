"""Read the 2025 TMAS lane-day extract and the two-day NDOT short report."""
from array import array
from collections import defaultdict
import csv
from datetime import date, timedelta
import json
import math
import re

DATES = [date(2025, 1, 1) + timedelta(days=i) for i in range(365)]
DOW = [d.isoweekday() % 7 for d in DATES]
DIR = {1:'N', 3:'E', 5:'S', 7:'W'}
EMPTY = 65535
HEADER = ('record_type state_code f_system station_id travel_dir travel_lane year_record '
          'month_record day_record day_of_week restrictions').split() + [
              f'hour_{h:02d}' for h in range(24)]


def features(path, key, width):
    obj = json.loads(path.read_text(encoding='utf8'))
    if obj.get('exceededTransferLimit'):
        raise ValueError('truncated point export')
    rows = {}
    for f in obj['features']:
        a = f['attributes']
        sid = str(a[key]).zfill(width)
        if not sid.isdigit() or len(sid) != width or sid in rows:
            raise ValueError('invalid or ambiguous counter ID')
        rows[sid] = a
    return rows


def hourly(path, stations):
    banks = defaultdict(dict)
    systems = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        if next(rows, []) != HEADER:
            raise ValueError('unexpected lane-day header')
        for r in rows:
            if (len(r) != len(HEADER) or r[:2] != ['3','32'] or r[6] != '2025'
                    or r[10].lower() not in ('nan','')):
                raise ValueError('expected unrestricted Nevada 2025 volume extract')
            sid = r[3].zfill(6)
            if sid not in stations or systems.setdefault(sid, r[2]) != r[2]:
                raise ValueError('unmatched station or changed system')
            d = (date(2025, int(r[7]), int(r[8])) - DATES[0]).days
            direction, lane = map(int, r[4:6])
            if not (direction in DIR and 1 <= lane <= 9 and DOW[d]+1 == int(r[9])):
                raise ValueError('unexpected heading, lane or weekday')
            code = direction*10 + lane
            if code not in banks[sid]:
                banks[sid][code] = array('H', [EMPTY])*8760
            stream = banks[sid][code]
            values = array('H', map(int, r[11:]))
            if stream[d*24] != EMPTY or EMPTY in values:
                raise ValueError('duplicate or invalid lane-day')
            stream[d*24:d*24+24] = values
    if set(banks) != set(stations):
        raise ValueError('station coverage mismatch')
    return banks


def summarize(bank, codes, days):
    n = [sum(DOW[d] == w for d in days) for w in range(7)]
    labels = set()
    if len(days) < 300 or min(n) < 40 or len({DATES[d].month for d in days}) < 12:
        labels.add('thin')
    lanes = defaultdict(list)
    for code in codes:
        dest = lanes[DIR[code//10]]
        if code % 10 != len(dest)+1:
            labels.add('lane_gap')
        totals = [0]*168
        zero = peak = 0
        for d in days:
            values = bank[code][24*d:24*d+24]
            z = values.count(0)
            if z >= 8:
                labels.add('zero8')
            if z == 24:
                labels.add('empty_lane_day')
            zero += z
            peak = max(peak, max(values))
            i = DOW[d]*24
            for h, v in enumerate(values):
                totals[i+h] += v
        if zero > 0.05*len(days)*24:
            labels.add('many_zeros')
        if peak > 2400:
            labels.add('spike')
        if peak > 1500:
            labels.add('over1500')
        if any(t > 1500*n[j//24] for j, t in enumerate(totals)):
            labels.add('mean_gt1500')
        dest.append(totals)
    return n, lanes, labels


def profile(bank, point, route, near, offset, direct):
    # Keep only simultaneous lane vectors. Missing lanes are never observations of zero.
    layouts = defaultdict(list)
    ordered = sorted(bank)
    for d in range(365):
        codes = tuple(k for k in ordered if bank[k][24*d] != EMPTY)
        if codes:
            layouts[codes].append(d)
    if not layouts or near or offset > 10000:
        return
    codes = max(layouts, key=lambda k: len(layouts[k]))
    days = layouts[codes]
    n, lanes, flags = summarize(bank, codes, days)
    if set(lanes) not in ({'N','S'}, {'E','W'}):
        return
    # Two busy urban freeway layouts are usable for timing shape only.
    busy = (point['functional_class'] == '1U' and route in ('IR15','IR215')
            and offset <= 300 and all(len(v) == 5 for v in lanes.values()))
    if direct and (offset > 300 or set(lanes) != {'N','S'} or
                   any(len(v) != 3 for v in lanes.values())):
        return
    allowed = {'over1500'}
    if direct:
        allowed.add('zero8')
    if busy:
        allowed.add('mean_gt1500')
    if flags - allowed:
        return
    if len(layouts) > 1:
        # One incomplete day on a busy freeway, excluded from every mean.
        if not busy or len(days) != 364 or len(layouts) != 2:
            return
        other = next(k for k in layouts if k != codes)
        if not set(other) < set(codes):
            return
        flags.update(('layout_change','fragment','subset_layout'))
        flags.update(summarize(bank, other, layouts[other])[2])
    observed = {d for ds in layouts.values() for d in ds}
    if len(observed) < 365:
        flags.add('gaps')
    if 67 in observed:
        flags.add('spring_fixed24')
    if 305 in observed:
        flags.add('fall_fixed24')
    if offset > 300:
        flags.add('analogue_location_uncertain')
    den = math.lcm(*n)
    dirs = {}
    for h, vectors in lanes.items():
        rows = vectors if direct else [list(map(sum, zip(*vectors)))]
        dirs[h] = [[v*(den//n[i//24]) for i,v in enumerate(row)] for row in rows]
    return dict(lat=point['latitude'], lon=point['longitude'], category=point['functional_class'],
                days=len(days), n=n, flags=sorted(flags), denominator=den, directions=dirs,
                week=sum(sum(row) for rows in dirs.values() for row in rows))


def distance(p, lat, lon):
    return math.hypot((p['latitude']-lat)*111000, (p['longitude']-lon)*90000)


def donors(points, volumes, ndot, freeway):
    pts = features(points, 'Station_Id', 6)
    banks = hourly(volumes, {k for k,p in pts.items() if p['state'] == 'NV'})
    pool = {}
    for k, bank in banks.items():
        p = pts[k]
        near = any(j != k and distance(p,q['latitude'],q['longitude']) < 100
                   for j,q in pts.items())
        a = ndot.get(k.zfill(7))
        route = a['ROUTE_NAME'] if a and a['StationType'] == 'Permanent' else None
        offset = distance(p,a['LAT_DECIMAL'],a['LON_DECIMAL']) if a else 0
        result = profile(bank, p, route, near, offset, k.zfill(7) == freeway)
        if result:
            pool[k] = result
    return pool


def short(text, station):
    if (station+',Las Vegas Blvd' not in text or '04/15/2025 through 04/16/2025' not in text
            or not re.search(r'(Road\s+S\s+N\s+){7}', text)):
        raise ValueError('unexpected short report, period or direction order')
    rows = [s.split() for s in text.splitlines() if re.match(r'^\s*\d\d:00\s+',s)]
    if [r[0] for r in rows] != [f'{h:02d}:00' for h in range(24)]:
        raise ValueError('expected all 24 hours in order')
    values = [list(map(int,r[1:])) for r in rows]
    if any(len(r) != 6 or min(r) < 0 or r[0] != r[1]+r[2] or r[3] != r[4]+r[5] for r in values):
        raise ValueError('invalid directional totals')
    totals = [s.split()[1:] for s in text.replace(',','').splitlines() if s.strip().startswith('Total ')]
    if len(totals) != 1 or list(map(int,totals[0])) != list(map(sum,zip(*values))):
        raise ValueError('short report daily total mismatch')
    dirs = {h:[[r[k]+r[k+3] for r in values]*7] for h,k in [('S',1),('N',2)]}
    return dict(directions=dirs, week=sum(sum(v[0]) for v in dirs.values()),
                flags=['location mismatch','two weekdays repeated'], days=2)
