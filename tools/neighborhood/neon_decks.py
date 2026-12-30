"""Finite overhead road strokes for the north I-15 continuation.

Key each group by directed way ID and source chord index. Geometry
© OpenStreetMap contributors, ODbL 1.0.
"""
import json
import math

from .owner_replay import city
from .. import valley_roads as vr

od = city.decks

TOP = -1664 * 64
BOTTOM = 0
HALO_M = 24.0  # same fitter, shade and receiver allowance as outer_decks.group


def stream(db):
    meta = dict(db.execute('SELECT key,value FROM meta'))
    if (meta.get('q'), meta.get('verified'), meta.get('sha256')) != ('64', '1', vr.SHA):
        raise ValueError('Expected verified Nevada Q64 road census')
    lower, upper = {}, {}
    sql = """SELECT id,rank,tags FROM ways
             WHERE highway='motorway' OR tags LIKE '%"bridge"%'
             ORDER BY id"""
    for way, rank, raw in db.execute(sql):
        tags = json.loads(raw)
        main = tags.get('highway') == 'motorway' and 'I 15' in tags.get('ref','').split(';')
        z = od.grade(tags)
        if not main and not z:
            continue
        if any(tags.get(k,'no') != 'no' for k in ('tunnel','covered','indoor')):
            if main:
                raise ValueError('Check enclosed mainline')
            continue
        if not main and tags.get('highway') not in vr.HIGHWAYS:
            continue
        rows = tuple(db.execute('SELECT seq,node_id,x64,y64 FROM vertices WHERE way_id=? ORDER BY seq', (way,)))
        if len(rows)<2 or any(i != v[0] for i,v in enumerate(rows)):
            raise ValueError('Missing census segment')
        track = tuple(v[1:] for v in rows)
        if main:
            if not any(-1880*64 < p[2] < 150*64 for p in track):
                continue
            if z is None or tags.get('oneway') not in ('yes','1'):
                raise ValueError('Unverified mainline direction or grade')
            lower[way] = (way, rank, tags, track)
        elif (min(p[1] for p in track) <= 300*64 and max(p[1] for p in track) >= -920*64
              and min(p[2] for p in track) <= 150*64 and max(p[2] for p in track) >= -1880*64):
            upper[way] = (way, vr.HIGHWAYS[tags['highway']], tags, track)
    return lower, upper


def segment_gap(a,b,c,d):
    if od.crossing(a,b,c,d) is not None:
        return 0.
    return min(od.distance(a,c,d), od.distance(b,c,d), od.distance(c,a,b), od.distance(d,a,b))


def prepare(db, offset_m=32.0, halo_m=HALO_M):
    """Return (flat references, direct crossings, source tracks, contributing deck records).

    offset_m is a search bound, never an increase in physical width. Default
    bounds both the original MapBrush and fitted regional mainline lanes.
    Each finite row must still be tested at the actual vehicle/receiver.
    """
    if not 0 <= offset_m <= 3276.8 or not 0 <= halo_m <= 100:
        raise ValueError('Search bounds must be nonnegative metres')
    lower, upper = stream(db)
    bins = od.index(upper.values(), vr.width)
    hits = od.find(bins, lower.values())
    crossings = tuple(sorted((k,h) for k,events in hits.items() for h in events
                             if TOP <= h.centre[1] < BOTTOM))
    # Only verified strict crossings. Search on both sides of split way IDs.
    # The same GIS stroke must not vanish at the next lower or upper vertex.
    pieces = {}
    for k,h in crossings:
        z = od.grade(upper[h.upper][2])
        # Index the whole verified deck before the finite distance cut.
        # A ramp can bend back toward the next split outside the crossing
        # tangent's search circle. This also covers the lamp footprint.
        for row in h.pieces:
            pieces[(h.upper,row)] = z
    result, evidence = {}, {}
    for way,_,tags,track in lower.values():
        z = od.grade(tags)
        for seq,(p,q) in enumerate(zip(track,track[1:])):
            a,b = p[1:],q[1:]
            if min(a[1],b[1]) >= BOTTOM or max(a[1],b[1]) < TOP or a == b:
                continue
            rows = []
            for (key,row),zz in pieces.items():
                if zz<=z:
                    continue
                # Fast AABB then true finite separation in unprojected metres.
                reach = row[4]/20 + offset_m + halo_m
                pad = math.ceil(reach * 64 * .39) + 1
                if (max(a[0],b[0])+pad < min(row[0],row[2]) or min(a[0],b[0])-pad > max(row[0],row[2])
                    or max(a[1],b[1])+pad < min(row[1],row[3]) or min(a[1],b[1])-pad > max(row[1],row[3])):
                    continue
                if segment_gap(a,b,row[:2],row[2:4]) <= reach:
                    rows.append((key,row))
            group = tuple(sorted({r for k,r in rows}))
            if len(group)>64:
                raise ValueError('Exceeded 64 finite strokes per group')
            result[way,seq] = group
            evidence[way,seq] = tuple(sorted(rows))
    return result, crossings, lower, evidence


def bind(groups, lookup, way_id, seq, code=0):
    """Use existing Groups.ids, refusing grouped owner-bit combinations as rim_deck_valid does."""
    if code not in range(4):
        raise ValueError('Expected the two low flags only')
    rows = lookup.get((way_id,seq), ())
    if code & 1 and rows:
        raise ValueError('rim_deck_valid forbids an owned point with a group')
    if len(rows)>64:
        raise ValueError('Deck group too large')
    index = groups.ids.setdefault(rows, len(groups.ids))
    if index >= 1<<14:
        raise ValueError('Too many deck groups')
    return code | (index << 2)
