"""Prepare LA Civic Center or Echo Park as tile-indexed LAB1 geometry."""
import argparse
from collections import Counter
import gzip
import hashlib
import io
from pathlib import Path
import struct

import numpy as np
import shapely as sh

if __package__:
    from . import la_profiles, la_sources
else:
    import la_profiles
    import la_sources

CENTER = (la_sources.EAST, la_sources.NORTH)
PARK = (383788, 3771064)
HALL = 2231107
STATION = 2054672
BOATHOUSE = 2009969


def repeated(shapes, attrs):
    """Resolve a duplicate only when two county generations agree in plan."""
    left, right = sh.STRtree(shapes).query(shapes, predicate="intersects")
    valid = left < right
    i, j = left[valid], right[valid]
    overlap = sh.area(sh.intersection(shapes[i], shapes[j]))
    excluded = set()
    for a, b in zip(i[overlap > 1], j[overlap > 1]):
        before, after = sorted((a, b), key=lambda k: int(attrs[k]["DATE_"]))
        both = shapes[a].intersection(shapes[b]).area
        if (attrs[before]["DATE_"] == attrs[after]["DATE_"]
                or both < max(shapes[a].area, shapes[b].area) * .95):
            raise ValueError("Review overlapping County buildings")
        excluded.add(before)
    return excluded


def profiles(attrs, shapes, h, base, points, offsets):
    excluded = repeated(shapes, attrs)
    counts = Counter()
    blocks = {}
    for i, a in enumerate(attrs):
        shape = sh.set_precision(shapes[i], 1 / 256)
        key = a["OBJECTID"]
        if key == STATION:
            counts["reserved for Angels Flight"] += 1
        elif key == BOATHOUSE:
            counts["reserved for the Echo Park boathouse"] += 1
        elif i in excluded:
            counts["earlier duplicate"] += 1
        elif h[i] < 2:
            counts["below 2 m"] += 1
        elif shape.area < 15:
            counts["below 15 m2"] += 1
        else:
            rows = points[offsets[i]:offsets[i + 1]]
            block = la_profiles.fit(shape, h[i], base[i], rows)
            counts[block.status] += 1
            if block.levels:
                blocks[key] = block
    print("Building decisions", sorted(counts.items()))
    return blocks


def owner(x, y, center):
    dx = x + CENTER[0] - center[0]
    dy = y + CENTER[1] - center[1]
    return min(15, max(0, int(dx // 250) + 8)) + 16 * min(15, max(0, int(dy // 250) + 8))


def tile_origin(index, center):
    return np.array(center) - CENTER + [250 * (index % 16) - 1875,
                                        250 * (index // 16) - 1875]


def rings(shape, origin):
    """Q4 local to the owning tile, with explicit holes and implicit close."""
    wire = sh.normalize(sh.set_precision(shape, 1 / 16))
    if wire.is_empty or not wire.is_valid:
        raise ValueError("Degenerate Q4 district geometry")
    for p in sh.get_parts(wire):
        for ring in sh.get_rings(p):
            xy = np.rint((sh.get_coordinates(ring)[:-1] - origin) * 16)
            if len(xy) < 3 or np.max(abs(xy)) > 32767:
                raise ValueError("Invalid tile coordinates")
            yield xy.astype("<i2")


def extent(xy):
    return (*xy.min(axis=0), *xy.max(axis=0))


def pack(blocks, center=CENTER):
    """No source IDs survive. A coordinate seed keeps all levels coherent."""
    directory, solids, knots = bytearray(), bytearray(), bytearray()
    first_vertex = []
    tiles = [[] for _ in range(256)]
    maximum = 0
    for key, block in sorted(blocks.items()):
        centroid = sh.set_precision(block.footprint, 0.).centroid
        x, y = centroid.x, centroid.y
        seed = (round(x * 16) * 15731 ^ round(y * 16) * 789221) & 65535
        tile = owner(x, y, center)
        flags = (4 if block.status != "county" else 0) | (8 if block.clearance else 0)
        if key == HALL:
            flags |= 16
        for j, (height, shape) in enumerate(block.levels):
            tiles[tile].append((height, block.clearance, flags | (2 if j else 1), seed, shape))
    for i, records in enumerate(tiles):
        origin = tile_origin(i, center)
        start = len(solids) // 20
        bounds, peak = [], 0
        for height, clearance, flags, seed, shape in records:
            first = len(first_vertex)
            parts = list(rings(shape, origin))
            xy = np.concatenate(parts)
            maximum = max(maximum, len(xy))
            peak = max(peak, height)
            bounds.extend((xy.min(axis=0), xy.max(axis=0)))
            for part in parts:
                first_vertex.append(len(knots) // 4)
                knots.extend(part.tobytes())
            solids.extend(struct.pack("<IHHBBH4h", first, len(parts), height,
                                      clearance, flags, seed, *extent(xy)))
        box = extent(np.array(bounds)) if bounds else (0, 0, 0, 0)
        directory.extend(struct.pack("<IHH4h", start, len(records), peak, *box))
    count = len(first_vertex)
    first_vertex.append(len(knots) // 4)
    data = directory + solids + np.asarray(first_vertex, dtype="<u4").tobytes() + knots
    header = struct.pack("<4s15I", b"LAB1", len(data) + 64, 32611, *CENTER,
                         *center, 2000, 250, 16, 10, len(blocks),
                         len(solids) // 20, count, len(knots) // 4, maximum)
    print("LAB1 header", struct.unpack("<4s15I", header))
    return header + data


def compressed(raw):
    payload = io.BytesIO()
    with gzip.GzipFile(fileobj=payload, mode="wb", filename="", compresslevel=6,
                       mtime=0) as stream:
        stream.write(raw)
    return payload.getvalue()


def write_pack(path, raw):
    for dest, payload in ((path, raw), (path.with_suffix(".bin.gz"), compressed(raw))):
        with dest.open("xb") as output:
            output.write(payload)
        print(dest.name, len(payload), hashlib.sha256(payload).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--echo-park", action="store_true")
    args = parser.parse_args()
    data = la_sources.buildings(args.sources, args.echo_park)
    points, offsets = la_sources.measurements(args.sources, *data[1:], park=args.echo_park)
    print("Interior 3DEP returns", len(points), "over", np.count_nonzero(np.diff(offsets)), "outlines")
    district = profiles(*data, points, offsets)
    args.output.mkdir(parents=True, exist_ok=True)
    name = "la-echo-buildings.bin" if args.echo_park else "la-buildings.bin"
    write_pack(args.output / name, pack(district, PARK if args.echo_park else CENTER))


if __name__ == "__main__":
    main()
