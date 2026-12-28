"""Offline VLP1 position packer for the pinned streetlight review. Python 3.10+.
City of Las Vegas streetlight inventory. Road match © OpenStreetMap contributors.
No map acquisition, road mutation, inferred lamps or photometry.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from struct import Struct

CSV_SHA = '4e69007a7e361b2c894faef71c6617b30b272beb9ffd6cbddc68c840c9bf5f37'
CSV_SIZE = 1009902
CSV_FIELDS = ('objectid jurisdiction x64 y64 way segment from_node to_node fraction side '
              'axis_m model_width_m beyond_edge_m width_basis second_way_axis_m rank highway access road').split()
STAMP, VRD, VST, DATE = 1798320081, 0x58053670, 0x42383bdd, 20261228
LEFT, TOP, SIDE, Q = -18944, -10752, 256, 64
C0, R0, COLS, ROWS = 39, 28, 44, 20
CELLS, UNIT = COLS*ROWS, SIDE*Q
HEADER, HALF, WORD = Struct('<4s15I'), Struct('<H'), Struct('<I')
START = (HEADER.size + (CELLS+1)*2 + 3) & ~3
PREFIX = (b'VLP1', STAMP, VRD, VST, DATE, C0, R0, COLS, ROWS, SIDE, Q)
CLV, LOCAL, TIGHT = 1<<28, 1<<29, 1<<30
EXPECTED = (7468, 7434, 3925, 182)
SIZE = START + 4*EXPECTED[0] + 4
HIGHWAY = {'residential':1, 'unclassified':1, 'tertiary':3, 'secondary':4, 'primary':5}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def crc32c(raw):
    x = 0xffffffff
    for byte in raw:
        x ^= byte
        for _ in range(8):
            x = (x >> 1) ^ (0x82f63b78 if x & 1 else 0)
    return x ^ 0xffffffff

def bounded(path, size):
    with path.open('rb') as f:
        data = f.read(size+1)
    require(len(data)==size, 'wrong input length')
    return data

def mm(value):
    # Review exports the signed-off distances to three decimal places.
    whole, sep, decimals = value.partition('.')
    require(whole.isdigit() and sep and decimals.isdigit() and len(decimals)<=3, 'distance format')
    return int(whole)*1000+int(decimals.ljust(3,'0'))

def lamp(r):
    agency, rank = r['jurisdiction'], int(r['rank'])
    require(agency in ('CLV','CNTY') and HIGHWAY.get(r['highway'])==rank, 'unexpected authority or road')
    axis, edge = mm(r['axis_m']), mm(r['beyond_edge_m'])
    width = mm(r['model_width_m'])
    require(2000<=axis<=17000 and edge<=6000 and abs(2*(axis-edge)-width)<=2, 'outside review band')
    other = r['second_way_axis_m']
    require(other=='>24' or mm(other)-axis>=2999, 'ambiguous way')
    # Strictly inside the smaller band. A rounded boundary is never promoted.
    flags = LOCAL if rank==1 else 0
    if agency=='CLV':
        flags |= CLV
        if 0<edge<4000:
            flags |= TIGHT
    return int(r['x64']), int(r['y64']), flags

def reviewed(path):
    raw = bounded(path, CSV_SIZE)
    require(hashlib.sha256(raw).hexdigest()==CSV_SHA, 'expected the reviewed positions.csv')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''))
    require(reader.fieldnames==CSV_FIELDS, 'wrong columns')
    previous = 0
    for row in reader:
        number = int(row['objectid'])
        require(number>previous, 'invalid source order')
        previous = number
        yield lamp(row)

def exterior(x,y):
    return not (-6245*Q<=x<4895*Q and -1666*Q<=y<3202*Q)

def encode(points):
    bins = [[] for _ in range(CELLS)]
    seen = set()
    city = local = 0
    for x,y,flags in points:
        col,dx = divmod(x-LEFT*Q,UNIT)
        row,dy = divmod(y-TOP*Q,UNIT)
        require(C0<=col<C0+COLS and R0<=row<R0+ROWS and exterior(x,y), 'outside reviewed region or in city seam')
        require(not flags & ~(CLV|LOCAL|TIGHT) and (flags & CLV or not flags & TIGHT), 'invalid flags')
        cell = x//Q, y//Q
        require(cell not in seen, 'duplicate source cell')
        seen.add(cell)
        city += bool(flags & CLV)
        local += bool(flags & LOCAL)
        bins[(row-R0)*COLS+col-C0].append(dx | (dy<<14) | flags)
    require(0<len(seen)<65536,'unsupported record count')
    out = bytearray(START)
    HEADER.pack_into(out,0,*PREFIX,len(seen),city,local,sum(bool(b) for b in bins),START)
    n = 0
    for i, bucket in enumerate(bins):
        HALF.pack_into(out,64+i*2,n)
        for word in sorted(bucket,key=lambda w:w & 0xfffffff):
            out.extend(WORD.pack(word))
        n += len(bucket)
    HALF.pack_into(out,64+CELLS*2,n)
    out.extend(WORD.pack(crc32c(out)))
    return bytes(out)

def index(data,i):
    return HALF.unpack_from(data,64+2*i)[0]

def unpack(data,i,j):
    word = WORD.unpack_from(data,START+4*j)[0]
    x = (LEFT+(C0+i%COLS)*SIDE)*Q + (word & 16383)
    y = (TOP+(R0+i//COLS)*SIDE)*Q + ((word>>14) & 16383)
    return x,y,word & 0xf0000000

def validate(data, *, pinned=True):
    require(len(data)>=START+4, 'short pack')
    head = HEADER.unpack_from(data)
    require(head[:11]==PREFIX and head[15]==START,'wrong edition or lattice')
    n,city,local,busy = head[11:15]
    require(0<n<65536 and len(data)==START+4*n+4,'size')
    require(not pinned or head[11:15]==EXPECTED,'wrong survey totals')
    require(crc32c(data[:-4])==WORD.unpack_from(data,len(data)-4)[0],'CRC32C')
    require(index(data,0)==0 and index(data,CELLS)==n and index(data,CELLS+1)==0,'sentinel or padding')
    peak=tight=0
    for i in range(CELLS):
        a,b = index(data,i),index(data,i+1)
        require(a<=b<=n,'invalid offsets')
        peak=max(peak,b-a)
        busy-=a<b
        prev=-1
        cells=set()
        for j in range(a,b):
            value = WORD.unpack_from(data,START+4*j)[0]
            coord = value & 0xfffffff
            x,y,flags=unpack(data,i,j)
            require(coord>prev and exterior(x,y),'ordering or city overlap')
            require(value>>31==0 and (flags & CLV or not flags & TIGHT),'bad flags')
            key=x//Q,y//Q
            require(key not in cells,'repeated cell')
            cells.add(key)
            prev=coord
            city-=bool(flags&CLV)
            local-=bool(flags&LOCAL)
            tight+=bool(flags&TIGHT)
    require(city==local==busy==0,'inconsistent totals')
    require(not pinned or peak==168,'wrong peak')
    return peak,tight

def query(data,box):
    """Reference only. Validated bytes, signed Q64 half-open box."""
    l,t,r,b=box
    if l>=r or t>=b:return
    x0=max(0,(l-LEFT*Q)//UNIT-C0)
    x1=min(COLS,1+(r-1-LEFT*Q)//UNIT-C0)
    y0=max(0,(t-TOP*Q)//UNIT-R0)
    y1=min(ROWS,1+(b-1-TOP*Q)//UNIT-R0)
    for row in range(y0,y1):
        for col in range(x0,x1):
            i=row*COLS+col
            for j in range(index(data,i),index(data,i+1)):
                x,y,flags=unpack(data,i,j)
                if l<=x<r and t<=y<b:yield x,y,flags

def build(path):
    points=list(reviewed(path))
    data=encode(points)
    peak,tight=validate(data)
    decoded=query(data,(LEFT*Q,TOP*Q,13824*Q,10752*Q))
    require(sorted(points)==sorted(decoded),'round trip failed')
    views={}
    for k,x,y,want in ((52,-13700,600,133),(53,-13648,-172,95),(54,-14532,-5510,283),(59,-9984,-5952,141)):
        box=x*32,y*32,(x+2560)*32,(y+1664)*32
        rows=list(query(data,box))
        require(len(rows)==want,'camera count')
        if k==59:
            require(all(a<box[0]+1280*32 and b>=box[1]+832*32 and f&CLV for a,b,f in rows),'59 extent')
            require(sum(bool(f&LOCAL) for a,b,f in rows)==114,'59 local count')
        views[k]=dict(total=want,clv=sum(bool(f&CLV) for a,b,f in rows),
                      tight=sum(bool(f&TIGHT) for a,b,f in rows))
    info=dict(format='VLP1',input_sha256=CSV_SHA,output_sha256=hashlib.sha256(data).hexdigest(),
              bytes=len(data),trailer_crc32c=f'{WORD.unpack_from(data,len(data)-4)[0]:08x}',
              survey=STAMP,inventory_date=DATE,records=len(points),clv=EXPECTED[1],county=len(points)-EXPECTED[1],
              local=EXPECTED[2],tight_clv=tight,busy=EXPECTED[3],peak=peak,views=views)
    return data,info

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('positions',type=Path)
    cli.add_argument('pack',type=Path)
    cli.add_argument('--verify',action='store_true',help='compare an existing pack to regenerated bytes without writing')
    args=cli.parse_args()
    data,info=build(args.positions)
    if args.verify:
        require(bounded(args.pack,SIZE)==data,'pack differs from pinned regeneration')
    else:
        with args.pack.open('xb') as out:
            out.write(data)
    print(json.dumps(info,sort_keys=True,indent=2))

if __name__=='__main__':
    main()
