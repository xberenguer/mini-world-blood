"""Rank regional light and land-cover discrepancies for replay.

Inspect *inputs*. A high score identifies a view worth checking. A light
source could be an industrial site, utility, moonlit cloud or neighboring
city. Never create geometry from the score or assume an unlit road from
the absence of a municipal lamp record. Read only verified survey files.
"""
from argparse import ArgumentParser
import csv
from pathlib import Path
import struct

import numpy as np

NC, NR, EDGE = 128, 84, 256
LEFT, TOP = -18944, -10752
OLD = (-6243, -1664, 4893, 3200)


def levels(codes):
    """Return the approximate radiance stored in a quantized climate node."""
    return np.expm1(codes.astype(np.float64) / 28.0)


def camera(col, row):
    x, y = LEFT + col * EDGE, TOP + row * EDGE
    return (max(2*LEFT, min(25088, 2*x + EDGE - 1280)),
            max(2*TOP, min(19840, 2*y + EDGE - 832)))


def old_area(x, y):
    a, b, c, d = OLD
    h = max(0, min(y + EDGE, d) - max(y, b))
    w = max(0, min(x + EDGE, c) - max(x, a))
    return w*h


def directory(path, skip=0):
    data = np.fromfile(path, '<u4', count=1+NC*NR, offset=skip+32)
    if data.size != 1+NC*NR or data[0] or np.any(data[1:] < data[:-1]):
        raise ValueError('bad regional directory')
    return data.astype(np.int64)


def climate(folder):
    samples = np.fromfile(folder/'season.bin', 'u1').reshape(337, 513, 24)[:, :, 4]
    # 4x4 strips of climate cells, with trapezoid weights at shared sides.
    nodes = levels(samples)
    flat = (nodes[:-1,:-1]+nodes[:-1,1:]+nodes[1:,:-1]+nodes[1:,1:]) / 4
    return flat.reshape(NR, 4, NC, 4).mean((1,3)).ravel()


def lot_pixels(folder):
    idx = directory(folder/'lots.bin')
    packed = np.fromfile(folder/'lots.bin', 'u1', offset=32+idx.size*4).reshape(-1,8)
    if idx[-1] != len(packed):
        raise ValueError('bad VLT1 spans')
    widths = np.r_[0, packed[:,2].cumsum(dtype=np.int64)]
    return np.diff(widths[idx])


def support(folder):
    path = folder/'basin.bin'
    index = np.fromfile(path, '<u4', NC*NR, offset=8256)
    if index.size != NC*NR:
        raise ValueError('bad BSN1 directory')
    occupied = np.zeros(NC*NR, dtype='i4')
    development = occupied.copy()
    with path.open('rb') as f:
        for i in np.flatnonzero(index):
            f.seek(int(index[i]))
            head = f.read(3152)
            height, blocks = struct.unpack_from('<HH', head)
            if height > 19 or blocks > 1024:
                raise ValueError('bad BSN1 header')
            if height:
                occupied[i] = np.count_nonzero(np.frombuffer(f.read(16384), 'u1'))*4
            density = np.frombuffer(head, 'u1', 1089, offset=2056)
            development[i] = round(density.mean())
    return occupied, development


def counts(path, size, start):
    if not path:
        return [-1]*(NC*NR)
    if path.stat().st_size < start+(size+1)*4:
        raise ValueError('invalid optional flow layer')
    return np.diff(np.fromfile(path,'<u4',size+1,offset=start).astype(np.int64))


def fixtures(path):
    if not path:
        return [-1]*(NC*NR)
    data = path.read_bytes()
    w = struct.unpack_from('<16I',data)
    if w[0]!=0x31504c56 or w[5:9]!=(39,28,44,20) or len(data)!=31704:
        raise ValueError('invalid VLP1')
    out = np.zeros((NR, NC), dtype=np.int64)
    out[28:48,39:83] = np.diff(np.frombuffer(data, '<u2', 881, 64)).reshape(20,44)
    return out.ravel()


def records(folder, traffic=None, lamps=None):
    light = climate(folder)
    paved = np.diff(directory(folder/'mountain-roads.bin'))
    local = np.diff(directory(folder/'mountain-streets.bin',16))
    roofs = lot_pixels(folder)
    height, density = support(folder)
    windows = counts(traffic, NC*NR, 96)
    lights = fixtures(lamps)
    # Bound live memory to one strip of the relief grid.
    with (folder/'ridge.bin').open('rb') as f:
        f.seek(8195*4)
        for row in range(NR):
            z = np.frombuffer(f.read(8195*128*4), '<u4').reshape(128,8195)[:,1:-2]
            land = ((z >> 16) & 15).reshape(128,NC,64)
            built = (land==4).sum((0,2))*8
            water = (land==7).sum((0,2))*8
            for col in range(NC):
                i = row*NC+col
                x, y = LEFT+col*EDGE, TOP+row*EDGE
                inner = old_area(x,y)
                pan_x, pan_y = camera(col,row)
                yield dict(col=col,row=row,pan_x=pan_x,pan_y=pan_y,
                           light=round(float(light[i]),3), inner=inner,
                           built=int(built[col]), water=int(water[col]),
                           density=int(density[i]), height=int(height[i]),
                           lots=int(roofs[i]),roads=int(paved[i]),local=int(local[i]),
                           windows=int(windows[i]),poles=int(lights[i]))


def review(rows):
    outer = [q for q in rows if not q['inner']]
    road = [q for q in outer if q['roads'] or q['local']]
    missing = [q for q in road if q['windows']==0]
    no_homes = [q for q in outer if not(q['height'] or q['lots']) and q['water'] < 32768]
    recent = [q for q in outer if q['lots']+q['height'] and not q['poles']]
    print('Registered tiles', len(rows), 'fully exterior', len(outer), 'road tiles', len(road))
    print('Road tiles without regional stream windows', len(missing))
    for name, part, key in (
            ('Check bright land without roof samples', no_homes, lambda q:q['light']*(q['built']+2048)),
            ('Review potential travel gaps', missing, lambda q:q['roads']+q['local']),
            ('Check built-up areas beyond lamp coverage', recent, lambda q:q['light']*(q['height']+q['lots']))):
        top = sorted(part,key=key,reverse=True)
        picks = []
        for q in top:
            if all(abs(q['col']-p['col'])>3 or abs(q['row']-p['row'])>2 for p in picks):
                picks.append(q)
            if len(picks)==6:
                break
        print(name, [(p['pan_x'],p['pan_y'],p['light']) for p in picks])


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--traffic',type=Path)
    cli.add_argument('--lamps',type=Path)
    cli.add_argument('--csv',type=Path)
    opts = cli.parse_args()
    rows = list(records(opts.folder, opts.traffic, opts.lamps))
    if opts.csv:
        with opts.csv.open('x',newline='',encoding='utf8') as f:
            w = csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    review(rows)


if __name__ == '__main__':
    main()
