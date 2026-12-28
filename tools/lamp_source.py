"""Offline position staging for VLP1. No network, runtime or third-party modules.

City of Las Vegas municipal inventory and an OSM-derived regional road survey.
See SOURCES.md for provenance and reuse limits. Python 3.10 or later.
"""
import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import ceil, hypot, isfinite
from pathlib import Path
from typing import NamedTuple


@dataclass(frozen=True)
class Edition:
    manifest: str
    nodes: str
    ways: str
    records: int
    positions: str


REVIEWED = Edition(
    '2ddb80d71e3066c5b13d43931fc71ff5c7a3871eec3ebc74aeb03bd9bc177ff0',
    'd4df1e4f9d05a1b862595ff07893927f85ecf075f94e3c86055a394e661599f6',
    '8c48fb2faed91a86b0dffb7b13468d92ab86e5fa4e565f747bf72e69ea61618c',
    54460,
    '4e69007a7e361b2c894faef71c6617b30b272beb9ffd6cbddc68c840c9bf5f37',
)
FIELDS = ('objectid jurisdiction x64 y64 way segment from_node to_node fraction side '
          'axis_m model_width_m beyond_edge_m width_basis second_way_axis_m rank highway access road')
Q = 64
OUTER = (-18944, -10752, 13824, 10752)
CITY = (-6243, -1664, 4893, 3200)
SEAM = (-6245, -1666, 4895, 3202)
GRID = 16 * Q
RADIUS = 24
A, B, C, D = .277079, -.267761, -.186376, -.195327
DET = (A * D - B * C) * Q
PAD_X = ceil(Q * RADIUS * hypot(A, B))
PAD_Y = ceil(Q * RADIUS * hypot(C, D))
PUBLIC = {'CLV', 'CNTY', 'NDOT', 'NLV'}
CLASSES = {'residential', 'unclassified', 'living_street', 'tertiary', 'secondary', 'primary'}
OK = {'yes', 'public', 'designated', 'official'}
OFF = {'false', '0', 'no'}
ACCESS = ('access', 'vehicle', 'motor_vehicle', 'motorcar')
PAVED = {None, 'asphalt', 'concrete', 'paved', 'concrete:plates', 'concrete:lanes',
         'paving_stones', 'cobblestone', 'sett', 'bricks', 'chipseal'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked_page(file, digest):
    with file.open('rb') as stream:
        raw = stream.read(320001)
    require(len(raw) <= 320000 and sha256(raw).hexdigest() == digest,
            f'Unexpected or oversized input {file.name}')
    return json.loads(raw)


def inventory(folder, edition):
    """Exhaust this iterator before exposing a result, including a single type."""
    manifest = checked_page(folder / 'manifest.json', edition.manifest)
    pages = (edition.records + 999) // 1000
    names = [f'lamps-{i:03d}.json' for i in range(pages)]
    require(sorted(manifest['hashes']) == names == sorted(p.name for p in folder.glob('lamps-*.json')),
            'Page set differs from the inventory')
    status = Counter()
    last = 0
    for index, name in enumerate(names):
        page = checked_page(folder / name, manifest['hashes'][name])
        require(page['geometryType'] == 'esriGeometryPoint' and page['spatialReference']['wkid'] == 4326,
                'Expected geographic points')
        require(len(page['features']) == min(1000, edition.records - index * 1000), 'Incomplete page')
        for feature in page['features']:
            a = feature['attributes']
            require(type(a['OBJECTID']) is int and a['OBJECTID'] > last, 'Repeated or unordered OBJECTID')
            last = a['OBJECTID']
            status[a['STATUS']] += 1
            g = feature.get('geometry')
            if g:
                require(all(isfinite(g[k]) for k in ('x', 'y')), 'Non-finite geometry')
            yield a, g
        del page
    require(status == manifest['status'] and sum(status.values()) == edition.records, 'Inventory totals differ')


def checked_lines(stream, digest, label):
    """Binary JSONL, including original LF endings. Hash while streaming once."""
    h = sha256()
    for line in stream:
        h.update(line)
        yield json.loads(line)
    require(h.hexdigest() == digest, f'Unexpected {label} stream')


def project(lon, lat):
    e = (lon + 115.1728) * 90000
    n = (lat - 36.1142) * 111000
    return round((830.8245 + A*e + B*n) * Q), round((513.8031 + C*e + D*n) * Q)


def metres(x, y):
    return complex(D*x - B*y, A*y - C*x) / DET


def inside(x, y, box):
    l, t, r, b = box
    return l*Q <= x < r*Q and t*Q <= y < b*Q


class Hit(NamedTuple):
    distance: float
    way: int
    index: int
    a: int
    b: int
    fraction: float
    side: str
    info: tuple


@dataclass(slots=True)
class Lamp:
    oid: int
    x: int
    y: int
    jurisdiction: str
    why: str
    best: Hit | None = None
    second: float = float('inf')
    close: bool = False
    blocked: bool = False
    on_road: bool = False


def eligibility(a):
    if a['STATUS'] != 'X':
        return 'status'
    if a['CONDITION'] != 'GOOD':
        return 'condition'
    if a['JDICTION'] not in PUBLIC:
        return 'jurisdiction'
    return ''


def candidates(folder, edition):
    items = []
    counts = Counter()
    for a, g in inventory(folder, edition):
        if not g:
            counts['missing'] += 1
            continue
        x, y = project(g['x'], g['y'])
        if not inside(x, y, OUTER):
            counts['outside'] += 1
        elif inside(x, y, CITY):
            counts['city'] += 1
        else:
            # Keep even ineligible neighbors for duplicate suppression.
            items.append(Lamp(a['OBJECTID'], x, y, a['JDICTION'], eligibility(a)))
    return items, counts


def corridor(t, rank):
    """Full modeled width in metres, following valley_roads and valley_streets."""
    m = re.fullmatch(r"(\d{1,3}(?:\.\d+)?)\s*(m|ft|feet|')?", t.get('width', '').strip())
    if m:
        width = float(m[1]) * (1 if m[2] in (None, 'm') else .3048)
        if 2.5 <= width <= 48:
            return round(width*10)/10, 'width'
    count = t.get('lanes', '')
    tagged = bool(re.fullmatch('[1-9]|1[0-2]', count))
    one = t.get('oneway') in ('yes', '1', '-1') or t.get('junction') == 'roundabout'
    n = int(count) if tagged else 3 if rank == 7 else 1 if rank == 2 or (rank == 1 and one) else 2
    lane, shoulder = {7:(36,38), 6:(36,20), 5:(35,10), 2:(36,20), 1:(31,5)}.get(rank, (33,8))
    dm = min(480, n*lane + shoulder)
    if not tagged and t['highway'] in ('service', 'living_street'):
        dm = min(dm, 50)
    return dm/10, 'lanes' if tagged else 'class'


def hold(t):
    if t['highway'] not in CLASSES or not t.get('name', '').strip():
        return 'road_class'
    markers = ('bridge', 'tunnel', 'covered', 'ford', 'barrier', 'construction', 'disused', 'temporary')
    if t.get('layer', '0') != '0' or any(t.get(k, 'no') not in OFF for k in markers):
        return 'structure'
    if t.get('service') or t.get('surface') not in PAVED or t.get('opening_hours', '24/7') != '24/7':
        return 'surface_access'
    if any(k.split(':')[0] in ACCESS and v not in OK for k, v in t.items()):
        return 'access'
    return 'lit_conflict' if t.get('lit') in OFF else ''


def neighbors(grid, x, y, u, v):
    for i in range((min(x,u)-PAD_X)//GRID, (max(x,u)+PAD_X)//GRID+1):
        for j in range((min(y,v)-PAD_Y)//GRID, (max(y,v)+PAD_Y)//GRID+1):
            yield from grid.get((i,j), ())


def build_grid(items):
    grid = defaultdict(list)
    for p in items:
        for q in neighbors(grid, p.x, p.y, p.x, p.y):
            if abs(metres(p.x-q.x,p.y-q.y)) <= 2 or (p.x//Q,p.y//Q) == (q.x//Q,q.y//Q):
                p.close = q.close = True
        grid[p.x//GRID, p.y//GRID].append(p)
    return grid


def consider(p, w, i, n, m, delta, chord, info):
    frac = max(0., min(1., (delta/chord).real))
    dist = abs(delta-chord*frac)
    if dist > RADIUS:
        return
    if dist < info[2]/2:
        p.on_road = True
    old = p.best
    if old and dist >= old.distance:
        if old.way != w:
            p.second = min(p.second, dist)
        return
    if old and old.way != w:
        p.second = old.distance
    side = 'L' if (chord.conjugate()*delta).imag > 0 else 'R'
    p.best = Hit(dist, w, i, n, m, frac, side, info)


def match(items, nodes, ways):
    grid = build_grid(items)
    gated = set()
    for nid, x, y, t in nodes:
        if (t.get('barrier','no') in OFF | {'kerb','entrance'} and
                t.get('railway') != 'level_crossing' and all(t.get(k,'yes') in OK for k in ACCESS)):
            continue
        if t.get('railway') != 'level_crossing':
            gated.add(nid)
        for p in neighbors(grid, x, y, x, y):
            if abs(metres(p.x-x,p.y-y)) <= 20:
                p.blocked = True
    for w, rank, t, points in ways:
        info = None
        for i, ((n,x,y),(m,u,v)) in enumerate(zip(points,points[1:])):
            if x == u and y == v:
                continue
            for p in neighbors(grid, x, y, u, v):
                if p.why or not (min(x,u)-PAD_X <= p.x <= max(x,u)+PAD_X and
                                 min(y,v)-PAD_Y <= p.y <= max(y,v)+PAD_Y):
                    continue
                # All competitors matter, even ones ineligible for assignment.
                if info is None:
                    reason = hold(t) or ('gate_way' if any(q[0] in gated for q in points) else '')
                    access = 'explicit' if any(k in t for k in ACCESS) else 'default'
                    info = (t.get('name',''), t['highway'], *corridor(t,rank), reason, rank, access)
                consider(p,w,i,n,m,metres(p.x-x,p.y-y),metres(u-x,v-y),info)


def decision(p):
    if p.why:
        return p.why
    if inside(p.x, p.y, SEAM):
        return 'seam'
    if p.close:
        return 'near_record'
    if p.blocked:
        return 'near_control'
    a = p.best
    if a is None:
        return 'beyond_24m'
    _, _, width, _, reason, _, _ = a.info
    if reason:
        return reason
    if a.fraction in (0,1):
        return 'vertex'
    if p.second-a.distance < 3:
        return 'ambiguous'
    if p.on_road or a.distance < max(2,width/2):
        return 'inside_road'
    return 'far' if a.distance > min(17,width/2+6) else 'accept'


def row(p):
    a = p.best
    name, h, width, basis, _, rank, access = a.info
    return (p.oid, p.jurisdiction, p.x, p.y, a.way, a.index, a.a, a.b, f'{a.fraction:.6f}', a.side,
            f'{a.distance:.3f}', width, f'{a.distance-width/2:.3f}', basis,
            f'{p.second:.3f}' if isfinite(p.second) else '>24', rank, h, access, name)


def stage(snapshot, nodes, ways, edition=REVIEWED):
    """Return canonical CSV bytes and an audit summary. Both streams are binary."""
    items, counts = candidates(snapshot, edition)
    match(items, checked_lines(nodes, edition.nodes, 'node'), checked_lines(ways, edition.ways, 'way'))
    dest = io.StringIO(newline='')
    writer = csv.writer(dest, lineterminator='\n')
    writer.writerow(FIELDS.split())
    authorities = Counter()
    for p in items:
        result = decision(p)
        counts[result] += 1
        if result == 'accept':
            writer.writerow(row(p))
            authorities[p.jurisdiction] += 1
    data = dest.getvalue().encode('utf-8')
    digest = sha256(data).hexdigest()
    require(digest == edition.positions, f'Unexpected positions digest {digest}')
    return data, dict(positions_sha256=digest, bytes=len(data), counts=counts, accepted_by_authority=authorities)


def lookup(snapshot, ids, edition=REVIEWED):
    """Snapshot TYPE only, joined by the private positions.csv objectid field."""
    wanted = set(ids)
    types = {}
    for a, _ in inventory(snapshot, edition):
        if a['OBJECTID'] in wanted:
            types[a['OBJECTID']] = a.get('TYPE')
    require(types.keys() == wanted, 'Unknown OBJECTID in this snapshot')
    return dict(manifest_sha256=edition.manifest, recorded_type=types)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    prep = commands.add_parser('prepare', help='stage private positions.csv for the VLP1 generator')
    prep.add_argument('snapshot', type=Path)
    prep.add_argument('nodes', type=Path)
    prep.add_argument('ways', help='ways.jsonl path or - for a binary stdin stream')
    prep.add_argument('output', type=Path)
    types = commands.add_parser('lookup', help='read historical TYPE for one or more snapshot IDs')
    types.add_argument('snapshot', type=Path)
    types.add_argument('objectid', nargs='+', type=int)
    args = parser.parse_args()
    if args.command == 'lookup':
        info = lookup(args.snapshot, args.objectid)
    else:
        with args.nodes.open('rb') as nodes:
            if args.ways == '-':
                data, info = stage(args.snapshot, nodes, sys.stdin.buffer)
            else:
                with Path(args.ways).open('rb') as ways:
                    data, info = stage(args.snapshot, nodes, ways)
        with args.output.open('xb') as out:
            out.write(data)
    print(json.dumps(info, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
