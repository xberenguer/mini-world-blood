"""Compile continuous driving paths before the regional tile cut.

The entire topology pass runs offline. A road crossing in projection does
not create a junction. Only a shared survey node permits a continuation.
"""
from array import array
from collections import defaultdict, Counter
from dataclasses import dataclass
from pathlib import Path
from math import cos, radians, hypot
import json
import re

from outer_curves import fit_way, ground

OUTER = (-18944, -10752, 13824, 10752)
CITY = (-6243, -1664, 4893, 3200)
Q = 64
NO = frozenset(('no','false','0'))
OPEN = frozenset(('yes','public','permissive','designated','official','destination'))
PASSABLE = frozenset(('no','entrance','kerb','cattle_grid','toll_booth','border_control','height_restrictor'))
SOFT = frozenset(('sand','ground','gravel','unsealed','compacted','dirt','grass','unpaved','mud','fine_gravel','rock','earth'))
MAJOR = ('','local','link','tertiary','secondary','primary','trunk','motorway')


def records(directory, stem):
    with (directory/(stem+'.jsonl')).open(encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def directions(t):
    if t.get('surface') in SOFT or t.get('smoothness') in ('impassable','very_horrible'):
        return ()
    if t.get('service') in ('parking_aisle','driveway','drive-through','emergency_access','alley'):
        return ()
    if any(t.get(k, 'no') not in NO for k in ('ford','barrier','construction','disused','temporary')):
        return ()
    if t.get('access') == 'destination' and not t.get('name'):
        return ()
    if t.get('opening_hours') not in (None, '24/7'):
        return ()
    if 'oneway:conditional' in t:
        return ()
    typ = t['highway']
    one = t.get('oneway:motorcar', t.get('oneway:motor_vehicle', t.get('oneway:vehicle', t.get('oneway'))))
    if one is None:
        one = 'yes' if typ == 'motorway' or t.get('junction') == 'roundabout' else 'no'
    if one in ('yes','true','1'):
        dirs = (1,)
    elif one in ('-1','reverse'):
        dirs = (-1,)
    elif one in NO:
        dirs = (1,-1)
    else:
        return ()
    def permit(d):
        side = 'forward' if d > 0 else 'backward'
        for key in ('motorcar','motor_vehicle','vehicle','access'):
            if key+':conditional' in t or key+':'+side+':conditional' in t:
                return False
            if t.get(key+':'+side, t.get(key,'yes')) not in OPEN:
                return False
        return True
    return tuple(d for d in dirs if permit(d))


def number(t, key, default):
    v = t.get(key,'')
    return int(v) if v.isdigit() and 0 <= int(v) <= 12 else default


def lanes(t, d, divided, rank):
    """Return through lanes and right-of-way centre offsets in decimetres."""
    side = 'forward' if d > 0 else 'backward'
    both = number(t, 'lanes:both_ways', 0)
    other = 'backward' if d > 0 else 'forward'
    default = 3 if rank == 7 else 2 if not divided else 1
    total = max(1,number(t, 'lanes', default))
    first = number(t,'lanes:'+side, -1)
    last = number(t,'lanes:'+other, -1)
    n = first if first >= 0 else total if divided else max(1,(total-both)//2 if last < 0 else total-both-last)
    if n == 0:
        return (),()
    def tags(key):
        code = t.get(key+':'+side, t.get(key,'') if divided else '')
        return code.split('|') if code and len(code.split('|'))==n else ['']*n
    turns = tags('turn:lanes')
    # Whole-way turn instructions also exclude an ordinary through movement.
    if 'turn:lanes:'+side not in t and not (divided and 'turn:lanes' in t):
        turn = t.get('turn:'+side, t.get('turn','') if divided else '')
        if turn:
            turns = [turn]*n
    buses = tags('bus:lanes')
    eligible = [v != 'designated' for v in buses]
    for key in ('access:lanes','vehicle:lanes','motor_vehicle:lanes','motorcar:lanes'):
        code = t.get(key+':'+side, t.get(key,'') if divided else '')
        if not code:
            continue
        values = code.split('|')
        if len(values)!=n:
            return (),()
        for i,v in enumerate(values):
            if v and v not in OPEN:
                eligible[i] = False
    through = [any(x in ('','none','through','merge_to_left','merge_to_right')
                   for x in code.split(';')) for code in turns]
    # A turn-only ramp may carry its signed turns. A denied through lane
    # must never cause the other lanes of a mixed ramp to become through.
    turn_only = rank==2 and not any(through)
    allowed = tuple(i for i in range(n) if eligible[i] and (through[i] or turn_only))
    width = 36 if rank in (2,6,7) else 35 if rank>=4 else 32 if rank==3 else 30
    centre = 0 if divided else 0 if total==1 else ((both+n)*width+1)//2
    offsets = tuple(centre+round(width*(i-(n-1)*.5)) for i in allowed)
    return allowed,offsets


def speed(t, d, rank):
    """Decimetres per second for the free road, before bends or traffic."""
    side = 'forward' if d > 0 else 'backward'
    tag = t.get('maxspeed:'+side, t.get('maxspeed','')).lower().strip()
    m = re.fullmatch(r'([0-9]{1,3})(?:\.0)?\s*(mph|km/h|kph|kmh)?', tag)
    if m:
        rate = int(m[1])*(4.4704 if m[2] == 'mph' else 10/3.6)
        if 14 <= rate <= 400:
            return round(rate)
    if t['highway'] in ('service','living_street'):
        return 55
    return (0,89,120,134,156,179,215,268)[rank]


def closed_node(t):
    return (t.get('barrier', 'no') not in PASSABLE or
            any(t.get(key, 'yes') not in OPEN for key in ('access','motorcar','vehicle','motor_vehicle')))


@dataclass(slots=True)
class Restriction:
    only: set
    banned: set


def restrictions(directory):
    rules = defaultdict(lambda: Restriction(set(),set()))
    for _, tag, members in records(directory,'turns'):
        how=next((tag[k] for k in ('restriction:motorcar','restriction:motor_vehicle',
            'restriction:vehicle','restriction','restriction:conditional') if k in tag), '')
        if not how:
            continue
        frm=[n for role,typ,n in members if role=='from' and typ=='w']
        to=[n for role,typ,n in members if role=='to' and typ=='w']
        via=[n for role,typ,n in members if role=='via' and typ=='n']
        for role,typ,way in members:
            if role=='via' and typ=='w':
                for f in frm:
                    rules[f,0].banned.add(way)
        for n in via:
            for f in frm:
                rule=rules[f,n]
                if how.startswith('only_'):
                    rule.only.update(to)
                elif not how.startswith('no_u_turn') or f not in to:
                    rule.banned.update(to)
    return dict(rules)


def permits(rules, a, n, b):
    for k in ((a,n),(a,0)):
        if k in rules:
            r=rules[k]
            if b in r.banned or (r.only and b not in r.only):
                return False
    return True

def keys(tags):
    refs = tuple(sorted(re.sub('[^0-9a-z]','',s.lower()) for s in tags.get('ref','').split(';') if s))
    words = tags.get('name','').lower().split()
    if words and words[0] in ('north','east','south','west'):
        words=words[1:]
    return refs, ' '.join(words)


def bounds(p):
    return (min(p[::2])/Q, min(p[1::2])/Q, max(p[::2])/Q, max(p[1::2])/Q)


def subject(p):
    l,t,r,b=bounds(p)
    return not (l>=OUTER[2]+12 or t>=OUTER[3]+12 or r<OUTER[0]-12 or b<OUTER[1]-12 or
                (l>=CITY[0]+42 and t>=CITY[1]+42 and r<CITY[2]-42 and b<CITY[3]-42))


def bearing(x,y):
    z=ground((x,y))
    return z/abs(z) if z else 0j


def control(tags, d):
    code=tags.get('highway')
    if code=='traffic_signals':
        signed=tags.get('traffic_signals:direction')
    else:
        signed=tags.get('direction')
    if signed == ('backward' if d>0 else 'forward'):
        return ''
    if code in ('traffic_signals','stop','give_way'):
        return code
    if tags.get('railway')=='level_crossing':
        return 'rail'
    if tags.get('crossing')=='traffic_signals' or tags.get('crossing:signals')=='yes':
        return 'traffic_signals'
    return ''


@dataclass(slots=True)
class Strip:
    way: int
    rank: int
    tags: dict
    a: int
    b: int
    points: array
    first: complex
    last: complex
    key: tuple
    first_marker: dict
    last_marker: dict
    first_gate: bool
    last_gate: bool

    def reverse(self):
        for i in range(len(self.points)-2,-1,-2):
            yield self.points[i], self.points[i+1]


@dataclass(slots=True)
class Direction:
    road: Strip
    d: int
    offsets: tuple
    speed: int
    entry: int
    exit: int
    source: complex
    target: complex
    end: str
    prev: int=-1
    next: int=-1

    @property
    def way(self):
        return self.road.way

    def path(self):
        if self.d>0:
            yield from zip(self.road.points[::2], self.road.points[1::2])
        else:
            yield from self.road.reverse()


def pieces(directory,stats,curves=True,*,owners=None):
    tags = {}
    for n,_,_,t in records(directory,'nodes'):
        if control(t,1) or control(t,-1) or closed_node(t) or t.get('highway') in (
                'motorway_junction','turning_loop','turning_circle'):
            tags[n]=t
    uses=Counter()
    for _,_,_,track in records(directory,'ways'):
        uses.update(p[0] for p in track)
    forced={n for n in uses if uses[n]>1}
    del uses
    for _,_,points in records(directory,'turns'):
        forced.update(n for role,typ,n in points if role=='via' and typ=='n')
    for way,rank,t,track in records(directory,'ways'):
        dirs=directions(t)
        if not dirs:
            stats['access withheld']+=1
            continue
        locked=[i for i,(n,x,y) in enumerate(track) if n in forced or n in tags]
        points=[(x/Q,y/Q) for n,x,y in track]
        if curves and len(points)>=4:
            line,anchors=fit_way(points,locked,min_radius_m=80 if rank>=6 else 12)
            stats['new samples'] += len(line)-len(points)
        else:
            line,anchors=points,range(len(points))
        key=keys(t)
        cuts=[0]+[i for i in locked if 0<i<len(track)-1]+[len(track)-1]
        for start,end in zip(cuts,cuts[1:]):
            a,b=track[start][0],track[end][0]
            coords=array('i')
            for x,y in line[anchors[start]:anchors[end]+1]:
                ix,iy=round(x*Q),round(y*Q)
                if not coords or coords[-2]!=ix or coords[-1]!=iy:
                    coords.extend((ix,iy))
            if len(coords)<4 or not subject(coords):
                continue
            first=bearing(coords[2]-coords[0],coords[3]-coords[1])
            last=bearing(coords[-2]-coords[-4], coords[-1]-coords[-3])
            u,v=tags.get(a,{}),tags.get(b,{})
            part=Strip(way,rank,t,a,b,coords,first,last,key,u,v,closed_node(u),closed_node(v))
            stats['strokes']+=1
            if owners is not None and way in owners.edges:
                owners.register(part,track,start,end,line,anchors)
            yield part,dirs


def strands(part,dirs):
    # For an otherwise two-way road with one direction denied, occupy
    # that side's half of the pavement rather than moving to the centre.
    one=part.tags.get('oneway') in ('true','yes','1','-1','reverse') or (
        'oneway' not in part.tags and (part.rank==7 or part.tags.get('junction')=='roundabout'))
    for d in dirs:
        _,offsets=lanes(part.tags,d,one,part.rank)
        if not offsets:
            continue
        v=speed(part.tags,d,part.rank)
        if d>0:
            yield Direction(part,d,offsets,v,part.a,part.b,part.first,part.last,control(part.last_marker,d))
        else:
            yield Direction(part,d,offsets,v,part.b,part.a,-part.last,-part.first,control(part.first_marker,d))


def priority(a,b,rules):
    if a.entry==b.exit and a.entry!=a.exit or a.exit!=b.entry:
        return 0
    if (a.road.last_gate if a.d>0 else a.road.first_gate):
        return 0
    if not permits(rules,a.way,a.exit,b.way):
        return 0
    along=(a.target.conjugate()*b.source).real
    if along<-.25:
        return 0
    same=a.way==b.way
    ar,an=a.road.key
    br,bn=b.road.key
    ref=any(k in br for k in ar)
    label=an and an==bn
    main_a=a.road.rank>=6
    main_b=b.road.rank>=6
    if a.road.tags.get('junction')=='roundabout' or b.road.tags.get('junction')=='roundabout':
        if a.road.tags.get('junction')!=b.road.tags.get('junction'):
            return 0
    if a.road.rank==2 or b.road.rank==2:
        if a.road.rank!=b.road.rank:
            return 0
    if not same and not ref and not label:
        if main_a or main_b or along<.92 or a.road.rank!=b.road.rank:
            return 0
        if (an or ar) and (bn or br):
            return 0
    if not same and not ref and main_a!=main_b:
        return 0
    if not same and along<.55 and not (label and a.road.rank==1):
        return 0
    rank=3200 if same else 2500 if ref else 2100 if label else 1200
    return rank + round(800*along) - abs(len(a.offsets)-len(b.offsets))*32


def link(paths,rules,stats):
    starts=defaultdict(list)
    for i,p in enumerate(paths):
        starts[p.entry].append(i)
    chosen={}
    for i,a in enumerate(paths):
        options=[]
        for j in starts.get(a.exit,()):
            b=paths[j]
            score=priority(a,b,rules)
            if score:
                options.append((score,j))
        if not options:
            continue
        options.sort(reverse=True)
        if len(options)>1 and options[0][0]-options[1][0]<20:
            stats['forks held']+=1
            continue
        score,j=options[0]
        old=chosen.get(j)
        if old is None or old[0]<score:
            chosen[j]=(score,i)
        elif old[0]==score:
            chosen[j]=(score,-1)
    for j,(_,i) in chosen.items():
        if i>=0:
            paths[i].next=j
            paths[j].prev=i
            stats['joins']+=1


def successive(paths,stats):
    seen=bytearray(len(paths))
    for loop in (False,True):
        for i,part in enumerate(paths):
            if seen[i] or (part.prev>=0 and not loop):
                continue
            step=i
            chain=[]
            while step!=-1 and not seen[step]:
                seen[step]=1
                p=paths[step]
                chain.append(p)
                step=p.next
            if step not in (-1,i):
                raise ValueError('overlapping directed road assignment')
            stats['loops' if step==i else 'paths']+=1
            yield chain,step==i
    if not all(seen):
        raise AssertionError('missing directed edges')
