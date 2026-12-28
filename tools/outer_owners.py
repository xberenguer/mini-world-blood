"""Offline centreline ownership, for the reviewed regional survey.
Use BEFORE assigning outer visibility, AFTER preserving the original graph.
The city/deck drawing masks still apply independently.
"""
from collections import defaultdict, Counter
from pathlib import Path
from math import floor
from typing import NamedTuple
import hashlib
import json
from outer_owner_manifest import DIGEST
from outer_network import records, ground, directions, Q

class Review(ValueError):
    """Reject the optional traffic build. Do not silently enable a second roster."""


def vector(a,b):
    return ground(((b[-2]-a[-2])/Q,(b[-1]-a[-1])/Q))


class Window(NamedTuple):
    family:int       # 0 candidate, 1 CC215 reserved, 2 Alexander, 4 College I-11 (3 stays unknown)
    lo:float         # original directional edge index plus fraction
    hi:float
    start_m:float    # distance along the uncut fitted Direction
    end_m:float


def _reference(doc):
    for w,f,r,h,l,b,dirs,start,end,track in doc['ways']:
        for i,(p,q) in enumerate(zip(track,track[1:])):
            lo,hi=max(0,start-i),min(1,end-i)
            if hi>lo:
                yield (w,i), (f,r,h,l,b,tuple(dirs),p,q,lo,hi)


