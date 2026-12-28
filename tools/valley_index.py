"""Index measured surroundings and the public Blood survey for the Las Vegas camera."""
from pathlib import Path
import sys, hashlib, os, struct, heapq
import numpy as np
from scipy.spatial import cKDTree

SIDE = 256
COLS, ROWS = 128, 84
ORIGIN_X, ORIGIN_Y = -18944, -10752
BASE = 64 + 8192 + COLS*ROWS*4
SEEDS = (331, 332, 299, 300, 363, 364, 270, 247, 469, 267, 467, 376, 344, 473, 277, 276)

def section(root, n):
    f = root / f"basin-{n}.block"
    if f.is_symlink() or not f.is_file() or f.stat().st_size != 8*1024*1024:
        raise ValueError(f"Expected one regular 4 by 4 survey at {f}")
    return np.fromfile(f, '<u4').reshape(16,256,256,2)

def codes(a):
    return (((a >> 6) & 0x3f000) | ((a >> 4) & 0xfc0) | ((a >> 2) & 63))

def rgb(a):
    return np.stack([(a >> b) & 255 for b in (16,8,0)], axis=-1)

def centroids(samples):
    # Exact observed means for every populated six-bit bin. Build a
    # deterministic 1,024-entry dictionary, separately for the exposures.
    keys = codes(samples)
    counts = np.bincount(keys, minlength=262144)
    ids = np.flatnonzero(counts)
    table = np.stack([(np.bincount(keys, (samples>>s)&255,
                         minlength=len(counts))[ids]/counts[ids]) for s in (16,8,0)], axis=-1)
    near = (np.arange(262144,dtype=np.int32)[:,None] >> [12,6,0]) & 63
    data = 4.0*near + 1.5
    data[ids] = table
    # Weighted median cut keeps frequent finishes precise without
    # discarding the less frequent white and amber lights.
    weights = np.sqrt(counts[ids])
    heap = []
    serial = 0
    def bucket(idx):
        nonlocal serial
        mass = weights[idx]
        mean = np.average(table[idx],axis=0,weights=mass)
        var = ((table[idx]-mean)**2*mass[:,None]).sum(axis=0)
        heapq.heappush(heap,(-float(np.sum(var)),serial,int(np.argmax(var)),idx,mean))
        serial += 1
    bucket(np.arange(len(ids)))
    while len(heap)<1024:
        _,_,axis,idx,_ = heapq.heappop(heap)
        idx = idx[np.argsort(table[idx,axis],kind='stable')]
        cum = np.cumsum(weights[idx])
        cut = max(1,min(len(idx)-1,int(np.searchsorted(cum,cum[-1]/2))+1))
        bucket(idx[:cut])
        bucket(idx[cut:])
    palette=np.rint([item[4] for item in sorted(heap,key=lambda t:t[1])]).astype(np.uint32)
    _,lut=cKDTree(palette).query(data,workers=1)
    diff=np.abs(palette[lut[keys]].astype('i2')-rgb(samples).astype('i2'))
    print('Colour errors', np.percentile(diff,[50,90,99,99.9]).round(2), float(diff.mean()),flush=True)
    return ((palette[:,0]<<16)|(palette[:,1]<<8)|palette[:,2]).astype('<u4'),lut.astype('u4')

def palettes(root):
    a=np.concatenate([section(root,i).reshape(-1,2)[::11].copy() for i in SEEDS])
    return [centroids(a[:,i]&0xffffff) for i in range(2)]

