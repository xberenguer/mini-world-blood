"""Offline aggregate Census-block frontage estimates. No route permissions."""
from argparse import ArgumentParser
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass, field
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import struct
from tempfile import TemporaryDirectory
import zipfile

import shapefile
from ..valley_roads import SHA
from .frontage import BOX, Q, Grid, OFFSET, Polygon, STEP, census_bbox, clip, extent, samples
from .housing_join import HEADER, MICRO
from .rules import resident_evidence

STEM = 'tl_2026_32_tabblock20'
ROAD = 'residential'
OTHER = ('living_street', 'unclassified')
FACILITY = re.compile(r'\b(prison|penitentiary|jail|detention|correctional|hotel|motel|casino|resort)\b', re.I)
HELD = {'blocked', 'restricted', 'barrier'}
FIELDS = ['STATEFP20', 'UR20', 'ALAND20', 'HOUSING20', 'POP20']


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def ledger(path):
    db = sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1', uri=True)
    try:
        db.executescript('PRAGMA query_only=ON; PRAGMA cache_size=-8192; '
                         'PRAGMA mmap_size=0; PRAGMA temp_store=MEMORY;')
        meta = dict(db.execute('SELECT key,value FROM meta'))
        version, = db.execute('PRAGMA user_version').fetchone()
        if (version != 1 or meta.get('verified') != '1' or meta.get('q') != str(Q)
                or meta.get('sha256') != SHA or not meta.get('stamp')
                or tuple(json.loads(meta.get('valley', '[]'))) != BOX):
            raise ValueError('check ledger provenance, units and bounds')
    except BaseException:
        db.close()
        raise
    return db


def block_rule(ur, area, hu, pop):
    # Filters on aggregate evidence only. POP20 includes group quarters.
    if not hu:
        return 'population_only' if pop else 'empty'
    if not pop:
        return 'units_only'
    if min(hu, pop) < 3:
        return 'small_counts'
    if pop > 6*hu or 2*pop < hu:
        return 'atypical_ratio'
    return area_rule(ur, area, hu)


def area_rule(ur, area, hu):
    if ur not in ('R', 'U') or area <= 0:
        return 'unknown_area'
    if ur == 'R' and (area > 500_000 or hu*10_000 < area):
        return 'rural_sparse_or_large'
    if (area > 4_000_000 or hu*25_000 < area or
            (area > 1_500_000 and hu*10_000 < area)):
        return 'urban_sparse_or_large'
    return ''


@dataclass(slots=True)
class Block:
    ur: str
    area: int
    hu: int
    pop: int
    sides: dict = field(default_factory=dict)
    geoid: str = ''

    def mass(self, bins, status):
        bins[status].update(blocks=1, units=self.hu, population=self.pop)


def census(source, stats, *, keyed=False):
    with zipfile.ZipFile(source) as archive, archive.open(STEM+'.shp') as shp:
        with shapefile.Reader(shp=shp, dbf=io.BytesIO(archive.read(STEM+'.dbf')),
                              shx=io.BytesIO(archive.read(STEM+'.shx'))) as reader:
            if [f[0] for f in reader.fields if f[0] in FIELDS] != FIELDS:
                raise ValueError('unexpected Census fields')
            stats['source']['statewide_records'] = len(reader)
            fields = FIELDS + ['GEOID20'] if keyed else FIELDS
            for record in reader.iterShapeRecords(bbox=census_bbox(), fields=fields):
                state, ur, area, hu, pop = (record.record[k] for k in FIELDS)
                if (state != '32' or record.shape.shapeType != shapefile.POLYGON or
                        any(type(n) is not int or n < 0 for n in (area,hu,pop))):
                    raise ValueError('invalid Nevada block record')
                b = Block(ur, area, hu, pop, geoid=record.record["GEOID20"] if keyed else "")
                reason = block_rule(b.ur, b.area, b.hu, b.pop)
                shape = record.shape
                pts = [complex((x+115.1728)*90000, (y-36.1142)*111000) for x,y in shape.points]
                cuts = list(shape.parts)+[len(pts)]
                rings = [pts[a:b] for a,b in zip(cuts, cuts[1:])]
                status = extent(rings)
                if status == 'outside':
                    continue
                if status == 'partial':
                    reason = 'edge_whole_block_counts_held'
                yield b, rings, reason


