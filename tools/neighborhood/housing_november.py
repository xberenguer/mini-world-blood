"""Offline November 2026 Nevada housing inventory on the original Census grid."""
from array import array
from collections import Counter, defaultdict
from contextlib import closing, ExitStack
import csv
from dataclasses import dataclass, replace
import io
import json
from math import isfinite
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import zipfile

import shapefile

from . import housing as h
from .housing_join import MICRO, read_rows

COUNT_SHA256 = 'df14ceb8e5adbfd84e9e5304a3c33514a7d4105164d6870549ddb1e85f4d867a'
COLUMNS = ('STATE','COUNTY','TRACT','BLOCK','BLOCK_GEOID',
           'TOTAL_HOUSING_UNITS','TOTAL_GROUP_QUARTERS')
KEYS = ['STATEFP20','COUNTYFP20','TRACTCE20','BLOCKCE20','GEOID20','HOUSING20']
EDGE = 'edge_whole_block_counts_held'


@dataclass(frozen=True, slots=True)
class Count:
    units: int
    quarters: int


def number(text):
    if not re.fullmatch('[0-9]{1,9}', text):
        raise ValueError('expected an unsigned Census count')
    return int(text)


def read_counts(stream):
    """Validate the complete state including its footer. Never strip a suffix."""
    records, splits, seen = {}, set(), set()
    reader = csv.reader(stream, delimiter='|', strict=True)
    if tuple(next(reader, [])) != COLUMNS:
        raise ValueError('unexpected Nevada address count columns')
    total = None
    hu = gq = 0
    for row in reader:
        if total is not None or len(row) != len(COLUMNS):
            raise ValueError('bad row or misplaced TOTAL')
        state, county, tract, block, key, units, quarters = row
        value = Count(number(units), number(quarters))
        if key == 'TOTAL':
            if any(row[:4]):
                raise ValueError('geography on TOTAL')
            total = value
            continue
        if (state != '32' or not re.fullmatch('[0-9]{3}', county)
                or not re.fullmatch(r'[0-9]{4}\.[0-9]{2}', tract)
                or not re.fullmatch('[0-9]{4}[A-Z]?', block)
                or not re.fullmatch('32[0-9]{13}[A-Z]?', key)):
            raise ValueError('invalid Nevada block geography')
        if key in seen:
            raise ValueError('duplicate address count record')
        seen.add(key)
        hu += value.units
        gq += value.quarters
        if county != '003' and not key.startswith('32003'):
            continue
        if key != state+county+tract.replace('.', '')+block:
            raise ValueError('inconsistent Clark County geography')
        records[key] = value
        if len(key) != 15:
            splits.add(key[:15])  # veto the parent, never attach child counts to it
    if not records or total != Count(hu,gq):
        raise ValueError('missing or inconsistent state total')
    return records, splits, total


def original(source):
    """Check the statewide inventory independently of the clipped road area."""
    result = {}
    with zipfile.ZipFile(source) as z:
        with shapefile.Reader(dbf=io.BytesIO(z.read(h.STEM+'.dbf'))) as dbf:
            for rec in dbf.iterRecords(fields=KEYS):
                key = rec['GEOID20']
                if (not re.fullmatch('32[0-9]{13}',key)
                        or key != ''.join(rec[field] for field in KEYS[:4]) or key in result):
                    raise ValueError('duplicate or inconsistent original geography')
                result[key] = rec['HOUSING20']
    return result


def reconcile(roots, records, splits, total):
    roots = {k:v for k,v in roots.items() if k.startswith('32003')}
    direct = {key for key in records if len(key) == 15}
    state = dict(original_blocks=len(roots), source_rows=len(records),
                 exact_original=len((direct & roots.keys())-splits),
                 suffix_rows=len(records)-len(direct), split_original=len(splits & roots.keys()),
                 absent_original=len(roots.keys()-direct-splits),
                 new_unmatched=len(direct-roots.keys()), unknown_parent=len(splits-roots.keys()),
                 mixed_parent=len(direct & splits), total_units=total.units,
                 total_group_quarters=total.quarters,
                 county_units=sum(x.units for x in records.values()),
                 county_group_quarters=sum(x.quarters for x in records.values()),
                 suffix_units=sum(x.units for k,x in records.items() if len(k)!=15))
    if not state['exact_original']:
        raise ValueError('no compatible original keys')
    return state


