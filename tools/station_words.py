"""Conservative candidate filter. No distances, count assignments or routing."""
from dataclasses import dataclass
import re

SUFFIX = dict(AVE='AVENUE', AV='AVENUE', BL='BOULEVARD', BLVD='BOULEVARD',
              DR='DRIVE', RD='ROAD', HWY='HIGHWAY', PKWY='PARKWAY', PWY='PARKWAY',
              ST='STREET', LN='LANE', TRL='TRAIL', CT='COURT', PL='PLACE', FWY='FREEWAY')
CARDINAL = dict(NORTH='N',SOUTH='S',EAST='E',WEST='W',N='N',S='S',E='E',W='W')
ROUTES = {'IR':'I','I':'I','INTERSTATE':'I','US':'US','US HIGHWAY':'US',
          'STATE ROUTE':'SR','NV':'SR','SR':'SR','CC':'CC','CLARK COUNTY':'CC'}
MAIN = frozenset('motorway trunk primary secondary tertiary unclassified residential'.split())
LINK = frozenset(k+'_link' for k in ('motorway','trunk','primary','secondary','tertiary'))
# A direction in "N of" is a position. Restrict offsets to an anchored distance.
OFFSET = re.compile(r'^(?:\d+(?:\.\d+)?|\.\d+)\s*(?:FT|FEET|MI|MILES?)\.?\s+[NESW]\s+OF\b')
RAMP = re.compile(r'^([NESW])\s*/?\s*B\s+(?:LOOP\s+)?(ON|OFF)[ -]*RAMP\b')
BOUND = re.compile(r'\b([NSEW])\s*/?\s*B\b|\b(NORTH|SOUTH|EAST|WEST)BOUND\b')
EXIT = re.compile(r'\bEXIT\s+(\d+[A-Z]?(?:/[A-Z0-9]+)?)')
SPECIAL = re.compile(r'\b(?:FRONTAGE|HOV|EXPRESS|COLLECTOR|FLY[ -]*OVER|CONNECTOR|LOOP)\b|HOV\b|^FROM\b')
ROADREF = re.compile(r'(INTERSTATE|IR|I|US HIGHWAY|US|NV|STATE ROUTE|SR|CC|CLARK COUNTY)\s*-?\s*0*(\d{1,4})')
def text(x):
    return ' '.join(str(x or '').upper().replace('. ', ' ').strip().rstrip('.').split())

def ref(x):
    m=ROADREF.fullmatch(text(x).replace('U.S.', 'US').replace('U.S ', 'US '))
    return ROUTES[m[1]]+m[2] if m else None

def name(x):
    """Return full street key and any address quadrant. Preserve type and ordinals."""
    tokens=re.findall('[A-Z0-9]+',text(x))
    side=''
    if len(tokens)>=3 and tokens[0] in CARDINAL:
        side=CARDINAL[tokens.pop(0)]
    elif len(tokens)>=3 and tokens[-1] in CARDINAL:
        side=CARDINAL[tokens.pop()]
    if tokens:
        tokens[-1]=SUFFIX.get(tokens[-1],tokens[-1])
        if len(tokens)>=3 and tokens[0] in ('FT','ST'):
            tokens[0]='FORT' if tokens[0]=='FT' else 'SAINT'
    return ' '.join(tokens),side

@dataclass(frozen=True)
class Station:
    id:str
    role:str                   # main, on, off, special, ambiguous
    refs:frozenset
    names:tuple
    direction:str=''           # travel on the parent, never the offset
    exit:str=''
    detail:str=''

@dataclass(frozen=True)
class Connection:
    """Independent topology supplied by caller for a directed, parent-connected link."""
    parent:dict                # OSM tags of the actual through parent
    role:str                   # on merges to parent, off leaves it
    direction:str              # verified N/E/S/W of parent at connection
    exit:str=''                # optional proof from the connected exit node

@dataclass(frozen=True)
class Result:
    status:str                 # candidate, hold or reject
    reason:str

