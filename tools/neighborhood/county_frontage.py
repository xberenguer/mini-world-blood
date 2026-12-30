"""Offline VNH1 enrollment and Census support. No named features or household rows."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
from dataclasses import dataclass
import gzip
import io
import json
import sqlite3
from struct import Struct
import zipfile

import shapefile

from tools.neighborhood import frontage as geo
from tools.neighborhood.home_places import cell
from tools.neighborhood.housing_join import MICRO, read_rows

PARENT = 0x9E27DC99
ENROLLED, TOTAL = 498942, 893378
PAIRS = 50216
STEM = 'tl_2026_32_tabblock20'
CLARK = '32003'
ACCEPT = {'replaced', 'new_frontage', 'retired_inventory'}
ORDER = ('residential', 'living_street', 'unclassified')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t')


def has_car(i):
    # home_family, auto_seed and only the zero-vehicle bins of household.
    k = i if i < 190000 else i + 64
    b, j = divmod(k, 113)
    z = (b * 2654435761 + 8917 * 793317991) & 0xffffffff
    z = ((z ^ (z >> 16)) * 2246822519) & 0xffffffff
    s = (z ^ (z >> 13)) % 1000000
    rank = ((113*b + (j*(1+s % 112)+s//112) % 113)*552137+156421) % TOTAL
    return not (rank < 39510 or 254362 <= rank < 270246 or
                556795 <= rank < 563628 or 689221 <= rank < 696219)


def enrollment(pack):
    # One debit per occupied sample index, including families without a car.
    counts, i = [], 0
    with pack.open('rb') as f:
        header = Struct('<4s7I').unpack(f.read(32))
        require(header == (b'VNH1', PAIRS, 3751986, 2008672, 601901, 475921541, 40, 12),
                'expected expanded VNH1')
        for (units,) in Struct('<28xI8x').iter_unpack(f.read(40*PAIRS)):
            milli = max(1, (9424*units+5000)//10000)
            n = max(4, (milli+999)//1000)
            while n <= milli and not any(has_car(i+j) for j in range(n)):
                n += 1
            require(n <= milli, 'zero-weight index needs separate handling')
            counts.append((units, n))
            i += n
            if len(counts) == 49942:
                require(i == 496147, 'parent slots changed')
    require(i == ENROLLED and len(counts) == PAIRS, 'unexpected sample count')
    return counts


def nominal(lon, lat):
    return complex((float(lon)+115.1728)*90000, (float(lat)-36.1142)*111000)


def boundaries(path):
    with gzip.open(path, 'rb') as f:
        features = json.load(f)['features']
    result = {}
    for feature in features:
        key = feature['properties']['GEOID']
        shape = feature['geometry']
        require(key not in result and shape['type'] == 'Polygon', 'unexpected BG geometry')
        rings = [[nominal(*p) for p in ring] for ring in shape['coordinates']]
        result[key] = geo.Polygon(rings, key)
    return result


def area_token(p):
    # Only whole 512 m cells inside the same half-open VNH1 projected footprint.
    w, s = (p.real//512)*512, (p.imag//512)*512
    l, t, r, b = geo.BOX
    for x in (w, w+512):
        for y in (s, s+512):
            u, v = geo.project(complex(x, y))
            if not (l <= u < r and t <= v < b):
                return 0
    return cell(p, 2)


@dataclass(frozen=True, slots=True)
class Support:
    units: int
    token: int
    mm: int
    reason: str


def inventory(blocks, ledger, groups, audit):
    book = {a['geoid20']: a for a in table(ledger) if a['geoid20'].startswith(CLARK)}
    result, grid = {}, geo.Grid()
    fields = ['GEOID20', 'HOUSING20', 'INTPTLAT20', 'INTPTLON20']
    with zipfile.ZipFile(blocks) as archive, archive.open(STEM+'.shp') as shp:
        with shapefile.Reader(shp=shp, dbf=io.BytesIO(archive.read(STEM+'.dbf')),
                              shx=io.BytesIO(archive.read(STEM+'.shx'))) as reader:
            for rec in reader.iterRecords(fields=fields):
                key, hu = rec['GEOID20'], rec['HOUSING20']
                if not key.startswith(CLARK):
                    continue
                audit.update(blocks=1, baseline=hu)
                row = book.pop(key, None)
                mm, reason = 0, 'county'
                if row:
                    require(int(row['hu20']) == hu, 'inventory baseline mismatch')
                    if row['decision'] in ACCEPT:
                        hu = int(row['hu_nov'])
                        audit['reviewed'] += 1
                    mm = int(row['frontage_out_mm'])
                    require(int(row['assigned_out']) == (hu if mm else 0), 'frontage mismatch')
                    reason = ('frontage' if mm else 'partial' if row['decision'] == 'partial_extent'
                              else 'streetless')
                if not hu:
                    continue
                p = nominal(rec['INTPTLON20'], rec['INTPTLAT20'])
                bg = groups[key[:12]]
                if not bg.contains(p.real, p.imag):
                    # Keep the control within the original BG budget only. A different
                    # polygon at the interior point cannot move an entire block.
                    require(not mm, 'ambiguous geography on assigned frontage')
                    reason = 'boundary_hold'
                if reason == 'streetless' and row['original_status'] in (
                        'units_only', 'atypical_ratio', 'urban_sparse_or_large',
                        'rural_sparse_or_large', 'broad_frontage_risk', 'unknown_area'):
                    reason = 'evidence_hold'
                token = area_token(p) if reason in ('frontage', 'streetless') else 0
                if not token and reason in ('frontage', 'streetless'):
                    reason = 'cell_edge'
                require(key not in result, 'repeated Census block')
                result[key] = Support(hu, token, mm, reason)
                if mm:
                    shape = reader.shape(rec.oid)
                    cuts = list(shape.parts)+[len(shape.points)]
                    pts = [nominal(*p) for p in shape.points]
                    grid.add([pts[a:b] for a, b in zip(cuts, cuts[1:])], key)
    require(not book, 'unmatched Clark ledger')
    audit.update(inventory=sum(x.units for x in result.values()), positive=len(result),
                 frontage=sum(x.units for x in result.values() if x.mm))
    return result, grid


def connectors(blocks, routes, slots, chords):
    """Recover each ordered route's positive physical chords, even at gated entrances."""
    links = {}
    for row in table(routes):
        if row['reason'] == 'ok':
            route = int(row['route'])
            require(route == len(links) and int(row['block']) not in links, 'unaligned VNH1 audit')
            links[int(row['block'])] = route
    require(len(links) == len(slots), 'missing VNH1 routes')
    for row in table(blocks):
        route = links.pop(int(row['block']), None)
        if route is None:
            continue
        w, start, end = (int(row[k]) for k in ('way_id', 'seq', 'end'))
        total = 0
        for seq in range(start, end):
            chord = chords.get((w, seq))
            if chord:
                require(chord[1] is None, 'duplicate VNH1 chord')
                chord[1] = route
                total += chord[0]
        require(total and total == round(float(row['units'])*MICRO) and
                round(total/MICRO*1000) == slots[route][0], 'route weight mismatch')
    require(not links, 'missing VNH1 blocks')


