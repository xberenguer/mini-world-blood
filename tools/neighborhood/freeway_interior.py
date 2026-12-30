"""Compile only missing in-city I/CC 215 and concurrent I-11/US 95 axes.
Same directed source and VFO1 clock contacts. No demand or renderer changes.
Geometry (c) OpenStreetMap contributors, ODbL 1.0.
"""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from struct import Struct

from ..outer_curves import ground
from ..valley_roads import crc32c
from . import neon_decks as neon, owner_checks, owner_packs as op, owner_replay as ow
from .owner_geometry import CITY, delta, inside, regions

od, vr, packer = neon.od, neon.vr, ow.city.pack
HEADER = Struct('<4s23I')
DIRECTORY = Struct('<4i4IiIHHBBH')
KNOT = Struct('<iiIHH')
LAYOUT = Struct('<8h')
STAMP = 1798320081

@dataclass(frozen=True)
class Port:
    route: int
    knot: int

@dataclass(frozen=True)
class Limit:
    way: int
    seq: int
    east_dm: int
    north_dm: int

# Dedicated mainlines already in beltmap.blood and cliff215map.blood.
# Stop at the surveyed positions, including pavement under the bridges.
EAST = (
    ('215-E-WB', Port(31681,7), Limit(663986485,10,21971,-57329)),
    ('215-E-EB', Limit(176111808,2,22231,-57685), Port(31683,32)),
)
REST = (
    ('215-S-WB', Limit(83334861,6,-15599,-52921), Port(34868,0)),
    ('215-S-EB', Port(31682,90), Limit(1419435125,1,-15600,-53159)),
    ('215-W-NB', Port(34868,109), Limit(663984376,3,-139302,116387)),
    ('215-W-SB', Limit(663990935,8,-139602,116532), Port(31682,13)),
    ('215-N-EB', Port(31680,408), Port(31680,415)),
    ('215-N-WB', Port(31688,228), Port(31688,233)),
    ('95-N1', Port(28120,477), Port(14567,0)),
    ('95-N2', Port(14567,79), Port(31724,0)),
    ('95-S1', Port(28688,258), Port(14568,0)),
    ('95-S2', Port(14568,85), Port(32172,0)),
)
ALL = EAST + REST

@dataclass(frozen=True)
class Edge:
    way: int
    seq: int
    a: tuple
    b: tuple
    lo: float = 0.
    hi: float = 1.

    def at(self,t):
        return tuple(round(i+(j-i)*t) for i,j in zip(self.a,self.b))

def sources(db):
    meta = dict(db.execute('SELECT key,value FROM meta'))
    if (meta.get('q'),meta.get('verified'),meta.get('sha256')) != ('64','1',vr.SHA):
        raise ValueError('Require the pinned Q64 census')
    ways = {}
    for w,rank,raw in db.execute("SELECT id,rank,tags FROM ways WHERE highway='motorway' ORDER BY id"):
        tags = json.loads(raw)
        refs = set(tags.get('ref','').split(';'))
        belt = bool(refs & {'CC 215','I 215'}) and tags.get('name') == 'Bruce Woodbury Beltway'
        if not belt and not {'I 11','US 95'} <= refs:
            continue
        ns = tuple(db.execute('SELECT node_id,x64,y64 FROM vertices WHERE way_id=? ORDER BY seq',(w,)))
        if not any(-6700*64 < x < 5400*64 and -1900*64 < y < 3620*64 for _,x,y in ns):
            continue
        if (tags.get('oneway')!='yes' or tags.get('maxspeed')!='65 mph'
                or od.grade(tags) is None or any(tags.get(k,'no')!='no' for k in ('tunnel','indoor'))):
            raise ValueError(f'Unreviewed way {w}')
        # These 21 still-mapped motorways carry minor work/widening tags.
        # Geometry only. Flag them for review instead of deducing a closure.
        road = dict(tags)
        if road.get('construction') in ('minor','widening'):
            del road['construction']
        if ow.net.directions(road)!=(1,) or len(ns)<2:
            raise ValueError(f'Unreviewed access or direction {w}')
        ways[w] = (w,rank,tags,ns)
    return ways

def chains(ways):
    start, ends = {}, set()
    for w,(_,_,tags,ns) in ways.items():
        if ns[0][0] in start or ns[-1][0] in ends:
            raise ValueError('Ambiguous signed mainline')
        start[ns[0][0]] = w
        ends.add(ns[-1][0])
    done = set()
    for node in sorted(start.keys()-ends):
        line = []
        while node in start:
            w = start[node]
            if w in done:
                raise ValueError('Repeated freeway way')
            done.add(w)
            ns = ways[w][3]
            for i,(a,b) in enumerate(zip(ns,ns[1:])):
                if line and line[-1].b != a[1:]:
                    raise ValueError('Discontinuous Q64 node')
                if a[1:] == b[1:]:
                    raise ValueError('Zero length mainline chord')
                line.append(Edge(w,i,a[1:],b[1:]))
            node = ns[-1][0]
        yield line
    if done != ways.keys():
        raise ValueError('Cyclic mainline')