def station(row):
    a=row.get('attributes',row)
    route=text(a.get('ROUTE_NAME'))
    desc=' '.join((a.get('LOCATION_D') or '').upper().split())
    parts=[p.strip(' .') for p in re.split('[(),;]',route) if p.strip(' .')]
    refs=frozenset(ref(p) for p in parts if ref(p))
    names=tuple(name(p) for p in parts if not ref(p))
    def record(role,why='',heading='',exit_id=''):
        return Station(str(a.get('Name') or ''),role,refs,names,heading,exit_id,why)
    if not route or not desc:return record('ambiguous','missing identity or description')
    if re.match(r'^FR[A-Z]*\d|^FRONTAGE\b',route):return record('special','frontage')
    lead=re.match(r'^(IR|I|US|SR|CC)[ -]?(\d+)(?=[ ,(])',desc)
    if lead and refs and ref(lead[0]) not in refs:
        return record('ambiguous','conflicting description reference')
    if OFFSET.match(desc):
        return record('main','offset only')
    m=RAMP.match(desc)
    if m:
        parent=ref(re.split(r'\s+(?:N|E|S|W)/?B\b',route)[0])
        if not refs and re.fullmatch(r'(?:US|IR|SR)\d+[NSEW]',route):
            return record('ambiguous','direction fused to route')
        # Refuse a competing destination presented as another direction of the same road.
        if parent and re.search(r'\bTO\s+'+re.escape(route)+r'\s+[NSEW]/?B\b',desc):
            return record('ambiguous','parent also named as destination')
        exit_id=EXIT.search(desc)
        if 'BEFORE THE RAMPS SPLIT' in desc or (exit_id and '/' in exit_id[1]):
            return record('special','split movement')
        return record(m[2].lower(),'explicit parent movement',m[1],exit_id[1] if exit_id else '')
    if SPECIAL.search(desc) or re.search(r'\b(?:ON|OFF)?[ -]*RAMPS?\b',desc):
        return record('special','connector or ambiguous ramp')
    if BOUND.search(desc) or not a.get('STREET_FRO') or not a.get('STREET_TO'):
        return record('ambiguous','direction or section unresolved')
    return record('main','section')

def eligible(tags):
    if tags.get('highway') not in MAIN|LINK:return False
    if any(tags.get(k) in ('no','private','agricultural','forestry','customers','delivery','destination')
           for k in ('access','vehicle','motor_vehicle','motorcar')):return False
    if tags.get('junction') in ('roundabout','circular') or tags.get('construction') or tags.get('proposed'): return False
    if any(tags.get(k+':conditional') for k in ('access','motor_vehicle','motorcar','vehicle','oneway')):return False
    if tags.get('oneway') in ('reversible','alternating') or tags.get('hov')=='designated':return False
    if re.search(r'\b(?:FRONTAGE|EXPRESS|HOV|COLLECTOR|SLIP|SERVICE)\b',text(tags.get('name'))):return False
    if tags['highway'] in MAIN and re.search(r'\b(?:RAMP|FLY[ -]*OVER)\b',text(tags.get('name'))):return False
    return not (tags.get('service') or tags.get('area')=='yes')

def identity(st,tags):
    raw=[x for x in re.split('[;,]',tags.get('ref') or '') if x.strip()]
    refs={r for x in raw if (r:=ref(x))}
    street,side=name(tags.get('name'))
    matched={d for k,d in st.names if k and k==street}
    if st.refs and raw and not st.refs.intersection(refs):
        return Result('reject','conflicting or unparsed reference')
    if any(v.startswith('I') for v in st.refs) and tags['highway'] not in ('motorway','trunk'):
        return Result('reject','not an interstate through way')
    if matched and side and '' not in matched and side not in matched:
        return Result('reject','address quadrant conflict')
    if st.refs.intersection(refs):
        if st.refs-refs:return Result('hold','partial route concurrency')
        if st.names and street and not matched:return Result('hold','reference agrees but name differs')
        return Result('candidate','ref+name' if matched else 'ref')
    if matched:
        if tags['highway']=='motorway':return Result('hold','motorway needs reference')
        if st.refs:return Result('hold','missing signed reference')
        return Result('candidate','name' if side in matched else 'name with one address prefix')
    return Result('reject','no measured-road identity')

def heading(value):
    # Caller-supplied, signed parent heading. Never parse a street name or a point offset.
    value=text(value)
    if value in CARDINAL:return CARDINAL[value]
    m=BOUND.fullmatch(value)
    return (m[1] or m[2][0]) if m else ''

def match(st,tags,connection=None):
    """A candidate still requires section and geometry checks. Holds cannot receive demand."""
    if not eligible(tags):return Result('reject','ineligible way')
    link=tags['highway'] in LINK
    if st.role not in ('main','on','off'):return Result('hold',st.detail)
    if st.role=='main':
        if link or connection is not None:return Result('reject','main vs link')
        return identity(st,tags)
    if not link:return Result('reject','ramp vs main')
    if tags['highway']!='motorway_link' and any(v.startswith('I') for v in st.refs):
        return Result('hold','interstate link class unresolved')
    if connection is None:return Result('hold','parent topology required')
    if tags.get('oneway') not in ('yes','1','true','-1'):return Result('hold','link direction required')
    if not eligible(connection.parent) or connection.parent.get('highway') not in MAIN:
        return Result('reject','invalid parent')
    if connection.role!=st.role or heading(connection.direction)!=st.direction:
        return Result('reject','wrong movement or parent heading')
    exits={text(x) for x in (connection.exit,tags.get('junction:ref')) if x}
    if len(exits)>1 or (st.exit and exits and st.exit not in exits):
        return Result('reject','exit conflict')
    if st.exit and not exits:return Result('hold','exit unverified')
    ident=identity(st,connection.parent)
    if ident.status!='candidate':return ident
    return Result('candidate','directed '+st.role+' via '+ident.reason)
