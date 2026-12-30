"""Surveyed Barcelona through routes for the shared Blood road traffic.

See docs/BARCELONA-TRAFFIC.md. Only numeric survey records are used.
An itinerary and signal hold are illustrative. None is a traffic count.
"""
from collections import defaultdict
from hashlib import sha256
import math
from pathlib import Path
import struct

import numpy as np

try:
    from .bcn_pack import read_ldn
except ImportError:
    from bcn_pack import read_ldn


STREETS = "89924f91ef51d5827f3013c0e07a1c595f61576e48f1df696d504773598f6847"


def lengths(points):
    d = np.diff(points, axis=0)
    return np.hypot(d[:, 0], d[:, 1])


def project(points, at, distance):
    return np.column_stack([np.interp(distance, at, points[:, dim]) for dim in (0, 1)])


class Links:
    """Only public ground-level carriageways, oriented along legal travel."""

    def __init__(self, directory):
        source = Path(directory) / "streets.json"
        if (source.is_symlink() or source.stat().st_size != 4606316 or
                sha256(source.read_bytes()).hexdigest() != STREETS):
            raise ValueError("unrecognized Barcelona street survey")
        _, raw = read_ldn(source)
        links = raw["edges"].reshape(-1, 8)
        nodes = raw["nodes"].reshape(-1, 2)
        self.xy = raw["edge.xy"].reshape(-1, 2) * [1.0, -1.0]
        self.at = raw["edge.at"].astype(np.int64)
        if (len(links) != 28144 or (np.diff(self.at) < 2).any() or
                not np.array_equal(self.xy[self.at[:-1]], nodes[links[:, 0]] * [1., -1.]) or
                not np.array_equal(self.xy[self.at[1:] - 1], nodes[links[:, 1]] * [1., -1.])):
            raise ValueError("street endpoints do not match the graph")
        self.edges = links.tolist()
        self.signals = defaultdict(list)
        for x, z, yaw, edge in raw["signals"].reshape(-1, 4).tolist():
            self.signals[int(edge)].append((x, -z, math.cos(yaw), -math.sin(yaw)))
        self.allowed = ((raw["layer"] == 0) & (raw["flush"] == 0) &
                        (links[:, 3] <= 5) & (links[:, 7] >= 20) &
                        (links[:, 5] >= np.where(links[:, 4] == 1, 38, 56)))

    def chains(self):
        # Every directed link can occur at most once. Prefer a through
        # movement with the same street name and rank to a turn. Exact
        # shared endpoints are mandatory, even across a small survey gap.
        starts = defaultdict(list)
        ends = defaultdict(list)
        active = []
        for i in np.flatnonzero(self.allowed).tolist():
            a, b, _, _, one, _, _, _ = self.edges[i]
            xy = self.xy[self.at[i]:self.at[i+1]]
            u = math.atan2(*(xy[1]-xy[0]))
            v = math.atan2(*(xy[-1]-xy[-2]))
            starts[a].append((i+1, u))
            ends[b].append((i+1, v))
            active.append(i+1)
            if not one:
                starts[b].append((-i-1, v+math.pi))
                ends[a].append((-i-1, u+math.pi))
                active.append(-i-1)

        follow = {}
        used = set()
        for node, before in ends.items():
            pairs = []
            for i, a in before:
                p = self.edges[abs(i)-1]
                for j, b in starts[node]:
                    q = self.edges[abs(j)-1]
                    dot = math.cos(a-b)
                    if dot < 0.83 or abs(i) == abs(j):
                        continue
                    score = dot - 0.07*abs(p[3]-q[3]) + 0.25*(p[2] == q[2] and p[2] != 0)
                    pairs.append((round(score*10000), i, j))
            for _, i, j in sorted(pairs, reverse=True):
                if i not in follow and j not in used:
                    follow[i] = j
                    used.add(j)

        seen = set()
        for start in sorted(active, key=used.__contains__):
            if start in seen or start not in follow:
                continue
            chain = []
            i = start
            while i and i not in seen:
                seen.add(i)
                chain.append(i)
                i = follow.get(i)
            yield chain

    def route(self, chain):
        # Source polylines are east and south. All geometry from this point
        # onward is east and north. Keep a right lane on two-way streets and
        # favor a through lane on wide one-way arterials.
        links = np.abs(chain)-1
        lines = []
        limits = []
        offsets = []
        ranks = []
        lights = []
        initial = 0
        for edge, sign in zip(links.tolist(), chain):
            _, _, _, rank, one, width, _, limit = self.edges[edge]
            line = self.xy[self.at[edge]:self.at[edge+1]]
            if sign < 0:
                line = line[::-1]
            for lamp in self.signals.get(edge, ()):
                lights.append((initial, initial+len(line), lamp))
            n = len(line)-1
            initial += n
            limits.extend([limit]*n)
            ranks.extend([rank]*n)
            lateral = -1.25 if one and width >= 65 else 0.0 if one else 1.48
            offsets.extend([lateral]*n)
            lines.append(line[:-1])
        xy = np.vstack([*lines, line[-1:]])
        at = np.r_[0., np.cumsum(lengths(xy))]
        if at[-1] < 195 or np.min(np.diff(at)) < 0.005:
            return
        lights_at = []
        for i, j, lamp in lights:
            start = xy[i:j-1]
            vec = xy[i+1:j] - start
            t = np.clip(np.sum((lamp[:2]-start)*vec, axis=1)/np.sum(vec*vec, axis=1), 0., 1.)
            k = np.sum((start+vec*t[:, None]-lamp[:2])**2, axis=1).argmin()
            if np.dot(vec[k], lamp[2:]) > 0:
                lights_at.append(at[i+k]+t[k]*(at[i+k+1]-at[i+k])-3.5)
        return chain, xy, at, np.array(offsets), np.array(limits), np.array(ranks), lights_at

