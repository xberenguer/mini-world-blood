"""Standalone LAB1 verifier. Optional --sources also audits survey registration."""
import argparse
from collections import Counter
from dataclasses import dataclass
import gzip
import hashlib
import io
from pathlib import Path
import struct

if __package__:
    from . import la_sources
else:
    import la_sources

HEADER = struct.Struct("<4s15I")
TILE = struct.Struct("<IHH4h")
SOLID = struct.Struct("<IHHBBH4h")
KNOT = struct.Struct("<hh")
ANCHOR = 385288, 3768814


@dataclass(frozen=True)
class Edition:
    size: int
    digest: str
    compressed: int
    transport: str
    crc: int
    center: tuple
    counts: tuple

    def header(self):
        return (b"LAB1", self.size, 32611, *ANCHOR, *self.center, 2000, 250,
                16, 10, *self.counts)


CITY = Edition(903656, "50ff0c31f4369ad403c46010490412fe8570a5f80cfc88aaa32ab33d186a8ac5",
               617556, "6bca615a47ae47ae3eec5c75fffcbe24a6b740dc0451c82d54cae459ec17c4f4",
               0xf4456b4e, ANCHOR, (7637, 9229, 10270, 168458, 590))
PARK = Edition(1055000, "7e9c64a27a511234332fb8d76c3532513cc35118935db9bbb0956688f7fcca1a",
               809739, "680d692e9b3638412bfd82e80384b3c20994aaf6c3352da2d1978d8c5646fde7",
               0x270c8438, (383788, 3771064), (14480, 14580, 14857, 174952, 260))


SOUTH = Edition(1019104, "c3d9d38545001fff7f0c5ce3e3490b1b85a7cb53f13bd5e7c0be211b122349e7",
                738146, "ffca1990aaf8ca5fb7eaafe9dbada42fd4d124c9eec81de23c57a4b73a908b53",
                0xa9dc2378, (382538, 3766064), (13941, 14237, 14598, 167952, 475))


def crc32c(data):
    table = []
    for c in range(256):
        for _ in range(8):
            c = (c >> 1) ^ (0x82f63b78 if c & 1 else 0)
        table.append(c)
    value = 0xffffffff
    for b in data:
        value = table[(value ^ b) & 255] ^ (value >> 8)
    return value ^ 0xffffffff


def verified(path, edition):
    size = path.stat().st_size
    if path.is_symlink() or size not in (edition.compressed, edition.size):
        raise ValueError("Missing or unregistered LA pack")
    data = path.read_bytes()
    if size == edition.compressed:
        if hashlib.sha256(data).hexdigest() != edition.transport:
            raise ValueError("Unexpected LAB1 transport")
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as fd:
            data = fd.read(edition.size + 1)
    if (len(data) != edition.size or hashlib.sha256(data).hexdigest() != edition.digest
            or crc32c(data) != edition.crc):
        raise ValueError("Unexpected LAB1 edition")
    return data


def limits(points):
    if not points:
        return (0, 0, 0, 0)
    x, y = zip(*points)
    return min(x), min(y), max(x), max(y)


def decode(raw, edition):
    """Read absolute Q4 positions relative to City Hall. No GIS dependencies."""
    if len(raw) != edition.size or HEADER.unpack_from(raw) != edition.header():
        raise ValueError("Unregistered LAB1 projection, extent or counts")
    count, n, loops, knots, largest = edition.counts
    records = HEADER.size + TILE.size * 256
    pointers = records + SOLID.size * n
    end = pointers + 4 * (loops + 1)
    if end + 4 * knots != len(raw):
        raise ValueError("Unexpected directory extent")
    offsets = struct.unpack_from(f"<{loops + 1}I", raw, pointers)
    if (offsets[0] or offsets[-1] != knots or
            any(a + 3 > b for a, b in zip(offsets, offsets[1:]))):
        raise ValueError("Missing or incomplete ring")
    bodies = []
    cursor = loop = maximum = 0
    for i in range(256):
        first, num, peak, *box = TILE.unpack_from(raw, HEADER.size + i * TILE.size)
        if first != cursor or first + num > n:
            raise ValueError("Unowned or reused solid")
        x = (edition.center[0] - ANCHOR[0] + 250 * (i % 16) - 1875) * 16
        y = (edition.center[1] - ANCHOR[1] + 250 * (i // 16) - 1875) * 16
        actual = 0
        corners = []
        for j in range(first, first + num):
            offset, nr, h, foot, flags, seed, *bounds = SOLID.unpack_from(raw, records + j * 20)
            if offset != loop or not nr or offset + nr > loops:
                raise ValueError("Invalid ring owner")
            if not 20 <= h <= 4000 or foot >= h or foot > 60:
                raise ValueError("Invalid roof or lower edge")
            if flags & 3 not in (1, 2) or flags & ~31 or bool(foot) != bool(flags & 8):
                raise ValueError("Invalid building flags")
            if flags & 1:
                bodies.append([])
            elif (j == first or h <= bodies[-1][-1][0] or seed != bodies[-1][-1][3]
                  or not flags & 4 or flags & 8 or flags & 16 != bodies[-1][-1][2] & 16):
                raise ValueError("Terrace lacks a matching lower level")
            maximum = max(maximum, offsets[loop + nr] - offsets[loop])
            geometry, points = [], []
            for ring in range(loop, loop + nr):
                u = end + 4 * offsets[ring]
                v = end + 4 * offsets[ring + 1]
                path = list(KNOT.iter_unpack(raw[u:v]))
                area = 0
                for a, b in zip(path, path[1:] + path[:1]):
                    if a == b:
                        raise ValueError("Duplicate corner")
                    area += a[0] * b[1] - a[1] * b[0]
                if not area or (area > 0 and not geometry):
                    raise ValueError("Zero area or inverted first ring")
                points.extend(path)
                geometry.append([(u + x, v + y) for u, v in path])
            if tuple(bounds) != limits(points):
                raise ValueError("Incorrect solid bounds")
            corners.extend([bounds[:2], bounds[2:]])
            bodies[-1].append((h, foot, flags, seed, geometry))
            actual = max(actual, h)
            loop += nr
        if actual != peak or tuple(box) != limits(corners):
            raise ValueError("Tile culling bounds miss geometry")
        cursor += num
    if (len(bodies), cursor, loop, maximum) != (count, n, loops, largest) or maximum > 640:
        raise ValueError("Wrong building totals or intersection buffer exceeded")
    return bodies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    la_sources.selector(parser)
    parser.add_argument("--sources", type=Path)
    args = parser.parse_args()
    edition = {la_sources.CIVIC: CITY, la_sources.ECHO: PARK, la_sources.SOUTH: SOUTH}[args.district]
    bodies = decode(verified(args.path, edition), edition)
    print(args.path.name, "levels per building", sorted(Counter(map(len, bodies)).items()))
    if args.sources:
        if __package__:
            from .la_registration import registration
        else:
            from la_registration import registration
        registration(args.sources, bodies, args.district)


if __name__ == "__main__":
    main()
