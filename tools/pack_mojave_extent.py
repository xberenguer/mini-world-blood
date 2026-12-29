"""Build the full 384 by 320 km MJR2 survey beside the existing MJR1.

The 50 m residuals retain their signed metre, including exceptionally
steep slopes. All surveyed inputs stay outside the source tree.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import struct

import numpy as np
from scipy.ndimage import map_coordinates

import pack_mojave_relief as base


EXTRA = Path(__file__).with_name('mojave_extent_inputs.txt')
RELEASE = '9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511'
WIDE_SIZE = 47_893_416
SITES = 32 * 32
SHAPE = (200, 240)
AREA = SHAPE[0] * SHAPE[1]
ESCAPE = -128


def sheets(core, extra):
    files = base.sheets(core)
    for line in EXTRA.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        name, size, digest = line.split()
        match = re.fullmatch(r'Copernicus_DSM_COG_10_N(3[3-6])_00_W(1[12]\d)_00_DEM\.tif', name)
        if not match:
            raise ValueError('Unrecognized sheet')
        key = -int(match[2]), int(match[1])+1
        if key in files:
            raise ValueError('Repeated sheet')
        base.checked(extra / name, int(size), digest)
        files[key] = extra / name
    # The northwestern edge crosses 119 W by less than one kilometre.
    required = {(-w, n) for w in range(115, 120) for n in range(34, 38)} | {(-120, 37)}
    if set(files) != required:
        raise ValueError('Incomplete regional coverage')
    return files


def residual(z, ground, x, y):
    """Use the same 200 m centre lattice as Blood, with no road taper."""
    out = np.empty(z.shape, '<i2')
    ay, ax = np.indices((32, 32))
    for start in range(0, len(x), 128):
        t = slice(start, start + 128)
        if not np.isfinite(z[t]).all():
            raise ValueError('Missing 50 m survey site')
        u = x[t, None, None]*8 + (ax+.5)*.25 - .5
        v = y[t, None, None]*8 + (ay+.5)*.25 - .5
        coarse = map_coordinates(ground, [v, u], order=1, mode='nearest', output='f4')
        values = np.rint(z[t] - coarse)
        if np.abs(values).max() > 32767:
            raise ValueError('Height residual out of range')
        out[t] = values
    return out


def header(count, exceptions):
    length = base.BASE + SITES*count + 8*exceptions
    return base.HEADER.pack(b'MJR2', length, 32611, 320000, 4032000, 240, 200,
                            50, 32, count, base.BASE, 200, 1, exceptions, 8, 0xa52ceee4)


def pack(grid):
    if grid.shape != (AREA, 32, 32) or grid.dtype != np.dtype('<i2'):
        raise ValueError('Expected signed metre residuals in tile order')
    active = grid.any(axis=(1, 2))
    n = int(active.sum())
    directory = np.zeros(AREA, '<u2')
    directory[active] = np.arange(1, n+1)
    # Store only the rare differences outside [-127,127] in a side table.
    # A -128 code never means a clipped elevation.
    codes = np.empty(n*SITES, 'i1')
    wide = bytearray()
    start = 0
    for i in range(0, AREA, 256):
        values = grid[i:i+256][active[i:i+256]].ravel()
        overflow = np.flatnonzero((values < -127) | (values > 127))
        for j in overflow:
            wide.extend(struct.pack('<Ii', start+int(j), int(values[j])))
        values[overflow] = ESCAPE
        codes[start:start+values.size] = values
        start += values.size
    return header(n, len(wide)//8) + directory.tobytes() + codes.tobytes() + wide


def verify(data, expected=RELEASE):
    if len(data) < base.BASE:
        raise ValueError('Truncated MJR2')
    fields = base.HEADER.unpack_from(data)
    n, count = fields[9], fields[13]
    if (n > AREA or count > n*SITES or len(data) != base.BASE + SITES*n + 8*count
            or data[:64] != header(n, count)):
        raise ValueError('Invalid MJR2 header')
    ids = np.frombuffer(data, '<u2', AREA, 64)
    if not np.array_equal(ids[ids > 0], np.arange(1, n+1)):
        raise ValueError('Invalid MJR2 tile order')
    codes = np.frombuffer(data, 'i1', n*SITES, base.BASE)
    tail = np.frombuffer(data, '<i4', 2*count, base.BASE + n*SITES).reshape(-1, 2)
    if (not codes.reshape(n, SITES).any(axis=1).all() or
            not np.array_equal(np.flatnonzero(codes == ESCAPE), tail[:, 0]) or
            ((tail[:, 1] >= -127) & (tail[:, 1] <= 127)).any() or
            (tail[:, 1] < -32767).any() or (tail[:, 1] > 32767).any()):
        raise ValueError('Invalid MJR2 exceptions or empty block')
    digest = sha256(data).hexdigest()
    if digest != expected:
        raise ValueError('Unexpected MJR2 survey revision')
    return n, count, digest


def build(atlas, core, extra):
    ground = base.coarse(atlas)
    y, x = np.indices(SHAPE).reshape(2, -1)
    z = base.surface(sheets(core, extra), x, y)
    grid = residual(z, ground, x, y)
    del z
    return pack(grid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--build', nargs=3, type=Path, metavar=('MJV1', 'GLO30', 'EXTRA'))
    args = parser.parse_args()
    if args.build:
        if args.output.resolve().is_relative_to(base.TOOLS.parent) or args.output.is_symlink():
            raise ValueError('Choose a new survey file outside Git')
        data = build(*args.build)
        n, count, digest = verify(data)
        with args.output.open('xb') as f:
            f.write(data)
    else:
        if args.output.is_symlink() or not args.output.is_file() or args.output.stat().st_size != WIDE_SIZE:
            raise ValueError('Expected the full MJR2 survey')
        data = args.output.read_bytes()
        n, count, digest = verify(data)
    print(n, 'tiles', count, 'wide differences', len(data), 'bytes', digest)


if __name__ == '__main__':
    main()
