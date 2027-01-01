"""Verify the single east-to-south Cheyenne / Commerce movement.

Run python -m tools.check_commerce_turn PACK [--pbf NEVADA_PBF].
Uses only registered geometry. Sweeps include traffic whether present or
not. Vehicle envelope and replay motion are estimates. Ground coordinates
are local metres from the same strip_xy registration as commerceturn.blood.
© OpenStreetMap contributors, ODbL. See the NTSB HWY22FH004 technical
reconstruction report, pp. 4–7, for the dedicated pocket and lane widths.
"""
import os
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

import numpy as np
import shapely as sh

from tools.terrain.roadgaps.queues import Flow, ground
from tools.terrain.roadgaps.space import sources, supplements

LAT, LON = 36.21797, -115.14309
ORIGIN = (ground(830.8245 * 64, 513.8031 * 64)
          + (LON + 115.1728) * 90000 + 1j * (LAT - 36.1142) * 111000)
FIRST, SECOND = 156594, 156595
TILE = 128 * ((-2304 + 10752) // 256) + (-1536 + 18944) // 256
RADIUS, ANGLE = 13.35, np.radians(88.5)
SPEED = RADIUS * ANGLE / 4.1


def points(z):
    return np.stack([z.real, z.imag], axis=-1)


def car(t):
    """Time in seconds relative to entering the corner."""
    heading = np.exp(-1j * ANGLE * np.clip(t / 4.1, 0., 1.))
    enter = -20. + SPEED * t - (50. - 6.582 * SPEED) * (t / 6.582)**2 - 14.1j
    exit_time = np.maximum(0., t - 4.1)
    travel = exit_time * (SPEED + .65 * exit_time)
    turn = -20. - 27.45j + heading * (1j * RADIUS + travel)
    return np.where(t < 0, enter, turn), heading


def footprint():
    # Continuous straight legs and a convex hull per 0.05 s of arc.
    # A 10 cm cushion exceeds the arc sagitta and coordinate rounding.
    t = np.r_[-6.582, np.linspace(0, 4.1, 83), 10.632]
    z, h = car(t)
    vertices = z[:, None] + h[:, None] * np.array([3.2+1.25j, 3.2-1.25j, -3.2-1.25j, -3.2+1.25j])
    pairs = points(np.column_stack((vertices[:-1], vertices[1:])))
    return sh.union_all(sh.convex_hull(sh.multipoints(pairs))).buffer(.1)


def neighbors(a, starts):
    """Broad-phase search in chunks. Omit false chords between trips."""
    for base in range(0, len(a)-1, 60000):
        p = a[base:base+60001, :2]
        z = ground(*p.T) - ORIGIN
        hit = np.ones(len(z)-1, bool)
        for axis, lo, hi in [(z.real, -108, 27), (z.imag, -120, 18)]:
            hit &= (np.minimum(axis[:-1], axis[1:]) <= hi) & (np.maximum(axis[:-1], axis[1:]) >= lo)
        for j in np.flatnonzero(hit):
            i = j + base
            row = int(np.searchsorted(starts, i, side="right")) - 1
            if row+1 < len(starts) and i+1 == starts[row+1]:
                continue
            if z[j] != z[j+1]:
                yield row, i, z[j], z[j+1]


def clear(root, flow):
    sweep = footprint()
    layouts = np.fromfile(root / "mountain-traffic.bin", "<i2", count=173*8,
                          offset=10494948).reshape(-1, 8)
    limits = {}

    def check(name, a, starts):
        for row, i, p, q in neighbors(a, starts):
            left = right = 0.
            if name == "mountain-traffic":
                # Enclose all lane positions even if a layout change
                # begins 1800 ms before or ends 1800 ms after a vertex.
                first = starts[row]
                end = starts[row+1] if row+1 < len(starts) else len(a)
                times = a[first:end, 2]
                lo = np.searchsorted(times, a[i, 2]-1800, side="right") - 1
                hi = np.searchsorted(times, a[i+1, 2]+1800, side="right")
                values = layouts[a[first+max(0,lo):first+hi, 3] & 65535, :6]
                left, right = values.min() * .1, values.max() * .1
            direction = (q-p)/abs(q-p)
            v = p - 3.2*direction
            w = q + 3.2*direction
            across = -1j * direction
            corners = np.array([v, w, w, v]) + across * np.array([left-1.25]*2 + [right+1.25]*2)
            distance = sweep.distance(sh.Polygon(points(corners)))
            limits[name] = min(limits.get(name, (1e6,)), (distance, row, i))
            if distance < .4:
                raise ValueError(f"Review {name} row {row} chord {i} at {distance:.3f} m")

    for name, a, starts, _ in sources(root):
        check(name, a, starts)
    check("supplement", *supplements())
    check("dense", flow.p, flow.r["f1"])
    for name, (gap, row, _) in limits.items():
        print(f"{name}: minimum envelope gap {gap:.3f} m near row {row}")


def registrations(flow, root):
    """Both lane sections must remain one complete, independent booking."""
    if not np.array_equal(np.flatnonzero(flow.r["f6"] == 130981), [FIRST, SECOND]):
        raise ValueError("Changed lane identity")
    a, b = flow.r[[FIRST, SECOND]]
    x, y = (np.array(flow.lane(i)[2]) for i in (FIRST, SECOND))
    if (a["f7"] != 52325 or b["f7"] != 58907 or a["f8"] != 1 or b["f8"] != 2
            or len(x) != 23 or not np.array_equal(x[:, 0], y[:, 0])
            or np.any(x[:, 1:] != [6582, 0]) or np.any(y[:, 1:] != [10632, 0])
            or flow.span[FIRST] != 6582 or flow.span[SECOND] != 10632):
        raise ValueError("Review Commerce clock")
    # The complete beat between the 120 s schedule and the 95 s signal.
    times = (58907 + x[:, 0] + np.arange(19)[:, None]*120000).ravel()
    phase = (times + 78000) % 95000
    choice = ((phase >= 30000) & (phase < 31800)) | ((phase >= 36900) & (phase < 38700))
    turns = times[choice]
    separation = min(np.diff(np.r_[turns, turns[0]+19*120000]))
    if min(np.diff(times)) != 2085 or len(turns) != 16 or separation < 5101:
        raise ValueError("Unsafe release")
    print(f"Upper bound {len(turns)}/{len(times)} before attendance and roles, {separation} ms minimum gap")

    # Footprint of both packet legs, including the southern cull extension.
    z, _ = car(np.arange(-6582, 10632) * .001)
    w = ORIGIN + z
    sx = .277079*w.real - .267761*w.imag
    sy = -.186376*w.real - .195327*w.imag
    for times, row in [(slice(None, 6582), a), (slice(6582, None), b)]:
        l, top, r, _ = row["f0"]
        if not (min(sx[times]) >= l and max(sx[times]) <= r and min(sy[times]) >= top
                and max(sy[times]) <= -2216):
            raise ValueError("Camera could lose a turn")
    if min(abs(z[5101:] - z[:-5101])) < 20:
        raise ValueError("Turn follower too close")
    with (root / "valley-flow.bin").open("rb") as src:
        directory = src.read(1188904)
    index = unpack_from("<I", directory, 20)[0]
    # The approach's original bounds extend two samples into the west
    # neighbor. Either tile can own it as the camera crosses the edge.
    for tile, runs in [(TILE - 1, (FIRST,)), (TILE, (FIRST, SECOND))]:
        lo, hi = unpack_from("<2I", directory, 64+4*tile)
        rows = np.frombuffer(directory, "<u4", count=hi-lo, offset=index+4*lo)
        for run in runs:
            if list(rows[(rows & 262143) == run] >> 18) != [9582]:
                raise ValueError("Unregistered turn tile or weight")


def pavement(root):
    data = (root / "mountain-roads.bin").read_bytes()
    if sha256(data).hexdigest() != "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13":
        raise ValueError("Unregistered VRD1")
    local = (root / "mountain-streets.bin").read_bytes()
    if sha256(local).hexdigest() != "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f":
        raise ValueError("Unregistered VST1")
    # The turning body leaves the straight chord. A new deck anywhere
    # on this pair of tile surveys requires a fresh occlusion review.
    for packet in (data, local[16:]):
        first, end = unpack_from("<2I", packet, 32 + 4*TILE)
        if not first < end or any(packet[43044 + 12*i + 11] != 8 for i in range(first, end)):
            raise ValueError("Review Commerce grade and decks")
    if unpack_from("<5hBB", data, 43044 + 12*27553) != (3624, 5929, 1943, 4765, 74, 4, 8):
        raise ValueError("Review receiving segment")
    segments = []
    for i in (27577, 27578):
        a, b, c, d, width, kind, flags = unpack_from("<5hBB", data, 43044+12*i)
        if kind != 5 or flags != 8:
            raise ValueError("Review approach grade")
        v = ground(np.array([a, c])-1536*64, np.array([b, d])-2304*64) - ORIGIN
        segments.append((v[0], v[1], width/20))
    # Numeric equivalents of the registered throat and taper in commerceturnroad.blood.
    segments.extend([(2.88-124j, 2.35-105j, 5.45), (2.64-115j, 1.9-86j, 6.8),
                     (2.32-101j, -.05-12j, 8.55), (-18.-14.1j, -10.5-17.6j, 2.45),
                     (-10.5-17.6j, -6.7-25.j, 2.45)])
    region = sh.union_all([sh.LineString(points(np.array([v, w]))).buffer(half)
                           for v, w, half in segments])
    if not region.covers(footprint()):
        raise ValueError("Turn leaves pavement")


def surveyed(path):
    """Confirm both ways, positive right-only evidence and the actual via node."""
    from tools.valley_roads import SHA
    os.environ["OSMIUM_POOL_THREADS"] = "1"
    import osmium as osm

    digest = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError("Unregistered Nevada extract")
    incoming, outgoing = 1025098146, 1025095423
    signal, via = 4808979835, 13278837556
    expected = {incoming, outgoing, signal}
    for item in osm.FileProcessor(str(path), osm.osm.NODE | osm.osm.WAY).with_filter(
            osm.filter.IdFilter(list(expected))):
        tags = item.tags
        if (item.is_node() and item.id == signal and tags.get("highway") == "traffic_signals"
                and tags.get("traffic_signals:direction") == "forward"):
            expected.discard(signal)
        if not item.is_way():
            continue
        if tags.get("layer", "0") != "0" or any(k in tags for k in ("bridge", "tunnel", "motor_vehicle", "access")):
            raise ValueError("Review access or level")
        ids = [n.ref for n in item.nodes]
        if (item.id == incoming and tags.get("turn:lanes") == "left|none|none|none|right"
                and tags.get("oneway") == "yes" and ids[-2:] == [signal, via]):
            expected.discard(incoming)
        if item.id == outgoing and "oneway" not in tags and ids[-1] == via:
            expected.discard(outgoing)
    if expected:
        raise ValueError(f"Check missing topology {expected}")
    for r in osm.FileProcessor(str(path), osm.osm.RELATION).with_filter(osm.filter.KeyFilter("restriction")):
        if any(m.type == "w" and m.role == "from" and m.ref == incoming for m in r.members):
            raise ValueError(f"Review restriction {r.id}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pbf", type=Path)
    args = parser.parse_args()
    if args.pbf:
        surveyed(args.pbf)
    f = Flow(args.root)
    registrations(f, args.root)
    pavement(args.root)
    clear(args.root, f)
