"""Station candidates in the expanded oblique survey. No count dispatch."""
import json, math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
import station_words as words

D=.277079*.195327+.267761*.186376
AXES={'N':(0,1),'S':(0,-1),'E':(1,0),'W':(-1,0)}
RADIUS=95
GRID=192

def ground(x64,y64):
    x=x64/64-830.8245
    y=y64/64-513.8031
    return ground_delta(x,y)

def ground_delta(x,y):
    return ((.195327*x-.267761*y)/D,(-.186376*x-.277079*y)/D)

def screen(e,n):
    return 830.8245+.277079*e-.267761*n,513.8031-.186376*e-.195327*n

def expansion(e,n):
    x,y=screen(e,n)
    return (-18944<=x<13824 and -10752<=y<10752 and
            not (-6243<=x<4893 and -1664<=y<3200))

def sense(t):
    flag=t.get('oneway','')
    if flag in ('yes','1','true'):return 1
    if flag=='-1':return -1
    if flag in ('no','false','0'):return 0
    if not flag and t['highway'] not in words.LINK:
        return 1 if t['highway']=='motorway' else 0
    return None

def allowed(t):
    if not words.eligible(t):return False
    if any(t.get(k) in ('no','private') for k in ('access:forward','access:backward','motor_vehicle:forward','motor_vehicle:backward')):return False
    return not any(t.get(k,'no') not in ('no','false','0') for k in ('covered','tunnel','indoor'))

@dataclass(slots=True)
class Target:
    id:str
    a:dict
    s:object
    e:float
    n:float
    hits:list=field(default_factory=list)
    rejected:Counter=field(default_factory=Counter)

def targets(path):
    result={}
    for feature in json.loads(Path(path).read_text())['features']:
        a=feature['attributes']
        e=(a['LON_DECIMAL']+115.1728)*90000
        n=(a['LAT_DECIMAL']-36.1142)*111000
        if not expansion(e,n):continue
        s=words.station(a)
        if not s.id or s.id in result:raise ValueError('invalid or duplicated station')
        result[s.id]=Target(s.id,a,s,e,n)
    return result

@dataclass(slots=True)
class Hit:
    wid:int
    rank:int
    t:dict
    i:int
    u:int
    v:int
    f:float
    e:float
    n:float
    dx:float
    dy:float
    dist:float
    travel:int
    endgap:float
    why:str
    def along(self,axis):
        x,y=AXES[axis]
        return x*self.dx+y*self.dy

@dataclass(slots=True)
class Fit:
    kind:str
    why:str
    picks:tuple=()
    proof:str=''

def closest(o,wid,rank,t,ns,pts,why):
    # Closest point in the ground plane. Keep source-order edge and fraction.
    best=None
    length=0.
    for i,((a,b),(x,y)) in enumerate(zip(pts,pts[1:])):
        dx,dy=x-a,y-b
        z=dx*dx+dy*dy
        if z==0:continue
        size=math.sqrt(z)
        f=max(0.,min(1.,((o.e-a)*dx+(o.n-b)*dy)/z))
        e,n=a+f*dx,b+f*dy
        dist=math.hypot(o.e-e,o.n-n)
        if best is None or dist<best[0]:best=dist,i,f,e,n,dx/size,dy/size,length+f*size
        length+=size
    if best is None or best[0]>RADIUS:return None
    d,i,f,e,n,dx,dy,along=best
    travel=sense(t)
    sign=travel or 1
    return Hit(wid,rank,t,i,ns[i][0],ns[i+1][0],f,e,n,sign*dx,sign*dy,d,travel,min(along,length-along),why)

def cell(x):return math.floor(x/GRID)
def bucket(items,pad):
    bins=defaultdict(list)
    for o in items:
        for i in range(cell(o.e-pad),cell(o.e+pad)+1):
            for j in range(cell(o.n-pad),cell(o.n+pad)+1):bins[i,j].append(o)
    return bins

def stream(path):
    with Path(path).open('rb') as f:
        for line in f:
            wid,rank,t,ns=json.loads(line)
            if len(ns)>=2:yield wid,rank,t,ns