def review_flags(stream, roots, records, history=None):
    """Use prior observations as vetoes only. Never apply year-on-year deltas."""
    flags, changes = {}, defaultdict(list)
    for row in csv.DictReader(stream):
        key = row['geoid']
        value = Count(number(row['hu26nov']),number(row['gq26nov']))
        if (key in flags or roots.get(key) != number(row['hu20']) or records.get(key) != value):
            raise ValueError('duplicate or stale boundary review')
        err = float(row['boundary_check_m'])
        if not isfinite(err) or err < 0:
            raise ValueError('invalid geography review distance')
        flags[key] = ('boundary_hold' if err > 4 or row['int20_inside_jul'] != '1'
                      else 'reviewed')
        prior = number(row['hu25jul'])
        july = number(row['hu26jul'])
        if history is not None:
            history[key] = (prior,july,number(row['gq26jul']),err)
        change = value.units-prior
        if change and change == july-prior:
            changes[key[:11],change].append(key)
    if not flags:
        raise ValueError('empty boundary review')
    for (tract,amount),group in changes.items():
        if (tract,-amount) in changes:
            for key in group:
                if flags[key] == 'reviewed':
                    flags[key] = 'offsetting_review'
    return flags


def boundary_records(path, roots, records, history):
    """Geographic evidence is separate from the text inventory."""
    with path.open(encoding='utf-8-sig') as stream:
        data = json.load(stream)
    if data.get('type') != 'FeatureCollection' or data.get('exceededTransferLimit'):
        raise ValueError('incomplete block layer')
    result = {}
    for feature in data['features']:
        a, shape = feature['properties'], feature['geometry']
        key = a['GEOID']
        if key in result or key not in records or a['TOT_HUTAB20'] != roots.get(key):
            raise ValueError('duplicate or incompatible comparison feature')
        if (key not in history or
                (a['TOT_HUACS25'],a['TOT_HUACS26'],a['TOT_GQACS26']) != history[key][:3]):
            raise ValueError('prior inventory does not match the polygon release')
        if shape['type'] not in ('Polygon','MultiPolygon'):
            raise ValueError('expected complete Census rings')
        shapes = shape['coordinates'] if shape['type']=='MultiPolygon' else [shape['coordinates']]
        rings = [[complex((lon+115.1728)*90000,(lat-36.1142)*111000)
                  for lon,lat in r] for poly in shapes for r in poly]
        if not rings or any(len(r)<4 or r[0]!=r[-1] or any(not isfinite(abs(p)) for p in r)
                            for r in rings):
            raise ValueError('invalid boundary ring')
        result[key] = (Count(a['TOT_HUACS26'],a['TOT_GQACS26']),rings)
    if history.keys() != result.keys():
        raise ValueError('incomplete geometry review')
    return result


def near_ring(first, second):
    """Require every vertex within one nominal metre of the opposite boundary."""
    edges = [(a,b-a) for a,b in zip(second,second[1:]) if a!=b]
    for p in first[:-1]:
        for a,d in edges:
            t = min(1.,max(0.,((p-a)/d).real))
            if abs(p-(a+t*d)) <= 1:
                break
        else:
            return False
    return True


def same_rings(original, newer):
    if len(original)!=len(newer):
        return False
    available = list(newer)
    for r in original:
        matches = [s for s in available if near_ring(r,s) and near_ring(s,r)]
        if len(matches) != 1:
            return False
        available.remove(matches[0])
    return True


class ComparableGrid:
    """Require unchanged membership on every road-side probe, including misses."""
    def __init__(self):
        self.original = h.Grid()
        self.check = h.Grid()
        self.reviewed = set()
        self.mismatch = set()

    def add(self, key, rings, reference=None):
        self.original.add(rings,key)
        if reference is not None:
            self.reviewed.add(key)
            self.check.add(reference,key)

    def hit(self, point):
        first = self.original.hit(point)
        other = self.check.hit(point)
        if first != other:
            if first in self.reviewed:
                self.mismatch.add(first)
            if other is not None:
                self.mismatch.add(other)
        return first


def assessment(key, b, rings, old, records, splits, flags, boundaries):
    if old == EDGE:
        return 'partial_extent'
    if key in splits:
        return 'suffix_hold'
    if key not in records:
        return 'missing_exact_key'
    if flags.get(key) in ('boundary_hold','offsetting_review'):
        return flags[key]
    value = records[key]
    if value.units == b.hu:
        return 'unchanged'
    if value.quarters:
        return 'group_quarters_review'
    if key not in boundaries or key not in flags:
        return 'unverified_geography'
    july, current = boundaries[key]
    if july != value:
        return 'changed_since_polygon_release'
    if not same_rings(rings,current):
        return 'ring_mismatch'
    return 'compare_frontage'


