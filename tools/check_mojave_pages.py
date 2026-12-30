"""Measure the complete Mojave survey independent of any road or camera.

See docs/world/MOJAVE10.md. All inputs are public, pinned numeric surveys.
"""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import io
from pathlib import Path

import numpy as np
from pyproj import Transformer

import pack_mojave_material as material
import pack_mojave_relief as original
import pack_mojave_wide as wide
from pack_mojave_fine import write_new

WEST, NORTH, SIDE = 320000, 4032000, 8000
COLS, ROWS = 48, 40
CELL = SIDE//25
DRIVE = (19198144, '55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227')
LATLON = Transformer.from_crs(32611, 4326, always_xy=True)


def drive_areas(lookup):
    """Exact footprint of 512 m drive tiles inside each 8 km page in square metres."""
    j, i = np.nonzero(lookup)
    east = 380928 + 512*i
    south = 3763200 + 512*j
    def widths(lo, lower, count):
        starts = lower+SIDE*np.arange(count)
        offset = lo[None, :] - starts[:, None]
        return np.maximum(0, np.minimum(SIDE, offset+512) - np.maximum(0, offset))
    x = widths(east, WEST, COLS)
    y = widths(south, NORTH-ROWS*SIDE, ROWS)[::-1]
    result = y@x.T
    if result.sum() != len(i)*512**2:
        raise ValueError('drive sheet extends beyond the survey')
    return result


