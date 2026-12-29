"""Build a sparse strip of material, terrain and climate along the drive."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import re
import struct
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.windows import Window

if __package__:
    from . import trip_grid as grid
else:
    import trip_grid as grid
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import la_basin_sources as basin

EDITION = (19198144, "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227", 0xa7743ed1)
MANIFEST = Path(__file__).with_name("trip_inputs.txt")
GLO = re.compile(r"Copernicus_DSM_COG_10_N3[3-6]_00_W11[6-9]_00_DEM\.tif")
ESA = re.compile(r"ESA_WorldCover_10m_2021_v200_N3[36]W1(?:17|20)_Map\.tif")
LL = Transformer.from_crs(32611,4326,always_xy=True)
STRIDE = 2048 + 512 + 4*24


def pins():
    result = {}
    for line in MANIFEST.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        name, size, sha, *ids = line.split()
        if not re.fullmatch("[0-9a-f]{64}",sha) or not 0 < int(size) < 150000000 or name in result:
            raise ValueError("Incorrect trip source pin")
        photo = basin.AIR.fullmatch(name)
        order = ()
        if photo:
            x,y = map(int, photo.groups())
            if x%16000 or y%16000 or len(ids)!=1:
                raise ValueError("Bad survey extent")
            order = tuple(map(int, ids[0].split(",")))
            if not order or min(order)<1 or tuple(sorted(set(order)))!=order:
                raise ValueError("Bad mosaic order")
        elif ids or not (GLO.fullmatch(name) or ESA.fullmatch(name)):
            raise ValueError("Unknown land observation")
        result[name] = int(size), sha, order
    if sum(bool(k[2]) for k in result.values()) != 45 or len(result)!=58:
        raise ValueError("Incomplete trip manifest")
    return result


def url(name, order):
    if basin.AIR.fullmatch(name):
        return basin.source_url(name, order)
    if GLO.fullmatch(name):
        return basin.GLO+name[:-4]+"/"+name
    if ESA.fullmatch(name):
        return basin.ESA+name
    raise ValueError("Unknown source")


def measured(datasets, xy, step, interpolate=False):
    """UTM cell centres to geographic raster sites, clamping only at DSM rims."""
    delta = np.arange(step//2,grid.STEP,step)
    n = len(delta)
    out = np.empty((len(xy), n, n), np.int16 if interpolate else np.uint8)
    for start in range(0,len(xy),64):
        e, north = xy[start:start+64].T
        x,y = np.broadcast_arrays(e[:,None,None]+delta[None,None,:],
                                  north[:,None,None]+delta[None,:,None])
        lon, lat = LL.transform(np.ascontiguousarray(x), np.ascontiguousarray(y))
        found = np.zeros(lon.shape, bool)
        row = out[start:start+len(e)]
        for ds in datasets:
            w,s,r,t = ds.bounds
            if lon.min() >= r or lon.max() < w or lat.min() > t or lat.max() <= s:
                continue
            ok = (lon>=w)&(lon<r)&(lat>s)&(lat<=t)
            if not ok.any():
                continue
            tx,ty = ~ds.transform * (lon[ok],lat[ok])
            if interpolate:
                tx,ty = np.clip(tx-.5,0,ds.width-1), np.clip(ty-.5,0,ds.height-1)
            ix,iy = tx.astype(np.int32), ty.astype(np.int32)
            x0,y0 = int(ix.min()),int(iy.min())
            x1,y1 = min(ds.width,int(ix.max())+2),min(ds.height,int(iy.max())+2)
            a = ds.read(1,window=Window(x0,y0,x1-x0,y1-y0))
            fx,fy = tx-ix,ty-iy
            ix -= x0
            iy -= y0
            v = a[iy,ix]
            if interpolate:
                j,k = np.minimum(ix+1,a.shape[1]-1),np.minimum(iy+1,a.shape[0]-1)
                v = (1-fy)*((1-fx)*v+fx*a[iy,j])+fy*((1-fx)*a[k,ix]+fx*a[k,j])
                if not np.isfinite(v).all() or v.min() < -100 or v.max() > 4100:
                    raise ValueError("Missing corridor heights")
                v = np.rint(v * 4)
            row[ok] = v
            found |= ok
        if not found.all():
            raise ValueError(f"Uncovered terrain {lon[~found][0]} {lat[~found][0]}")
    return out


def classify(rgb, cover):
    """Coarse material codes, never photographed buildings or shadow masks."""
    r,g,b = rgb.astype(np.int16).transpose(2,0,1)
    level = (r+g*2+b)//4
    warm = r-b
    green = (2*g-r-b > 13) & (g > r-6) & (g > b)
    # Limestone, alluvium and dark washes have a broad range of reflectance.
    out = np.full(r.shape,11,np.uint8)
    out[level<127] = 10
    out[level<99] = 9
    out[(warm>=31)&(level<166)] = 12
    out[(warm<12)&(level<142)] = 13
    out[level>=171] = 14
    out[level>=203] = 15
    out[(cover==20)&(level<148)] = 2
    out[(cover==30)&(level<150)] = 4
    out[cover==40] = 5
    built = cover==50
    out[built] = 7
    out[built&(level<113)] = 6
    out[built&(level>=157)] = 8
    out[green] = 3
    out[(cover==10)&(level<155)] = 1
    out[(cover==80)|((cover==90)&(b>r))] = 0
    return out


def material(xy, cover, folder, rows):
    out = np.full_like(cover,255)
    work = defaultdict(list)
    for k,(x,y) in enumerate(xy):
        for e in range(x//16000*16000,x+512,16000):
            for n in range(y//16000*16000,y+512,16000):
                work[f"T-{e}-{n}-16000-8.png"].append((k,x-e,y-n))
    for name, blocks in sorted(work.items()):
        if name not in rows:
            raise ValueError(f"Missing window {name}")
        with Image.open(folder/name) as image:
            if image.mode!="RGB" or image.size!=(2000,2000):
                raise ValueError("Expected 8 m sample spacing")
            rgb = np.asarray(image)[::-1]
        for k,x,y in blocks:
            x,y = x//8,y//8
            c,r = max(x,0),max(y,0)
            w,h = min(2000,x+64)-c,min(2000,y+64)-r
            ix = (k,slice(r-y,r-y+h),slice(c-x,c-x+w))
            out[ix] = classify(rgb[r:r+h,c:c+w],cover[ix])
    if out.max()>15:
        raise ValueError("Uncovered material site")
    return out


def seasons(xy, path):
    """Four original MJV1 records in each 512 m tile, SW, SE, NW, NE."""
    size,sha,_ = basin.pins()["mojave.bin"]
    grid.check(path,sha,size)
    archive = np.memmap(path,mode="r",offset=64,shape=(750*4096,24),dtype=np.uint8)
    x = (xy[:,0,None]+[128,384,128,384]-320000)//200
    y = (4032000-xy[:,1,None]-[128,128,384,384])//200
    i = ((y//64)*30+x//64)*4096+(y%64)*64+x%64
    return archive[i]


def encode(ids, land, height, weather):
    count = len(land)
    if land.shape!=(count,64,64) or height.shape!=(count,16,16) or weather.shape!=(count,4,24):
        raise ValueError("Wrong block shapes")
    if land.max()>15 or ids.max()!=count:
        raise ValueError("Invalid land records")
    header = struct.pack("<4s15I",b"TRL1",grid.BASE+count*STRIDE,32611,grid.WEST,grid.SOUTH,
                         grid.WIDTH,grid.HEIGHT,grid.STEP,count,grid.BASE,STRIDE,
                         8,32,4,2024,2021)
    values = np.empty((count,STRIDE), np.uint8)
    values[:,:2048] = (land[:,:,::2] | (land[:,:,1::2]<<4)).reshape(count,-1)
    values[:,2048:2560] = height.astype("<i2").view(np.uint8).reshape(count,-1)
    values[:,2560:] = weather.reshape(count,-1)
    return header + ids.tobytes() + values.tobytes()


def prepare(args, rows):
    ids,xy = grid.extent(args.route)
    with ExitStack() as ctx:
        cover,elev = [],[]
        for name,(size,sha,_) in rows.items():
            path = (args.worldcover if ESA.fullmatch(name) else args.folder)/name
            grid.check(path,sha,size)
            if not basin.AIR.fullmatch(name):
                ds = ctx.enter_context(rasterio.open(path))
                if ds.crs.to_epsg()!=4326:
                    raise ValueError("Incorrect geographic source")
                (cover if ESA.fullmatch(name) else elev).append(ds)
        dem = measured(elev,xy,32,True)
        print("elevation", dem.shape, dem.min()/4, dem.max()/4, flush=True)
        codes = measured(cover,xy,8)
    ground = material(xy,codes,args.folder,rows)
    print("materials",np.bincount(ground.ravel()).tolist(),flush=True)
    return encode(ids,ground,dem,seasons(xy,args.mojave))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", action="store_true")
    p.add_argument("route", nargs="?", type=Path)
    p.add_argument("folder", nargs="?", type=Path)
    p.add_argument("worldcover", nargs="?", type=Path)
    p.add_argument("mojave", nargs="?", type=Path)
    p.add_argument("output", nargs="?", type=Path)
    args = p.parse_args()
    rows = pins()
    if args.sources:
        for name,(_,_,order) in rows.items():
            print(name,url(name,order))
        return
    if not all([args.route,args.folder,args.worldcover,args.mojave,args.output]):
        p.error("Supply a route, survey folder, WorldCover folder, Mojave pack and output")
    grid.finish(args.output,prepare(args,rows),EDITION)


if __name__=="__main__":
    main()
