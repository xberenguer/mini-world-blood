"""Offline Barcelona extension. Numeric tile inputs only. See docs/BARCELONA-WEST.md."""
import argparse
import gzip
import hashlib
from pathlib import Path
import struct

# The first two signed words locate the owner tile. What follows is the
# original BCN1 body layout including holes, decimetres and contiguous IDs.
HEADER = struct.Struct('<ii4H4HIBB')
FIRST = 131672
SIZE = 14536632
SHA = '8bb9632b07b50d7139e4cd0235c0f0f8bc7f3065bf4493c51259c87dc82c489b'
COUNTS = (219093, 230206, 1933409)


def checked(raw):
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("unverified Barcelona building extension")
    return raw


def rows(raw):
    offset = 0
    gid = FIRST
    while offset < len(raw):
        if offset + HEADER.size > len(raw):
            raise ValueError("short municipal footprint header")
        e, n, a, b, c, d, h, base, year, use, key, rings, points = HEADER.unpack_from(raw, offset)
        start = offset + HEADER.size
        end = start+rings+4*points
        sizes = raw[start:start+rings]
        bbox = (e+a-32768, n+b-32768, e+c-32768, n+d-32768)
        if (end > len(raw) or not 1 <= rings <= 31 or points > 238 or
                min(sizes) < 3 or sum(sizes) != points or key != gid or
                not 1 <= h <= 1600 or base or use > 1 or year >= 2100 or
                not -102400 <= bbox[0] < bbox[2] <= 53760 or
                not -81920 <= bbox[1] < bbox[3] <= 94720 or
                e != ((bbox[0]+bbox[2])//5120)*2560 or n != ((bbox[1]+bbox[3])//5120)*2560):
            raise ValueError("invalid municipal footprint")
        yield (e, n), bbox, rings, points, raw[offset+8:end]
        offset = end
        gid += 1


def west_buildings(data_dir, span):
    """Append to the normal tile owners. Return additional parts, rings and vertices."""
    path = Path(data_dir).parent.parent/'west'/'blocks.gz'
    if path.is_symlink() or not 1 <= path.stat().st_size <= SIZE:
        raise ValueError("unexpected municipal file size or link")
    with gzip.open(path, 'rb') as stream:
        raw = checked(stream.read(SIZE+1))
    total = nr = nv = 0
    for owner, bounds, rings, count, body in rows(raw):
        tile, a, b, c, d = span((bounds[:2], bounds[2:]))
        if (tile.e, tile.n) != owner or bounds != (a, b, c, d):
            raise ValueError("BCN1 owner registration mismatch")
        tile.homes.extend(body)
        nr += rings
        nv += count
        total += 1
    if (total, nr, nv) != COUNTS:
        raise ValueError("incomplete municipal layer")
    return [total, nr, nv]


def prepare(data_dir):
    from bcn_west_geometry import build
    path = data_dir.parent.parent/'west'/'blocks.gz'
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    raw, summary = build(data_dir)
    checked(raw)
    with path.open('xb') as out:
        out.write(gzip.compress(raw, compresslevel=6, mtime=0))
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path, help='verified public/data directory')
    args = parser.parse_args()
    print(prepare(args.data_dir))