# The central bus has its own moving timetable. Reserve the curved lane,
# including its lead-in, two bends and the exit beyond Diagonal. The
# offsets below are rounded metre versions of BCN24_AXIS.
BUS = [(-90, 64), (-96, 61), (-124, 46), (-145, 61), (-236, 154), (-120, 269),
       (-122, 281), (-132, 288), (-154, 292), (-170, 308), (-186, 327),
       (-205, 348), (-270, 419), (-377, 533), (-415, 574), (-513, 681),
       (-554, 725), (-694, 874), (-765, 951), (-779, 965), (-827, 1015),
       (-864, 1053)]

# Survey name indexes, including the through streets at Port Vell,
# Barceloneta, Icària and the Olímpic waterfront. Eligibility still
# requires a ground carriageway, never a promenade or tunnel.
COAST = frozenset((1881, 2151, 2423, 2443, 2551, 2553, 3620, 3758))
STEP = 1.4


class Lane:
    def __init__(self, source, route):
        chain, xy, at, offsets, limits, ranks, lights = route
        self.chain = chain
        self.coast = any(source.edges[abs(k)-1][2] in COAST for k in chain)
        self.nodes = at[np.cumsum([source.at[abs(i)]-source.at[abs(i)-1]-1 for i in chain])]
        s = np.arange(0, at[-1], STEP)
        k = np.searchsorted(at[1:], s)
        self.s = s
        self.limits = limits[k]
        self.ranks = ranks[k]
        self.lights = np.array(lights)
        center = project(xy, at, s)
        # A seven metre blend on each side of the transition between two surveyed carriageway
        # widths. Three-metre look-ahead rounds short polyline corners.
        shift = np.convolve(np.pad(offsets[k], 5, mode="edge"), np.ones(11)/11, mode="valid")
        u = project(xy, at, s+3.) - project(xy, at, s-3.)
        unit = u / np.maximum(0.001, np.hypot(*u.T))[:, None]
        mid = center + np.column_stack((unit[:, 1], -unit[:, 0])) * shift[:, None]
        curve = np.pad(mid, ((2, 2), (0, 0)), mode="edge")
        self.pos = (curve[:-4]+2*curve[1:-3]+3*curve[2:-2]+2*curve[3:-1]+curve[4:])/9.
        # Reject reversals, hairpins or junctions too tight for a car.
        d = np.gradient(self.pos, axis=0)
        bearing = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        self.turn = np.abs(np.gradient(bearing))/np.maximum(0.1, np.hypot(*d.T))
        self.block = (self.turn > 0.118) | (np.hypot(*d.T) < 0.61*STEP)

    def sections(self):
        good = ~self.block
        # Split only at an obstruction. Continuous trajectories may
        # cross hundreds of public links and any number of survey tiles.
        gaps = np.flatnonzero(np.diff(np.r_[False, good, False])).reshape(-1, 2)
        for a, b in gaps:
            a += 3
            b -= 3
            length = (b-a)*STEP
            if length < (135 if self.coast else 195):
                continue
            if not any((self.s[a] < self.nodes) & (self.nodes < self.s[b-1])):
                continue
            yield a, b