def sides(database, chords, grid):
    """Replay only positive chords in housing.distribute order. No tags or names."""
    probes = defaultdict(dict)
    uri = database.resolve().as_uri()+'?mode=ro&immutable=1'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.executescript('PRAGMA query_only=ON; PRAGMA cache_size=-8192; PRAGMA mmap_size=0;')
        sql = 'SELECT x64,y64 FROM vertices WHERE way_id=? ORDER BY seq'
        for kind in ORDER:
            for (w,) in db.execute('SELECT id FROM ways WHERE highway=? ORDER BY id', (kind,)):
                prev = None
                for seq, point in enumerate(db.execute(sql, (w,)), start=-1):
                    key = (w, seq)
                    if key in chords:
                        a, b = geo.clip(prev, point)
                        for p, mm in geo.samples(a, b, round(abs(b-a)*1000)):
                            group = grid.hit(p)
                            if group is not None:
                                d = probes[group]
                                d[key] = d.get(key, 0) + mm
                        chords[key][3] = kind == 'residential'
                    prev = point
    return probes


def split_frontage(support, parts, chords):
    """Use the accepted side denominator. Some blocks exclude weak road classes."""
    if sum(parts.values()) != support.mm:
        parts = {key: mm for key, mm in parts.items() if chords[key][3]}
    require(support.mm > 0 and sum(parts.values()) == support.mm, 'unsupported side denominator')
    cumulative = last = 0
    for key, mm in parts.items():
        cumulative += mm
        stop = (support.units*MICRO*cumulative + support.mm//2)//support.mm
        yield key, stop-last
        last = stop


def route_weights(database, weights, blocks, routes, slots, inventory, grid, audit, *, observer=None):
    with weights.open(encoding='ascii') as stream:
        chords = {key: [u, None, 0, False] for key, u, _ in read_rows(stream) if u}
    connectors(blocks, routes, slots, chords)
    probes = sides(database, chords, grid)
    grid.cells.clear()
    by_route = [Counter() for _ in slots]
    for block, support in inventory.items():
        if support.mm:
            for key, u in split_frontage(support, probes.pop(block, {}), chords):
                row = chords[key]
                if observer is not None:
                    observer.front(block, key, u, row[1])
                row[2] += u
                if row[1] is not None:
                    by_route[row[1]][block] += u
    require(not probes and all(u == actual for u, _, actual, _ in chords.values()),
            'Census side weights do not reproduce this edition')
    audit.update(positive_chords=len(chords), routed_chords=sum(r is not None for _, r, _, _ in chords.values()),
                 mixed_routes=sum(len(v) > 1 for v in by_route))
    return by_route
