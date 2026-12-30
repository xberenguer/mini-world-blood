"""Lossless transport of verified USGS 10 m terrain, independent of roads."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import struct
import zlib

import numpy as np

from mojave_page_sources import COLS, ROWS, CELLS, HALO, STEP, DIM, origin
import pack_mojave_wide as wide

VERSION = 'a675aaa7abef397daeaf5ee7d7a30a0fc80dff7aba2bc06c9e79f85aabd6c860'
HEADER = struct.Struct('<4s7I32s')
LIMIT = 12*1024**2


def grid():
    """4 by 2 pages per independent stage, in geographic order."""
    return [(x, y, 4, 2) for y in range(0, ROWS, 2) for x in range(0, COLS, 4)]


def members(rect):
    x, y, w, h = rect
    if not 1 <= w <= 4 or not 1 <= h <= 2:
        raise ValueError('invalid section size')
    origin(x, y)
    origin(x+w-1, y+h-1)
    return [(i, j) for j in range(y, y+h) for i in range(x, x+w)]


def shape(rect):
    members(rect)
    return rect[3]*CELLS+2*HALO, rect[2]*CELLS+2*HALO


def name(rect):
    members(rect)
    return 'mojave-%02d-%02d-%dx%d.mjz' % rect


def pages(z, rect):
    if z.shape != shape(rect) or z.dtype != '<i2':
        raise ValueError('invalid section grid')
    for i, j in members(rect):
        x, y = (i-rect[0])*CELLS, (j-rect[1])*CELLS
        yield (i, j), z[y:y+DIM, x:x+DIM]


def mosaic(session, rect):
    """Check both copies of each adjoining 960 m border before sharing it."""
    z = np.empty(shape(rect), '<i2')
    for (i, j), local in pages(z, rect):
        page = session.surface(i, j)
        if page.shape != (DIM, DIM) or page.dtype != '<i2':
            raise ValueError('invalid page geometry')
        if i > rect[0] and not np.array_equal(local[:, :2*HALO], page[:, :2*HALO]):
            raise ValueError('horizontal halo mismatch')
        if j > rect[1] and not np.array_equal(local[:2*HALO], page[:2*HALO]):
            raise ValueError('vertical halo mismatch')
        local[:] = page
    return z


def section(z, rect):
    """Take a reversible mixed first difference modulo 65536, then zigzag.

    Separate byte planes let long runs of zero high bytes compress easily.
    Absolute heights, voids and fractional heights all remain bit-exact.
    """
    if z.shape != shape(rect) or z.dtype != '<i2':
        raise ValueError('invalid section geometry')
    delta = z.copy()
    delta[:, 1:] = np.diff(z, axis=1)
    delta[1:] = np.diff(delta, axis=0)
    zig = ((delta << 1) ^ (delta >> 15)).view('<u2')
    planes = np.stack([zig.astype('u1'), (zig >> 8).astype('u1')])
    return (HEADER.pack(b'MJZ1', *rect, z.size, STEP, wide.CRC, sha256(z).digest())
            + zlib.compress(planes, level=5))


def unpack(raw, rect):
    h, w = shape(rect)
    if not HEADER.size < len(raw) <= LIMIT:
        raise ValueError('invalid section length')
    *header, check = HEADER.unpack_from(raw)
    if header != [b'MJZ1', *rect, h*w, STEP, wide.CRC]:
        raise ValueError('unregistered section geometry')
    decoder = zlib.decompressobj()
    try:
        buf = decoder.decompress(raw[HEADER.size:], 2*h*w+1)
    except zlib.error as exc:
        raise ValueError('damaged section') from exc
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or len(buf) != 2*h*w:
        raise ValueError('unexpected section extent')
    planes = np.frombuffer(buf, 'u1').reshape(2, h, w)
    zig = planes[0].astype('<u2') | (planes[1].astype('<u2') << 8)
    z = ((zig >> 1) ^ (0 - (zig & 1))).view('<i2')
    np.cumsum(z, axis=0, dtype='<i2', out=z)
    np.cumsum(z, axis=1, dtype='<i2', out=z)
    if sha256(z).digest() != check:
        raise ValueError('section elevation digest mismatch')
    return z


def read(folder, rect):
    path = Path(folder)/name(rect)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError('section must be a local bounded file')
    return unpack(path.read_bytes(), rect)


def plan(session, rectangles):
    groups = []
    for rect in rectangles:
        ranges = set()
        for key in members(rect):
            ranges.update(session.plan(*key)[0])
        groups.append((rect, sorted(ranges)))
    return groups


def schedule(groups):
    """Drop only temporary source ranges following their last consumer."""
    needed = Counter(chunk for _, required in groups for chunk in required)
    live = set()
    for rect, required in groups:
        start = set(required)-live
        live.update(start)
        needed.subtract(required)
        stop = {chunk for chunk in required if not needed[chunk]}
        yield rect, sorted(start), sorted(stop), sum(q[2] for q in live)
        live.difference_update(stop)
    if live:
        raise ValueError('unfinished range schedule')
