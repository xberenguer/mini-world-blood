"""Offline 2025 station demand preparation. Private inputs and output stay outside Git."""
import argparse
from collections import Counter
import gzip
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path

from regional_demand import Demand
import station_fit
import station_hours

EXPECTED = {'sloan_lane_means': 1, 'short_week_simulation': 1,
            'tmas_analogue_simulation': 136, 'hold': 520}
REFERENCE = '1bf4f158426357cf09f7622fe226c0ff72cba8d2321cf8613d2c608a7db46e60'


def identify(ndot):
    def unique(route, clue, permanent=False):
        found = [k for k,a in ndot.items()
                 if a['ROUTE_NAME'] == route and clue in (a['LOCATION_D'] or '')
                 and (not permanent or a['StationType'] == 'Permanent')]
        if len(found) != 1:
            raise ValueError('missing or ambiguous Sloan reference')
        return found[0]
    return unique('IR15', 'Sloan Intch', True), unique('Las Vegas Blvd', 'Sloan Rd')


def headings(dirs, edges, route):
    ns = 'N' in dirs
    if route in ('IR15','IR11','US93','US95','IR515, US95') and not ns:
        return
    if route in ('IR215','CC215') and ns:
        return
    bound = .40 if route in ('IR15','IR11','US93','US95','IR515, US95','IR215','CC215') else .75
    v = [a['dn' if ns else 'de'] for a in edges]
    if min(map(abs,v)) < bound or v[0]*v[1] >= 0:
        return
    return [('N' if z > 0 else 'S') if ns else ('E' if z > 0 else 'W') for z in v]


def suitable(rank, route, pair, source, parent):
    cat = source['category']
    if rank == 7:
        return (pair and cat in ('1R','1U') and route in ('IR15','IR11','IR215')
                and parent.get('ROUTE_NAME') == route and parent.get('StationType') == 'Permanent')
    if rank in (5,6):
        return cat in ('3U','3R')
    if rank == 4:
        return cat in (('3U','3R') if pair else ('3U','5R'))
    return rank == 3 and not pair and cat == '5R'


def candidates(counter, edges, pair, pool, ndot, special):
    freeway, boulevard = special
    sid, a = counter.id, counter.a
    rank = edges[0]['rank']
    for key, p in pool.items():
        if sid == freeway:
            if key.zfill(7) != freeway or not pair or rank != 7:
                continue
        elif sid == boulevard:
            if key != 'short-'+boulevard or pair:
                continue
        elif key.startswith('short-'):
            continue
        else:
            if not suitable(rank, a['ROUTE_NAME'], pair, p, ndot.get(key.zfill(7), {})):
                continue
            daily = p['week']/(7*p['denominator'])
            limit = 3 if rank == 7 else 2.5
            if not 1/limit <= a['AADT_2025']/daily <= limit:
                continue
        hs = headings(p['directions'], edges, a['ROUTE_NAME'])
        if not hs:
            continue
        distance = 0 if sid == boulevard else math.hypot((p['lat']-a['LAT_DECIMAL'])*111000, (p['lon']-a['LON_DECIMAL'])*90000)
        radius = 300 if sid == freeway else 15000 if key.zfill(7) == freeway else 35000
        if distance <= radius:
            yield distance, key, hs


