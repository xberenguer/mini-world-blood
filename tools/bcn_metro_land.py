"""Offline preparation of the metropolitan 8 m surface from ICGC observations.

The sampled terrain service is the 5 m DTM used by Volta, fetched in native
Web Mercator tiles. The land cover survey is ICGC 2024. The output is
registered in the same metric grid as the streets and clipped to dry land.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import io
import math
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image
import bcn_terrain as city
from bcn_roads import OUTER

W, S, E, N = OUTER
STEP = 8
ROWS, COLS = (N-S)//STEP+1, (E-W)//STEP+1
PITCH = 2048
URL = 'https://geoserveis.icgc.cat/servei/catalunya/contextmaps-terreny-5m-rgb/wmts/14'
HEADER = {'User-Agent': 'MiniWorldBlood-Geography/1.0 (https://github.com/xberenguer/mini-world-blood)'}


def axes():
    east = np.arange(W, E+STEP, STEP, dtype=np.float64)
    north = np.arange(N, S-STEP, -STEP, dtype=np.float64)
    u = (2.17 + east/83641 + 180)/360 * 8388608 - .5
    v = (1-np.arcsinh(np.tan(np.radians(41.387+north/111061)))/math.pi)*4194304-.5
    return u, v


def requests():
    for y in range(0, ROWS, PITCH):
        for x in range(0, COLS, PITCH):
            width, height = min(COLS-x, PITCH), min(ROWS-y, PITCH)
            left = W - STEP/2 + STEP*x
            top = N + STEP/2 - STEP*y
            bounds = (41.387+(top-height*STEP)/111061, 2.17+left/83641,
                      41.387+top/111061, 2.17+(left+width*STEP)/83641)
            url = (city.COVER_URL.split('&BBOX=')[0] + '&BBOX=' +
                   ','.join(f'{q:.12f}' for q in bounds) +
                   f'&WIDTH={width}&HEIGHT={height}&FORMAT=image/png&TRANSPARENT=TRUE')
            yield f'cover-{x}-{y}.png', url, (width, height)
    u, v = axes()
    for y in range(int(v[0]//512), 1+int((v[-1]+1)//512)):
        for x in range(int(u[0]//512), 1+int((u[-1]+1)//512)):
            yield f'14_{x}_{y}.png', f'{URL}/{x}/{y}.png', (512, 512)


def fetch(folder):
    if folder.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Use an external cache')
    folder.mkdir(exist_ok=True, parents=True)
    def receive(entry):
        name, url, size = entry
        path = folder / name
        if path.is_symlink():
            raise ValueError('Invalid cached tile')
        if path.is_file():
            return
        for attempt in range(4):
            try:
                with urlopen(Request(url, headers=HEADER), timeout=35) as res:
                    raw = res.read(4*1024**2)
                if raw[:2] == b'\x1f\x8b':
                    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as src:
                        raw = src.read(4*1024**2)
                with Image.open(io.BytesIO(raw), formats=['PNG']) as im:
                    if im.size != size:
                        raise ValueError((name, im.size, size))
                    im.verify()
                break
            except HTTPError as err:
                if err.code == 404 and name.startswith('14_'):
                    # Only accept missing tiles after testing the independent
                    # cover and coastline mask at every undelivered sample.
                    raw = b''
                    break
                if attempt == 3 or err.code in (401, 403):
                    raise
                time.sleep(3 << attempt)
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2 << attempt)
        with path.open('xb') as out:
            out.write(raw)
    jobs = list(requests())
    print('Registered', len(jobs), 'requests', flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, _ in enumerate(pool.map(receive, jobs), 1):
            if i % 100 == 0 or i == len(jobs):
                print('Verified', i, flush=True)


INPUTS = "a631aef83d935764b82be451fa77e596e15f8b0cb60178541d10482954d28945"
# 1/32 m ground elevation, plus a material nibble and the survey subtype.
FORMAT = np.dtype([('z', '<u2'), ('kind', 'u1')])


def labels(folder):
    codes = np.empty((ROWS, COLS), np.uint8)
    palette = np.array([0]+[(int(c, 16)<<8)+255 for c in city.PALETTE[1:]], dtype=">u4")
    order = np.argsort(palette)
    for name, _, size in requests():
        if not name.startswith('cover'):
            continue
        x, y = map(int, name[:-4].split('-')[1:])
        with Image.open(folder/name, formats=['PNG']) as image:
            if image.size != size or image.mode != "RGBA":
                raise ValueError('Unregistered land cover')
            raw = np.asarray(image).view('>u4')[:, :, 0]
        for row in range(0, size[1], 128):
            block = raw[row:row+128]
            ix = np.searchsorted(palette[order], block)
            if ix.max() >= len(order) or not np.array_equal(palette[order[ix]], block):
                raise ValueError('Unknown terrain class')
            codes[y+row:y+row+len(block), x:x+size[0]] = order[ix]
    return codes


def elevations(folder, heights):
    # Work a single tile row at a time. The last row of each stripe
    # can interpolate against row zero of the following stripe.
    u, v = axes()
    x0, x1 = int(u[0]//512), int((u[-1]+1)//512)
    y0, y1 = int(v[0]//512), int((v[-1]+1)//512)
    col = (u-x0*512).astype('i4')
    a = (u-x0*512-col).astype('f4')
    width = 512*(x1-x0+1)
    def stripe(y):
        line = np.zeros((512, width), 'f4')
        for x in range(x0, x1+1):
            path = folder / f'14_{x}_{y}.png'
            if path.stat().st_size == 0:
                continue
            with Image.open(path, formats=['PNG']) as im:
                p = np.asarray(im.convert('RGBA')).view('>u4')[:, :, 0].astype('u4')
            dm = (p >> 8).astype('i4')-100000
            valid = ((p & 255) != 0) & (dm > -500) & (dm < 40000)
            line[:, (x-x0)*512:(x+1-x0)*512] = np.where(valid, dm, 0)
        return line
    next_line = stripe(y0)
    for yy in range(y0, y1+1):
        line = next_line
        next_line = stripe(yy+1) if yy < y1 else None
        block = np.vstack((line, next_line[:1])) if next_line is not None else line
        for j in np.flatnonzero(v.astype('i4')//512 == yy):
            y = int(v[j])-yy*512
            b = np.float32(v[j]-int(v[j]))
            t = block[y, col]*(1-a)+block[y, col+1]*a
            s = block[y+1, col]*(1-a)+block[y+1, col+1]*a
            h = np.maximum(0, t*(1-b)+s*b)
            if np.any(h > 20470):
                raise ValueError("Unexpected high ground outside Catalonia")
            heights[j] = np.rint(h*3.2).astype('<u2')


def survey(folder):
    h = hashlib.sha256()
    for name, _, _ in requests():
        path = folder / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size >= 4*1024**2:
            raise ValueError('Bad source tile')
        h.update(name.encode('ascii') + b'\0' + hashlib.sha256(path.read_bytes()).digest())
    if h.hexdigest() != INPUTS:
        raise ValueError(f'Unregistered Catalonia survey {h.hexdigest()}')
    data = np.zeros((ROWS, COLS), FORMAT)
    label = labels(folder)
    elevations(folder, data['z'])
    for i in range(0, ROWS, 128):
        sl = slice(i,i+128)
        data['kind'][sl] = city.TERRAIN[label[sl]]
    print('Highest ground (m)', data['z'].max()/32, 'transparent sites over 3 m',
          int(np.count_nonzero((data['z']>96) & (label==0))), flush=True)
    for x,y in ((22671,17202),(-5437,17957),(-12956,19660),(0,0),(-10240,-750),(-7000,-430)):
        i, j = round((N-y)/STEP), round((x-W)/STEP)
        print(x, y, data['z'][i,j]/32, data['kind'][i,j], label[i,j])
    print('Cover counts', np.bincount(label.ravel()).tolist(), flush=True)
    return data, label


def finish(data, label, core):
    """Meet BCN1's exact border and transfer its measured cover by class.

    Only an exterior 128 m collar needs a height correction. Transport the
    local discrepancy along the normal and fade it to zero at the far side.
    Keep one halo cell for central differences. No offshore extrapolation.
    """
    old = np.frombuffer(core, dtype=city.NODE).reshape(city.SHAPE)
    x0, y0 = (-10240-W)//STEP, (N-9472)//STEP
    rows, cols = old.shape
    x1, y1 = x0+cols-1, y0+rows-1
    middle = np.s_[y0:y1+1, x0:x1+1]
    land = data['kind']
    z = data['z']
    if np.any(z[label == 0] > 100):
        raise ValueError('Missing cover on elevated terrain')
    z[land == city.SEA] = 0
    # Do not assume that all scrub is forest or all grass is lawn.
    # Derive the canopy density from the overlap, quantised in seventeenths.
    ok = old['kind'] == land[middle]
    index = label[middle][ok]
    occupied = np.bincount(index, weights=old['cover'][ok], minlength=len(city.TERRAIN))
    support = np.bincount(index, minlength=len(city.TERRAIN))
    density = np.rint(occupied/(17*np.maximum(1, support))).astype('u1')
    for y in range(0, ROWS, 128):
        sl = slice(y, y+128)
        land[sl] |= density[label[sl]] << 4
    inner = (old['z'].astype('i4')+1)//2
    for ix, iy in ((np.arange(x0, x1+1), np.full(cols, y0)),
                   (np.arange(x0, x1+1), np.full(cols, y1)),
                   (np.full(rows-2, x0), np.arange(y0+1, y1)),
                   (np.full(rows-2, x1), np.arange(y0+1, y1))):
        target = inner[iy-y0, ix-x0]
        diff = np.clip(target-z[iy, ix], -384, 384)
        dx = int(np.all(ix == x1))-int(np.all(ix == x0))
        dy = int(np.all(iy == y1))-int(np.all(iy == y0))
        # Assign corners to the north and south edges once.
        for j in range(1, 16):
            key = iy+j*dy, ix+j*dx
            t = j/16
            lift = np.rint(diff*(1-3*t*t+2*t*t*t)).astype('i4')
            z[key] = np.where((land[key]&15) == city.SEA, 0,
                              np.maximum(0, z[key]+lift))
    z[middle] = inner
    # BCN1 is authoritative in this rectangle. Sparse zeroes avoid duplicating
    # millions of unused stations in a release. Retain edge and slope halos.
    data[y0+2:y1-1, x0+2:x1-1] = (0, 0)
    print('Metro sites, unique dry sites, maximum m', data.size,
          np.count_nonzero((land != 0) & ((land & 15) != city.SEA)), z.max()/32, flush=True)
    return data.tobytes()


def metropolitan_ground(folder, core):
    data, label = survey(folder)
    return finish(data, label, core)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--fetch', action='store_true')
    opt = parser.parse_args()
    if opt.fetch:
        fetch(opt.folder)
