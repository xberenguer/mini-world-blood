"""Rank regional light and land-cover discrepancies for replay.

Inspect *inputs*. A high score identifies a view worth checking. A light
source could be an industrial site, utility, moonlit cloud or neighboring
city. Never create geometry from the score or assume an unlit road from
the absence of a municipal lamp record. Read only verified survey files.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from math import isfinite, log2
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
    with (folder/'lots.bin').open('rb') as f:
        f.seek(32+idx.size*4)
        return lot_sections(idx, f.read())


def lot_sections(idx, packed):
    # VLT1 indexes origins. Each 8-byte span can reach only the next tile.
    if int(idx[-1])*8 != len(packed):
        raise ValueError('bad VLT1 spans')
    totals = [0]*(len(idx)-1)
    for tile in range(len(totals)):
        for pos in range(8*int(idx[tile]), 8*int(idx[tile+1]), 8):
            width = packed[pos+2]
            spill = max(0, packed[pos]+width-EDGE)
            totals[tile] += width-spill
            if spill:
                if (tile+1)%NC == 0:
                    raise ValueError('VLT1 span outside grid')
                totals[tile+1] += spill
    return totals


def support(folder):
    path = folder/'basin.bin'
    index = np.fromfile(path, '<u4', NC*NR, offset=8256)
    if index.size != NC*NR:
        raise ValueError('bad BSN1 directory')
    occupied = np.zeros(NC*NR, dtype='i4')
    development = np.full_like(occupied, -1)  # Missing BSN1 density.
    with path.open('rb') as f:
        for i in np.flatnonzero(index):
            f.seek(int(index[i]))
            head = f.read(3152)
            if len(head) != 3152:
                raise ValueError('short BSN1 header')
            height, blocks = struct.unpack_from('<HH', head)
            if height > 19 or not 1 <= blocks <= 1024:
                raise ValueError('bad BSN1 header')
            if height:
                plane = f.read(16384)
                if len(plane) != 16384:
                    raise ValueError('short BSN1 height plane')
                occupied[i] = np.count_nonzero(np.frombuffer(plane, 'u1'))*4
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
    offsets = struct.unpack_from('<881H', data, 64)
    if offsets[0] or offsets[-1] != 7468:
        raise ValueError('invalid VLP1 directory')
    out = [-1]*(NC*NR)
    for i, (a, b) in enumerate(zip(offsets, offsets[1:])):
        if a > b:
            raise ValueError('invalid VLP1 offsets')
        out[(28+i//44)*NC+39+i%44] = b-a
    return out


# Raw edition from tools/outer_details.py. Pin the entire layout (including
# registration, directory, flags, references and checksum) before indexing.
DETAIL_SIZE = 23180
DETAIL_SHA = 'f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20'


def read_details(path):
    if not path.is_file() or path.stat().st_size != DETAIL_SIZE:
        raise ValueError(f'expected a {DETAIL_SIZE}-byte VXD1 file')
    with path.open('rb') as f:
        data = f.read(DETAIL_SIZE+1)
    if sha256(data).hexdigest() != DETAIL_SHA:
        raise ValueError('unreviewed VXD1 edition')
    return data


def detail_sections(data, paved):
    """Count each lamp in its own section and each through-road pair once."""
    lights, _, pairs, poles, table = struct.unpack_from('<5I', data, 40)
    idx = np.frombuffer(data, '<u2', NC*NR+1, 64)
    flags = np.frombuffer(data, '<u4', lights, poles) >> 28
    prefix = np.zeros(lights+1, dtype=np.int32)
    np.cumsum(flags, out=prefix[1:])
    refs = np.frombuffer(data, '<u2', pairs*3, table).reshape(-1, 3)
    sections = refs[:, 0]
    if np.any(refs[:, 1:].max(axis=1) >= paved[sections]):
        raise ValueError('VXD1 join outside local VRD1 section')
    return np.diff(idx), np.diff(prefix[idx]), np.bincount(sections, minlength=NC*NR)


def records(folder, traffic=None, lamps=None, details=None):
    if details is None:
        yield from base_records(folder, traffic, lamps)
        return
    data = read_details(details)
    paved = np.diff(directory(folder/'mountain-roads.bin'))
    added, masts, joins = detail_sections(data, paved)
    for record in base_records(folder, traffic, lamps, paved):
        i = record['row']*NC + record['col']
        record.update(vxd_lights=int(added[i]), vxd_masts=int(masts[i]),
                      vxd_joins=int(joins[i]))
        yield record


def base_records(folder, traffic, lamps, paved=None):
    light = climate(folder)
    if paved is None:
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


def viirs_mean(nodes, col, row):
    """Same shared edges as climate(), on the unquantized registered grid."""
    total = 0.0
    weights = (1, 2, 2, 2, 1)
    for j, wy in enumerate(weights):
        line = nodes[4*row+j]
        for i, wx in enumerate(weights):
            value = float(line[4*col+i])
            if not isfinite(value) or not 0 <= value < 20000:
                return None
            total += value * wx * wy
    return total / 64


def relative(rows, nodes):
    """One signed review metric. Hold out each tile from its own baseline."""
    groups = {}
    for q in rows:
        light = viirs_mean(nodes, q['col'], q['row'])
        q.update(viirs=light, peers=0, peer_median=None, delta_log2=None)
        if q['inner'] or q['water'] >= EDGE*EDGE//2:
            q['status'] = 'masked'
        elif light is None:
            q['status'] = 'missing_light'
        elif not 0 <= q['density'] <= 255 or min(q['height'], q['lots']) < 0:
            q['status'] = 'missing_support'
        else:
            # Presence, development byte in eighths, built land in quarters.
            key = (bool(q['height'] or q['lots']), q['density']//32, min(3, q['built']//16384))
            groups.setdefault(key, []).append(q)
            q['status'] = 'few_peers'
    for group in groups.values():
        group.sort(key=lambda q:q['viirs'])
        n = len(group)-1
        for index, q in enumerate(group):
            q['peers'] = n
            if n < 8:
                continue
            lo, hi = (n-1)//2, n//2
            a = group[lo + (index <= lo)]['viirs']
            b = group[hi + (index <= hi)]['viirs']
            median = (a+b)/2
            q.update(status='ranked', peer_median=median,
                     delta_log2=log2(1+q['viirs'])-log2(1+median))
    return sorted((q for q in rows if q['status']=='ranked'),
                  key=lambda q:(-abs(q['delta_log2']), q['row'], q['col']))


def report_relative(rows, path):
    from pins import NIGHT
    from registration import CLIMATE, read_array
    nodes = read_array(path, CLIMATE, '<f4', NIGHT)
    ranked = relative(rows, nodes)
    print('Relative VIIRS review', dict(Counter(q['status'] for q in rows)))
    for sign, label in ((1, 'Brighter'), (-1, 'Darker')):
        picks = [q for q in ranked if sign*q['delta_log2'] > 0][:6]
        print(label, 'than peers (pan_x, pan_y, delta_log2, peers)',
              [(q['pan_x'], q['pan_y'], round(q['delta_log2'], 5), q['peers']) for q in picks])


def review(rows):
    outer = [q for q in rows if not q['inner']]
    road = [q for q in outer if q['roads'] or q['local']]
    missing = [q for q in road if q['windows']==0]
    no_homes = [q for q in outer if not(q['height'] or q['lots']) and q['water'] < 32768]
    recent = [q for q in outer if q['lots']+q['height'] and q['poles']==0]
    print('Registered tiles', len(rows), 'fully exterior', len(outer), 'road tiles', len(road))
    print('Road tiles without regional stream windows', len(missing),
          'unknown', sum(q['windows'] < 0 for q in road))
    for name, part, key in (
            ('Check bright land without roof samples', no_homes, lambda q:q['light']*(q['built']+2048)),
            ('Review potential travel gaps', missing, lambda q:q['roads']+q['local']),
            ('Structure samples with zero registered poles inside VLP1', recent, lambda q:q['light']*(q['height']+q['lots']))):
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
    cli.add_argument('--details', type=Path, metavar='VXD1',
                     help='count supplemental lamps, high masts and through-road pairs separately')
    cli.add_argument('--csv',type=Path)
    cli.add_argument('--relative', type=Path, metavar='NIGHT_NPY',
                     help='rank continuous VIIRS against mapped peers using pinned night.npy')
    opts = cli.parse_args()
    rows = list(records(opts.folder, opts.traffic, opts.lamps, opts.details))
    if opts.details is not None:
        print('VXD1 lights (including high masts), high masts, matched road joins',
              *(sum(q[k] for q in rows) for k in ('vxd_lights', 'vxd_masts', 'vxd_joins')))
    if opts.relative:
        report_relative(rows, opts.relative)
    if opts.csv:
        with opts.csv.open('x',newline='',encoding='utf8') as f:
            w = csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    review(rows)


if __name__ == '__main__':
    main()