def load_blocks(source, stats):
    grid, blocks = Grid(), []
    for b, rings, reason in census(source, stats):
        if reason == 'edge_whole_block_counts_held':
            b.mass(stats['extent'], reason)
            continue
        b.mass(stats['extent'], 'inside')
        b.mass(stats['by_urban_rural'], b.ur+'_inside')
        if reason:
            b.mass(stats['blocks'], reason)
        else:
            grid.add(rings, len(blocks))
            blocks.append(b)
    return grid, blocks


def way_rule(tags, access, dirs):
    if not dirs or access not in {'open', 'private', 'residents', 'destination', 'permissive'}:
        return 'access_held'
    if (tags.get('service') or tags.get('junction') in ('roundabout','circular') or
            any(tags.get(k, 'no') != 'no' for k in ('bridge', 'tunnel'))):
        return 'non_frontage'
    if (tags.get('private') == 'military' or tags.get('amenity') in ('prison', 'casino') or
            tags.get('tourism') in ('hotel', 'motel', 'resort') or FACILITY.search(tags.get('name',''))):
        return 'facility_risk'
    return ''


def geometry_key(a, b):
    return struct.pack('<4i', *min(a,b), *max(a,b))


def add_sides(grid, blocks, idx, start, end, mm, stats):
    hit = False
    for point, weight in samples(start, end, mm):
        k = grid.hit(point)
        stats['probes'] += 1
        if k is None:
            stats['no_supported_block_mm'] += weight
        else:
            hit = True
            sides = blocks[k].sides
            sides[idx] = sides.get(idx, 0) + weight
            stats['candidate_mm'] += weight
    return hit


def roads(db, grid, blocks, stats):
    rows, seen, gaps = [], set(), []
    vertices = '''SELECT w.seq,n.x64,n.y64,p.kind,n.tags FROM way_nodes w
        JOIN nodes n ON n.id=w.node_id LEFT JOIN passage p ON p.node_id=w.node_id
        WHERE w.way_id=? ORDER BY w.seq'''
    # Priority for identical physical chords. One pass per class, no lane expansion.
    for kind in (ROAD, *OTHER):
        totals = stats['roads'][kind]
        query = '''SELECT id,tags,access,dirs,node_count,valley_m FROM ways
                   WHERE highway=? ORDER BY id'''
        for wid, raw, access, dirs, count, reference in db.execute(query, (kind,)):
            totals['ways'] += 1
            tags = json.loads(raw)
            reason = way_rule(tags, access, dirs)
            private = access in ('private', 'residents') or resident_evidence(tags)
            prev, length, seq = None, 0., -1
            for j, x, y, passage, node_tags in db.execute(vertices, (wid,)):
                if j != seq+1:
                    raise ValueError('non-contiguous road sequence')
                seq = j
                current = (x,y)
                prior = prev
                scoped = node_tags != '{}' and resident_evidence(json.loads(node_tags))
                prev = (current, passage, scoped)
                if not prior:
                    continue
                a, before, before_scoped = prior
                totals['chords'] += 1
                seg = clip(a, current)
                if seg is None:
                    totals['outside_or_zero'] += 1
                    continue
                start, end = seg
                length += abs(end-start)
                mm = round(abs(end-start)*1000)
                totals['in_map_mm'] += mm
                hold = reason
                if not hold and (passage in HELD or before in HELD):
                    hold = 'passage_held'
                if not hold and mm <= 0:
                    hold = 'sub_mm'
                if not hold:
                    key = geometry_key(a, current)
                    if key in seen:
                        hold = 'duplicate_geometry'
                    else:
                        seen.add(key)
                if hold:
                    totals[hold] += 1
                    totals[hold+'_mm'] += mm
                    continue
                # Scope is for aggregate reporting, never a traversal grant.
                guard_local = private or before_scoped or scoped or 'gate' in (passage, before)
                hit = add_sides(grid, blocks, len(rows), start, end, mm, stats['sides'])
                if not hit and kind == ROAD:
                    gaps.append((len(rows), start, end))
                rows.append((wid, j-1, mm, kind, guard_local))
                totals['sampled_chords'] += 1
                totals['sampled_mm'] += mm
            if count != seq+1 or abs(length-reference) > .001:
                raise ValueError('ledger node or length mismatch')
    if stats['sides']['candidate_mm']+stats['sides']['no_supported_block_mm'] != 2*sum(r[2] for r in rows):
        raise ValueError('side length balance')
    return rows, gaps


