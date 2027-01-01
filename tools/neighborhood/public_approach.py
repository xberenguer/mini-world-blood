"""Optional, append-only public service fragments. Never authorize a gate.

Data © OpenStreetMap contributors, ODbL 1.0. Work in census Q64, using
survey node identities only. Retain the original per-way exclusion reason.
"""
from array import array
from collections import defaultdict, deque
from functools import lru_cache
import json
from math import floor

from .owner_replay import net, track
from ..outer_curves import ground


def xy(p):
    return ground((p[-2]/64, p[-1]/64))


def clear(a, b, bins):
    """Keep a 12 m guard around all passage nodes, including other ways."""
    d = b-a
    if abs(d) < 0.35 or abs(d) > 400:
        return False
    for i in range(floor((min(a.real,b.real)-12)/32), floor((max(a.real,b.real)+12)/32)+1):
        for j in range(floor((min(a.imag,b.imag)-12)/32), floor((max(a.imag,b.imag)+12)/32)+1):
            for p in bins.get((i,j), ()):
                fraction = max(0., min(1., ((p-a)/d).real))
                if abs(p-(a+d*fraction)) < 12:
                    return False
    return True


def permitted(raw, access, mask, rank):
    # Only an additional veto on top of the original eligibility decision.
    if access != 'open' or not mask or raw['highway'] not in (
            'residential','living_street','unclassified','tertiary','secondary','primary','service'):
        return None
    if raw.get('layer','0') != '0' or raw.get('level','0') != '0':
        return None
    if any(raw.get(k,'no') not in net.NO for k in (
            'bridge','covered','tunnel','indoor','area','proposed','ford','junction','military')):
        return None
    if raw.get('location') not in (None,'surface') or raw.get('parking') in ('underground','multi-storey'):
        return None
    if any('conditional' in k or k.startswith(('turn:', 'turn_lanes','restriction','change:'))
           or k == 'turn' or (k.split(':')[0] in ('access','vehicle','motor_vehicle','motorcar')
           and v not in ('yes','public','designated','official')) for k,v in raw.items()):
        return None
    t = raw.copy()
    if t['highway']=='service':
        if t.get('service') not in (None,'access','parking_aisle','alley'):
            return None
        if t.get('service') in ('parking_aisle','alley'):
            t['service']='local_access'
    ds = net.directions(t)
    if not ds or any(not mask & (1 if d>0 else 2) for d in ds):
        return None
    if any(not net.lanes(t,d,len(ds)==1,rank)[1] for d in ds):
        return None
    return t,ds


