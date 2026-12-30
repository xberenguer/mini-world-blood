"""Pack selected 10 m USGS elevation pages on the full regional grid.

Only --download can request missing source bytes. Use --plan-all to audit
the pinned directory inventory without retrieving the elevation payload.
See docs/world/MOJAVE10.md for the public proof and its limits.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import os

import numpy as np

import pack_mojave_wide as wide
from pack_mojave_fine import external
from pack_sphere import crc32c
from mojave_page_sources import (Session, CELLS, COLS, ROWS, DIM, WEST, NORTH,
                                 SIDE, STEP, HALO, origin)

PAGES = COLS*ROWS
FIRST = 64+4*(PAGES+1)
BLOCKS = (DIM//8)**2
START = (BLOCKS+1)*4
PROOF = ((24, 0), (25, 0), (22, 1), (23, 1), (24, 1), (25, 1),
         (12, 2), (13, 2), (32, 16), (35, 30), (36, 30), (37, 30),
         (38, 30), (39, 30), (8, 37))
PROOF_SHA = '2f9c97fe1407e47ac66eed3a10140befb27abccb213ee40e5e14d5b30e783fc4'
DEFAULT_LIMIT = 16*1024**2


def header(size, selected):
    return struct.pack('<4s15I', b'MJT1', size, 32611, WEST, NORTH, COLS, ROWS, SIDE,
                       STEP, HALO, 4, 5703, 8, wide.CRC, selected, 1)


def encode(z):
    if z.shape != (DIM, DIM) or z.dtype != '<i2':
        raise ValueError('invalid page geometry')
    offsets, payload = wide.encode(z)
    return (offsets+START).tobytes()+payload.tobytes()


def decode(raw):
    if not START+2*BLOCKS <= len(raw) <= START+130*BLOCKS:
        raise ValueError('unsupported page size')
    index = np.frombuffer(raw, '<u4', BLOCKS+1)
    if index[0] != START or index[-1] != len(raw):
        raise ValueError('unsupported page span')
    return wide.decode(index-START, np.frombuffer(raw, 'u1', offset=START), (DIM, DIM))


def directory(data):
    if not FIRST+4 <= len(data) <= FIRST+(START+130*BLOCKS)*PAGES+4:
        raise ValueError('unsupported file length')
    offsets = np.frombuffer(data, '<u4', PAGES+1, offset=64)
    count = int(np.sum(offsets[1:] > offsets[:-1]))
    if (data[:64] != header(len(data), count) or data[-4:] != bytes(4)
            or offsets[0] != FIRST or offsets[-1] != len(data)-4 or not count
            or np.any(offsets[1:] < offsets[:-1])):
        raise ValueError('unregistered elevation directory')
    return {(k%COLS, k//COLS): (int(a), int(b))
            for k, (a, b) in enumerate(zip(offsets, offsets[1:])) if a < b}


def inventory(data):
    """Decode every strip and compare the two independent copies of each halo."""
    pages, edges = {}, {}
    for (i, j), (a, b) in directory(data).items():
        z = decode(data[a:b])
        for other, side in [((i-1, j), z[:, :2*HALO]), ((i, j-1), z[:2*HALO])]:
            if other in pages:
                key = other, (i, j)
                if edges.pop(key) != sha256(side.tobytes()).digest():
                    raise ValueError("mismatch across neighboring elevation pages")
        edges[(i, j), (i+1, j)] = sha256(z[:, -2*HALO:].tobytes()).digest()
        edges[(i, j), (i, j+1)] = sha256(z[-2*HALO:].tobytes()).digest()
        centre = z[HALO:-HALO, HALO:-HALO]
        pages[i, j] = int(np.sum(centre != wide.VOID))
    return pages


def assemble(session, selected, target, limit, expected=None):
    """Stream a single copy of each page and atomically expose the verified result."""
    if not selected or len(set(selected)) != len(selected) or target.exists() or target.is_symlink():
        raise ValueError("use a new pack path and unique page addresses")
    external(target)
    for i, j in selected:
        origin(i, j)
    with TemporaryDirectory(dir=target.parent) as tmp:
        path = Path(tmp)/'pack'
        with path.open('xb') as out:
            out.seek(FIRST)
            offsets = np.zeros(PAGES+1, '<u4')
            for pos in range(PAGES):
                offsets[pos] = out.tell()
                key = (pos%COLS, pos//COLS)
                if key not in selected:
                    continue
                z = session.surface(*key)
                raw = encode(z)
                if not np.array_equal(decode(raw), z):
                    raise ValueError("10 m round trip differs from source")
                if out.tell()+len(raw)+4 > limit:
                    raise ValueError("pack exceeds the explicit byte budget")
                out.write(raw)
            offsets[PAGES] = out.tell()
            out.write(bytes(4))
            size = out.tell()
            out.seek(0)
            out.write(header(size, len(selected)))
            out.write(offsets)
        data = np.memmap(path, mode='r', dtype='u1')
        digest = sha256(data).hexdigest()
        if expected is not None and digest != expected:
            raise ValueError("unregistered 10 m proof")
        pages = inventory(memoryview(data))
        os.link(path, target)
        return pages


def plan(session, keys):
    ranges, tiles = set(), set()
    for key in keys:
        chunks, required = session.plan(*key)
        ranges.update(chunks)
        tiles.update(required)
    missing = sum(n for name, off, n, _ in ranges
                  if not (session.cache/f'{name}-{off}-{n}.bin').exists())
    return len(tiles), len(ranges), sum(v[2] for v in ranges), missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path, help='working directory outside Git')
    parser.add_argument('--metadata', type=Path, help='reuse SHEET/head.tif and SHEET/meta.xml')
    parser.add_argument('--black', type=Path, help='reuse the verified MJF1 source tiles')
    parser.add_argument('--download', action='store_true', help='request missing pinned source ranges')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--proof', action='store_true')
    mode.add_argument('--page', nargs=2, type=int, action='append', metavar=('COL', 'ROW'))
    mode.add_argument('--plan-all', action='store_true', help='check all 1,920 addresses, metadata only')
    parser.add_argument('--source-limit', type=int, default=160*1024**2, help='new COG payload bytes')
    parser.add_argument('--pack-limit', type=int, default=DEFAULT_LIMIT, help='output bytes')
    parser.add_argument('--output', type=Path, help='omit to report the plan only')
    args = parser.parse_args()
    if args.plan_all and args.output:
        parser.error('--plan-all has no output file')
    if args.plan_all:
        keys = [(i, j) for j in range(ROWS) for i in range(COLS)]
    else:
        keys = PROOF if args.proof else sorted(set(tuple(k) for k in args.page))
    session = Session(args.cache, args.metadata, args.black, args.download)
    blocks, ranges, size, missing = plan(session, keys)
    print(f'{len(keys)} pages, {blocks} native blocks, {ranges} pinned ranges, {size} bytes, {missing} missing')
    if args.output:
        if missing > args.source_limit:
            parser.error('selected ranges exceed the source budget')
        pages = assemble(session, keys, args.output, args.pack_limit, PROOF_SHA if args.proof else None)
        data = np.memmap(args.output, mode='r', dtype='u1')
        print(f'{sum(pages.values())}/{len(pages)*CELLS**2} heights')
        print(len(data), sha256(data).hexdigest(), f'{crc32c(memoryview(data)):08x}')


if __name__ == '__main__':
    main()
