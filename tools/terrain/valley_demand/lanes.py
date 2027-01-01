"""Attribute the pinned VLF1 to directional lane paths and OSM subtypes.

The registered packet stores a maximum rank per path. Only the beginning
of a low-rank path is assigned a finer type. Never infer access, direction
or a new connection from this match. © OpenStreetMap contributors, ODbL.
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from itertools import pairwise
from math import hypot
from zoneinfo import ZoneInfo

import numpy as np

from ..roadgaps.queues import Flow, ground
from .inputs import ROOT, SRC

# The original road and station solvers use sibling imports.
sys.path.insert(0, str(ROOT / "tools"))
try:
    import outer_network as net
    import station_fit as fit
    # station_fit shares this short-lived sibling import context.
finally:
    sys.path.pop(0)

__all__ = [
    "FlowDay",
    "attend",
    "expected",
    "first_class",
    "fit",
    "ground",
    "midnight",
    "net",
    "seed",
]
PER = 120000
MILE = 1609.344
DAY = 86400000
ZONE = ZoneInfo("America/Los_Angeles")
RANK = (
    "none",
    "local",
    "link",
    "tertiary",
    "secondary",
    "primary",
    "trunk",
    "motorway",
)


def seed(t, lane):
    # cars.blood auto_seed, including 32-bit wrap.
    z = np.asarray(t, dtype="u4") * np.uint32(2654435761) + np.asarray(
        lane, dtype="u4"
    ) * np.uint32(793317991)
    z ^= z >> 16
    z *= np.uint32(2246822519)
    z ^= z >> 13
    return z % np.uint32(1000000)


def midnight(d):
    return int(datetime(d.year, d.month, d.day, tzinfo=ZONE).timestamp()) * 1000


def attend(cycle, local):
    mins = (cycle * 2 - 480) % 1440
    wd = ((cycle * 2 - 480) // 1440 + 4) % 7
    h = mins // 60
    f = mins % 60
    q = CURVES[((wd == 0) | (wd == 6)).astype("i4"), h]
    p = CURVES[((wd == 0) | (wd == 6)).astype("i4"), h + 1]
    raw = (q * (60 - f) + p * f) // 60
    return np.where(local & (mins < 360), raw * 69 // 100, raw)


def profiles():
    text = (SRC / "valleyflow.blood").read_text()

    def read(key):
        pattern = r"let\s+" + key + r"\s*=\s*\[([^\]]+)\]"
        raw = re.search(pattern, text)[1].replace("i32", "")
        return [int(x.strip()) for x in raw.split(",") if x.strip()]

    result = np.array([read("ordinary"), read("weekend")], dtype="i4")
    assert result.shape == (2, 25) and np.all(result[:, 0] == result[:, -1])
    return result


CURVES = profiles()


def expected():
    # Expected successes per slot in a calendar-typical week, not one observed day.
    week = midnight(date(2027, 1, 4)) // PER + np.arange(720 * 7)
    return np.array([attend(week, i).sum() / 7000 for i in [False, True]])


class FlowDay:
    def __init__(self, packet):
        self.f = Flow(packet)
        r = self.f.r
        self.r = r
        self.first = np.flatnonzero(np.r_[True, np.diff(r["f6"]) != 0])
        self.li = r["f6"] - 1
        self.rank = r["f4"][self.first]
        self.cnt = r["f3"].astype("i4")
        self.n = self.cnt[self.first]
        self.start = r["f5"]
        self.fslot = self.f.s
        self.pt = r["f1"]
        self.lanes = len(self.first)
        assert self.lanes == 171095 and len(r) == 214044
        assert np.array_equal(self.li[self.first], np.arange(self.lanes))
        assert np.all(self.n[self.li] == self.cnt) and np.all(
            self.rank[self.li] == r["f4"]
        )
        assert (
            np.all(self.fslot[self.start, 0] == 0)
            and self.cnt.sum() == len(self.fslot) == 1736301
        )
        assert self.n.sum() == 1101857
        delta = np.diff(self.f.p[:, :2], axis=0)
        length = abs(ground(*delta.T))
        length[self.f.p[1:, 2] == 0] = 0
        self.mm = np.floor(np.add.reduceat(length, self.pt) * 1000 + 0.5).astype("i8")
        self.mi = self.mm / 1609344.0
        self.lane_mi = self.sum(self.mi)
        self.lane_load = expected()[(self.rank == 1).astype(int)] * self.n
        self.expected_miles = self.lane_load * self.lane_mi
        self.v6_active = (
            self.sum(np.add.reduceat(self.fslot[:, 1], self.start))
            * self.lane_load
            / self.n
            / DAY
        )
        self.cls = np.array([RANK[i] for i in self.rank], dtype="U28")
        self.conflict = np.zeros(self.lanes, dtype=bool)

    def sum(self, v):
        return np.add.reduceat(
            v,
            self.first,
            dtype=np.int64 if np.issubdtype(v.dtype, np.integer) else np.float64,
        )


CLASSES = [
    "unknown",
    "residential",
    "unclassified",
    "living_street",
    "service",
    "aisle",
    "alley",
    "tertiary_link",
    "secondary_link",
    "primary_link",
    "trunk_link",
    "motorway_link",
]


def first_class(flow, files):
    with files["passages"].open() as f:
        public = {
            int(r["way"]) for r in csv.DictReader(f) if r["decision"] == "passage"
        }
    with files["fragments"].open() as f:
        for r in csv.DictReader(f):
            public.add(int(r["way"]))
    assert len(public) == 127101
    start = flow.pt[flow.first]
    x, y = flow.f.p[start, :2].T
    tangent = ground(*(flow.f.p[start + 1, :2] - flow.f.p[start, :2]).T)
    end = np.r_[flow.pt[flow.first[1:]], len(flow.f.p)] - 1
    tail = defaultdict(list)
    rx, ry = flow.f.p[end, :2].T
    endvec = ground(*(flow.f.p[end, :2] - flow.f.p[end - 1, :2]).T)
    far = np.zeros(flow.lanes, "i8")
    far_conflict = np.zeros(flow.lanes, dtype=bool)
    side = defaultdict(list)
    for i in np.flatnonzero(flow.rank <= 2):
        side[int(x[i]), int(y[i])].append(i)
        if flow.rank[i] == 1:
            tail[int(rx[i]), int(ry[i])].append(i)
    match = np.zeros(flow.lanes, "u1")
    edges = np.zeros(flow.lanes, "i8")
    ways = np.zeros(flow.lanes, "i8")
    degree = Counter()
    with files["ways"].open("rb") as f:
        for line in f:
            if int(line[1 : line.index(b",")]) not in public:
                continue
            wid, _mask, _rank, t, path = json.loads(line)
            # Dead-end proxy uses degree on admitted survey ways, never
            # an access override. Count both ends of every centreline chord.
            for node, _, _ in path:
                degree[node] += 2
            degree[path[0][0]] -= 1
            degree[path[-1][0]] -= 1
            h = t["highway"]
            if h not in CLASSES:
                continue
            rank = 2 if h.endswith("_link") else 1
            if h == "service" and t.get("service") in ("parking_aisle", "alley"):
                h = "aisle" if t["service"] == "parking_aisle" else "alley"
                t["service"] = "local_access"
            code = CLASSES.index(h)
            dirs = net.directions(t)
            for sign in dirs:
                offsets = net.lanes(t, sign, len(dirs) == 1, rank)[1]
                if not offsets:
                    continue
                p = path if sign > 0 else path[::-1]
                for (node, a, b), (last_node, u, v) in pairwise(p):
                    dx, dy = u - a, v - b
                    if not (dx or dy):
                        continue
                    e = 0.195327 * dx - 0.267761 * dy
                    n = -0.186376 * dx - 0.277079 * dy
                    length = hypot(e, n)
                    e /= length
                    n /= length
                    for offset in offsets:
                        key = (
                            a + round((0.277079 * n + 0.267761 * e) * 6.4 * offset),
                            b + round((0.195327 * e - 0.186376 * n) * 6.4 * offset),
                        )
                        if rank == 1:
                            for i in tail.get((key[0] - a + u, key[1] - b + v), ()):
                                z = endvec[i]
                                if z.real * e + z.imag * n < 0.94 * abs(z):
                                    continue
                                if far[i] and far[i] != last_node:
                                    far_conflict[i] = True
                                far[i] = last_node
                        for i in side.get(key, ()):
                            if flow.rank[i] != rank:
                                continue
                            z = tangent[i]
                            if z.real * e + z.imag * n < 0.94 * abs(z):
                                continue
                            if match[i] and (match[i] != code or edges[i] != node):
                                flow.conflict[i] = True
                            match[i] = code
                            edges[i] = node
                            ways[i] = wid * sign
    match[flow.conflict] = 0
    # Degree one in admitted geometry at either end, not evidence of no driveways.
    flow.dead = np.fromiter(
        (bool(m) and degree[v] == 1 for v, m in zip(edges, match)),
        bool,
        count=flow.lanes,
    )
    terminal_end = (
        np.fromiter((v != 0 and degree[v] == 1 for v in far), bool, count=flow.lanes)
        & ~far_conflict
    )
    flow.dead |= terminal_end
    flow.ways = ways
    for i, h in enumerate(CLASSES[1:], 1):
        flow.cls[match == i] = h
    if ((flow.rank == 1) & (match > 0)).sum() != 158106 or (
        (flow.rank == 2) & (match > 0)
    ).sum() != 4325:
        raise ValueError("Unexpected origin classification")
    return flow.cls