def obstacles(directory, lanes):
    # 512 m cells are processed one at a time. Use half-metre binary
    # occupancy of footprint exteriors and fixed tree/lamp positions.
    # No image or imported footprint is part of the traffic table.
    from PIL import Image, ImageDraw
    points = np.vstack([r.pos for r in lanes])
    flagged = np.ones(len(points), dtype=bool)
    u = np.column_stack((points[:, 0], -points[:, 1]))
    keys = np.floor(u/512).astype(np.int32)
    keys = keys[:, 0]*100+keys[:, 1]
    order = np.argsort(keys)
    ids, begin = np.unique(keys[order], return_index=True)
    ring = [(a, b) for a in range(-3, 4) for b in range(-3, 4) if a*a+b*b <= 11]
    for key, group in zip(ids, np.split(order, begin[1:])):
        cx, cz = divmod(int(key)+50, 100)
        cz -= 50
        path = Path(directory)/"cells"/f"{cx}_{cz}.json"
        if not path.is_file():
            continue
        _, part = read_ldn(path)
        base = np.array([cx, cz])*1024-8
        mask = Image.new("1", (1040, 1040))
        paint = ImageDraw.Draw(mask)
        q = np.rint(part["ring.xy"].reshape(-1, 2)*2).astype(int)-base
        floor = np.flatnonzero((part["mh"] < 2.30) & (part["h"] >= 0.25))
        for h in floor.tolist():
            i = part["rings"][h]
            start, end = part["ring.at"][i:i+2]
            if end-start >= 3:
                paint.polygon(q[start:end].ravel().tolist(), fill=1)
        kerbs = np.rint(part["kerb.xy"].reshape(-1, 2)*2).astype(int)-base
        for start, end in zip(part["kerb.at"][:-1], part["kerb.at"][1:]):
            if end-start > 1:
                paint.line(kerbs[start:end].ravel().tolist(), fill=1)
        objects = part["pts"].reshape(-1, 6)
        fixed = objects[np.isin(objects[:, 0], [0, 1, 3, 4, 5, 8]), 1:3]
        if len(fixed):
            paint.point((np.rint(fixed*2).astype(int)-base).ravel().tolist(), fill=1)
        if -3 <= cx <= 0 and -3 <= cz <= 0:
            bus = (np.array(BUS)*[2, -2]-base).ravel().tolist()
            paint.line(bus, fill=1, width=13, joint="curve")
        raster = np.asarray(mask)
        x, z = (np.rint(2*u[group]).astype(int)-base).T
        blocked = np.zeros(len(x), dtype=bool)
        for a, b in ring:
            blocked |= raster[z+b, x+a]
        flagged[group] = blocked
    index = 0
    for lane in lanes:
        lane.block |= flagged[index:index+len(lane.pos)]
        index += len(lane.pos)


# One minute is the repeat period for a set of conflict-free departures.
# Individual vehicles, colors and time-of-day demand change independently.
PERIOD = 60
ALL = (1 << PERIOD) - 1