def resolve(counter, fit, pool, ndot, special):
    def hold(reason):
        return dict(basis='hold', reason=reason)
    if fit.kind not in ('shared','pair') or counter.s.role != 'main':
        return hold('ramp requires movement data' if fit.kind == 'ramp' else 'geometry held')
    edges = list(station_fit.directed(fit))
    pair = fit.kind == 'pair'
    if (len(edges) != 2 or len({a['way'] for a in edges}) != (2 if pair else 1)
            or len({(a['way'],a['sign']) for a in edges}) != 2
            or any(a['sign'] not in (-1,1) for a in edges)):
        return hold('incomplete cut')
    if len({a['rank'] for a in edges}) != 1:
        return hold('class conflict')
    q = float(counter.a['AADT_2025'] or 0)
    if not q.is_integer() or q <= 0:
        return hold('no usable AADT')
    choice = min(candidates(counter, edges, pair, pool, ndot, special), default=None)
    if choice is None:
        return hold('no suitable profile')
    dist, key, hs = choice
    freeway, boulevard = special
    basis = ('sloan_lane_means' if counter.id == freeway else 'short_week_simulation'
             if counter.id == boulevard else 'tmas_analogue_simulation')
    anchors = [dict(way=a['way'], sign=a['sign'], edge=a['edge'], heading=h) for a,h in zip(edges,hs)]
    return dict(basis=basis, source=key, aadt=int(q),
                distance_m=None if counter.id == boulevard else round(dist), anchors=anchors)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def prepare(ways, ndot, points, volumes, report):
    auth = station_hours.features(ndot, 'Name', 7)
    special = identify(auth)
    pool = station_hours.donors(points, volumes, auth, special[0])
    pool['short-'+special[1]] = station_hours.short(report.read_text(encoding='utf8'), special[1])
    rows = station_fit.assign(ways, ndot)
    stations = {sid: resolve(o, fit, pool, auth, special) for sid,(o,fit) in rows.items()}
    for key, basis in zip(special, ('sloan_lane_means','short_week_simulation')):
        if stations.get(key,{}).get('basis') != basis:
            raise ValueError('missing required Sloan profile')
    files = dict(ways=ways, ndot=ndot, points=points, volumes=volumes, report=report)
    return dict(schema='regional-demand-1', stations=stations, sources=pool,
                provenance={k:digest(p) for k,p in files.items()})


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',',':'), allow_nan=False).encode('ascii')


def fingerprint(obj):
    # Path, extraction order and line endings do not affect this comparison.
    data = {k:obj[k] for k in ('schema','stations','sources')}
    return hashlib.sha256(canonical(data)).hexdigest()


TICKETS = '3475fa2a1a4864e90cfb502a0f5850ee6646c733aeaaebbcffa2b053c172fe38'


def ticket_digest(obj):
    demand = Demand(BytesIO(encode(obj)))
    digest = hashlib.sha256()
    for sid, row in sorted(demand.stations.items()):
        if row['basis'] == 'hold':
            continue
        observed = row['basis'] == 'sloan_lane_means'
        weight = budget = 0
        for a in row['anchors']:
            k = sid, a['way'], a['sign']
            weight += sum(demand.weights(*k))
            for lane in ((None,1,2,3) if observed else (None,)):
                for d in range(7):
                    counts = demand.day(*k, d, lane=lane, counts=True)
                    digest.update(canonical(counts))
                    if lane is None:
                        budget += sum(counts)
        if abs(weight-1) > 1e-10 or (not observed and budget != 7*row['aadt']):
            raise ValueError('station budget mismatch')
    return digest.hexdigest()


def verify(obj):
    groups = Counter(v['basis'] for v in obj['stations'].values())
    fp = fingerprint(obj)
    if groups != EXPECTED or fp != REFERENCE:
        raise ValueError(f'changed input or policy, review required {dict(groups)} {fp}')
    if ticket_digest(obj) != TICKETS:
        raise ValueError("hourly tickets changed")
    return fp


def encode(obj):
    stream = BytesIO()
    with gzip.GzipFile(filename='', fileobj=stream, mode='wb', mtime=0, compresslevel=9) as f:
        f.write(canonical(obj))
    return stream.getvalue()


def save(path, obj):
    parent = path.resolve().parent
    for directory in (parent, *parent.parents):
        if (directory/'.git').exists() or directory == Path(__file__).resolve().parent:
            raise ValueError('choose non-repository external scratch')
    verify(obj)
    blob = encode(obj)
    with path.open('xb') as f:
        f.write(blob)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('ways','ndot','points','volumes','report'):
        cli.add_argument('--'+key, type=Path, required=True)
    cli.add_argument('--output', type=Path, help='new external .json.gz file, omit for check only')
    args = vars(cli.parse_args())
    dest = args.pop('output')
    result = prepare(**args)
    if dest is None:
        verify(result)
    else:
        save(dest, result)
    print('Verified', EXPECTED, REFERENCE, TICKETS)
