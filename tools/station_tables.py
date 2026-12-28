"""Reproduce the regional hourly pack's counter and directed anchor tables.

Read the registered Nevada extract and station response off-line. The five
listed supplemental cuts were checked against the signed I-15 mainlines.
They provide daily scales only. Refuse to reuse one with new geometry.
Route selectors derived from © OpenStreetMap contributors (ODbL 1.0).
"""
from argparse import ArgumentParser
import csv
from pathlib import Path

import station_fit as fit
from outer_network import records


# Travel order, including the same-direction through lane from each signed
# junction to the subsequent merge. A station label is not an exit sign.
FREEWAYS = {
    ('25', 'S'): (523564646, 1018452325, 619107377, 172367246, 619108269, 25680082),
    ('25', 'N'): (33173414, 619108172, 1521957992, 1521957993, 1521957991,
                  25680083, 619107774, 1521957986, 25680081),
    ('64', 'S'): (1531392888, 620771510, 25794430, 25794429, 52825140),
}
# NDOT, travel, role, date-specific distance along the checked pilot in m, links
RAMPS = {
    '0030020': ('N', 'off', 287.56, (1521957990, 1521957988, 1521957987, 1521957989, 14290383)),
    '0030025': ('S', 'off', 251.84, (177553853, 1027607792)),
    '0030026': ('S', 'on', 369.70, (14281896, 1483259239)),
    '0030027': ('N', 'on', 61.00, (14287613, 1521957994)),
    '0030127': ('S', 'off', 269.32, (881733559,)),
}


def audit(counter, match):
    data = counter.a
    return dict(station=counter.id, route=data['ROUTE_NAME'], role=counter.s.role,
                travel=counter.s.direction, exit=counter.s.exit,
                lat=data['LAT_DECIMAL'], lon=data['LON_DECIMAL'],
                observed_aadt_2025=data['AADT_2025'], fit=match.kind,
                reason=match.why, parent_trace=match.proof)


def anchors(counter, match):
    for hit in match.picks:
        for sign in ((hit.travel,) if hit.travel else (1, -1)):
            yield dict(station=counter.id, fit=match.kind, rank=hit.rank, way=hit.wid,
                       sign=sign, east_m=round(hit.e, 3), north_m=round(hit.n, 3))


def trace(ways, ordered, motorway):
    nodes = []
    for way in ordered:
        tags, track = ways[way]
        if (not track or tags.get('oneway') != 'yes' or
                (nodes and nodes[-1] != track[0][0])):
            raise ValueError(f'missing or discontinuous link {way}')
        if motorway and ('I 15' not in tags.get('ref', '').split(';')
                         or tags['highway'] != 'motorway'):
            raise ValueError(f'not a signed I-15 carriageway {way}')
        nodes.extend(point[0] for point in track[1 if nodes else 0:])
    return nodes


def signed_parent(tags, through, exit_number, parent, role):
    if len(through) != len(set(through)) or parent not in through:
        raise ValueError('missing or ambiguous parent')
    signs = [(i, tags[n].get('ref')) for i, n in enumerate(through)
             if tags.get(n, {}).get('highway') == 'motorway_junction']
    positions = [i for i, ref in signs if ref == exit_number]
    if len(positions) != 1:
        raise ValueError('missing or ambiguous exit sign')
    a, b = positions[0], through.index(parent)
    if ((role == 'off' and b != a) or (role == 'on' and b <= a)
            or any(a < i <= b and ref for i, ref in signs)):
        raise ValueError('exit or merge does not match the signed direction')
    return through[a]


def supplemental(directory, rows):
    need = {way for ls in FREEWAYS.values() for way in ls}
    need.update(way for *_, ls in RAMPS.values() for way in ls)
    ways = {wid: (t, track) for wid, rank, t, track in records(directory, 'ways') if wid in need}
    junctions = {i for t, p in ways.values() for i, _, _ in p}
    tags = {i: t for i, _, _, t in records(directory, 'nodes') if i in junctions}
    for sid, (direction, role, distance, links) in RAMPS.items():
        c, r = rows[sid]
        a = c.a
        hits = [h for h in c.hits if h.dist <= 28 and fit.expansion(h.e, h.n)]
        if (r.kind != 'hold' or r.why != 'exit unverified' or not hits or
                (len(hits) > 1 and hits[1].dist < hits[0].dist + 6) or
                hits[0].travel != 1 or hits[0].endgap < 2 or hits[0].wid not in links or
                c.s.direction != direction or c.s.role != role or
                a['StationType'] != 'ShortTerm' or a['Visible'] != 'Y' or
                a['ROUTE_NAME'] != 'IR15' or not a['AADT_2025'] or
                f'{direction}/B {role}-ramp' not in a['LOCATION_D'] or
                f'Exit {c.s.exit}' not in a['LOCATION_D']):
            raise ValueError(f'changed ramp evidence for {sid}')
        hit = hits[0]
        chain = trace(ways, links, False)
        through = trace(ways, FREEWAYS[c.s.exit, direction], True)
        parent = chain[0] if role == 'off' else chain[-1]
        signed = signed_parent(tags, through, c.s.exit, parent, role)
        yield dict(station=sid, way=hit.wid, sign=1,
                   east_m=round(hit.e, 3), north_m=round(hit.n, 3),
                   entry=chain[0], exit_node=chain[-1], ways=','.join(map(str, links)),
                   direction=direction, role=role, exit=c.s.exit, signed_node=signed,
                   parent=parent, aadt=int(a['AADT_2025']), station_m=distance)


def write(path, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=rows[0], delimiter='\t', lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    print(path.name, len(rows))


def main():
    parser = ArgumentParser(description=__doc__)
    for key in ('directory', 'ndot', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    rows = fit.assign(args.directory / 'ways.jsonl', args.ndot)
    pairs = [rows[sid] for sid in sorted(rows)]
    audit_rows = [audit(c, r) for c, r in pairs]
    points = [p for c, r in pairs for p in anchors(c, r)]
    ramps = list(supplemental(args.directory, rows))
    args.output.mkdir()
    for name, records_ in [('audit', audit_rows), ('anchors', points), ('ramps', ramps)]:
        write(args.output / f'{name}.tsv', records_)


if __name__ == '__main__':
    main()