def inventory_rule(b, units, prior):
    """Do not divide an old population by a newer housing count."""
    if not units:
        return 'zero_inventory'
    if units < 3:
        return 'small_inventory'
    if prior in ('population_only','atypical_ratio','units_only','unknown_area'):
        return 'prior_ambiguity'
    return h.area_rule(b.ur,b.area,units)


def collect(source, roots, records, splits, flags, boundaries, stats):
    grid, blocks, screen = ComparableGrid(), [], []
    for b,rings,old in h.census(source,stats,keyed=True):
        k = b.geoid
        if roots.get(k) != b.hu:
            raise ValueError('inconsistent baseline inventory')
        status = assessment(k,b,rings,old,records,splits,flags,boundaries)
        current = None
        if status == 'compare_frontage':
            current = boundaries[k][1]
        if not old or current is not None:
            grid.add(len(blocks),rings,current)
        screen.append((old,status))
        blocks.append(b)
    return grid, blocks, screen


def choose(block, old, status, value, rows):
    """Return old and replacement allocations and one decision for the ledger."""
    hold, before, _ = h.evidence(block,rows) if not old else (old,{},0)
    if hold:
        before = {}
    if status!='compare_frontage':
        return hold,before,status,before,block.hu
    if value.units==0:
        return hold,before,'retired_inventory',{},0
    reason = inventory_rule(block,value.units,old)
    if not reason:
        reason, after, _ = h.evidence(replace(block,hu=value.units),rows)
    if reason:
        return hold,before,'hold_'+reason,before,block.hu
    return hold,before,'replaced' if before else 'new_frontage',after,value.units


LEDGER = ('geoid20','hu20','pop20','hu_nov','gq_nov','raw_delta','review',
          'original_status','decision','frontage20_mm','frontage_out_mm',
          'assigned20','assigned_out','assigned_delta','hu25jul','hu26jul','gq26jul',
          'boundary_check_m','nov_minus_25jul','nov_minus_26jul')


def assign(path, blocks, screen, mismatch, rows, records, flags, history, stats):
    original_units, updated, population, unused = [array('q',[0])*len(rows) for _ in range(4)]
    decisions = stats['decisions'] = defaultdict(Counter)
    totals = stats['totals'] = Counter()
    with path.open('x', encoding='ascii',newline='') as out:
        writer = csv.writer(out,delimiter='\t',lineterminator='\n')
        writer.writerow(LEDGER)
        for idx,b in enumerate(blocks):
            old,status = screen[idx]
            if idx in mismatch:
                status = 'frontage_mismatch'
            value = records.get(b.geoid)
            hold,before,decision,after,units = choose(b,old,status,value,rows)
            if before:
                h.distribute(b,before,original_units,population)
            if after:
                h.distribute(replace(b,hu=units,pop=0),after,updated,unused)
            old_mass = b.hu if before else 0
            new_mass = units if after else 0
            change = new_mass-old_mass
            if old != EDGE:
                totals.update(blocks=1,hu20=b.hu,pop20=b.pop,assigned20=old_mass,
                              assigned_out=new_mass,assigned_delta=change,
                              assigned_pop20=b.pop if before else 0)
                if value:
                    totals.update(exact_keys=1,hu20_matched=b.hu,nov_matched=value.units,
                                  nov_gq=value.quarters,raw_changed=int(value.units!=b.hu))
            row = decisions[decision]
            row.update(blocks=1,assigned20=old_mass,assigned_out=new_mass,assigned_delta=change)
            if value:
                row.update(raw_changed=int(value.units!=b.hu),raw_delta=value.units-b.hu)
            prior = history.get(b.geoid)
            evidence = (*prior,value.units-prior[0],value.units-prior[1]) if prior else ('',)*6
            writer.writerow((b.geoid,b.hu,b.pop,value.units if value else '',
                             value.quarters if value else '',value.units-b.hu if value else '',
                             flags.get(b.geoid,''),hold or 'assigned',decision,
                             sum(before.values()),sum(after.values()),old_mass,new_mass,change,*evidence))
    for field,data in (('assigned20',original_units),('assigned_out',updated),('assigned_pop20',population)):
        if sum(data)!=totals[field]*MICRO:
            raise ValueError('unbalanced weights')
    return original_units,updated,population


