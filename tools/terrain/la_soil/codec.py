"""Compile LAM8 material corrections against the pinned LAG1. No scene rendering."""
import hashlib
import struct
import sys
from collections import Counter
from tools import la_basin_sources as sources
from .png_rgb import decode

W,H=16000,12000
STEP=8
WEST,NORTH=320000,3808000
TW=2000
SIZE=64+W*H//2
HEADER=struct.pack('<4s15I',b'LAM8',SIZE,32611,WEST,NORTH,W,H,STEP,4,1,32,2024,0x85436709,0x56d77174,1,0)
LAG_SHA='6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa'
YARD_SHA='26f74dd5744110580168d9c6232a39bdf109ed67348107037d216078dd7eb2d9'
MANIFEST_SHA='b85b31a47f20715a2a869a0e3342faf076552e64e23b3b87be264c750ef95d5d'
TINT=((0,0,0),(8,0,-8),(-6,6,-6),(2,3,-8))
LIGHT=(0,5,11,18)
# Coordinates below are 8 m cells in the north-first regional plane.
YARDS=(4000,4000,10000,7000)
# Conservative no-detail policy. The rectangle carries no boundary claim.
HOLD=(10000,8256,10640,8800)

def bounds(name):
    tile=sources.AIR.fullmatch(name)
    if not tile: raise ValueError('Bad sample name')
    e,n=map(int,tile.groups())
    if (e-WEST)%16000 or (NORTH-n)%16000 or not WEST<=e<WEST+W*STEP or not NORTH-H*STEP<=n<NORTH:
        raise ValueError('Unregistered tile')
    return (e-WEST)//STEP,(NORTH-n-16000)//STEP

def in_box(x,y,box):
    return box[0]<=x<box[2] and box[1]<=y<box[3]

def load_lag(folder):
    if sys.byteorder!='little':raise ValueError('Use a little-endian host')
    for name,size in (('la-yards.bin',18000064),('la-basin.bin',58372868)):
        path=folder/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size!=size:
            raise ValueError('Missing or wrong size '+name)
    for path,sha in [(sources.MANIFEST,MANIFEST_SHA),(folder/'la-yards.bin',YARD_SHA)]:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError('Mismatched '+path.name)
    b=(folder/'la-basin.bin').read_bytes()
    if len(b)!=58372868 or hashlib.sha256(b).hexdigest()!=LAG_SHA:
        raise ValueError('Mismatched LAG1')
    return memoryview(b)[64:24000064].cast('H'),memoryview(b)[24000064:48000064].cast('H')

def unpack565(c):
    return ((c>>11)*8+(c>>13),((c>>5)&63)*4+((c>>9)&3),(c&31)*8+((c&31)>>2))

def rgb565(r,g,b):
    return ((r*31+127)//255)<<11|((g*63+127)//255)<<5|((b*31+127)//255)

def material(r,g,b,low):
    """One positive light residual and a hue cue. No dark observation is stored."""
    if r==g==b==253: return 0
    l=(r+2*g+b)//4
    if l<104: return 0
    # Hold strong blue departures on the existing surface.
    if b>g+9 and b>r+9: return 0
    d=l-low
    step=0
    if l>=142 and d>=12:
        step=3 if l>=178 and d>=36 else 2 if l>=157 and d>=23 else 1
    # Low-gain tints with zero (1,2,1) weighted brightness. No NDVI, species
    # or surface use is inferred. Reduce noise on faint colour differences.
    if g>=r+3 and g>=b+7 and 20*(2*g-r-b)>=3*l: return 8+step
    if l>=116 and r>=g+7 and 9*(r-b)>=l: return 4+step
    if l>=116 and abs(r-g)<=6 and 10*(min(r,g)-b)>=l: return 12+step
    return step

def paint(base,code):
    k=LIGHT[code&3]
    return tuple(min(255,max(0,b+t+k)) for b,t in zip(base,TINT[code>>2]))

def pack_pairs(values):
    if len(values)%2:raise ValueError('Incomplete nibble pair')
    return bytes(a|(b<<4) for a,b in zip(values[::2],values[1::2]))

def low_tile(colors,left,top):
    # Read a one-cell halo from the same LAG1, even across source windows.
    # Integer interpolation at each 8 m centre avoids 32 m seams.
    rows=[]
    for y in range(top//4-1,top//4+501):
        start=min(max(y,0),2999)*4000
        channel=bytearray()
        for x in range(left//4-1,left//4+501):
            r,g,b=unpack565(colors[start+min(max(x,0),3999)])
            channel.append((r+2*g+b)//4)
        rows.append(channel)
    return rows

def trimmed(block):
    """Independent 32 m vote and packed LAG1 comparison, including tRNS."""
    if block.count(b'\xfd')>=9:
        missing=sum(r==g==b==253 for r,g,b in zip(block[::3],block[1::3],block[2::3]))
        if missing>2:return None
    return rgb565(*((sum(sorted(block[k::3])[2:14])+6)//12 for k in (0,1,2)))

def compile_tile(path,lag):
    sources.verify(path,sources.pins()[path.name])
    left,top=bounds(path.name)
    surface,colors=lag
    raw=decode(path)
    low=low_tile(colors,left,top)
    parent=bytearray(500*500)
    stats=Counter()
    for y in range(500):
        base=(top//4+y)*4000+left//4
        for x in range(500):
            j=base+x
            if surface[j]>>12==8:
                stats['water']+=16
                continue
            if in_box(left+4*x,top+4*y,YARDS):
                stats['yards']+=16
                continue
            if in_box(left+4*x,top+4*y,HOLD):
                stats['held']+=16
                continue
            k=24000*y+12*x
            block=raw[k:k+12]+raw[k+6000:k+6012]+raw[k+12000:k+12012]+raw[k+18000:k+18012]
            m=trimmed(block)
            if m is None:
                stats['missing']+=16
                continue
            if m!=colors[j]:
                raise ValueError('LAG1 evidence does not register in '+path.name+' at '+str((x,y)))
            parent[y*500+x]=1
            stats['registered']+=16
    codes=bytearray(4000000)
    for y in range(TW):
        iy,fy=divmod(2*y+5,8)
        above,below=low[iy],low[iy+1]
        row=[a*(8-fy)+b*fy for a,b in zip(above,below)]
        origin=y*TW
        coarse=(y//4)*500
        for x in range(500):
            if not parent[coarse+x]:continue
            a,b,c=row[x],row[x+1],row[x+2]
            start=origin+x*4
            for i,m in enumerate(((3*a+5*b+32)>>6,(a+7*b+32)>>6,(7*b+c+32)>>6,(5*b+3*c+32)>>6)):
                j=(start+i)*3
                codes[start+i]=material(raw[j],raw[j+1],raw[j+2],m)
    counts=Counter(codes)
    stats['bins']=[counts[i] for i in range(16)]
    stats['effect']=4000000-counts[0]
    stats['gain_sum']=sum(counts[i]*LIGHT[i&3] for i in range(16))
    return pack_pairs(codes),dict(stats)