def fragments(db, kept, held, stats):
    """Return isolated directions with a signed arrival AND departure witness.

    Only already retained, fully ungated ways can witness either end.
    Keep a disconnected pocket behind a gate out of the anchor set.
    """
    ban, via = set(),set()
    for members, in db.execute('SELECT members FROM turns'):
        for role,typ,k in json.loads(members):
            if typ=='w': ban.add(k)
            if typ=='n': via.add(k)
    gates=set()
    bins=defaultdict(list)
    for n,x,y in db.execute('SELECT node_id,x64,y64 FROM passage JOIN nodes ON id=node_id'):
        z=xy((x,y))
        gates.add(n)
        bins[floor(z.real/32),floor(z.imag/32)].append(z)
    bad = gates | via

    @lru_cache(4096)
    def ways(n):
        return tuple(k for k, in db.execute(
            'SELECT way_id FROM way_nodes WHERE node_id=? ORDER BY way_id',(n,)) if k in kept)

    @lru_cache(4096)
    def way(k):
        if k in ban: return None
        row=db.execute('SELECT tags,access,dirs,rank FROM ways WHERE id=?',(k,)).fetchone()
        if not row: return None
        raw=json.loads(row[0])
        allow=permitted(raw,*row[1:])
        if not allow: return None
        t,ds=allow
        path=track(db,k)
        nodes={p[0]:i for i,p in enumerate(path)}
        if len(nodes)!=len(path) or (k in kept and any(n in gates for n in nodes)):
            return None
        return t,ds,path,nodes,row[3]

    @lru_cache(4096)
    def marker(n):
        return json.loads(db.execute('SELECT tags FROM nodes WHERE id=?',(n,)).fetchone()[0])

    def witness(path, incoming):
        # Walk backward to prove inbound travel, forward for egress.
        # Stop at a signed, usable street edge, never at a bare node.
        a,b=(path[0],path[1]) if incoming else (path[-1],path[-2])
        blocked={p[0] for p in path}
        q=deque([(a,xy(a)-xy(b),(),0.,frozenset())])
        seen=set()
        while q and len(seen)<192:
            p,delta,chain,dist,prior=q.popleft()
            n=p[0]
            for k in ways(n):
                record=way(k)
                if not record: continue
                tags,ds,line,indices,rank=record
                i=indices[n]
                for d in ds:
                    j=i+(-d if incoming else d)
                    if not 0<=j<len(line): continue
                    nxt=line[j]
                    nn=nxt[0]
                    if nn in bad or nn in prior or nn in blocked: continue
                    v=xy(nxt)-xy(p)
                    if abs(delta)<0.35 or abs(v)<0.35 or (v/delta).real < -.25*abs(v/delta): continue
                    if not clear(xy(p),xy(nxt),bins): continue
                    if (n,k,nn) in seen: continue
                    seen.add((n,k,nn))
                    link=(k,d,nn,n) if incoming else (k,d,n,nn)
                    trail=chain+(link,)
                    if tags['highway'] in ('tertiary','secondary','primary'):
                        return trail[::-1] if incoming else trail
                    if len(trail)<20 and dist+abs(v)<=320:
                        q.append((nxt,v,trail,dist+abs(v),prior|{n}))
        return ()

    for k in sorted(k for k,v in held.items() if v=='unverified access or egress'):
        p=track(db,k)
        gate_idx=[i for i,a in enumerate(p) if a[0] in gates]
        if not gate_idx:
            stats['no barrier on excluded service']+=1
            continue
        record=way(k)
        if not record or record[0]['highway']!='service':
            stats['service veto']+=1
            continue
        t,ds,line,indices,rank=record
        # Never include either chord adjacent to the cut. An interior
        # island between two barriers is not evidence of public access.
        for lo,hi in ((0,gate_idx[0]),(gate_idx[-1]+1,len(line))):
            contacts=[i for i in range(lo,hi) if line[i][0] not in bad and ways(line[i][0])]
            for i,j in zip(contacts,contacts[1:]):
                q=line[i:j+1]
                if any(z[0] in bad or net.closed_node(marker(z[0])) for z in q): continue
                if any(net.control(marker(z[0]),d) for z in q[1:-1] for d in ds): continue
                if any(not (net.OUTER[0]*64<=x<net.OUTER[2]*64 and
                            net.OUTER[1]*64<=y<net.OUTER[3]*64) for _,x,y in q): continue
                points=list(map(xy,q))
                length=sum(abs(b-a) for a,b in zip(points,points[1:]))
                if length<12 or any(not clear(a,b,bins) for a,b in zip(points,points[1:])): continue
                if any(((c-b)/(b-a)).real < 0 for a,b,c in zip(points,points[1:],points[2:])): continue
                a,b=q[0][0],q[-1][0]
                coords=array('i',(v for point in q for v in point[1:]))
                first=net.bearing(q[1][1]-q[0][1],q[1][2]-q[0][2])
                last=net.bearing(q[-1][1]-q[-2][1],q[-1][2]-q[-2][2])
                strip=net.Strip(k,rank,t,a,b,coords,first,last,net.keys(t),
                                marker(a),marker(b),False,False)
                for edge in net.strands(strip,ds):
                    if len(edge.offsets)!=1 or abs(edge.offsets[0])>18: continue
                    if len(ds)>1 and not edge.offsets[0]: continue
                    travel=q[::edge.d]
                    enter=witness(travel,True)
                    if not enter: continue
                    leave=witness(travel,False)
                    if not leave: continue
                    yield edge,i,j,length,enter,leave,bins


def isolated(db, kept, held, stats, flow):
    for edge,i,j,length,enter,leave,bins in fragments(db,kept,held,stats):
        if flow.activity(edge)>2 or flow.approach_flags(edge,0):
            continue
        # Audit the exact right-hand lane after Q64 rounding. Reject
        # collapsed, reversed and gate-adjacent chords, even at curves.
        aligned=flow.trace([edge],0)[0]
        raw=list(edge.path())
        if len(raw)!=len(aligned): continue
        if any(abs(xy(p)-xy(q))>2.1 for p,q in zip(raw,aligned)): continue
        if any(not clear(xy(a),xy(b),bins) or
               ((xy(b)-xy(a))/(xy(v)-xy(u))).real<.5
               for a,b,u,v in zip(aligned,aligned[1:],raw,raw[1:])): continue
        yield edge,i,j,length,enter,leave,bins


def runs(db, kept, held, stats, flow):
    """Keep the same lane across adjacent intervals of the same way only."""
    def order(item):
        e,i,j = item[:3]
        return (e.way,e.d,i if e.d>0 else -j)

    def continuous(group):
        edges=[r[0] for r in group]
        if len(edges)==1:
            return True
        # At a newly joined bend the normal changes at the common vertex.
        # Keep the previous validated offsets if the joined trace departs
        # from the original geometry or reverses a short chord.
        raw=list(edges[0].path())
        for e in edges[1:]:
            raw.extend(list(e.path())[1:])
        line=flow.trace(edges,0)[0]
        if len(line)!=len(raw) or any(abs(xy(a)-xy(b))>2.1 for a,b in zip(raw,line)):
            return False
        if any(((xy(c)-xy(b))/(xy(b)-xy(a))).real<0 for a,b,c in zip(raw,raw[1:],raw[2:])):
            return False
        bins=group[0][-1]
        return all(clear(xy(a),xy(b),bins) and ((xy(b)-xy(a))/(xy(v)-xy(u))).real>=.5
                   for a,b,u,v in zip(line,line[1:],raw,raw[1:]))

    run=[]
    for item in sorted(isolated(db,kept,held,stats,flow),key=order):
        e=item[0]
        if run:
            prev=run[-1][0]
            if (prev.way!=e.way or prev.d!=e.d or prev.exit!=e.entry
                    or not continuous(run+[item])):
                yield [r[:-1] for r in run]
                run=[]
        run.append(item)
    if run:
        yield [r[:-1] for r in run]
