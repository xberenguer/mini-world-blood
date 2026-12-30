"""Fill unassigned public collector and arterial directions in the original city.
Offline Q64 registration. Geometry © OpenStreetMap contributors, ODbL 1.0.
"""
from collections import Counter, defaultdict
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json, sys, time

from .owner_replay import city, net, track
from . import owner_checks, district_links
from .owner_packs import VUC, checked

pack = city.pack

@contextmanager
def streets(db):
    # The approved VUC1 build split at nodes shared by the same three
    # classes. Recreate its graph before checking each directional key.
    ways, upper = [], []
    sql = """SELECT id,rank,tags FROM ways NOT INDEXED
          WHERE city_m>0 AND rank>0 AND node_count>=2 ORDER BY id"""
    for wid, rank, raw in db.execute(sql):
        t=json.loads(raw)
        road=rank in (3,4,5) and t.get("name")
        elevated=city.decks.grade(t)
        if not (road or elevated):
            continue
        row=(wid,rank,t,track(db,wid))
        if road:ways.append(row)
        if elevated:upper.append(row)
    def nodes():
        for n,x,y,raw in db.execute("SELECT id,x64,y64,tags FROM tagged_nodes ORDER BY id"):
            tags=json.loads(raw)
            if (net.control(tags,1) or net.control(tags,-1) or net.closed_node(tags) or
                tags.get("highway") in ("motorway_junction","turning_loop","turning_circle")):
                yield n,x,y,tags
    def rules():
        for i,raw,members in db.execute("SELECT id,tags,members FROM turns ORDER BY id"):
            t=json.loads(raw)
            if t.get('type','').startswith('restriction'):
                yield i,t,[r for r in json.loads(members) if r[0] in ('from','via','to')]
    def source(_,kind):
        return {"nodes":nodes,"turns":rules,"ways":lambda:iter(ways)}[kind]()
    original=net.records,net.subject
    net.records,net.subject=source,city.free
    try:
        yield ways,upper
    finally:
        net.records,net.subject=original

def read_keys(path):
    src=checked(path, VUC, 400000)
    head=city.HEADER.unpack_from(src)
    assert head[:5]==(b'VUC1',city.STAMP,110,len(src),3967389971)
    assert city.crc32c(src[96:])==head[4]
    return {row[7]:row for row in city.RECORD.iter_unpack(src[96:96+head[2]*48])}

def line_key(chain):
    a=chain[0]
    return pack.clock_key(a.way,a.entry,a.d)