def explain_gaps(source, rows, gaps, units, population, stats):
    """Second sequential pass, aggregate only. No backfill from nearby blocks."""
    bins = defaultdict(list)
    classifications, weights = [], []
    for i,start,end in gaps:
        if units[i] or population[i]:
            raise ValueError('unmatched chord acquired mass')
        for p,w in samples(start, end, rows[i][2]):
            bins[math.floor(p.imag/128)].append((p.real, p.imag, len(weights)))
            classifications.append(None)
            weights.append(w)
    for band in bins.values():
        band.sort()
    for _, rings, reason in census(source, stats):
        if not reason:
            continue
        poly = Polygon(rings, reason)
        x0, y0, x1, y1 = poly.bbox
        for j in range(math.floor(y0/128), math.ceil(y1/128)):
            band = bins.get(j, ())
            for k in range(bisect_left(band, (x0,)), bisect_left(band, (x1,))):
                x,y,idx = band[k]
                if poly.contains(x, y):
                    classifications[idx] = 'ambiguous' if classifications[idx] else reason
    reasons = Counter()
    for code,w in zip(classifications,weights):
        reasons[code or 'unmatched'] += w
    # A residential hit may fail the thin or broad frontage checks
    # or be below output precision. Count the whole affected chord separately.
    zero_mm = sum(row[2] for i,row in enumerate(rows)
                  if row[3] == ROAD and not (units[i] or population[i]))
    remainder = 2*zero_mm - sum(weights)
    if remainder < 0:
        raise ValueError('gap partition')
    reasons['chord_with_candidate_but_no_mass'] = remainder
    stats['residential_zero_chords_side_mm'] = reasons


def evidence(b, rows):
    """Return a hold reason, eligible side weights, and weak-class exclusions."""
    core = {i:w for i,w in b.sides.items() if rows[i][3] == ROAD}
    strong, total = sum(core.values()), sum(b.sides.values())
    broad = b.area > 1_500_000
    corroborated = (not broad and b.ur == 'U' and b.hu >= 5 and b.hu*5000 >= b.area
                    and strong >= 24_000 and strong*10 >= total)
    kept = b.sides if corroborated else core
    used = sum(kept.values())
    if not total:
        reason = 'no_candidate_frontage'
    elif not used:
        reason = 'weak_only'
    elif broad and (len({rows[i][0] for i in core}) < 3 or
                    strong < 1000*math.sqrt(b.area) or strong > b.hu*120_000):
        reason = 'broad_frontage_risk'
    elif used < max(16_000, 350*math.sqrt(b.area), b.hu*500):
        reason = 'thin_frontage'
    else:
        reason = ''
    return reason, kept, total-used


