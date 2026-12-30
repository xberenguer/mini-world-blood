"""Registered motion packets and a disposable in-memory spatial index."""
from array import array
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import ceil
from pathlib import Path
import re
from struct import Struct
from typing import NamedTuple

from .census import Q

# Only the reviewed editions have these record layouts and runtime guards.
VFO = "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004"
VUC = "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af"
ACCESS = "0a1d7b7b8c2c317c802de29dfeafc9a84c8e667f5d6ad37913db275e5b6fdf62"
VISIT = "e97d7eaeefcc3fdb0b2dd047d3fdf3f18c24bc8b84a79b0d14dbcabb291058d0"
HEADER = Struct("<4s23I")
REGION = Struct("<IIIIIHHHBBI")
CITY = Struct("<4i6I2H2BH")
POINT = Struct("<iiIHH")
CELL = 32 * Q


def checked(path, digest, limit):
    with Path(path).open("rb") as source:
        data = source.read(limit + 1)
    if len(data) > limit or sha256(data).hexdigest() != digest:
        raise ValueError(f"unreviewed input {Path(path).name}")
    return data


class Route(NamedTuple):
    first: int
    count: int
    key: int
    rank: int
    streams: int
    flags: int
    week: int


class Pack:
    def __init__(self, path, regional):
        self.regional = regional
        self.data = checked(path, VFO if regional else VUC, 11 << 20 if regional else 400000)
        self.header = HEADER.unpack_from(self.data)
        self.count = self.header[18] // REGION.size if regional else self.header[2]
        self.path = lru_cache(maxsize=96)(self._path)

    def route(self, rid):
        if not 0 <= rid < self.count:
            raise ValueError("unknown packet route")
        h = self.header
        if self.regional:
            fields = REGION.unpack_from(self.data, h[11] + rid * REGION.size)
            p, _, _, _, key, n, _, week, streams, rank, flags = fields
            return Route(h[12] + POINT.size*p, n, key, rank, streams, flags, h[15] + 336*week)
        fields = CITY.unpack_from(self.data, HEADER.size + rid * CITY.size)
        p, _, week, key, _, _, n, _, streams, rank, _ = fields[4:]
        return Route(p, n, key, rank, streams, 0, week)

    def _path(self, rid):
        r = self.route(rid)
        end = r.first + POINT.size*r.count
        return tuple(POINT.iter_unpack(memoryview(self.data)[r.first:end]))

    def scheduled(self, rid):
        r = self.route(rid)
        end = r.week + 336 * (r.streams if r.flags & 2 else 1)
        return any(self.data[r.week:end])


def registrations(directory, pack):
    """Check the renderer exclusions against this packet. Never execute source."""
    access = checked(directory / "rimaccess.blood", ACCESS, 65536).decode()
    visit = checked(directory / "rimvisit.blood", VISIT, 65536).decode()
    inactive = {int(i): int(k) for i, k in re.findall(r"(\d+)=>key==(\d+)", access)}
    visits = {int(i) for i in re.findall(r"const KNIGHT_(?:OUT|BACK):u64=(\d+)", visit)}
    if len(inactive) != 10 or len(visits) != 2 or visits.intersection(inactive):
        raise ValueError("unrecognized runtime registration")
    for i, key in inactive.items():
        if pack.route(i).flags != 8 or pack.route(i).key != key:
            raise ValueError("runtime exclusion has no matching direction")
    if any(pack.route(i).flags != 8 for i in visits):
        raise ValueError("visit profile mismatch")
    return frozenset(inactive), frozenset(visits)


def cells(a, b, pad):
    x0, x1 = sorted((a[0], b[0]))
    y0, y1 = sorted((a[1], b[1]))
    for y in range((y0-pad)//CELL, (y1+pad)//CELL + 1):
        for x in range((x0-pad)//CELL, (x1+pad)//CELL + 1):
            yield x, y


class Index:
    """The two packs have separate zero-based route number spaces."""

    def __init__(self, vfo, vuc):
        self.vfo, self.vuc = vfo, vuc
        self.grid = defaultdict(lambda: array("I"))
        for offset, pack in ((0, vfo), (vfo.count, vuc)):
            for rid in range(pack.count):
                points = pack.path(rid)
                if len(points) > 65537 or offset + rid >= 65536:
                    raise ValueError("index token overflow")
                for i, (a, b) in enumerate(zip(points, points[1:])):
                    if a[:2] == b[:2]:
                        continue
                    token = ((offset + rid) << 16) | i
                    for cell in cells(a, b, 0):
                        self.grid[cell].append(token)

    def query(self, a, b, radius):
        # Both rows of the local projection have norm below 0.39 samples/m.
        found = set()
        for cell in cells(a, b, ceil(Q * .39 * radius)):
            found.update(self.grid.get(cell, ()))
        for token in sorted(found):
            rid, i = divmod(token, 65536)
            if rid < self.vfo.count:
                pack = self.vfo
            else:
                rid -= self.vfo.count
                pack = self.vuc
            path = pack.path(rid)
            yield pack, rid, i, path[i], path[i+1]

    def knots(self, point):
        """Exact endpoint occurrences only, including repeated coordinates."""
        for pack, rid, i, a, b in self.query(point, point, 0):
            if pack.regional:
                if a[:2] == point:
                    yield rid, i
                if b[:2] == point:
                    yield rid, i + 1