def lane_estimate(sources, rank, x, y):
    """Model a through position from nearby Vegas profiles of this class."""
    # The baseline table includes the 168 local hour shares, the local
    # weekend and commute shape, and the original lane divisor. Limit a
    # distant match to the class median, never claim counts at a new cut.
    tier = [a for a in sources if a[0] == rank]
    if not tier:
        return None
    group = sorted(tier, key=lambda r: ((r[1]-x)**2 + (r[2]-y)**2,r[3]))[:5]
    profile = tuple(sum(v) for v in zip(*(s[-1] for s in group)))
    weekly = sorted(sum(a[-1]) for a in tier)[len(tier)//2]
    # Use one conservative through slot. Surveyed volume includes side
    # movements, parking arrivals and buses. Do not claim those here.
    shortfall = min(weekly, sum(profile)//len(group))
    return pack.per_week(2*shortfall//3,profile),[a[3] for a in group]

def projection(db,src,dest,*,rim_table=None):
    keys=read_keys(src)
    raw=src.read_bytes()
    profiles=[]
    for key, r in sorted(keys.items()):
        week=pack.ROW.unpack_from(raw,r[6])
        profiles.append((r[13],(r[0]+r[2])/2,(r[1]+r[3])/2,key,week))
    stats=Counter()
    seen=set()
    result=[]
    with streets(db) as (ways,upper):
        chains=list(city.paths(None,stats))
        known=[c for c in chains if line_key(c) in keys]
        if len(known)!=len(keys) or set(keys)!={line_key(c) for c in known}:
            raise ValueError("base route changes")
        print("profiles",Counter(r[0] for r in profiles),"roads",len(chains),flush=True)
        empty=SimpleNamespace(edges={})
        heads=city.shared_heads(chains)
        groups=city.decks.Groups(city.decks.find(city.decks.index(iter(upper),city.width),iter(ways)))
        keys_seen=set()
        nodes=Counter()
        for _,_,_,tr in ways:
            for i,(n,x,y) in enumerate(tr):
                nodes[n]+=1 if i in (0,len(tr)-1) else 2
        for chain in known+sorted((c for c in chains if line_key(c) not in keys),key=line_key):
            key=line_key(chain)
            if key in keys_seen:raise ValueError("two clocks collide")
            keys_seen.add(key)
            known_clock=key in keys
            knots,dist,caps,states,signs,matches,_=pack.linework(chain,empty,{},None if known_clock else groups)
            if not known_clock and dist[-1]<150:
                stats["short"]+=1
                continue
            if not known_clock and (nodes[chain[0].entry]<2 or nodes[chain[-1].exit]<2):
                stats["unresolved endpoint"]+=1
                continue
            xy,arc,speed,flags,marks,_=city.track(knots,dist,caps,states,signs,matches,list(city.limits(chain)))
            times=pack.pace(xy,arc,speed)
            if known_clock:
                r=keys[key]
                if times[-1]!=r[9] or len(times)!=r[10]:
                    raise ValueError("base route alignment")
            signs=[(i,typ,heads.get(k,k) if typ==1 else k,axis) for i,typ,k,axis in marks]
            gates=list(pack.stopping(signs,times,arc,speed))
            if len(gates)>48 or times[-1]+len(gates)*90000>7000000:
                stats["long"]+=1
                continue
            chords=[(a,b) for a,b in zip(knots,knots[1:])]
            if any(e in seen for e in chords) or len(chords)!=len(set(chords)):
                stats["repeat"]+=1
                if known_clock:raise ValueError("duplicate counter")
                continue
            seen.update(chords)
            if known_clock:continue
            xs,ys=zip(*xy)
            box=(min(xs)//64-10,min(ys)//64-10,max(xs)//64+11,max(ys)//64+11)
            rank=chain[0].road.rank
            borrowed=lane_estimate(profiles,rank,(box[0]+box[2])/2,(box[1]+box[3])/2)
            if borrowed is None:
                stats["no profile "+str(rank)]+=1
                continue
            table,refs=borrowed
            if max(table)>950 or not max(table):raise ValueError("volume")
            pos=times[-1]//2
            coords=b''.join(city.POINT.pack(x,y,tick,0,code) for (x,y),tick,code in zip(xy,times,flags,strict=True))
            result.append((key,chain,box,pos,times,gates,table,coords,refs,arc[-1]))
        manifest = rim_table or Path(__file__).resolve().parents[2] / 'src/rimlinktable.blood'
        original_rank = {row[0]: row[1][0].road.rank for row in result}
        result, edits = district_links.resolve(db, result, known, heads, groups,
                                               src.with_name('mountain-traffic.bin'), manifest)
    headlen=city.HEADER.size+len(result)*city.RECORD.size
    body=bytearray()
    directory=bytearray()
    dest.mkdir(mode=0o700)
    with (dest/'changes.tsv').open('x') as changes:
        print("key status reasons old_anchor desired_anchor anchor from_node to_node metres".replace(" ", "\t"), file=changes)
        for edit in edits:
            print(*edit, sep="\t", file=changes)
    with (dest/"district.tsv").open("x") as log:
        for key,chain,box,pos,times,gates,table,coords,refs,metres in result:
            first=headlen+len(body);body+=coords
            controls=headlen+len(body);body+=b''.join(gates)
            week=headlen+len(body);body+=pack.ROW.pack(*table)
            rank=original_rank[key]
            directory+=city.RECORD.pack(*box,first,controls,week,key,pos,times[-1],len(times),len(gates),1,rank,0)
            print(key,chain[0].road.key[1],round(metres),*box,len(times),len(gates),sum(table),max(table),table[45],rank,chain[0].entry,chain[-1].exit,','.join(map(str,refs)),sep="\t",file=log)
    extra=groups.payload()
    payload=directory+body+extra
    checksum=city.crc32c(payload)
    head=city.HEADER.pack(b'VUD1',city.STAMP,len(result),len(payload)+city.HEADER.size,checksum,*([0]*18),len(extra))
    out=head+payload
    (dest/'district.bin').write_bytes(out)
    print('holds',stats)
    print(len(result),round(sum(r[-1] for r in result)),len(extra),len(out),hex(checksum),sha256(out).hexdigest())

if __name__=='__main__':
    with owner_checks.database(Path(sys.argv[1])) as db:
        projection(db,Path(sys.argv[2]),Path(sys.argv[3]))