@dataclass
class Contact:
    line: int
    index: int
    frac: float
    ref: object
    key: int = 0
    count: int = 0
    rank: int = 0
    age: int = 0
    knots: tuple = ()

def contact(raw,lines,ref,head):
    if isinstance(ref,Limit):
        (i,j,e), = [(i,j,e) for i,l in enumerate(lines) for j,e in enumerate(l)
                    if (e.way,e.seq)==(ref.way,ref.seq)]
        goal = complex(ref.east_dm,ref.north_dm)*.1
        d = goal-ground((e.a[0]/64-830.8245,e.a[1]/64-513.8031))
        v = delta(e.a,e.b)
        t = (d/v).real
        if not 0 < t < 1 or abs(d-t*v)>.08:
            raise ValueError('Dedicated owner moved')
        return Contact(i,j,t,ref)
    a,_,_,_,key,n,st,_,count,rank,flags = op.REGION.unpack_from(raw,978556+ref.route*32)
    pts = tuple(op.POINT.unpack_from(raw,2311772+16*(a+k)) for k in range(n))
    p,q = pts[ref.knot:ref.knot+2]
    if st or rank<6 or p[4]&1 or not 1<=count<=4 or flags not in (4,8):
        raise ValueError('Held, signaled or unsupported port')
    (i,j), = [(i,j) for i,l in enumerate(lines) for j,e in enumerate(l)
              if (e.a,e.b)==(p[:2],q[:2])]
    (x,y), = [(x,y) for region,x,y in regions(p[:2],q[:2]) if region=='city']
    t = x if head else y
    if not 0<t<1 or (head and y!=1) or (not head and x!=0):
        raise ValueError('Wrong-way contact')
    return Contact(i,j,t,ref,key,count,rank,round(p[2]+(q[2]-p[2])*t),pts)

def trim(lines,head,tail):
    if head.line!=tail.line or head.index>=tail.index:
        raise ValueError('Unconnected or reversed section')
    result = []
    for i in range(head.index,tail.index+1):
        e = lines[head.line][i]
        a = head.frac if i==head.index else 0.
        b = tail.frac if i==tail.index else 1.
        if not any(area=='city' and lo<=a<b<=hi for area,lo,hi in regions(e.a,e.b)):
            raise ValueError('Exterior interval')
        result.append(Edge(e.way,e.seq,e.a,e.b,a,b))
    return result

@dataclass
class Chord:
    edge: Edge
    a: tuple
    b: tuple
    ms: int
    slots: tuple
    original: int = -1

def fragment(raw,c,other,head,edges):
    # Original fitted points and exact time differences, through the last
    # packed interior node. The first/last chord ends at the city cut.
    if not c.knots:
        return [],0
    same = c.ref.route == getattr(other.ref,'route',None)
    if same and not head:
        return [],0
    start = c.ref.knot if head else 0
    end = other.ref.knot+1 if same else len(c.knots)-1 if head else c.ref.knot+1
    indices = list(range(start,end))
    if not head:
        indices.reverse()
    nodes = [e.a for e in edges]+[edges[-1].b]
    goal = c.knots[end if head else start][:2]
    if not same and nodes.count(goal)!=1:
        raise ValueError('No unique contact with the original fitted route')
    k = len(edges) if same else nodes.index(goal) if head else len(edges)-nodes.index(goal)
    if k<1:
        raise ValueError('Missing fitted reach')
    section = edges[:k] if head else edges[-k:]
    out = []
    for i in indices:
        p,q = c.knots[i:i+2]
        a,b,t,u = p[:2],q[:2],p[2],q[2]
        if head and i==start:
            a,t = edges[0].at(c.frac),c.age
        if i==end-1 and (not head or same):
            b,u = edges[-1].at(other.frac if same else c.frac),other.age if same else c.age
        if p[4]&1 or u<=t:
            raise ValueError('Held or non-monotone VFO1 chord')
        mid = tuple((x+y)*.5 for x,y in zip(a,b))
        e = min(section,key=lambda e: od.distance(mid,e.a,e.b))
        if od.distance(mid,e.a,e.b)>1.6:
            raise ValueError('Off-axis VFO1 knot')
        slots = LAYOUT.unpack_from(raw,10494948+16*p[3])
        out.append(Chord(e,a,b,u-t,slots,i))
    if not head:
        out.reverse()
    return out,k

