"""Optional numeric Barcelona metropolitan building layer. See docs/BARCELONA-BUILDINGS.md."""
from argparse import ArgumentParser
import gzip
import hashlib
from pathlib import Path
import struct
from tempfile import TemporaryDirectory, TemporaryFile

from bcn_west import HEADER

FIRST = 400000
LOW = (-204800, -153600)
HIGH = (327680, 307200)
SIZE = 66831123
SHA = '630283e9b8fd54178a0867c990e4b9c1d311a9dc8ec2dcac1a0d6d469a952a69'
COUNTS = (1083362, 1107915, 8305587)


def decode(buffer, gid):
    """Decode a complete batch of tile bodies and verify the owner registration."""
    offset = 0
    while offset < len(buffer):
        if offset+HEADER.size > len(buffer):
            raise ValueError("short metropolitan header")
        e, n, a, b, c, d, h, base, year, use, key, rings, points = HEADER.unpack_from(buffer, offset)
        start = offset + HEADER.size
        end = start+rings+4*points
        sizes = buffer[start:start+rings]
        box = (e+a-32768, n+b-32768, e+c-32768, n+d-32768)
        if (end > len(buffer) or not 1 <= rings <= 31 or points > 238 or
                min(sizes) < 3 or sum(sizes) != points or key != gid or
                not 1 <= h <= 1600 or base or use > 1 or year >= 2100 or
                not LOW[0] <= e < HIGH[0] or not LOW[1] <= n < HIGH[1] or
                not 0 < c-a <= 11000 or not 0 < d-b <= 6000 or
                e != ((box[0]+box[2])//5120)*2560 or n != ((box[1]+box[3])//5120)*2560):
            raise ValueError("invalid metropolitan footprint")
        yield (e, n), box, rings, points, buffer[offset+8:end]
        offset = end
        gid += 1


def stream_rows(stream):
    """Slice a sequential gzip member on record boundaries using 1 MiB reads."""
    rest = b''
    gid = FIRST
    while data := stream.read(1024**2):
        source = rest+data
        end = 0
        while end+HEADER.size <= len(source):
            stop = end+HEADER.size+source[end+28]+source[end+29]*4
            if stop > len(source):
                break
            end = stop
        for row in decode(source[:end], gid):
            yield row
            gid += 1
        rest = source[end:]
    if rest:
        raise ValueError("incomplete metropolitan batch")


def inspect(stream):
    digest = hashlib.sha256()
    length = 0
    while data := stream.read(1024**2):
        length += len(data)
        if length > SIZE:
            raise ValueError("oversized metropolitan layer")
        digest.update(data)
    if length != SIZE or digest.hexdigest() != SHA:
        raise ValueError("unverified metropolitan layer")


def cache_path(data_dir):
    return Path(data_dir).parent.parent/'west'/'metro'/'blocks.gz'


def metro_buildings(data_dir, span):
    """Append verified whole parts to the existing tile builder, including cross-border roofs."""
    path = cache_path(data_dir)
    if path.is_symlink() or not 1 <= path.stat().st_size <= SIZE:
        raise ValueError("unexpected metropolitan file size or link")
    total = nr = nv = 0
    with gzip.open(path, 'rb') as stream:
        inspect(stream)
        stream.seek(0)
        for owner, bounds, rings, count, body in stream_rows(stream):
            tile, a, b, c, d = span((bounds[:2], bounds[2:]))
            if (tile.e, tile.n) != owner or bounds != (a, b, c, d):
                raise ValueError("BCN1 owner registration mismatch")
            tile.homes.extend(body)
            nr += rings
            nv += count
            total += 1
    if (total, nr, nv) != COUNTS:
        raise ValueError("incomplete metropolitan layer")
    return [total, nr, nv]


def prepare(data_dir):
    from bcn_metro_geometry import compile_strips, stage
    path = cache_path(data_dir)
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=path.parent) as temp, TemporaryFile(dir=path.parent) as target:
        scratch = Path(temp)
        frontier, summary = stage(path.parent.parent, scratch)
        with gzip.GzipFile(fileobj=target, mode='wb', compresslevel=6, mtime=0) as out:
            for chunk, stats in compile_strips(data_dir, scratch, frontier):
                out.write(chunk)
                summary.update(stats)
        target.seek(0)
        with gzip.GzipFile(fileobj=target, mode='rb') as packed:
            inspect(packed)
        target.seek(0)
        with path.open('xb') as out:
            while data := target.read(1024**2):
                out.write(data)
    return summary


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path, help='verified public/data directory')
    print(prepare(parser.parse_args().data_dir))
