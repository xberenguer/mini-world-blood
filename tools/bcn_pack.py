"""Compile Barcelona public geographic observations for the Blood city renderer.

Only numeric survey fields leave the reader. The reference files are from
Volta's LDN1 export, with coordinates relative to Placa de Catalunya.
"""
import base64
import json
from pathlib import Path
import struct

import numpy as np


REVISION = "d78d07af602aa2295417fef90162f32a3bea2702"
TYPES = {"uint8": "u1", "int8": "i1", "uint16": "<u2", "int16": "<i2",
         "uint32": "<u4", "int32": "<i4", "float32": "<f4"}


def read_ldn(path):
    """Read one bounded LDN1 record into a header and flat NumPy views."""
    path = Path(path)
    if path.is_symlink() or not 32 <= path.stat().st_size <= 8 * 1024**2:
        raise ValueError("invalid cell size or link")
    wrapped = json.loads(path.read_bytes())
    if not isinstance(wrapped, list) or len(wrapped) != 1 or not isinstance(wrapped[0], str):
        raise ValueError("invalid cell envelope")
    raw = base64.b64decode(wrapped[0], validate=True)
    if len(raw) < 12 or raw[:4] != b"LDN1":
        raise ValueError("invalid cell header")
    offset = 8 + struct.unpack_from("<I", raw, 4)[0]
    if not 10 <= offset <= len(raw) or offset % 8:
        raise ValueError("invalid header size")
    head = json.loads(raw[8:offset])
    arrays = {}
    end = 0
    for name, (kind, start, count) in head["sections"].items():
        if kind not in TYPES or type(start) is not int or type(count) is not int:
            raise ValueError("unknown survey field")
        dtype = np.dtype(TYPES[kind])
        if start != (end + 3) & ~3 or count < 0 or count > (len(raw)-offset-start)//dtype.itemsize:
            raise ValueError("overlapping or truncated survey fields")
        arrays[name] = np.frombuffer(raw, dtype=dtype, offset=offset+start, count=count)
        end = start + count*dtype.itemsize
    if not 0 <= len(raw)-offset-end <= 3:
        raise ValueError("unexpected trailing bytes")
    return head, arrays


# Tiles own a whole part, including holes and metre-accurate extents. Clipped
# duplicates in neighbouring survey cells never become extra buildings.
class Tile:
    def __init__(self, e, n):
        self.e = e
        self.n = n
        self.bounds = [e, n, e + 2560, n + 2560]
        self.homes = bytearray()
        self.streets = bytearray()
        self.points = bytearray()

    def coordinate(self, e, n):
        return struct.pack("<HH", e-self.e+32768, n-self.n+32768)

    def path(self, points, target):
        target.extend(b"".join(self.coordinate(e, n) for e, n in points))


def metric(a):
    # Volta stores east and SOUTH from the Catalonia Square origin.
    return np.rint(a.reshape(-1, 2) * [10., -10.]).astype(np.int32).tolist()