class Drive:
    def __init__(self, lane, a, b):
        self.xy = lane.pos[a:b]
        self.coast = lane.coast
        self.rank = int(np.median(lane.ranks[a:b]))
        self.tag = int((lane.chain[0]*259 + a*71) % 65521)
        self.phases = []
        self.limits = lane.limits[a:b]
        distance = lengths(self.xy)
        self.s = np.r_[0., np.cumsum(distance)]
        # The field is a speed ceiling in km/h. Leave a margin for
        # urban traffic, braking and lateral acceleration on curves.
        velocity = np.minimum(self.limits*(0.70+0.012*(self.tag % 8))/3.6, 19.)
        velocity = np.minimum(velocity, np.sqrt(1.55/np.maximum(0.0001, lane.turn[a:b])))
        self.hold = np.zeros(len(self.s))
        last = -100.
        for k, signal in enumerate(lane.lights):
            if not lane.s[a]+20 < signal < lane.s[b-1]-17:
                continue
            i = round(signal/STEP)-a
            if (self.tag+k*11) % 3 == 1 and self.s[i]-last > 105.0:
                self.hold[i] = 6+(self.tag+k*17) % 9
                velocity[i] = 0.
                last = self.s[i]

        # Clamp from both ends at 1.5 m/s² acceleration and 2.0 m/s²
        # deceleration. The arriving and departing knots of a red-light
        # hold have the same place and a zero-speed tangent.
        speeds = np.minimum.accumulate(velocity**2 - 3.*self.s) + 3.*self.s
        speeds = np.minimum.accumulate((speeds + 4.*self.s)[::-1])[::-1] - 4.*self.s
        self.speed = np.sqrt(np.maximum(0., speeds))
        travel = 2.*distance/(self.speed[:-1]+self.speed[1:])
        self.time = np.r_[0., np.cumsum(travel+self.hold[:-1])]

    def knots(self):
        # Keep all red lights. Else reduce the polyline only where the
        # reconstructed trajectory stays within 14 cm and 0.22 m/s.
        pivots = [0, *np.flatnonzero(self.hold).tolist(), len(self.s)-1]
        t = self.time
        v = self.speed
        p = self.xy
        stack = list(zip(pivots[:-1], pivots[1:]))
        keep = set(pivots)
        while stack:
            i, j = stack.pop()
            if j-i < 2:
                continue
            tick = t[i]+self.hold[i]
            dt = t[j]-tick
            u = (t[i+1:j]-tick)/dt
            w = 1.0-u
            x, y = p[j]-p[i]
            length = math.hypot(x, y)
            if length < 1.0:
                k = (i+j)//2
            else:
                along = u*u*(3.-2.*u)+dt*u*w*(w*v[i]-u*v[j])/length
                speed = 6.*u*w*length/dt+w*(1.-3.*u)*v[i]+u*(3.*u-2.)*v[j]
                dx = p[i+1:j, 0]-p[i, 0]-x*along
                dy = p[i+1:j, 1]-p[i, 1]-y*along
                score = np.maximum(dx*dx+dy*dy, (0.64*(v[i+1:j]-speed))**2)
                k = score.argmax()
                if score[k] <= 0.14**2:
                    continue
                k += i+1
            keep.add(k)
            stack.extend(((i, k), (k, j)))
        for i in sorted(keep):
            x, y = p[i]
            yield x, y, t[i], v[i]
            if self.hold[i]:
                yield x, y, t[i]+self.hold[i], 0.


def avoid(start, end):
    # Inclusive forbidden whole seconds on the cyclic departure clock.
    a, b = math.ceil(start), math.floor(end)
    if a > b:
        return 0
    if b-a >= PERIOD-1:
        return ALL
    bits = ((1 << (b-a+1))-1) << (a % PERIOD)
    return (bits | (bits >> PERIOD)) & ALL


