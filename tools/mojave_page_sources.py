"""Read small, source-pinned areas of the USGS 3DEP sheets that back MJF2.

The grid has no concept of roads. Select addresses by column and row.
See docs/world/MOJAVE10.md for range budgets and measurement limits.
"""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import math

import numpy as np
from pyproj import Transformer
from scipy.ndimage import map_coordinates
import tifffile

from check_mojave_pages import COLS, ROWS, SIDE, WEST, NORTH
import mojave_wide_sheets as sheets
import pack_mojave_fine as pilot
import pack_mojave_wide as wide

STEP, HALO = 10, 48
CELLS = SIDE//STEP
DIM = CELLS+2*HALO
GEOGRAPHIC = Transformer.from_crs(32611, 4269, always_xy=True)
COLLAR = .00030


def origin(i, j):
    if not 0 <= i < COLS or not 0 <= j < ROWS:
        raise ValueError("outside the Mojave grid")
    return WEST + i*SIDE, NORTH - j*SIDE


def grid(i, j):
    x, y = origin(i, j)
    delta = (np.arange(DIM)-HALO+.5)*STEP
    return GEOGRAPHIC.transform(*np.meshgrid(x+delta, y-delta))


def owners(lon, lat):
    for w in range(math.floor(lon.min()-COLLAR), math.floor(lon.max()+COLLAR)+1):
        for s in range(math.floor(lat.min()-COLLAR), math.floor(lat.max()+COLLAR)+1):
            yield f'n{s+1}w{-w}', w, s


def checked(path, size, digest):
    if path.is_symlink() or not 0 < path.stat().st_size <= size:
        raise ValueError("invalid USGS source path or length")
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError("unexpected USGS source revision")
    return data


def sheet_url(item):
    name = item['name']
    return sheets.SOURCE + name + '/USGS_13_' + name + '_' + item['date']


class Sheet:
    def __init__(self, item, head):
        self.name = item['name']
        self.head = head
        self.blocks = {}
        with tifffile.TiffFile(BytesIO(head)) as t:
            page = t.pages[0]
            self.west, self.north = page.tags[33922].value[3:5]
            self.dx, self.dy = page.tags[33550].value[:2]
            if (page.shape != (10812, 10812) or (page.tilewidth, page.tilelength) != (512, 512)
                    or page.tags[42113].value != '-999999'
                    or t.geotiff_metadata['GeographicTypeGeoKey'] != 4269
                    or abs(self.dx*10800-1) > 1e-7 or abs(self.dy*10800-1) > 1e-7):
                raise ValueError("unexpected native USGS geometry")
            for start, n, digest in item['ranges']:
                for k, (a, b) in enumerate(zip(page.dataoffsets, page.databytecounts)):
                    if start <= a and a+b <= start+n:
                        self.blocks[k] = (a, b, (self.name, start, n, digest))

    def position(self, lon, lat):
        return (lon-self.west)/self.dx-.5, (self.north-lat)/self.dy-.5

    def needed(self, lon, lat):
        x, y = self.position(lon, lat)
        # Floor plus the right/lower tap. Include both sides of each 512-site
        # COG boundary even when it lies on the outer edge of the requested halo.
        i0, i1 = math.floor(x.min())//512, (math.floor(x.max())+1)//512
        j0, j1 = math.floor(y.min())//512, (math.floor(y.max())+1)//512
        if min(i0, j0) < 0 or max(i1, j1) > 21:
            raise ValueError('outside the source collar')
        keys = [j*22+i for j in range(j0, j1+1) for i in range(i0, i1+1)]
        if not all(k in self.blocks for k in keys):
            raise ValueError('missing native tile in the pinned 25 m inventory')
        return i0, j0, i1, j1, keys


