"""Register Census I-15 north and I-10 east on the published TRS1 grid."""
import argparse
from itertools import pairwise
import math
from pathlib import Path
import struct

import numpy as np
import shapefile

if __package__:
    from . import trip_grid as grid, trip_streets as streets
else:
    import trip_grid as grid
    import trip_streets as streets

# FIPS, LINEARID, first and last source vertices inclusive, signed travel order.
# Nevada is digitised from NE to SW. Only join at identical county endpoints.
SOURCES = (
    ("06071", 1104747998929, 49, 2825),
    ("32003", 1104257608089, 2078, 1599),
    ("06037", 11015922199899, 45, 629),
    ("06071", 11015922199900, 0, 186),
)
# Stage, vertices, TRS1 links, length, traffic limits and lane-evidence gaps (mm).
AXES = (
    (2, 3256, 4156, 357860331, 133494, 315069035, 22125000, 22995000),
    (4, 771, 907, 62363203, 60992056, 62093782, 34410000, 36120000),
)
EDITION = (98712, "51816881557f0e04d6271df279627398b8ee37e7cd1438959a87ff83e12472d9", 0xa240f008)
VERTEX, PIECE, TILE, STAMP = 256, 64688, 84940, 95068


def source_points(folder):
    lines = {}
    for county, digest in streets.COUNTIES.items():
        source = folder / f"tl_2026_{county}_roads.zip"
        grid.check(source, digest)
        wanted = {str(k): i for i, (c, k, _, _) in enumerate(SOURCES) if c == county}
        with shapefile.Reader(str(source)) as reader:
            for row in reader.iterRecords(fields=["LINEARID", "MTFCC", "FULLNAME"]):
                if row.LINEARID not in wanted:
                    continue
                index = wanted[row.LINEARID]
                _, _, first, last = SOURCES[index]
                name = "I- 15" if index < 2 else "I- 10"
                shape = reader.shape(row.oid)
                if (index in lines or row.MTFCC != "S1100" or row.FULLNAME != name
                        or len(shape.parts) != 1):
                    raise ValueError(f"unexpected Census feature {row.LINEARID}")
                step = 1 if first < last else -1
                lines[index] = [(shape.points[i], index << 16 | i)
                                for i in range(first, last + step, step)]
    if len(lines) != len(SOURCES):
        raise ValueError("missing opposing carriageway")
    for i in (0, 2):
        if lines[i][-1][0] != lines[i+1][0][0]:
            raise ValueError("disconnected county join")
        coords, labels = zip(*(lines[i] + lines[i+1][1:]))
        yield list(zip(*streets.TRANSFORM.transform(*zip(*coords)))), labels


def pavement(drive):
    ids, xy = grid.extent(drive / "i15-route.bin")
    path = drive / "i15-streets.bin"
    grid.check(path, streets.EDITION[1], streets.EDITION[0])
    data = path.read_bytes()
    if ids.tobytes() != data[64:grid.BASE]:
        raise ValueError("tile coverage differs from published TRS1")
    offsets = np.frombuffer(data, "<u4", len(xy)+1, grid.BASE).tolist()
    start = grid.BASE + len(offsets)*4
    records = {}
    for tile, (first, past) in enumerate(pairwise(offsets), 1):
        for i in range(first, past):
            x, y, u, v = streets.RECORD.unpack_from(data, start + 8*i)
            if x >> 13 == 4:
                records[tile, x & 8191, y, u, v] = i
    return ids, xy, records


def register(points, survey):
    """Cover every source chord exactly, even if a TRS1 split reverses in storage."""
    ids, xy, records = survey
    dm = [(round((x-grid.WEST)*10), round((y-grid.SOUTH)*10)) for x, y in points]
    for chord, (a, b) in enumerate(pairwise(dm)):
        pin = a
        for tile, piece in streets.parts(*a, *b, ids):
            key = records.get((tile, *piece))
            if key is None:
                raise ValueError(f"missing TRS1 pavement at chord {chord}, tile {tile}")
            x, y = xy[tile-1]
            east, north = 10*(int(x)-grid.WEST), 10*(int(y)-grid.SOUTH)
            p = (east+piece[0], north+piece[1])
            q = (east+piece[2], north+piece[3])
            if pin != p and pin != q:
                raise ValueError(f"broken tile join on TRS1 street {key}")
            reverse = pin == q
            pin = p if reverse else q
            yield key | reverse << 18 | chord << 19, tile
        if pin != b or a == b:
            raise ValueError(f"incomplete opposing chord {chord}")


def encode(folder, drive):
    survey = pavement(drive)
    data = bytearray(EDITION[0])
    route_crc = grid.crc32c((drive / "i15-route.bin").read_bytes())
    struct.pack_into("<4s22I4x4Q", data, 0, b"OPP2", len(data), 32611, 1000,
                     grid.WEST, grid.SOUTH, route_crc, streets.EDITION[2],
                     128, 2, 64, VERTEX, 4027, 16, PIECE, 5063, 4,
                     TILE, 5063, 2, STAMP, 5, 32, *(s[1] for s in SOURCES))
    vertex = piece = 0
    used = set()
    for axis, (points, labels) in enumerate(source_points(folder)):
        stage, count, links, length, *limits = AXES[axis]
        if len(points) != count:
            raise ValueError("wrong source extent")
        metre = 0.0
        for j, (x, y) in enumerate(points):
            if j:
                metre += math.dist(points[j-1], points[j])
            struct.pack_into("<4I", data, VERTEX + 16*(vertex+j), round(metre*1000),
                             round((x-grid.WEST)*1000), round((y-grid.SOUTH)*1000), labels[j])
        matches = list(register(points, survey))
        if len(matches) != links or round(metre*1000) != length:
            raise ValueError(f"wrong registration or stationing on stage {stage}")
        struct.pack_into("<6I20x4I", data, 128 + 64*axis, stage, vertex, count,
                         piece, links, length, *limits)
        for ref, tile in matches:
            key = ref & 262143
            if key in used:
                raise ValueError(f"reused TRS1 pavement {key}")
            used.add(key)
            struct.pack_into("<I", data, PIECE + 4*piece, ref)
            struct.pack_into("<H", data, TILE + 2*piece, tile)
            piece += 1
        vertex += count
    pins = [grid.ROUTE, streets.EDITION[1], *streets.COUNTIES.values()]
    data[STAMP:STAMP+32*len(pins)] = bytes.fromhex("".join(pins))
    return bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="2026 Census All Roads ZIP directory")
    parser.add_argument("drive", type=Path, help="published i15-route.bin and i15-streets.bin directory")
    parser.add_argument("output", type=Path, help="new opposite.bin (refuses overwrite)")
    args = parser.parse_args()
    grid.finish(args.output, encode(args.folder, args.drive), EDITION)


if __name__ == "__main__":
    main()