def distribute(b, kept, units, population):
    """Partition exactly once by cumulative nearest rounding, in micro-units."""
    den = sum(kept.values())
    if den <= 0:
        raise ValueError('missing denominator')
    cumulative = last_u = last_p = 0
    for i, w in kept.items():
        cumulative += w
        u = (b.hu*MICRO*cumulative + den//2)//den
        p = (b.pop*MICRO*cumulative + den//2)//den
        units[i] += u-last_u
        population[i] += p-last_p
        last_u, last_p = u, p
    if (last_u, last_p) != (b.hu*MICRO, b.pop*MICRO):
        raise ValueError('block balance')


def allocate(blocks, rows, stats):
    units = array('q', [0])*len(rows)
    population = array('q', [0])*len(rows)
    denominators = []
    sides = stats['sides']
    for b in blocks:
        hold, kept, rejected = evidence(b, rows)
        sides['weak_rejected_mm'] += rejected
        den = sum(kept.values())
        if hold:
            sides['held_block_mm'] += den
        else:
            denominators.append(den)
            sides['allocated_mm'] += den
            b.mass(stats['by_urban_rural'], b.ur+'_assigned')
            if b.area > 1_500_000:
                b.mass(stats['overlap'], 'large_urban_supported_subset')
            if len({rows[i][4] for i in kept}) == 2:
                b.mass(stats['overlap'], 'private_or_gate_and_other_shared_denominator')
            distribute(b, kept, units, population)
        b.mass(stats['blocks'], hold or 'assigned')
    if sides['candidate_mm'] != sum(sides[k] for k in ('weak_rejected_mm','held_block_mm','allocated_mm')):
        raise ValueError('frontage balance')
    if sum(stats['blocks'].values(), Counter()) != stats['extent']['inside']:
        raise ValueError('block partition')
    if denominators:
        denominators.sort()
        stats['assigned_denominator_mm'] = {
            str(p):denominators[(len(denominators)-1)*p//100] for p in (0,10,50,90,100)}
    return units, population


def decimal(value):
    return f'{value//MICRO}.{value%MICRO:06d}'


def export(path, rows, units, population, stats):
    emitted, local = stats['output'], stats['private_or_gate_subset']
    prev_way = prev_seq = None
    way_covered = False
    gap = 0
    with path.open('x', encoding='ascii', newline='') as f:
        f.write(HEADER)
        for i in sorted(range(len(rows)), key=lambda j: rows[j][:2]):
            wid, seq, mm, kind, guarded = rows[i]
            u, p = units[i], population[i]
            totals = stats['roads'][kind]
            if prev_way == wid and seq <= prev_seq:
                raise ValueError('duplicate key or out of order')
            if wid != prev_way:
                totals['sampled_ways'] += 1
                gap, way_covered = 0, False
            elif seq != prev_seq+1:
                gap = 0
            prev_way, prev_seq = wid, seq
            if u or p:
                gap = 0
                if not way_covered:
                    totals['positive_ways'] += 1
                    way_covered = True
                totals.update(positive_chords=1, positive_mm=mm, units_micro=u, population_micro=p)
            else:
                if gap == 0:
                    totals['unassigned_runs'] += 1
                for m in (100,250,500,1000):
                    if gap < m*1000 <= gap+mm:
                        totals[f'unassigned_runs_ge_{m}m'] += 1
                gap += mm
                totals['max_unassigned_run_mm'] = max(totals['max_unassigned_run_mm'],gap)
                totals.update(unassigned_chords=1, unassigned_mm=mm)
                if kind != ROAD:
                    continue
            f.write(f'{wid}\t{seq}\t{decimal(u)}\t{decimal(p)}\n')
            emitted.update(rows=1, mm=mm, units_micro=u, population_micro=p)
            totals['output_rows'] += 1
            if guarded:
                local.update(rows=1, mm=mm, units_micro=u, population_micro=p)
        f.flush()
        os.fsync(f.fileno())
    for t in stats['roads'].values():
        t['unassigned_ways'] = t['sampled_ways']-t['positive_ways']
        if (t['sampled_mm'] != t['positive_mm']+t['unassigned_mm'] or
                t['sampled_chords'] != t['positive_chords']+t['unassigned_chords']):
            raise ValueError('road balance')
    for metric in ('units','population'):
        if emitted[metric+'_micro'] != stats['blocks']['assigned'][metric]*MICRO:
            raise ValueError('export balance')


def build(database, source, output, report):
    """Write a new private TSV and aggregate report from a completed ledger."""
    database, source, output, report = map(Path, (database, source, output, report))
    if output.resolve() == report.resolve():
        raise ValueError('output and report must be different paths')
    for path in (output, report):
        if os.path.lexists(path):
            raise FileExistsError(path)
    stats = {k: defaultdict(Counter) for k in ('extent', 'blocks', 'overlap',
                                              'by_urban_rural', 'roads')}
    stats.update(sides=Counter(), output=Counter(), private_or_gate_subset=Counter())
    with closing(ledger(database)) as db:
        meta = dict(db.execute('SELECT key,value FROM meta'))
        stats['source'] = dict(census=STEM, census_sha256=digest(source),
                               ledger_sha256=digest(database), osm_stamp=meta['stamp'],
                               osm_sha256=meta['sha256'], pyshp=shapefile.__version__,
                               box=BOX, step_m=STEP, offset_m=OFFSET)
        grid, blocks = load_blocks(source, stats)
        if not blocks:
            raise ValueError('no supported Nevada blocks in extent')
        rows, gaps = roads(db, grid, blocks, stats)
        del grid
    units, population = allocate(blocks, rows, stats)
    del blocks
    explain_gaps(source, rows, gaps, units, population, stats)
    del gaps
    with TemporaryDirectory(dir=output.parent) as t, TemporaryDirectory(dir=report.parent) as r:
        tsv, summary = Path(t)/'weights', Path(r)/'summary'
        export(tsv, rows, units, population, stats)
        stats['output']['sha256'] = digest(tsv)
        with summary.open('x', encoding='ascii', newline='\n') as f:
            json.dump(stats, f, sort_keys=True, indent=2)
            f.write('\n')
        # A TSV is ready to consume only after the report has also landed.
        os.link(summary, report)
        try:
            os.link(tsv, output)
        except OSError:
            if report.samefile(summary):
                report.unlink()
            raise
    return stats


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--database', required=True, type=Path, help='verified road census SQLite')
    parser.add_argument('--blocks', required=True, type=Path, help='Nevada TABBLOCK20 ZIP')
    parser.add_argument('--output', required=True, type=Path, help='new private TSV')
    parser.add_argument('--report', required=True, type=Path, help='new aggregate JSON')
    parser.add_argument('--november-counts', type=Path, help='November 2026 Nevada pipe file')
    parser.add_argument('--baseline', type=Path, help='original housing TSV for exact comparison')
    parser.add_argument('--review', type=Path, help='block geography and prior-year review CSV')
    parser.add_argument('--boundaries', type=Path, help='Census change layer GeoJSON in longitude/latitude')
    parser.add_argument('--ledger', type=Path, help='new private decision TSV for every in-scope block')
    args = parser.parse_args()
    options = (args.november_counts, args.baseline, args.review, args.boundaries, args.ledger)
    if any(options) and not all(options):
        parser.error('use --november-counts, --baseline, --review, --boundaries and --ledger together')
    try:
        if args.november_counts:
            from .housing_november import update
            stats = update(args.database, args.blocks, args.output, args.report, *options)
        else:
            stats = build(args.database, args.blocks, args.output, args.report)
    except (OSError, ValueError, sqlite3.Error, zipfile.BadZipFile, KeyError,
            shapefile.ShapefileException) as exc:
        parser.error(str(exc))
    print(json.dumps(stats['output'], sort_keys=True))


if __name__ == '__main__':
    main()