def resolve(doc,stream):
    # Only use buckets for search. Ownership requires an ordered, complete
    # node-to-node chain on the same facility type, direction and deck.
    refs=dict(_reference(doc))
    index=defaultdict(list)
    size=64*Q
    for key,(_,r,h,l,b,ds,p,q,lo,hi) in refs.items():
        if not vector(p,q):raise Review(('zero owner edge',key))
        for i in range((min(p[1],q[1])-4)//size,(max(p[1],q[1])+4)//size+1):
            for j in range((min(p[2],q[2])-4)//size,(max(p[2],q[2])+4)//size+1):
                index[i,j,r].append(key)
    hits=defaultdict(list)
    for way,rank,t,track in stream:
        for i,(a,c) in enumerate(zip(track,track[1:])):
            nearby=index.get((a[1]//size,a[2]//size,rank))
            if not nearby:continue
            for k in nearby:
                _,_,h,l,b,ds,p,q,_,_=refs[k]
                if (t['highway'],t.get('layer','0'),t.get('bridge','no'))!=(h,l,b):continue
                v=vector(p,q)
                def position(node):
                    if node[0] in (p[0],q[0]):
                        pin=p if node[0]==p[0] else q
                        if tuple(node)!=tuple(pin):raise Review(('moved pin',node[0]))
                        return float(node[0]==q[0])
                    u=vector(p,node)
                    s=(u/v).real
                    if 0<s<1 and abs(u-s*v)<=.075:return s
                x,y=position(a),position(c)
                if x is None or y is None or x==y:continue
                sign=1 if y>x else -1
                if {d*sign for d in directions(t)}!=set(ds):continue
                n,m=(a[0],c[0]) if sign>0 else (c[0],a[0])
                hits[k].append((min(x,y),max(x,y),n,m,way,i,sign,tuple(a),tuple(c)))
    edges=defaultdict(dict)
    for k,(family,_,_,_,_,_,p,q,lo,hi) in refs.items():
        prev,s=p[0],0.
        for x,y,n,m,w,i,d,a,c in sorted(hits[k]):
            if x!=s or n!=prev:raise Review(('split, gap or ambiguity',k,w,i))
            prev,s=m,y
            if y<=lo or hi<=x:continue
            left=(max(lo,x)-x)/(y-x)
            right=(min(hi,y)-x)/(y-x)
            if d<0:left,right=1-right,1-left
            if i in edges[w]:raise Review(('double claim',w,i))
            edges[w][i]=(family,left,right,k,a,c)
        if s!=1 or prev!=q[0]:raise Review(('incomplete owner',k))
    return dict(edges)


def reviewed(data, profile):
    if profile not in DIGEST or hashlib.sha256(data).hexdigest()!=DIGEST[profile]:
        raise Review('owner manifest and requested profile disagree')
    return json.loads(data)


def load(directory,manifest=None,*,profile="v2"):
    # The fork build must never accept the earlier through-only selection by accident.
    manifest=Path(manifest) if manifest else directory/'owners.json'
    with manifest.open('rb') as source:
        doc=reviewed(source.read(16385),profile)
    edition=json.loads((directory/'edition.json').read_text())
    count=18 if profile=="v2" else 16
    if doc.get('schema')!=2 or Counter(r[1] for r in doc['ways'])!={1:7,2:10,4:count} or len({r[0] for r in doc['ways']})!=17+count:
        raise Review('expected the combined CC215, Alexander and College manifest')
    if any(edition[k]!=doc[k] for k in ('clock','sha256')):
        raise Review('new survey requires a reviewed manifest')
    return Owners(resolve(doc,records(directory,'ways')))


class Owners:
    def __init__(self,edges):
        self.edges=edges
        self.masks={}

    def register(self,part,track,start,end,line,anchors):
        # Hook once just before pieces() yields a Strip. No geometry, controls,
        # restrictions, lane decisions, predecessor or successor are mutated.
        by_index=self.edges.get(part.way)
        if not by_index:return
        key=part.way,part.a,part.b
        if key in self.masks:raise Review(('ambiguous strip',key))
        # Map anchors through the exporter's consecutive duplicate removal.
        indices=[]
        last=None
        j=-1
        for x,y in line[anchors[start]:anchors[end]+1]:
            pt=round(x*Q),round(y*Q)
            if pt!=last:
                j+=1
                if tuple(part.points[2*j:2*j+2])!=pt:raise Review('strip registration')
                last=pt
            indices.append(j)
        if 2*(j+1)!=len(part.points):raise Review('strip length')
        spans=[]
        for i in range(start,end):
            if i not in by_index:continue
            f,lo,hi,_,p,q=by_index[i]
            if tuple(track[i])!=p or tuple(track[i+1])!=q:
                raise Review(('stale edge index',key,i))
            a,b=anchors[i],anchors[i+1]
            def cut(t):
                if t==0:return indices[a-anchors[start]]
                if t==1:return indices[b-anchors[start]]
                # Intersect the station normal with this fitted subchain only.
                # Fractions are on the source chord, not on the whole Strip.
                v=vector(track[i],track[i+1])
                def along(point):
                    off=(point[0]-track[i][1]/Q,point[1]-track[i][2]/Q)
                    return (ground(off)/v).real
                left=along(line[a])
                for h in range(a,b):
                    right=along(line[h+1])
                    if left<=t<=right and right>left:
                        return indices[h-anchors[start]]+(t-left)/(right-left)
                    left=right
                raise Review(('lost boundary',key,i))
            u,v=cut(lo),cut(hi)
            if v<=u:raise Review(('collapsed owner',key,i))
            if spans and spans[-1][2]==u and spans[-1][0]==f:
                spans[-1]=(f,spans[-1][1],v)
            else:spans.append((f,u,v))
        self.masks[key]=tuple(spans)

    def _spans(self,part):
        key=part.way,part.a,part.b
        if part.way in self.edges and key not in self.masks:
            raise Review(('missing pieces hook',key))
        return self.masks.get(key,())

    def reserved(self,direction,edge,fraction):
        """Centre owner at one directed edge position. Both authored ends count."""
        n=len(direction.road.points)//2-1
        if not (0<=edge<n and 0<=fraction<=1):raise ValueError('outside directed edge')
        s=edge+fraction
        if direction.d<0:s=n-s
        for f,a,b in self._spans(direction.road):
            if a-1e-10<=s<=b+1e-10:return f
        return 0

    def intervals(self,direction):
        """Travel-order partition. Preserve the running clock through held spans."""
        spans=self._spans(direction.road)
        points=list(direction.path())
        length=len(points)-1
        if direction.d<0:spans=[(f,length-v,length-u) for f,u,v in reversed(spans)]
        metres=[0.]
        for a,b in zip(points,points[1:]):metres.append(metres[-1]+abs(vector(a,b)))
        def distance(s):
            i=floor(s)
            return metres[i] if s==i else metres[i]+(s-i)*(metres[i+1]-metres[i])
        cursor=0
        for family,u,v in spans:
            if cursor<u:yield Window(0,cursor,u,distance(cursor),distance(u))
            yield Window(family,u,v,distance(u),distance(v))
            cursor=v
        if cursor<length:yield Window(0,cursor,length,distance(cursor),metres[-1])

    def free(self,direction):
        return (s for s in self.intervals(direction) if s.family==0)