def departures(drive, occupied):
    # Every sample reserves the times a body can cover that point,
    # including the front overhang and the rear clearing after a hold.
    # Check all existing routes, including perpendicular crossings.
    begin = np.interp(drive.s-3.45, drive.s, drive.time)
    end = np.interp(drive.s+3.45, drive.s, drive.time+drive.hold)
    # Reserve both overhangs at a route boundary, even during the fade.
    p = drive.xy
    lead = (p[0]-p[1])/drive.s[1]
    tail = (p[-1]-p[-2])/(drive.s[-1]-drive.s[-2])
    body = np.vstack((p[0]+2.3*lead, p, p[-1]+2.3*tail))
    probes = zip(body.tolist(), np.pad(begin, 1, mode="edge").tolist(),
                 np.pad(end, 1, mode="edge").tolist())
    own = {}
    slots = []
    wait = 9
    blocked = 0
    for j, ((x, y), a, b) in enumerate(probes):
        cell = math.floor(x/3.)*10000 + math.floor(y/3.)
        for delta in (-10001, -10000, -9999, -1, 0, 1, 9999, 10000, 10001):
            # A loop could bring a route back through its own entrance.
            old = own.get(cell+delta)
            if old and j-old[2] > 14 and (x-old[0])**2+(y-old[1])**2 < 2.75**2:
                return
            for px, py, lo, hi, phases in occupied.get(cell+delta, ()):
                if (x-px)**2+(y-py)**2 < 2.65**2:
                    bits = avoid(lo-b-0.65, hi-a+0.65)
                    for phase in phases:
                        blocked |= ((bits << phase) | (bits >> (PERIOD-phase))) & ALL
        own[cell] = (x, y, j)
        if blocked == ALL:
            return
        wait = max(wait, math.ceil(b-a+1.25))
        slots.append((cell, (x, y, a, b, drive.phases)))
    quota = 5 if drive.coast or drive.rank <= 2 else 3 if drive.rank <= 4 else 2
    for i in range(quota):
        preferred = drive.tag+i*PERIOD//quota
        for skip in range(PERIOD):
            next_time = (preferred+(-1 if skip % 2 else 1)*((skip+1)//2)) % PERIOD
            if not (blocked >> next_time) & 1:
                drive.phases.append(next_time)
                blocked |= avoid(next_time-wait, next_time+wait)
                break
    if drive.phases:
        for key, slot in slots:
            occupied[key].append(slot)


def schedule(lanes):
    candidates = [Drive(r, a, b) for r in lanes for a, b in r.sections()]
    candidates.sort(key=lambda r: (not r.coast, r.rank, -int(r.s[-1])))
    occupied = defaultdict(list)
    for drive in candidates:
        departures(drive, occupied)
        if drive.phases:
            yield drive


def pack(routes):
    table = bytearray()
    bends = bytearray()
    for drive in routes:
        first = len(bends)//8
        stamp = -1
        for east, north, sec, velocity in drive.knots():
            x, y = round(east*10)+131072, round(north*10)+131072
            t = round(sec*100)
            v = round(velocity*10)
            if (not 0 <= x < 2**18 or not 0 <= y < 2**18 or
                    not stamp < t < 2**20 or not 0 <= v <= 255):
                raise ValueError("traffic knot outside BCT1 limits")
            bends.extend(struct.pack("<Q", x | y << 18 | t << 36 | v << 56))
            stamp = t
        box = [*np.floor(drive.xy.min(axis=0)*2+24000).astype(int),
               *np.ceil(drive.xy.max(axis=0)*2+24000).astype(int)]
        departures = drive.phases+[255]*(7-len(drive.phases))
        table.extend(struct.pack("<4HIII8B", *box, first, len(bends)//8, stamp,
                                 drive.rank+8*drive.coast, *departures))
    return struct.pack("<4s3I", b"BCT1", len(table)//28, len(bends)//8, PERIOD) + table + bends


def traffic(data_dir):
    """Return the BCT1 side table for a verified local public/data folder."""
    graph = Links(data_dir)
    lanes = [Lane(graph, route) for chain in graph.chains() if (route := graph.route(chain))]
    obstacles(data_dir, lanes)
    table = pack(schedule(lanes))
    if sha256(table).hexdigest() != "860c5399f1814e4506db956478d6edb1f6dbbe9b3d5c921dc101d4c340318e3b":
        raise ValueError("unexpected BCT1 table, check the street and building survey")
    return table