def geometry(data_dir):
    tiles = {}
    counts = [0] * 6
    owners = set()

    def tile(e, n):
        key = e//2560*2560, n//2560*2560
        if key not in tiles:
            tiles[key] = Tile(*key)
        return tiles[key]

    def span(points):
        east, north = zip(*points)
        a, b, c, d = min(east), min(north), max(east), max(north)
        t = tile((a+c)//2, (b+d)//2)
        l, s, r, m = t.bounds
        t.bounds = min(a, l), min(b, s), max(c, r), max(d, m)
        return t, a, b, c, d

    for path in sorted((data_dir / "cells").glob("*.json")):
        if path.name.endswith(".street.json"):
            continue
        h, fields = read_ldn(path)
        a = {k: fields[k].tolist() for k in ("ring.at", "rings", "gid", "h", "mh", "year", "use")}
        xy = metric(fields["ring.xy"])
        counts[0] += 1
        for i in range(h["own"]):
            gid = a["gid"][i]
            if gid in owners:
                raise ValueError("duplicate survey owner")
            owners.add(gid)
            first, last = a["rings"][i:i+2]
            at = a["ring.at"][first:last+1]
            lengths = [y-x for x, y in zip(at, at[1:])]
            points = xy[at[0]:at[-1]]
            if not 1 <= len(lengths) <= 31 or not 3 <= min(lengths) or len(points) > 238:
                raise ValueError("invalid footprint")
            t, e1, n1, e2, n2 = span(points)
            t.homes.extend(t.coordinate(e1, n1) + t.coordinate(e2, n2))
            t.homes.extend(struct.pack("<HHHHIBB", round(10*a["h"][i]), round(10*a["mh"][i]),
                                       a["year"][i], a["use"][i], gid, len(lengths), len(points)))
            t.homes.extend(bytes(lengths))
            t.path(points, t.homes)
            counts[1] += 1
            counts[2] += len(lengths)
            counts[3] += len(points)
        points = fields["pts"].reshape(-1, 6)
        for kind, x, z, angle, _, species in points[np.isin(points[:, 0], [0, 1, 6, 8])].tolist():
            e, n = round(x*10), round(-z*10)
            t = tile(e, n)
            entry = int(species) if kind == 0 else round(angle*128/np.pi) % 256
            t.points.extend(t.coordinate(e, n) + bytes([int(kind), entry]))
            counts[5] += 1

    _, a = read_ldn(data_dir / "streets.json")
    xy = metric(a["edge.xy"])
    at = a["edge.at"].tolist()
    for i, edge in enumerate(a["edges"].reshape(-1, 8).tolist()):
        points = xy[at[i]:at[i+1]]
        layer = int(a["layer"][i])
        if not 2 <= len(points) <= 212 or not -8 <= layer <= 7:
            raise ValueError("invalid street")
        t = span(points)[0]
        t.streets.extend(struct.pack("<HBB", edge[5], (layer+8)*16+edge[3], len(points)))
        t.path(points, t.streets)
        counts[4] += 1

    if counts != [593, 131672, 159137, 1273864, 28144, 418678] or owners != set(range(131672)):
        raise ValueError(f"incomplete Barcelona survey {counts}")
    table = bytearray()
    content = bytearray()
    at = 64 + 40*len(tiles)
    for key in sorted(tiles):
        t = tiles[key]
        road = at+len(t.homes)
        point = road+len(t.streets)
        end = point+len(t.points)
        table.extend(struct.pack("<6i4I", *key, *t.bounds, at, road, point, end))
        content.extend(t.homes + t.streets + t.points)
        at = end
    return len(tiles), counts, table + content


def assemble(items, land, bus):
    n, counts, content = items
    if len(land) != 2209 * 1953 * 6:
        raise ValueError("invalid Barcelona terrain")
    start = 64 + len(content)
    stop = start + len(land)
    header = struct.pack("<4s15I", b"BCN1", stop+len(bus), n, start, stop, *counts, 0, 0, 0, 0, 0)
    return header + content + land + bus



def build(directory, target):
    from hashlib import sha256

    from bcn_terrain import terrain
    from bcn_transit import transit

    data = Path(directory) / "public/data"
    target = Path(target)
    if target.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("write the compiled pack outside the checkout")
    road = data / "streets.json"
    if road.is_symlink() or road.stat().st_size != 4606316 or sha256(road.read_bytes()).hexdigest() != (
            "89924f91ef51d5827f3013c0e07a1c595f61576e48f1df696d504773598f6847"):
        raise ValueError("different street edition")
    land = terrain(data).tobytes()
    raw = assemble(geometry(data), land, transit(data))
    pin = sha256(raw).hexdigest()
    if pin != "dd3d313d7288dec8fbbac37460a2e615e88f1800cfac75c3edcce9f43ae7a454":
        raise ValueError(f"unexpected Barcelona build {pin}")
    with target.open("xb") as out:
        out.write(raw)
    print(target.name, len(raw), pin)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    build(args.directory, args.target)