def compare(baseline, path):
    """Every prior key must survive. Population estimates are carried verbatim."""
    tally = Counter()
    with baseline.open(encoding='ascii') as old, path.open(encoding='ascii') as new:
        original = read_rows(old)
        first = next(original,None)
        for key,u,p in read_rows(new):
            if first and first[0] < key:
                raise ValueError('lost an original chord')
            if first and first[0] == key:
                _,previous,persons = first
                first = next(original,None)
            else:
                previous = persons = 0
                tally['new_keys'] += 1
            if p != persons:
                raise ValueError('population changed')
            tally['rows'] += 1
            tally['increased' if u>previous else 'decreased' if u<previous else 'unchanged'] += 1
            tally['became_positive'] += int(u>0 and previous==0)
            tally['became_zero'] += int(u==0 and previous>0)
            tally['gain_micro'] += max(0,u-previous)
            tally['loss_micro'] += max(0,previous-u)
        if first:
            raise ValueError('truncated inventory')
    return tally


def render(path,rows,units,pop,roads):
    stats = dict(roads={kind:t.copy() for kind,t in roads.items()},output=Counter(),
                 private_or_gate_subset=Counter(),blocks={'assigned':dict(
                     units=sum(units)//MICRO,population=sum(pop)//MICRO)})
    h.export(path,rows,units,pop,stats)
    return stats


def publish(files):
    linked = []
    try:
        for src,dest in files:
            os.link(src,dest)
            linked.append((src,dest))
    except OSError:
        for src,dest in reversed(linked):
            if dest.exists() and src.samefile(dest):
                dest.unlink()
        raise


def update(database,source,output,report,counts,baseline,review,boundaries,ledger,
           *,expected_sha256=COUNT_SHA256):
    """No network or mutable input. Build and validate before linking new outputs."""
    targets = (output,report,ledger)
    if len({p.resolve() for p in targets})!=3 or any(os.path.lexists(p) for p in targets):
        raise FileExistsError('choose three distinct, new output paths')
    inputs = dict(database=database,blocks=source,counts=counts,baseline=baseline,
                  review=review,boundaries=boundaries)
    hashes = {name:h.digest(path) for name,path in inputs.items()}
    if hashes['counts'] != expected_sha256:
        raise ValueError('unexpected Nevada November edition')
    stats = dict(source=hashes.copy(),roads=defaultdict(Counter),sides=Counter())
    roots = original(source)
    with counts.open(encoding='utf-8-sig',newline='') as f:
        records,splits,total = read_counts(f)
    stats['inventory'] = reconcile(roots,records,splits,total)
    stats['population_vintage'] = 2020
    stats['housing_vintage'] = '2020 baseline with separately supported November 2026 replacements'
    history = {}
    with review.open(encoding='utf-8-sig',newline='') as f:
        flags = review_flags(f,roots,records,history)
    shapes = boundary_records(boundaries,roots,records,history)
    stats['review'] = dict(blocks=len(history),flags=Counter(flags.values()))
    grid,blocks,screen = collect(source,roots,records,splits,flags,shapes,stats)
    del shapes,roots
    with closing(h.ledger(database)) as db:
        rows,_ = h.roads(db,grid,blocks,stats)
    mismatch = grid.mismatch
    del grid
    with ExitStack() as stack:
        tsv,summary,book = [Path(stack.enter_context(TemporaryDirectory(dir=p.parent)))/'staged'
                            for p in targets]
        old,units,population = assign(book,blocks,screen,mismatch,rows,records,flags,history,stats)
        del blocks,screen
        recreated = tsv.with_name('baseline')
        render(recreated,rows,old,population,stats['roads'])
        if h.digest(recreated)!=hashes['baseline']:
            raise ValueError('original weights differ from baseline, refusing to overlay')
        result = render(tsv,rows,units,population,stats['roads'])
        stats.update({k:result[k] for k in ('roads','output','private_or_gate_subset')})
        comparison = stats['comparison'] = compare(baseline,tsv)
        if comparison['gain_micro']-comparison['loss_micro']!=stats['totals']['assigned_delta']*MICRO:
            raise ValueError('chord changes differ from block ledger')
        stats['output']['sha256'] = h.digest(tsv)
        stats['ledger_sha256'] = h.digest(book)
        if any(h.digest(p)!=hashes[n] for n,p in inputs.items()):
            raise ValueError('input changed during preparation')
        summary.write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n',encoding='ascii')
        publish([(book,ledger),(summary,report),(tsv,output)])
    return stats
