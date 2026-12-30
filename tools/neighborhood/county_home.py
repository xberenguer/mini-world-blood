"""VCH1. Complementary Clark County household groups for one reviewed VNH1 edition."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
import json
from pathlib import Path
from struct import Struct

from tools.check_outer_pack import crc32c
from tools.neighborhood import county_frontage as src
from tools.neighborhood.county_frontage import ENROLLED, MICRO, PARENT, TOTAL, require
from tools.neighborhood.home_places import valid_area

REST = TOTAL - ENROLLED
HEADER = Struct('<4s7I')
ROW = Struct('<II4H')
MAPPED, NO_FRONTAGE, FALLBACK = 1, 2, 4
PINS = {
    'tiger': 'e16d93cb0120dfc730d1d96fc700f3fd1f622e0ac8ecde47cb107d377b5844f8',
    'boundaries': '20413ccf460b2424de0ace67d1e71789c7fd9a5ac0909e3bdb29b8388099e26d',
    'controls': '16bcf85714a02f794eee274cc025090cb280776db8ecc8472e6977e23b84b469',
    'ledger': '4231d419339838cdfa196082de65cd9572a483c894e117a9cbc82bd56a92f409',
    'weights': '3bd2ebe6efc121da8887a5b17661aa4f8338b6fd484e62398f273027ae9e47ad',
    'database': '786343d2bc2f7adddb3d063f3732921d242008e0089167fa06166e23d057fda7',
    'routes': '7b854dbb585166441242440e72e0f4cde443324efce0a7c0a98ecb5035bc166e',
    'blocks': 'a5d8683b340bc48845850d0e7a1825a0793c04922d622ff578d0c629402ebc3c',
    'trips': '03a0aeab046a967778575d09624562e31e9945bcfb1b5c0f10cf9c587e1fabda',
}


def rank(index):
    if 190000 <= index < 190064:
        return index-190000
    if ENROLLED+64 <= index < TOTAL:
        return index-ENROLLED
    return None


def lookup(ends, i):
    require(0 <= i < REST, 'unused rank outside edition')
    p = (4051*i+7321) % REST
    j = bisect_right(ends, p)
    return j+1, p-(ends[j-1] if j else 0)


def apportion(n, weights):
    """Hamilton allocation with fixed key order, no random tie breaks."""
    require(n >= 0 and all(x >= 0 for x in weights.values()), 'negative weight')
    if not n:
        return {}
    den = sum(weights.values())
    require(den, 'no support for an allocation')
    parts = {k: divmod(n*w, den) for k, w in weights.items() if w}
    result = {k: q for k, (q, _) in parts.items()}
    for k in sorted(parts, key=lambda k: (-parts[k][1], k))[:n-sum(result.values())]:
        result[k] += 1
    return {k: v for k, v in result.items() if v}


def deficits(n, weights, taken):
    """Inputs are a count of new ranks, relative support and already enrolled micros."""
    require(not (taken.keys()-weights.keys()) and min(taken.values(), default=0) >= 0,
            'unsupported deduction')
    total = sum(taken.values())+n*MICRO
    base = sum(weights.values())
    return apportion(n, {k: max(0, total*w-base*taken.get(k, 0)) for k, w in weights.items()})


def controls(path, groups):
    bg = {}
    county = None
    for a in src.table(path):
        key = a['geoid']
        if key == src.CLARK and a['acs'] == '2025-1y':
            require(county is None and int(a['occupied']) == TOTAL, 'county denominator')
            county = a
        elif a['acs'] == '2024-5y' and a['GEO_ID'].startswith('1500000US32003'):
            require(key not in bg and key == a['GEO_ID'][9:], 'unexpected block group')
            bg[key] = a
    require(county and bg.keys() == groups.keys() and len(bg) == 1325, 'control geography')
    return bg, county


def rates(row, county):
    n = int(row['occupied'])
    # B08301 includes workers in group quarters. Never encode more
    # household workers than the entire estimated population in housing.
    if not (n and 0 <= int(row['hh_zero']) <= n and
            0 <= int(row['workers']) <= min(7*n, int(row['in_housing']))):
        row, flag = county, FALLBACK
        n = int(row['occupied'])
    else:
        flag = 0
    return (flag, ((n-int(row['hh_zero']))*1000+n//2)//n,
            (int(row['workers'])*1000+n//2)//n)


def allocate(bg, county, blocks, by_route, slots, audit, *, observer=None):
    # Every route debits its actual enrolled indices. Fractional allocation
    # avoids converting frontage weights into claimed household locations.
    debt = Counter()
    for (_, count), weights in zip(slots, by_route, strict=True):
        debt.update(apportion(count*MICRO, weights))
    require(sum(debt.values()) == ENROLLED*MICRO and debt.keys() <= blocks.keys(), 'sample balance')
    occupied = {k: int(v['occupied']) for k, v in bg.items()}
    samples, mass, buckets = Counter(), Counter(), defaultdict(list)
    for key, b in blocks.items():
        group = key[:12]
        samples[group] += debt[key]
        mass[group] += b.units
        buckets[group].append(key)
    require(all(mass[k] for k in bg if occupied[k]), 'occupied BG lacks housing support')
    target = deficits(REST, occupied, samples)
    # An existing overfull BG cannot be fixed by relocating enrolled IDs.
    den = sum(occupied.values())
    surplus = {k: v*den - TOTAL*MICRO*occupied[k] for k, v in samples.items()
               if v*den > TOTAL*MICRO*occupied[k]}
    require(not surplus.keys() & target.keys(), 'double allocation in filled BG')
    audit.update(occupied=sum(occupied.values()), sample_micro=sum(samples.values()),
                 bg_total=len(bg), bg_new=len(target), bg_sampled=sum(v > 0 for v in samples.values()),
                 bg_both=sum(samples[k] > 0 for k in target),
                 bg_filled=sum(v > 0 and k not in target for k, v in samples.items()),
                 bg_zero=sum(v == 0 for v in occupied.values()),
                 bg_zero_sample_micro=sum(samples[k] for k in bg if not occupied[k]),
                 bg_over_target=len(surplus), excess_sample_micro=sum(surplus.values())//den,
                 new_without_bg_sample=sum(n for k, n in target.items() if not samples[k]),
                 held_inventory=sum(mass[k] for k in bg if not occupied[k]))
    stats = defaultdict(Counter)
    result = Counter()
    for ordinal, k in enumerate(sorted(bg), 1):
        n = target.get(k, 0)
        fallback, cars, workers = rates(bg[k], county)
        # Deduct at cell scale first, then split that cell's residual across
        # its supported blocks. Shared cells cannot absorb another full quota.
        units, booked, cells = Counter(), Counter(), defaultdict(list)
        for key in buckets[k]:
            b = blocks[key]
            cells[b.token].append(key)
            units[b.token] += b.units
            booked[b.token] += debt[key]
            stats[b.reason].update(blocks=1, units=b.units, sample_micro=debt[key])
        for token, amount in deficits(n, units, booked).items():
            subset = cells[token]
            assigned = deficits(amount, {i: blocks[i].units for i in subset},
                                {i: debt[i] for i in subset})
            for key, count in assigned.items():
                b = blocks[key]
                if observer is not None:
                    observer.capacity(ordinal, key, b, count, debt[key])
                flags = fallback | (MAPPED if token else 0) | (0 if b.mm else NO_FRONTAGE)
                result[ordinal, token, flags, cars, workers] += count
                stats[b.reason]['new'] += count
                if not debt[key]:
                    audit['new_without_route_support'] += count
    require(sum(v['new'] for v in stats.values()) == REST, 'scope balance')
    audit['scope'] = dict(stats)
    return result


def encode(rows):
    payload = bytearray()
    end = mapped = 0
    for (bg, token, flags, cars, workers), count in sorted(rows.items()):
        require(count > 0, 'empty group')
        end += count
        if token:
            mapped += count
        payload += ROW.pack(end, token, bg, flags, cars, workers)
    require(end == REST, 'wrong complementary population')
    return HEADER.pack(b'VCH1', 1, PARENT, ENROLLED, REST, len(rows), mapped, crc32c(payload)) + payload


def decode(data):
    require(len(data) >= HEADER.size, 'short file')
    magic, version, parent, sampled, rest, groups, mapped, crc = HEADER.unpack_from(data)
    buf = memoryview(data)[HEADER.size:]
    require((magic, version, parent, sampled, rest) == (b'VCH1', 1, PARENT, ENROLLED, REST)
            and 0 < groups <= REST and len(buf) == groups*ROW.size and crc32c(buf) == crc,
            'bad edition, length or checksum')
    previous = (0, 0, 0)
    total = inside = 0
    rows = {}
    for end, token, bg, flags, cars, workers in ROW.iter_unpack(buf):
        require(total < end <= REST and 1 <= bg <= 1325 and flags <= 7
                and cars <= 1000 and workers <= 7000 and previous < (bg, token, flags),
                'invalid group')
        require(bool(token) == bool(flags & MAPPED) and
                (not token or valid_area(token) and ((token >> 22) & 3) == 2), 'invalid area')
        if token:
            inside += end-total
        rows[bg, token, flags, cars, workers] = end-total
        previous, total = (bg, token, flags), end
    require((total, inside) == (REST, mapped), 'unbalanced groups')
    return rows


def compile_groups(paths, *, observer=None):
    for key, pin in PINS.items():
        with paths[key].open('rb') as f:
            require(file_digest(f, 'sha256').hexdigest() == pin, 'unexpected input '+key)
    audit = Counter()
    slots = src.enrollment(paths['trips'])
    regions = src.boundaries(paths['boundaries'])
    bg, county = controls(paths['controls'], regions)
    inventory, grid = src.inventory(paths['tiger'], paths['ledger'], regions, audit)
    del regions
    routes = src.route_weights(paths['database'], paths['weights'], paths['blocks'],
                               paths['routes'], slots, inventory, grid, audit, observer=observer)
    rows = allocate(bg, county, inventory, routes, slots, audit, observer=observer)
    data = encode(rows)
    require(decode(data) == rows, 'failed round trip')
    audit.update(enrolled=ENROLLED, remaining=REST, total=TOTAL, groups=len(rows),
                 cells=len({k[1] for k in rows if k[1]}),
                 bg_off_map_only=len({k[0] for k in rows if not k[1]}-{k[0] for k in rows if k[1]}),
                 groups_off_map=sum(not k[1] for k in rows),
                 mapped=sum(v for k, v in rows.items() if k[1]),
                 off_map=sum(v for k, v in rows.items() if not k[1]),
                 mapped_no_frontage=sum(v for k, v in rows.items() if k[1] and k[2] & NO_FRONTAGE),
                 fallback=sum(v for k, v in rows.items() if k[2] & FALLBACK))
    return data, dict(audit, bytes=len(data), crc32c=f'{crc32c(data):08x}',
                      sha256=sha256(data).hexdigest(), pins=PINS)


def main():
    parser = ArgumentParser(description=__doc__)
    for key in (*PINS, 'output', 'report'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = vars(parser.parse_args())
    paths = args['output'], args['report']
    require(paths[0].resolve() != paths[1].resolve() and
            not any(p.exists() or p.is_symlink() for p in paths), 'use distinct new output files')
    data, document = compile_groups(args)
    with args['output'].open('xb') as out, args['report'].open('x', encoding='ascii') as report:
        out.write(data)
        print(json.dumps(document, indent=2, sort_keys=True), file=report)


if __name__ == '__main__':
    main()