def population(nodes):
    # Count developed ground within 66 source samples. One overlap
    # grid for the entire region means adjacent tiles share border data.
    mask=(nodes[1:-1,1:-1,2]&15)==4
    strip=np.zeros((2689,4097),'u1')
    u=np.arange(4097)*2
    left=np.maximum(0,u-16)
    right=np.minimum(8193,u+17)
    for start in range(0,2689,32):
        v=np.arange(start,min(start+32,2689))*4
        top=np.maximum(0,v-32)
        bottom=np.minimum(10753,v+33)
        s=int(top.min())
        buf=mask[s:int(bottom.max())].cumsum(1,dtype='i4').cumsum(0,dtype='i4')
        buf=np.pad(buf,[(1,0),(1,0)])
        n=buf[(bottom-s)[:,None],right]-buf[(bottom-s)[:,None],left]-buf[(top-s)[:,None],right]+buf[(top-s)[:,None],left]
        strip[start:start+len(v)]=(255*n//((bottom-top)[:,None]*(right-left))).astype('u1')
    return strip

def encode(a, ix, iy, density, day, night):
    x=ORIGIN_X+ix*256
    y=ORIGIN_Y+iy*256
    if x>=-6243 and x+256<=4893 and y>=-1664 and y+256<=3200:
        return
    level=density[iy*32:iy*32+33,ix*32:ix*32+33]
    flags=a[:,:,1]>>24
    # 0 ground, 1 road/finished surface, 2 water, 3 roof/facade,
    # 4 lamp, 5 to 14 existing registered plant materials.
    mat=flags>>4
    if mat.max()>10: raise ValueError("Unexpected material")
    kind=(flags&1).copy()
    kind[(flags&8)!=0]=4
    kind[(flags&2)!=0]=2
    kind[mat!=0]=4+mat[mat!=0]
    kind[(flags&4)!=0]=3
    z=(a[:,:,0]>>24).astype('u1')
    high=z.reshape(128,2,128,2).max(axis=(1,3))
    # Omit empty eight by eight sample packets. Keep a complete
    # apron next to the previous map, even on bare ground.
    present=kind.reshape(32,8,32,8).max(axis=(1,3))!=0
    d=np.maximum(level[:-1],level[1:])
    present|=np.maximum(d[:,:-1],d[:,1:])>=4
    xx=x+np.arange(32)*8
    yy=y+np.arange(32)*8
    near=(yy[:,None]>=-1664-256)&(yy[:,None]<3200+256)&(xx>=-6243-256)&(xx<4893+256)
    present|=near
    if not present.any():return
    idx=np.cumsum(present,dtype='<u2').reshape(32,32)
    idx[~present]=0
    cells=np.repeat(np.repeat(present,8,0),8,1)
    records=a.reshape(32,8,32,8,2).transpose(0,2,1,3,4)[present]
    marks=kind.reshape(32,8,32,8).transpose(0,2,1,3)[present]
    pack=day[codes(records[:,:,:,0])]|(night[codes(records[:,:,:,1])]<<10)|(marks<<20)
    payload=pack.astype('<u4').view('u1').reshape(-1,4)[:,:3].tobytes()
    assert len(payload)==int(present.sum())*192 and int(cells.sum())*3==len(payload)
    h=int(high.max())
    result=struct.pack('<HHI',h,int(present.sum()),0)+idx.tobytes()+level.tobytes()+bytes(7)
    assert len(result)==3152
    if h:result+=high.tobytes()
    return result+payload

def build(root, dest):
    if dest.exists() or dest.is_symlink():raise ValueError('Output exists')
    grid=root/'ridge.bin'
    if grid.is_symlink() or grid.stat().st_size!=352548900:raise ValueError('Missing ridge grid')
    nodes=np.memmap(grid,'u1','r',shape=(10755,8195,4))
    if hashlib.sha256(nodes).hexdigest()!='c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2':
        raise ValueError('Incompatible ridge grid')
    density=population(nodes)
    (day,dl),(night,nl)=palettes(root)
    offsets=np.zeros(COLS*ROWS,dtype='<u4')
    blocks=0
    cells=0
    with dest.open('xb') as f:
        f.write(bytes(64)+day.tobytes()+night.tobytes()+offsets.tobytes())
        assert f.tell()==BASE
        for num in range(672):
            if not (root/f'basin-{num}.block').exists():continue
            buf=section(root,num)
            blocks+=1
            for j in range(16):
                ix=4*(num%32)+j%4
                iy=4*(num//32)+j//4
                part=encode(buf[j],ix,iy,density,dl,nl)
                if not part:continue
                cells+=struct.unpack_from('<H',part,2)[0]*64
                offsets[iy*128+ix]=f.tell()
                f.write(part)
            if blocks%50==0:print('Blocks',blocks,'tiles',int((offsets>0).sum()),'samples',cells,'size',f.tell(),flush=True)
        if blocks!=533:raise ValueError('Expected 533 occupied sectors')
        f.write(bytes(4))
        total=f.tell()
        head=struct.pack('<4s7I',b'BSN1',1798320081,128,84,total,blocks,cells,int((offsets>0).sum()))
        f.seek(0)
        f.write(head)
        f.seek(64+8192)
        f.write(offsets.tobytes())
    print('Indexed',blocks,'tiles',int((offsets>0).sum()),'samples',cells,'size',total,flush=True)
    digest = hashlib.sha256(np.memmap(dest, 'u1', 'r')).hexdigest()
    if digest != "a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1":
        raise ValueError(f"Edition mismatch ({digest}). Check the survey and NumPy/SciPy versions.")
    print("SHA", digest, flush=True)

if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv) != 3:
        raise SystemExit("usage: valley_index.py SURVEY_DIRECTORY OUTPUT")
    build(Path(sys.argv[1]), Path(sys.argv[2]))