def collect(items,path):
    bins=bucket((o for o in items if o.s.role in ('main','on','off')),RADIUS)
    # Retain only link endpoints in the neighbourhood of a ramp station.
    halo=bucket((o for o in items if o.s.role in ('on','off')),800)
    links={}
    for wid,rank,t,ns in stream(path):
        if not allowed(t):continue
        link=t['highway'] in words.LINK
        pts=[ground(x,y) for _,x,y in ns]
        ax=min(x for x,y in pts);bx=max(x for x,y in pts)
        ay=min(y for x,y in pts);by=max(y for x,y in pts)
        if link and any((cell(x),cell(y)) in halo for x,y in (pts[0],pts[-1])):
            a,z=ns[0][0],ns[-1][0]
            if sense(t)==-1:a,z=z,a
            length=sum(math.dist(p,q) for p,q in zip(pts,pts[1:]))
            links[wid]=(a,z,t,length)
        checked=set()
        for i in range(cell(ax),cell(bx)+1):
            for j in range(cell(ay),cell(by)+1):
                for o in bins.get((i,j),()):
                    if o.id in checked or link!=(o.s.role!='main'):continue
                    checked.add(o.id)
                    if not (ax-RADIUS<=o.e<=bx+RADIUS and ay-RADIUS<=o.n<=by+RADIUS):continue
                    if link:why='link'
                    else:
                        m=words.match(o.s,t)
                        if m.status!='candidate':
                            o.rejected[m.reason]+=1
                            continue
                        why=m.reason
                    h=closest(o,wid,rank,t,ns,pts,why)
                    if h:o.hits.append(h)
    for o in items:o.hits.sort(key=lambda h:(h.dist,h.wid))
    return links

def compatible(a,b):
    if a.wid==b.wid or a.rank!=b.rank:return False
    if a.t.get('layer','0')!=b.t.get('layer','0'):return False
    if a.dx*b.dx+a.dy*b.dy>-.94:return False
    # In right-hand traffic the opposing carriageway is to the left.
    x,y=b.e-a.e,b.n-a.n
    if not (3<=a.dx*y-a.dy*x<=75 and abs(a.dx*x+a.dy*y)<=10):return False
    if not (3<=b.dy*x-b.dx*y<=75 and abs(b.dx*x+b.dy*y)<=10):return False
    ka,sa=words.name(a.t.get('name'));kb,sb=words.name(b.t.get('name'))
    if ka and kb and (ka!=kb or (sa and sb and sa!=sb)):return False
    return True

def main_fit(o):
    if not o.hits:
        reason='no nearby measured-road identity'
        if o.rejected:reason+=' / '+o.rejected.most_common(1)[0][0]
        return Fit('hold',reason)
    near=[h for h in o.hits if h.dist<=75 and h.endgap>=2 and expansion(h.e,h.n)]
    if not near or near[0].dist>35:return Fit('hold','outside tight radius or clipped endpoint')
    if o.hits[0].dist+3<near[0].dist:return Fit('hold','closer endpoint ambiguity')
    if any(h.travel is None for h in near):return Fit('hold','unknown direction')
    offset=words.OFFSET.match(o.a['LOCATION_D'].upper().strip())
    if offset:
        axis=offset[0].split()[-2]
        if any(abs(h.along(axis))<.48 for h in near):return Fit('hold','offset axis conflict')
    if len(near)==1 and near[0].travel==0:
        if near[0].dist>20:return Fit("hold","shared road beyond 20 m")
        if near[0].t['highway']=='motorway':return Fit('hold','two-way motorway anomaly')
        return Fit('shared','one two-way section',tuple(near))
    if len(near)==1:return Fit('hold','only one directed carriageway')
    if len(near)!=2 or not all(h.travel for h in near):return Fit('hold','competing sections')
    if not compatible(*near):return Fit('hold','pair geometry or identity conflict')
    return Fit('pair','opposing carriageways / one budget',tuple(near))

