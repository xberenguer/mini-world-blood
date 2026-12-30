"""Check a local BCN1/BCT1 export and all dispatch phases without rendering.

Example: python3 tools/bcn_traffic_check.py /path/to/barcelona.bin --step-ms 50
No data are downloaded, modified or copied into the source tree.
"""

import argparse
from hashlib import sha256
from pathlib import Path
import struct

import numpy as np


def section(path):
    with path.open("rb") as fh:
        header = fh.read(52)
        if header[:4] == b"BCT1":
            fh.seek(0)
        elif len(header) == 52 and header[:4] == b"BCN1":
            start, end = struct.unpack_from("<II", header, 44)
            if start != struct.unpack_from("<I", header, 16)[0]+950 or end-start != 380364:
                raise ValueError("wrong traffic offsets")
            fh.seek(start)
        else:
            raise ValueError("expected a BCN1 pack or raw BCT1 section")
        data = fh.read(380364)
    if sha256(data).hexdigest() != "860c5399f1814e4506db956478d6edb1f6dbbe9b3d5c921dc101d4c340318e3b":
        raise ValueError("unrecognized traffic section")
    return data


class Survey:
    """Vectorized independent evaluation of each imported cubic segment."""

    def __init__(self, data):
        _, count, size, period = struct.unpack_from("<4s3I", data)
        if (count, size, period) != (1301, 42990, 60):
            raise ValueError("wrong BCT1 envelope")
        period *= 1000
        knots = np.frombuffer(data, dtype="<u8", offset=16+28*count, count=size)
        xy = np.column_stack((knots & 262143, (knots >> 18) & 262143))
        self.p = (xy.astype(np.float64)-131072)*0.1
        self.v = (knots >> 56).astype(np.float64)*0.1
        self.time = ((knots >> 36) & 1048575).astype(np.int64)*10
        trips = []
        last = 0
        held = 0
        for route in range(count):
            row = struct.unpack_from("<4HIII8B", data, 16+28*route)
            a, b, end = row[4:7]
            segment = slice(a, b)
            if a != last or b <= a+1 or self.time[a] or end*10 != self.time[b-1]:
                raise ValueError("broken route index")
            delta = np.diff(self.time[segment])
            stops = (np.diff(self.p[segment], axis=0) == 0).all(axis=1)
            wrong = (self.v[a:b-1]+self.v[a+1:b] != 0) | (delta < 6000) | (delta > 14000)
            if np.any(delta <= 0) or (stops & wrong).any():
                raise ValueError("invalid station order or signal hold")
            held += int(stops.sum())
            for phase in row[8:]:
                if phase == 255:
                    break
                # Use all slots, even if the city hour would thin demand.
                for start in range(phase*1000, -end*10, -period):
                    trips.append((start, start+end*10, a, b))
            last = b
        if last != size or held != 1420:
            raise ValueError("lost a stop or knot")
        self.trips = np.array(trips)
        self.clock = self.time+np.cumsum(self.time == 0)*1000000

    def bodies(self, now):
        trip = self.trips
        start, _, first, end = trip[(trip[:, 0] <= now) & (now < trip[:, 1])].T
        tick = self.clock[first]+now-start
        j = np.searchsorted(self.clock, tick, side="right")
        i = j-1
        if (i < first).any() or (j >= end).any():
            raise ValueError("invalid pose lookup")
        delta = self.p[j]-self.p[i]
        dist = np.linalg.norm(delta, axis=1)
        duration = self.time[j]-self.time[i]
        u = (tick-self.clock[i])/duration
        v = 1.-u
        along = u*u*(3.-2.*u) + duration*0.001*u*v*(v*self.v[i]-u*self.v[j])/np.maximum(0.01, dist)
        if along.min() < -1e-5 or along.max() > 1.00001:
            raise ValueError("cubic overshoot")
        pos = self.p[i]+along[:, None]*delta
        stop = dist < 0.01
        delta[stop] = self.p[i[stop]]-self.p[i[stop]-1]
        unit = delta / np.linalg.norm(delta, axis=1)[:, None]

        # Same smoothed headings as the renderer, including both ends
        # of a repeated point at a traffic light.
        for side, gap in ((-1, along), (1, 1.-along)):
            edge = i if side < 0 else j
            weight = np.where(stop, 3. if side < 0 else 0., gap*np.maximum(4., dist))
            use = (weight < 2.) & (edge+side >= first) & (edge+side < end)
            edge = edge[use]
            near = edge+side
            dup = (self.p[near] == self.p[edge]).all(axis=1)
            near[dup] += side
            if (near < first[use]).any() or (near >= end[use]).any():
                raise ValueError("unbounded turn")
            tangent = side*(self.p[near]-self.p[edge])
            tangent /= np.linalg.norm(tangent, axis=1)[:, None]
            w = weight[use, None]*0.5
            unit[use] += (tangent-unit[use])*0.5*(1.-w*w*(3.-2.*w))
        unit /= np.linalg.norm(unit, axis=1)[:, None]
        return pos, unit


def check_bodies(pos, unit):
    # Four grids offset by half a bin guarantee that centers within
    # five metres share a bin. Resolve candidates by the separating
    # axis test on 4.50 by 1.88 m oriented bodies, including bikes.
    if not np.isfinite(unit).all() or not np.isfinite(pos).all():
        raise ValueError("nonfinite vehicle")
    bins = np.floor(pos/5.).astype(np.int64)
    cross = np.column_stack((-unit[:, 1], unit[:, 0]))
    for dx, dy in ((0, 0), (0, 1), (1, 0), (1, 1)):
        code = ((bins[:, 0]+dx)//2)*4096+(bins[:, 1]+dy)//2
        order = np.argsort(code)
        values = code[order]
        for n in range(1, len(order)):
            pair = values[:-n] == values[n:]
            if not pair.any():
                break
            a, b = order[:-n][pair], order[n:][pair]
            delta = pos[b]-pos[a]
            near = np.sum(delta*delta, axis=1) < 25.
            if not near.any():
                continue
            a, b, delta = a[near], b[near], delta[near]
            overlap = np.ones(len(a), dtype=bool)
            for axis in (unit[a], cross[a], unit[b], cross[b]):
                radius = np.zeros(len(a))
                for index in (a, b):
                    radius += 2.25*np.abs((axis*unit[index]).sum(axis=1))
                    radius += 0.94*np.abs((axis*cross[index]).sum(axis=1))
                overlap &= np.abs((axis*delta).sum(axis=1)) < radius
            if overlap.any():
                raise ValueError("vehicle envelopes overlap")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--step-ms", type=int, choices=(10, 20, 50, 100, 200), default=100)
    args = parser.parse_args()
    schedule = Survey(section(args.pack))
    total = 0
    for stamp in range(0, 60000, args.step_ms):
        p, h = schedule.bodies(stamp)
        check_bodies(p, h)
        total += len(p)
    print(f"BCT1 passed 1301 routes, 1420 stops and {total} poses sampled every {args.step_ms} ms")


if __name__ == "__main__":
    main()