def source_rows(path, y, size):
    """Read only a multiple of eight rows from the checked 25 m file."""
    n = wide.NX
    if y % 8 or size % 8 or not 0 <= y < y+size <= 8*wide.NY:
        raise ValueError('invalid row interval')
    start = (y//8)*n
    table = np.memmap(path, offset=64+4*start, dtype='<u4', mode='r', shape=(size//8*n+1,))
    lo, hi = int(table[0]), int(table[-1])
    if not 64 < lo < hi <= wide.SIZE-4:
        raise ValueError('invalid height span')
    raw = np.memmap(path, offset=lo, dtype='u1', mode='r', shape=(hi-lo,))
    return wide.decode(table-lo, raw, (size, n*8))


def survey(path):
    """Yield all reporting rows, with the display halo stripped once."""
    original.checked(path, wide.SIZE, wide.DIGEST)
    for row in range(ROWS):
        values = np.empty((CELL, wide.W), '<i2')
        for j in range(0, CELL, 64):
            stripe = source_rows(path, row*CELL+wide.BORDER+j, 64)
            values[j:j+64] = stripe[:, wide.BORDER:-wide.BORDER]
        yield values


def classes(folder):
    """Check each missing height against its nearest ESA 2021 observation.

    Only unpack the 1024-square WorldCover blocks containing voids. Return
    class zero separately. Missing land cover must never stand for water.
    """
    import tifffile
    files = {}
    for line in material.INPUTS.read_text().splitlines():
        if line.startswith('ESA_WorldCover_'):
            name, _, length, pin = line.split()
            path = folder/name
            original.checked(path, int(length), pin)
            with tifffile.TiffFile(path) as src:
                page = src.pages[0]
                if (page.shape != (36000, 36000) or page.tilelength != 1024 or
                        page.tilewidth != 1024 or src.geotiff_metadata['GeographicTypeGeoKey'] != 4326):
                    raise ValueError('unregistered WorldCover geometry')
                files[page.tags[33922].value[3:5]] = path
    if len(files) != 4:
        raise ValueError('incomplete WorldCover inventory')

    @lru_cache(maxsize=6)
    def tile(path, i):
        with tifffile.TiffFile(path) as src:
            page = src.pages[0]
            src.filehandle.seek(page.dataoffsets[i])
            data = src.filehandle.read(page.databytecounts[i])
            return page.decode(data, i)[0].reshape(1024, 1024)

    def read(east, north):
        lon, lat = LATLON.transform(east, north)
        samples = np.full(len(east), 255, 'u1')
        for (west, top), path in files.items():
            ix = np.flatnonzero((lon >= west) & (lon < west+3) & (lat <= top) & (lat > top-3))
            if not ix.size:
                continue
            x = np.floor((lon[ix]-west)*12000).astype(np.int32)
            y = np.floor((top-lat[ix])*12000).astype(np.int32)
            keys = (y//1024)*36+x//1024
            for k in np.unique(keys):
                selected = keys == k
                samples[ix[selected]] = tile(path, int(k))[y[selected]%1024, x[selected]%1024]
        if not np.all(np.isin(samples, [0, *material.CODES])):
            raise ValueError('unknown WorldCover sample')
        return samples
    return read


def inventories(folder):
    original.checked(folder/'i15-land.bin', *DRIVE)
    lookup = np.memmap(folder/'i15-land.bin', mode='r', offset=64, dtype='<u2', shape=(480, 576))
    original.checked(folder/'mojave.bin', 73728068, original.SURVEY)
    blocks = np.memmap(folder/'mojave.bin', mode='r', offset=64, dtype='u1',
                       shape=(25, 30, 64, 64, 24))
    kind = blocks[:, :, :, :, 2].transpose(0, 2, 1, 3).reshape(1600, 1920) & 15
    return drive_areas(lookup), kind


def coverage(folder, cover=None, pages=None):
    drive, base = inventories(folder)
    check = classes(cover) if cover else None
    rows, flags = [], Counter()
    for j, data in enumerate(survey(folder/'mojave-25m.bin')):
        for i in range(COLS):
            x0, y0 = WEST+i*SIDE, NORTH-j*SIDE
            part = data[:, CELL*i:CELL*(i+1)]
            dry = base[j*40:j*40+40, i*40:i*40+40] != 7
            miss = (part == wide.VOID)
            dry_miss = miss.reshape(40, 8, 40, 8) & dry[:, None, :, None]
            measured = part[~miss]
            record = {
                'col': i, 'row': j, 'west': x0, 'north': y0,
                'drive_m2': int(drive[j, i]), 'area_m2': SIDE**2,
                'valid25': len(measured), 'void25': int(miss.sum()),
                'nonwater200_sites25': int(dry.sum())*64,
                'void_nonwater200': int(dry_miss.sum()),
                'minimum_m': int(measured.min())/4 if measured.size else '',
                'maximum_m': int(measured.max())/4 if measured.size else '',
            }
            if check:
                r, c = np.nonzero(miss)
                k = check(x0+12.5+25*c, y0-12.5-25*r) if len(r) else np.empty(0, 'u1')
                flags.update(dict(zip(*np.unique(k, return_counts=True))))
                record['void_water10'] = int(np.sum(k == 80))
                record['void_nonwater10'] = int(np.sum((k != 80) & (k != 0)))
                record['void_unclassified10'] = int(np.sum(k == 0))
            if pages is not None:
                record['valid10'] = pages.get((i, j), '')
            rows.append(record)
    return rows, {int(k): int(n) for k, n in sorted(flags.items())}


def summary(rows):
    pages = [r['valid25'] for r in rows]
    return dict(total=len(rows), complete=pages.count(CELL**2), empty=pages.count(0),
                all_off_drive=sum(r['drive_m2'] == 0 for r in rows),
                **{s: sum(r[s] for r in rows) for s in
                   ('area_m2', 'drive_m2', 'valid25', 'void25', 'nonwater200_sites25', 'void_nonwater200')},
                valid25_wholly_outside_drive=sum(r['valid25'] for r in rows if r['drive_m2'] == 0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('maps', type=Path, help='MJV1, MJF2 and i15-land.bin directory')
    parser.add_argument('--worldcover', type=Path, help='check 25 m voids against ESA 2021')
    parser.add_argument('--detail', type=Path, help='verify an MJT1 file and include 10 m coverage')
    parser.add_argument('--csv', type=Path, help='new local output path')
    args = parser.parse_args()
    pages = None
    if args.detail:
        from pack_mojave_pages import inventory
        pages = inventory(memoryview(np.memmap(args.detail, mode='r', dtype='u1')))
    rows, tags = coverage(args.maps, args.worldcover, pages)
    print(summary(rows))
    if pages:
        fine = [r for r in rows if r['valid10'] != '']
        outside = [r for r in fine if r['drive_m2'] == 0]
        print(dict(pages10=len(fine), valid10=sum(pages.values()),
                   area10_m2=len(fine)*SIDE**2, valid10_m2=sum(pages.values())*100,
                   drive_in_pages10_m2=sum(r['drive_m2'] for r in fine),
                   all_off_drive10=len(outside),
                   valid10_wholly_outside_drive=sum(r['valid10'] for r in outside)))
    if args.worldcover:
        print('WorldCover at missing elevations', tags)
    if args.csv:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        write_new(args.csv, output.getvalue().encode('ascii'))