def layout(t,n):
    if not t.get('lanes','').isdigit():
        raise ValueError('Missing through lane evidence')
    ids,_ = ow.net.lanes(t,1,True,7)
    count = int(t['lanes'])
    meta = (1 if t.get('placement')=='transition' else 0) | (2 if t.get('construction') else 0)
    hov = t.get('hov:lanes','').split('|')
    if 'hov:lanes' in t and len(hov)!=count:
        if len(hov)!=count+1 or hov!=['designated']+['']*count:
            raise ValueError('Unreviewed managed lane split')
        meta |= 8
    turns = t.get('turn:lanes','').split('|')
    if 'turn:lanes' in t and len(turns)!=count:
        # Keep only the common inner prefix. The unknown outer positions
        # could include exits. Do not dispatch any extra lane from this.
        if (count,t['turn:lanes']) not in ((6,'none|through;slight_right|slight_right'),
                                           (5,'|||slight_right')):
            raise ValueError('Unreviewed exit split')
        ids = [i for i in ids if i<len(turns)-1]
        meta |= 4
    ids = [i for i in ids if i>=len(hov) or hov[i]!='designated']
    origin = count/2
    placement = t.get('placement','center')
    if placement.startswith('right_of:'):
        origin = int(placement.split(':')[1])
    elif placement.startswith('middle_of:'):
        origin = int(placement.split(':')[1])-.5
    elif placement not in ('center','transition'):
        raise ValueError('Unreviewed placement')
    row = tuple(round(36*(i+.5-origin)) for i in ids)
    if not row or not 1<=n<=4:
        raise ValueError('No supported through positions')
    # Never duplicate a surveyed position. Last two *unused* elements
    # carry qualification bits and the narrower run's supported capacity.
    slots = packer.key_offsets(row,min(len(row),n))
    return slots[:6]+(meta,len(row) if len(row)<n else 0)

def middle(ways,edges,n):
    if not edges:
        return []
    knots = [e.at(e.lo) for e in edges]+[edges[-1].at(edges[-1].hi)]
    dist = [0.]
    for a,b in zip(knots,knots[1:]):
        dist.append(dist[-1]+abs(delta(a,b)))
    times = packer.pace(knots,dist,[29.1]*len(knots))
    return [Chord(e,a,b,t1-t0,layout(ways[e.way][2],n))
            for e,a,b,t0,t1 in zip(edges,knots,knots[1:],times,times[1:])]

def fit(raw,lines,ways,spec):
    name,start,end = spec
    p = contact(raw,lines,start,True)
    q = contact(raw,lines,end,False)
    edges = trim(lines,p,q)
    a,i = fragment(raw,p,q,True,edges)
    b,j = fragment(raw,q,p,False,edges)
    if i+j>len(edges):
        raise ValueError('Packet fragments overlap')
    width = max(p.count,q.count)
    core = middle(ways,edges[i:len(edges)-j],width)
    for contact_port,fragment_rows in ((p,a),(q,b)):
        if contact_port.count<width:
            for row in fragment_rows:
                row.slots = row.slots[:7]+(contact_port.count,)
    rows = a+core+b
    for k,r in enumerate(rows):
        if r.a==r.b or r.ms<=0 or (k and rows[k-1].b!=r.a):
            raise ValueError('Disconnected output')
        if not (all(CITY[i]<=pt[i]<=CITY[i+2] for pt in (r.a,r.b) for i in range(2))
                and inside(tuple((x+y)/2 for x,y in zip(r.a,r.b)),CITY)):
            raise ValueError('Exterior output')
    for r in rows:
        node = ways[r.edge.way][3][r.edge.seq]
        if node[0] in (1586236086,1586236611) and r.a==node[1:]:
            r.slots = r.slots[:6]+(r.slots[6]|16,r.slots[7])
        valid = r.slots[7] or width
        if not 1<=valid<=width or any(x>=y for x,y in zip(r.slots[:valid],r.slots[1:valid])):
            raise ValueError('Duplicate or reversed lane position')
    return name,p,q,edges,rows

