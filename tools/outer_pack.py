"""Region-wide directional routes for the shared ASCII engine.

Build from the same external survey as the road tiles. Signed coordinates
use 64ths of a source sample. Motion stays in metres and milliseconds until
the final camera transform. Each complete chain has exactly one admission
clock, regardless of the number of windows it visits.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from math import ceil, floor, sqrt
from statistics import median
import csv
import hashlib
import json
import struct

import outer_owners as ownership
from outer_curves import ground
from outer_network import CITY, OUTER, Q, pieces, strands, restrictions, link, successive
from regional_demand import Demand, outer_lane

SIDE, X, Y = 256, 128, 84
HEAD = 96
# x,y,time,section profile, flags
POINT = struct.Struct('<iiIHH')
# first point, first signal, cumulative length in dm, screen time, key,
# point count, signal count, week table, count of streams, type, flags
ROUTE = struct.Struct('<IIIIIHHHBBI')
# passage time, session offset, speed in dm/s, control, flags
MARK = struct.Struct('<IIHBB')
RANGE = struct.Struct('<III')
ROW = struct.Struct('<168H')
OFFSET = struct.Struct('<8h')
TEMPLATE = 24 * 7
MINUTES = 60_000
HALO = 16
CLOSED, EXACT, PAIRED, ESTIMATE = 1, 2, 4, 8
HOLDS = 1
BRIDGE = 2
TAGS = {'traffic_signals':1,'stop':2,'give_way':3,'rail':4}


def clock_key(way, entry, sign):
    # A reproducible phase including direction. The real ID is not exported.
    x=0x9e3779b9
    for n in (way,entry,sign):
        x=((x^n)*0x85ebca6b)&0xffffffff
        x^=x>>16
    return (x&0x7fffffff) or 1


def delta(a,b):
    return ground(((b[0]-a[0])/Q,(b[1]-a[1])/Q))


def controls(part):
    """Control at the end of this direction. Keep orthogonal approaches
    in opposite phases, including when the source way runs in reverse.
    """
    tag=TAGS.get(part.end,0)
    if not tag:
        return None
    axis=int(abs(part.target.real)>abs(part.target.imag))
    return tag,clock_key(part.exit,0,0),axis


def stations(path):
    with path.open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream,delimiter='\t'))


def site_guess(rows):
    # Use one position per verified cut. Coordinates are on the selected
    # source edge, in the same local plane as ground(). Never match by
    # name alone or reverse a one-way link to fill a missing count.
    index=defaultdict(list)
    for r in rows:
        index[int(r['way']),int(r['sign'])].append(r)
    return index


def anchor_position(line,base,starts):
    best={}
    for i,(a,b) in enumerate(zip(line,line[1:])):
        v=delta(a,b)
        metres=abs(v)
        if not metres:continue
        for entry in starts:
            p=ground(((a[0]/Q)-830.8245,(a[1]/Q)-513.8031))
            t=complex(float(entry['east_m']),float(entry['north_m']))-p
            frac=max(0.,min(1.,(t/v).real))
            test=abs(t-frac*v),base+frac*metres
            k=entry['station']
            if test<best.get(k,(float('inf'),0)):best[k]=test
        base+=metres
    return best


def attributes(leg):
    t=leg.road.tags
    elevated=t.get('bridge','no') not in ('no','false','0')
    return BRIDGE if elevated else 0


def linework(chain,mask,index,decks=None):
    """One shared vertex at a turn. Split precisely where another renderer
    owns a crossing. Position and trip age continue behind the mask.
    """
    knots=[]
    dist=[]
    caps=[]
    states=[]
    approach={}
    signs=[]
    cuts={}
    sample=Counter()
    # Convert the maximum absolute through-slot offset to metres once.
    reach=0.
    if decks is not None and any(leg.way in decks.hits for leg in chain):
        reach=max((abs(o) for leg in chain for o in leg.offsets),default=0)/10
    for leg in chain:
        line=list(leg.path())
        if knots and knots[-1]!=line[0]:
            raise ValueError('unregistered way join')
        if not knots:
            knots.append(line[0])
            dist.append(0.)
            caps.append(leg.speed/10)
        p=dist[-1]
        evidence=index.get((leg.way,leg.d))
        if evidence:
            for k,(error,loc) in anchor_position(line,p,evidence).items():
                if error<1.7 and (error,loc)<cuts.get(k,(float('inf'),0)):
                    cuts[k]=(error,loc)
                    approach[k]=(leg.way,leg.d)
        mode=attributes(leg)
        hidden=mask.edges.get(leg.way)
        windows=list(mask.intervals(leg)) if hidden else None
        v=leg.speed/10
        for j,(a,b) in enumerate(zip(line,line[1:])):
            w=[(1.,False)]
            if windows is not None:
                w=[(min(j+1,part.hi)-j,part.family!=0) for part in windows
                   if part.lo<j+1-1e-8 and part.hi>j+1e-8]
            for fraction,hold in w:
                z=(round(a[0]+(b[0]-a[0])*fraction),round(a[1]+(b[1]-a[1])*fraction))
                length=abs(delta(knots[-1],z))
                if length==0:continue
                caps[-1]=min(caps[-1],v)
                code=mode|int(hold)
                if decks is not None:
                    code=decks.flags(code,leg.way,knots[-1],z,reach)
                states.append((leg.offsets,code))
                knots.append(z)
                dist.append(dist[-1]+length)
                caps.append(v)
                if not hold:sample[(leg.road.rank,len(leg.offsets))]+=length
        c=controls(leg)
        if c:
            signs.append((len(dist)-1,*c))
    active={k:(pos,*approach[k]) for k,(error,pos) in cuts.items()}
    return knots,dist,caps,states,signs,active,sample


def pace(knots,dist,v):
    """Corner speed from the radius in ground metres. Limit approach and
    recovery acceleration on both sides, including across a way boundary.
    """
    for i in range(1,len(knots)-1):
        a=delta(knots[i-1],knots[i])
        b=delta(knots[i],knots[i+1])
        angle=(a.conjugate()*b).real/(abs(a)*abs(b))
        if angle<.99998:
            radius=(abs(a)+abs(b))/(2*sqrt(2*(1-angle)))
            v[i]=min(v[i],max(3.2,sqrt(radius*2.8)))
    for i in range(len(v)-2,-1,-1):
        v[i]=min(v[i],sqrt(v[i+1]**2+4.4*(dist[i+1]-dist[i])))
    for i in range(1,len(v)):
        v[i]=min(v[i],sqrt(v[i-1]**2+3.2*(dist[i]-dist[i-1])))
    times=[0]
    for i in range(1,len(v)):
        times.append(times[-1]+max(1,round(2000*(dist[i]-dist[i-1])/(v[i]+v[i-1]))))
    return times


def interpolate(d,x,y):
    if d<=x[0]:return y[0]
    if d>=x[-1]:return y[-1]
    i=bisect_right(x,d)-1
    return round(y[i]+(d-x[i])*(y[i+1]-y[i])/(x[i+1]-x[i]))


def stopping(signs,times,dist,v):
    """Draw queues upstream of the intersection. Adjacent duplicate
    signal heads marking the same crossing never create two waits.
    """
    events=[]
    for i,tag,key,axis in signs:
        if tag==4:continue  # no train schedule here
        back=10 if tag==1 else 2.5
        where=max(0.,dist[i]-back)
        if where<5:continue
        if events and where-events[-1][0]<(52 if tag==1 else 14):
            if tag>=events[-1][2]:continue
            events.pop()
        events.append((where,interpolate(where,dist,times),tag,key,axis,round(v[i]*10)))
    for _,tick,tag,key,axis,cap in events:
        yield MARK.pack(tick,key,cap,tag,axis)

def per_week(count,weights):
    """Round cumulative targets once so the weekly budget survives rounding."""
    total=sum(weights)
    if not total>0:raise ValueError('empty activity series')
    carry=value=0
    result=[]
    for q in weights:
        carry+=q
        new=round(carry*count/total)
        result.append(new-value)
        value=new
    return tuple(result)


class Roster:
    """Use one count budget per route. Disconnected geometry does not
    inherit a remote station merely because the road has the same name.
    """
    def __init__(self,demand,stations,anchors):
        self.demand=demand
        self.stations={f['station']:f for f in stations}
        self.blocks=bytearray()
        self.known={}
        self.proxy={}
        samples=defaultdict(dict)
        for a in anchors:
            key=a['station']
            value=self.stations[key]['observed_aadt_2025']
            if value and float(value)>0:
                samples[int(a['rank']),a['fit']][key]=round(float(value))
        self.by_type={k:round(median(group.values())) for k,group in samples.items()}
        # An uncounted street uses the average of normalized source weeks,
        # with neither direction favored. Do not add the volumes together.
        for name,entry in sorted(demand.stations.items()):
            if entry['basis']!='tmas_analogue_simulation':continue
            source=entry['source']
            if source in self.proxy:continue
            a,b=entry['anchors']
            shape=tuple(u+v for u,v in zip(
                demand.weights(name,a['way'],a['sign']),demand.weights(name,b['way'],b['sign'])))
            self.proxy[source]=shape
        if not self.proxy:raise ValueError('missing normalized time-of-week profiles')
        self.mean=tuple(sum(cols)/len(cols) for cols in zip(*self.proxy.values()))
        self.memo={}
        self.ramp_cuts={}
        self.used_cuts=set()

    def bind_ramps(self,rows,anchors):
        # Supplemental verified cuts are local daily scales only. Keep
        # them out of the reference population for unmeasured ramps.
        assigned={a['station'] for a in anchors}
        for a in rows:
            k=a['station']
            f=self.stations[k]
            if (k in assigned or k in self.ramp_cuts or f['fit']!='hold' or
                    f['reason']!='exit unverified' or f['route']!='IR15' or
                    self.demand.stations.get(k,{}).get('basis','hold')!='hold' or
                    (a['exit'],a['direction'],a['role'])!=(f['exit'],f['travel'],f['role']) or
                    a['sign']!='1' or int(a['aadt'])!=float(f['observed_aadt_2025']) or
                    int(a['aadt'])<=0 or not f['parent_trace'].startswith(a['parent']+':') or
                    f['parent_trace'].split('links=')[-1].split(',')[0]!=a['way']):
                raise ValueError('conflicting ramp evidence '+k)
            self.ramp_cuts[k]=a

    def register(self,rows):
        if rows in self.known:return self.known[rows]
        idx=len(self.blocks)//ROW.size
        for row in rows:
            if len(row)!=TEMPLATE or min(row)<0 or max(row)>65535:
                raise ValueError('unsupported free-flow volume')
            self.blocks.extend(ROW.pack(*row))
        self.known[rows]=idx
        return idx

    def _scenario(self,aadt,split):
        key=(aadt,split)
        if key not in self.memo:
            self.memo[key]=self.register((per_week(round(aadt*7/split),self.mean),))
        return self.memo[key]

    def select(self,chain,cuts,metres,rank,n):
        daily=self.ramp_cuts.keys() & cuts.keys()
        if daily:
            k=next(iter(daily))
            a=self.ramp_cuts[k]
            loc,way,sign=cuts[k]
            route=','.join(map(str,dict.fromkeys(p.way for p in chain)))
            if (len(cuts)!=1 or k in self.used_cuts or rank!=2 or n!=1 or
                    route!=a['ways'] or any(p.d!=1 or p.road.rank!=2 for p in chain) or
                    (chain[0].entry,chain[-1].exit)!=(int(a['entry']),int(a['exit_node'])) or
                    (way,sign)!=(int(a['way']),1) or abs(loc-float(a['station_m']))>.05):
                raise ValueError('unexpected daily ramp chain '+k)
            self.used_cuts.add(k)
            return loc,self._scenario(int(a['aadt']),1),n,ESTIMATE,k
        def order(k):
            record=self.demand.stations.get(k,{})
            basis=record.get('basis','hold')
            level={'sloan_lane_means':4,'short_week_simulation':3,
                    'tmas_analogue_simulation':2}.get(basis,1)
            return -level,abs(cuts[k][0]-metres*.5),k
        for name in sorted(cuts,key=order):
            loc,way,sign=cuts[name]
            entry=self.demand.stations.get(name,{})
            fitted=self.stations[name]
            if entry.get('basis','hold')!='hold':
                def week(lane=None):
                    return tuple(q for day in range(7) for q in
                                self.demand.day(name,way,sign,day,lane=lane,counts=True))
                if self.demand.stations[name]['basis']=='sloan_lane_means':
                    return loc,self.register(tuple(week(outer_lane(i,3)) for i in range(3))),3,EXACT,name
                return loc,self.register((week(),)),n,PAIRED,name
            # A station without an appropriate hourly match supplies only a
            # daily scale. No directional survey is implied by that scale.
            value=fitted['observed_aadt_2025']
            if value and float(value)>0:
                amount=round(float(value))
                return loc,self._scenario(amount,1 if fitted['fit']=='ramp' else 2),n,ESTIMATE,name
        # Unmetered traffic is an explicit scenario. Sector medians bound
        # the demand by road class. A short residential dead end is a much
        # smaller source than a continuous avenue. Access limits are checked
        # in the topology pass before any demand can be assigned.
        main=max(chain,key=lambda p:len(p.road.points))
        category='ramp' if rank==2 else 'pair' if main.road.tags.get('oneway') in ('yes','true','1','-1') or rank==7 else 'shared'
        aadt=self.by_type[rank,category]
        if rank==1:
            scale=1. if main.road.tags.get('highway')=='unclassified' else min(1.,metres/750)
            if main.road.tags.get('highway') in ('service','living_street'):scale*=.3
            aadt=max(10,round(aadt*scale/10)*10)
        if rank==2 and main.road.tags.get('highway') not in ('motorway_link','trunk_link'):
            aadt=min(aadt,round(self.by_type[3,'shared']/2))
        return metres*.5,self._scenario(aadt,1 if rank==2 else 2),n,ESTIMATE,''


def tiling(a,b,left=OUTER[0],top=OUTER[1]):
    # Split very long diagonal chords into half-section pieces before
    # finding the touched sections. Only draw inside the true owner.
    x0,y0=a[0]/Q-left,a[1]/Q-top
    x1,y1=b[0]/Q-left,b[1]/Q-top
    n=max(1,ceil(max(abs(x0-x1),abs(y0-y1))/128))
    for k in range(n):
        f=k/n
        g=(k+1)/n
        u,v=x0+(x1-x0)*f,y0+(y1-y0)*f
        p,q=x0+(x1-x0)*g,y0+(y1-y0)*g
        lo=max(0,floor((min(u,p)-HALO)/SIDE)); hi=min(X-1,floor((max(u,p)+HALO)/SIDE))
        for j in range(max(0,floor((min(v,q)-HALO)/SIDE)),min(Y-1,floor((max(v,q)+HALO)/SIDE))+1):
            for i in range(lo,hi+1):
                x,y=i*SIDE+left,j*SIDE+top
                if not (x>=CITY[0] and y>=CITY[1] and x+SIDE<=CITY[2] and y+SIDE<=CITY[3]):
                    yield i+j*X,f,g


def key_offsets(row,n):
    # A persistent stream occupies the nearest corresponding through slot
    # if pockets appear or a lane is added. Do not invent a through lane
    # in an excluded gap. Distances are signed decimetres to travel-right.
    a=len(row)
    return tuple(row[min(a-1,(2*k+1)*a//(2*n))] for k in range(n))+(0,)*(8-n)


class Store:
    def __init__(self,profiles,decks=None):
        self.decks=decks
        self.profiles=profiles
        self.week=profiles.blocks
        self.slots={}
        self.points=bytearray()
        self.marks=bytearray()
        self.journeys=bytearray()
        self.sections=defaultdict(list)
        self.stats=Counter()
        self.audit=[]

    def offset(self,layout,n):
        row=key_offsets(layout,n)
        if row not in self.slots:self.slots[row]=len(self.slots)
        return self.slots[row]

    def add(self,chain,loop,data):
        knots,dist,v,states,signs,cuts,sample=data
        if not sample or dist[-1]<10:
            self.stats['no traversable length']+=1
            return
        rank,n=max(sample,key=sample.get)
        # One ticket roster across changes of lane count. Use the most
        # common layout by distance when no lane survey is present.
        n=min(n,8)
        times=pace(knots,dist,v)
        spans={}
        for i,(a,b) in enumerate(zip(knots,knots[1:])):
            if states[i][1]&HOLDS:continue
            t=times[i]
            diff=times[i+1]-t
            for tile,f,g in tiling(a,b):
                begin,end=t+floor(f*diff),t+ceil(g*diff)
                if tile in spans:begin=min(spans[tile][0],begin)
                spans[tile]=(begin,end)
        if not spans:
            self.stats['not visible']+=1
            return
        screen,table,n,flags,label=self.profiles.select(chain,cuts,dist[-1],rank,n)
        sampletime=interpolate(screen,dist,times)
        if loop:flags|=CLOSED
        idx=len(self.journeys)//ROUTE.size
        start=len(self.points)//POINT.size
        mark=len(self.marks)//MARK.size
        for i,(x,y) in enumerate(knots):
            offsets,code=states[min(i,len(states)-1)]
            self.points.extend(POINT.pack(x,y,times[i],self.offset(offsets,n),code))
        for buf in stopping(signs,times,dist,v):self.marks.extend(buf)
        first=chain[0]
        key=clock_key(first.way,first.entry,first.d)
        cues=len(self.marks)//MARK.size-mark
        self.journeys.extend(ROUTE.pack(start,mark,round(dist[-1]*10),sampletime,key,
                                    len(knots),cues,table,n,rank,flags))
        for tile,(a,b) in spans.items():
            self.sections[tile].append((idx,a,b))
        self.stats['paths']+=1
        self.stats['metres']+=round(dist[-1])
        self.stats['streams']+=n
        self.stats['counter']+=bool(label)
        self.stats['screens']+=len(cuts)
        self.stats['max trip']=max(self.stats['max trip'],times[-1])
        self.stats['max stops']=max(self.stats['max stops'],cues)
        self.stats['lane merge']+=any(q<n for r,q in sample)
        self.audit.append((idx,rank,n,len(knots),cues,round(dist[-1]),times[-1],label,table,flags,
                           first.way,chain[-1].way,*[round(v/Q) for v in knots[0]+knots[-1]]))

    def bytes(self):
        directory=bytearray()
        ranges=bytearray()
        for tile in range(X*Y):
            directory+=struct.pack('<I',len(ranges)//RANGE.size)
            for record in self.sections.get(tile,()):
                ranges+=RANGE.pack(*record)
        directory+=struct.pack('<I',len(ranges)//RANGE.size)
        slots=b''.join(OFFSET.pack(*row) for row in self.slots)
        blocks=[directory,ranges,self.journeys,self.points,self.marks,slots,self.week]
        sizes=[len(block) for block in blocks]
        base=HEAD
        starts=[]
        for length in sizes:
            starts.append(base)
            base+=length
        self.stats.update({'knots':len(self.points)//POINT.size,'curves':len(self.slots),
                          'profiles':len(self.week)//ROW.size,'contacts':len(self.marks)//MARK.size,
                          'ranges':len(ranges)//RANGE.size,'sections':len(self.sections)})
        from valley_roads import crc32c
        # VFO1 word 23 is the trailing byte count. All seven sections
        # keep their original offsets, lengths and field layout.
        extra=self.decks.payload() if self.decks is not None else b''
        if extra:
            blocks.append(extra)
            base+=len(extra)
            self.stats['deck bytes']=len(extra)
            self.stats['deck groups']=len(self.decks.ids)
        payload=b''.join(blocks)
        crc=crc32c(payload)
        return struct.pack('<24I',int.from_bytes(b'VFO1','little'),1798320081,0x58053670,0x42383bdd,
                           X,Y,SIDE,base,crc,*starts,*sizes,len(extra))+payload

def prepare(directory,manifest,demand,audit,anchors,curves=True,*,ramp_cuts=None,bridge_clips=False):
    active=Demand(demand)
    anchor_rows=stations(anchors)
    rates=Roster(active,stations(audit),anchor_rows)
    mask=ownership.load(directory,manifest)
    if ramp_cuts and hashlib.sha256(ramp_cuts.read_bytes()).hexdigest()!=(
            'd3f3de7917157ad1fd05b376ee5f65a6632f6b49cf90ad09e0eb7cf2e503e596'):
        raise ValueError('expected reviewed daily ramp supplement')
    extra=stations(ramp_cuts) if ramp_cuts else []
    rates.bind_ramps(extra,anchor_rows)
    index=site_guess(anchor_rows+extra)
    ops=Counter()
    decks=None
    if bridge_clips:
        import outer_decks
        from outer_network import records
        from valley_roads import width
        bins=outer_decks.index(records(directory,'ways'),width)
        decks=outer_decks.Groups(outer_decks.find(bins,records(directory,'ways')))
        del bins
        if not decks.hits:
            raise ValueError('no registered crossings')
    roads=[p for part,dirs in pieces(directory,ops,curves,owners=mask) for p in strands(part,dirs)]
    link(roads,restrictions(directory),ops)
    out=Store(rates,decks)
    for chain,loop in successive(roads,ops):
        out.add(chain,loop,linework(chain,mask,index,decks))
    if rates.used_cuts!=rates.ramp_cuts.keys():
        raise ValueError('unmatched daily ramp cut')
    return out,ops


def main():
    cli=ArgumentParser(description=__doc__)
    for key in ('directory','manifest','demand','audit','anchors','output'):
        cli.add_argument(key,type=Path)
    cli.add_argument('--inventory',type=Path)
    cli.add_argument('--ramp-cuts',type=Path,help='optional reviewed daily-only ramp supplements')
    cli.add_argument('--bridge-clips',action='store_true',help='append finite upper-road clip groups')
    args=cli.parse_args()
    out,ops=prepare(args.directory,args.manifest,args.demand,args.audit,args.anchors,ramp_cuts=args.ramp_cuts,
                    bridge_clips=args.bridge_clips)
    data=out.bytes()
    digest=hashlib.sha256(data).hexdigest()
    print('Graph',dict(ops))
    print('Table',dict(out.stats))
    print('Header',struct.unpack_from('<24I',data))
    print('SHA256',digest)
    if args.inventory:
        with args.inventory.open('x',encoding='utf8',newline='') as f:
            write=csv.writer(f,delimiter='\t',lineterminator='\n')
            write.writerow('id rank n points marks meters ms counter profile flags first last x y x1 y1'.split())
            write.writerows(out.audit)
    with args.output.open('xb') as f:f.write(data)


if __name__=='__main__':
    main()
