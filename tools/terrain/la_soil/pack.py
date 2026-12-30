"""Offline build and independent full-plane verification of a single LAM8 edition."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

from tools import la_basin_sources as sources
from tools.terrain.check_la_buildings import crc32c
from .codec import HEADER, H, HOLD, SIZE, TW, W, YARDS, bounds, compile_tile, load_lag

DIGEST = '8dbbc1496fde572b207ed5406bb8c743b4febe95d3c82b30e5cbe3c76096739c'
CRC = 0x855492f5


def word_code(p,x,y):
    i=y*W+x
    return (p[64+i//2]>>(4*(i%2)))&15

def inspect_window(data,left,top):
    hist=Counter()
    for row in range(top,top+2000):
        start=64+row*8000+left//2
        part=data[start:start+1000]
        hist.update(part)
    bins=[0]*16
    for k,n in hist.items():
        bins[k&15]+=n
        bins[k>>4]+=n
    return bins

def enforce_holes(data,surface):
    for x0,y0,x1,y1 in (YARDS,HOLD):
        blank=bytes((x1-x0)//2)
        for y in range(y0,y1):
            start=64+y*8000+x0//2
            if data[start:start+len(blank)]!=blank:
                raise ValueError('Overwrote an excluded subregion')
    words=memoryview(data)[64:].cast('H')
    water=0
    for j,c in enumerate(surface):
        if (c>>12)!=8:continue
        row,col=divmod(j,4000)
        p=row*16000+col
        if words[p]|words[p+4000]|words[p+8000]|words[p+12000]:
            raise ValueError('Water must stay on LAG1')
        water+=16
    return water

def transfer(io,name,buf=None):
    x,y=bounds(name)
    start=64+(W*y+x)//2
    out=bytearray() if buf is None else None
    if buf is not None and len(buf)!=TW*TW//2:raise ValueError('Bad length')
    for row in range(TW):
        io.seek(start+row*(W//2))
        if buf is None:
            out+=io.read(TW//2)
        else:
            io.write(buf[row*(TW//2):(row+1)*(TW//2)])
    return out


def verify(file, scene):
    if file.is_symlink() or not file.is_file() or file.stat().st_size != SIZE:
        raise ValueError('Missing or unregistered LAM8')
    surface, _ = load_lag(scene)
    data = file.read_bytes()
    if data[:64] != HEADER or sha256(data).hexdigest() != DIGEST or crc32c(data) != CRC:
        raise ValueError('Unexpected LAM8 edition')
    water = enforce_holes(data, surface)
    windows = {bounds(n) for n in sources.pins() if sources.AIR.fullmatch(n)}
    changed = 0
    for y in range(0, H, TW):
        for x in range(0, W, TW):
            bins = inspect_window(data, x, y)
            if (x, y) not in windows and bins[0] != TW*TW:
                raise ValueError('Unpinned sample outside input coverage')
            changed += sum(bins[1:])
    if (water, changed) != (56263568, 34922240):
        raise ValueError('Unexpected water or correction counts')
    print(f'LAM8 {SIZE} bytes, {changed} corrected, {water} neutral water samples')
    print(f'Yards, hold and eight omitted windows neutral. CRC32C {CRC:08x} SHA-256 {DIGEST}')


def build(file, scene, sources_root):
    # No requests, cache mutation or replacement of an existing pack.
    if file.exists() or file.is_symlink():
        raise FileExistsError(file)
    if file.resolve().is_relative_to(Path(sources.__file__).resolve().parents[1]):
        raise ValueError('Choose a separate output directory outside the checkout')
    sources.verify_naip(sources_root)
    lag = load_lag(scene)
    registered = changed = 0
    with NamedTemporaryFile(dir=file.parent, prefix='.lam8-') as out:
        out.write(HEADER)
        out.truncate(SIZE)
        for path in sources.load_naip(sources_root):
            block, stats = compile_tile(path, lag)
            transfer(out, path.name, block)
            registered += stats.get('registered', 0)
            changed += stats['effect']
        if (registered, changed) != (120450416, 34922240):
            raise ValueError('Input registration changed')
        del lag
        print(f"Registered {registered} sites. Verifying the complete pack.")
        out.flush()
        verify(Path(out.name), scene)
        os.link(out.name, file)