class Session:
    """Read local files only unless --download was requested explicitly."""
    def __init__(self, cache, heads=None, black=None, download=False):
        self.cache = pilot.external(cache)
        self.heads = self.cache if heads is None else heads
        self.download = download
        self.items = sheets.sources()
        self.local = {}
        if black is not None:
            for k, offset, n, path in pilot.inputs(black, False):
                self.local['n37w117', k] = offset, n, path
        self.loaded = {}
        self.read_range = lru_cache(maxsize=5)(self.range_data)

    def header(self, name):
        if name not in self.loaded:
            rec = self.items[name]
            folder = self.heads/name
            if folder.is_symlink():
                raise ValueError("invalid metadata path")
            for filename, suffix, size, key in [('meta.xml', '.xml', 1048576, 'xml'),
                                                 ('head.tif', '.tif', 32768, 'header')]:
                path = folder/filename
                if not path.exists() and self.download:
                    pilot.external(folder).mkdir(exist_ok=True, parents=True)
                    n = 32768 if key == 'header' else None
                    data = sheets.fetch(sheet_url(rec)+suffix, rec[key], 0, n, rec['size'])
                    pilot.write_new(path, data)
                raw = checked(path, size, rec[key])
            self.loaded[name] = Sheet(rec, raw)
        return self.loaded[name]

    def range_data(self, chunk):
        name, offset, n, pin = chunk
        path = self.cache/f'{name}-{offset}-{n}.bin'
        if not path.exists() and self.download:
            self.cache.mkdir(exist_ok=True, parents=True)
            rec = self.items[name]
            raw = sheets.fetch(sheet_url(rec)+'.tif', pin, offset, n, rec['size'])
            pilot.write_new(path, raw)
            return raw
        return checked(path, n, pin)

    def plan(self, i, j):
        """Conservative geographic envelope. The 480 m apron covers gradients
        and 400 m solar rays, with spare taps and projection curvature.
        """
        x, y = origin(i, j)
        d = HALO*STEP
        l, b, r, t = GEOGRAPHIC.transform_bounds(x-d, y-SIDE-d, x+SIDE+d, y+d, densify_pts=20)
        # Extra metre of geographic guard for the densified envelope.
        lon, lat = np.array([l-.000012, r+.000012]), np.array([b-.000012, t+.000012])
        ranges, tiles = set(), set()
        for name, w, s in owners(lon, lat):
            layer = self.header(name)
            x = np.clip(lon, w-COLLAR, w+1+COLLAR)
            y = np.clip(lat, s-COLLAR, s+1+COLLAR)
            for k in layer.needed(x, y)[-1]:
                tiles.add((name, k))
                if (name, k) not in self.local:
                    ranges.add(layer.blocks[k][2])
        return ranges, tiles

    def sample(self, layer, lon, lat):
        i0, j0, i1, j1, keys = layer.needed(lon, lat)
        source = np.empty(((1+j1-j0)*512, (1+i1-i0)*512), np.float32)
        with tifffile.TiffFile(BytesIO(layer.head)) as t:
            page = t.pages[0]
            for k in keys:
                a, b, ref = layer.blocks[k]
                local = self.local.get((layer.name, k))
                if local is None:
                    start = a-ref[1]
                    raw = self.read_range(ref)[start:start+b]
                else:
                    if local[:2] != (a, b):
                        raise ValueError('pilot tile belongs to a different source')
                    raw = local[2].read_bytes()
                x, y = (k%22-i0)*512, (k//22-j0)*512
                source[y:y+512, x:x+512] = page.decode(raw, k)[0].reshape(512, 512)
        source[source < -10000] = np.nan
        x, y = layer.position(lon, lat)
        return map_coordinates(source, [y-j0*512, x-i0*512], order=1, cval=np.nan)

    def surface(self, i, j):
        lon, lat = grid(i, j)
        owner = np.full(lon.shape, np.nan, np.float32)
        total, mass = np.zeros_like(lon), np.zeros_like(lon)
        for name, w, s in owners(lon, lat):
            ax, ay = np.minimum(lon-w, w+1-lon), np.minimum(lat-s, s+1-lat)
            use = (ax > -COLLAR) & (ay > -COLLAR)
            if not use.any():
                continue
            values = self.sample(self.header(name), lon[use], lat[use])
            in_sheet = ((lon >= w) & (lon < w+1) & (lat >= s) & (lat < s+1))
            owner[in_sheet] = values[in_sheet[use]]
            gain = np.minimum(1., .5 + ax[use]/(2*COLLAR))*np.minimum(1., .5 + ay[use]/(2*COLLAR))
            good = np.isfinite(values)
            gain[~good] = 0
            total[use] += gain*np.where(good, values, 0)
            mass[use] += gain
        valid = np.isfinite(owner)
        # A neighboring source can soften a sheet edge but cannot fill a hole
        # in the owner. The weighting depends on coordinates, not the camera.
        q = np.rint(4*total[valid]/mass[valid])
        if not np.all((q > wide.VOID) & (q <= 32767)):
            raise ValueError("unrepresentable elevation")
        z = np.full(lon.shape, wide.VOID, '<i2')
        z[valid] = q
        return z