def coverings(db,ways,parts):
    upper = {}
    for w,rank,raw in db.execute("""SELECT id,rank,tags FROM ways
                                      WHERE tags LIKE '%"bridge"%' ORDER BY id"""):
        t = json.loads(raw)
        if (not od.grade(t) or t.get('highway') not in vr.HIGHWAYS
                or any(t.get(k,'no')!='no' for k in ('covered','tunnel','indoor'))):
            continue
        track = tuple(db.execute('SELECT node_id,x64,y64 FROM vertices WHERE way_id=? ORDER BY seq',(w,)))
        upper[w] = (w,vr.HIGHWAYS[t['highway']],t,track)
    used = {e.way for _,_,_,edges,_ in parts for e in edges}
    hits = od.find(od.index(upper.values(),vr.width),[ways[w] for w in sorted(used)])
    # Propagate each confirmed finite stroke through adjacent split way IDs.
    # No lamp halo or shadow margin changes the physical deck width.
    bins = defaultdict(set)
    for w in hits:
        for hit in hits[w]:
            level = od.grade(upper[hit.upper][2])
            for row in hit.pieces:
                for cell in od.cells(row[:2],row[2:4]):
                    bins[cell].add((level,row))
    def group(r):
        t = ways[r.edge.way][2]
        z = od.grade(t)
        if t.get('covered')=='yes':
            return 1,()
        cells = {(i+x,j+y) for i,j in od.cells(r.a,r.b) for x in (-1,0,1) for y in (-1,0,1)}
        pieces = {row for cell in cells for level,row in bins.get(cell,()) if level>z}
        reach = max(map(abs,r.slots[:4]))/10+neon.HALO_M
        rows = tuple(sorted(row for row in pieces if
                     neon.segment_gap(r.a,r.b,row[:2],row[2:4]) <= reach + row[4]/20))
        return 2 if z else 0,rows
    return group,hits

def encode(parts,group):
    layouts = {}
    groups = od.Groups({})
    points,records = bytearray(),bytearray()
    for name,p,q,edges,rows in parts:
        base = 96+48*len(parts)+len(points)
        duration = 0
        for r in rows:
            layout_id = layouts.setdefault(r.slots,len(layouts))
            flags,pieces = group(r)
            code = neon.bind(groups,{(0,0):pieces},0,0,flags)
            points.extend(KNOT.pack(*r.a,duration,layout_id,code))
            duration += r.ms
        points.extend(KNOT.pack(*r.b,duration,layout_id,code))
        home = p if p.knots else q
        both = bool(p.knots and q.knots)
        first = p.age if p.knots else q.age-duration
        second = q.ref.route if both else 65535
        flags = int(bool(p.knots))+2*int(bool(q.knots))
        if both and p.ref.route==q.ref.route and first+duration!=q.age:
            raise ValueError('Clock drift on a re-entry')
        xs,ys = zip(*[r.a for r in rows],rows[-1].b)
        box = min(xs)//64-12,min(ys)//64-12,max(xs)//64+13,max(ys)//64+13
        records.extend(DIRECTORY.pack(*box,base,q.age if both else 0,home.ref.route,
                       home.key,first,duration,len(rows)+1,second,home.count,home.rank,flags))
    offsets = b''.join(LAYOUT.pack(*row) for row in layouts)
    decks = groups.payload()
    payload = records+points+offsets+decks
    header = HEADER.pack(b'VFC1',STAMP,len(parts),96+len(payload),crc32c(payload),
                         len(points)//16,96+len(records)+len(points),len(layouts),56831826,
                         *([0]*14),len(decks))
    return bytes(header+payload)

def validate_joins(db,parts):
    used = set()
    for name,p,q,edges,rows in parts:
        for e in edges:
            if (e.way,e.seq) in used:
                raise ValueError('Repeated ownership')
            used.add((e.way,e.seq))
    ids = {w for w,k in used}
    # Future motorway junction tags do not establish a mainline closure.
    # Keep track geometry but identify the exact unresolved crossing age.
    nodes = {}
    for row in db.execute('SELECT node_id,kind FROM passage'):
        nodes[row[0]] = row[1]
    for w in sorted(ids):
        for i,node in db.execute('SELECT seq,node_id FROM way_nodes WHERE way_id=?',(w,)):
            if node not in nodes or not ((w,i) in used or (w,i-1) in used):
                continue
            info = json.loads(db.execute('SELECT tags FROM nodes WHERE id=?',(node,)).fetchone()[0])
            if (node not in (1586236086,1586236611) or nodes[node]!='blocked'
                    or info.get('highway')!='construction' or info.get('construction')!='motorway_junction'):
                raise ValueError('Unexpected passage control')
    for members, in db.execute('SELECT members FROM turns'):
        if any(role=='from' and typ=='w' and w in ids for role,typ,w in json.loads(members)):
            raise ValueError('Mainline restriction needs review')


def compile_routes(db,vfo,east_only=False):
    raw = op.checked(vfo,op.VFO,11000000)
    ways = sources(db)
    lines = list(chains(ways))
    parts = [fit(raw,lines,ways,spec) for spec in (EAST if east_only else ALL)]
    validate_joins(db,parts)
    group,_ = coverings(db,ways,parts)
    return encode(parts,group)

def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('database',type=Path)
    ap.add_argument('vfo',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--east-only',action='store_true')
    args = ap.parse_args()
    with owner_checks.database(args.database) as db:
        data = compile_routes(db,args.vfo,args.east_only)
    with args.output.open('xb') as f:
        f.write(data)
    print(len(data),sha256(data).hexdigest())

if __name__=='__main__':
    main()