def topology(path,links):
    # Second streaming pass. Keep incidence only where a directed link ends.
    graph=defaultdict(list)
    for wid,(a,z,t,length) in links.items():
        graph[a].append(('start',wid));graph[z].append(('end',wid))
    parents=defaultdict(list)
    for wid,rank,t,ns in stream(path):
        if t.get('highway') in words.LINK:continue
        hit=[j for j,v in enumerate(ns) if v[0] in graph]
        if not hit:continue
        flow=sense(t)
        for j in hit:
            node,x,y=ns[j]
            if flow not in (1,-1) or not allowed(t):
                parents[node].append(('cross',wid,t,0.,0.))
                continue
            for sign in (-1,1):
                k=j+sign*flow
                if not 0<=k<len(ns):continue
                _,xx,yy=ns[k]
                dx,dy=ground_delta((xx-x)/64,(yy-y)/64)
                size=math.hypot(dx,dy)
                if size>.01:parents[node].append(('in' if sign<0 else 'out',wid,t,sign*dx/size,sign*dy/size))
    return graph,parents

def parent(o,h,links,graph,parents):
    role=o.s.role
    side='start' if role=='off' else 'end'
    current=h.wid
    chain=[]
    run=0.
    while current in links and current not in chain and len(chain)<5:
        start,end,t,length=links[current]
        if not sense(t):break
        chain.append(current)
        run+=length
        node=start if role=='off' else end
        branch=graph[node]
        if parents.get(node):
            if len(branch)!=1 or len(parents[node])!=2:break
            arms={e[0]:e for e in parents[node]}
            if set(arms)!={'in','out'}:break
            _,p,t1,x,y=arms['in']
            _,q,t2,u,v=arms['out']
            if x*u+y*v<.90:break
            de,dn=AXES[o.s.direction]
            if min(x*de+y*dn,u*de+v*dn)<.55:break
            # Demand evidence on both sides of the exact merge or diverge node.
            if any(words.identity(o.s,tg).status!='candidate' for tg in (t1,t2)):break
            proof=f'{node}:{p}>{q} {o.s.direction} links='+','.join(map(str,chain))
            conn=words.Connection(t1 if role=='off' else t2,role,o.s.direction)
            m=words.match(o.s,h.t,conn)
            return m,proof
        if len(branch)!=2 or {k for k,_ in branch}!={'start','end'} or run>550:break
        current=next(v for k,v in branch if k!=side)
    return None,''

def ramp_fit(o,links,graph,parents):
    near=[h for h in o.hits if h.dist<=28 and expansion(h.e,h.n)]
    if not near:return Fit('hold','no link inside ramp radius')
    # Do not skip a closer unproven branch to reach another movement.
    if len(near)>1 and near[1].dist<near[0].dist+6:return Fit('hold','competing ramp cuts')
    h=near[0]
    if not h.travel or h.endgap<2:return Fit('hold','link direction or endpoint')
    m,proof=parent(o,h,links,graph,parents)
    if not m:return Fit('hold','directed through parent unresolved')
    return Fit('ramp' if m.status=='candidate' else 'hold',m.reason,(h,) if m.status=='candidate' else (),proof)

def assign(path,counts):
    rows=targets(counts)
    links=collect(rows.values(),path)
    graph,parents=topology(path,links)
    result={}
    for sid,o in rows.items():
        if o.s.role=='main':fit=main_fit(o)
        elif o.s.role in ('on','off'):fit=ramp_fit(o,links,graph,parents)
        else:fit=Fit('hold',o.s.detail)
        result[sid]=(o,fit)
    conflicts(result)
    return result

def conflicts(rows):
    # A single station owns one measurement. Multiple stations along
    # a continuous way constrain flow, never imply multiple emitters.
    byway=defaultdict(list)
    for sid,(o,r) in rows.items():
        for h in r.picks:byway[h.wid].append((sid,h))
    clashes=defaultdict(set)
    for cuts in byway.values():
        for i,(a,x) in enumerate(cuts):
            for b,y in cuts[i+1:]:
                if a!=b and math.hypot(x.e-y.e,x.n-y.n)<80:
                    clashes[a].add(b)
                    clashes[b].add(a)
    for a,others in clashes.items():
        o,r=rows[a]
        rows[a]=(o,Fit('hold','competing cuts '+','.join(sorted(others)),(),r.proof))

def directed(fit):
    """One counter cut, with signs relative to node order, independent of lane count."""
    for h in fit.picks:
        for sign in ((h.travel,) if h.travel else (1,-1)):
            direction=sign if not h.travel else 1
            yield dict(way=h.wid,rank=h.rank,edge=h.i,sign=sign,
                       de=round(direction*h.dx,7),dn=round(direction*h.dy,7))
