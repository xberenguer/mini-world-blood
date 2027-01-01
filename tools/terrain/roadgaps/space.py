"""Find VLF1 motion intervals disjoint from other registered road traffic.

Use ground metres, without assuming a bridge, a vacant crossing, an absent
driver or a viewport cut. Dilation applies only to this clearance check.
Geometry © OpenStreetMap contributors, ODbL 1.0.
"""

import re
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

import numpy as np
import shapely as sh

if __package__:
    from .queues import ground
else:
    from queues import ground

PINS = {
    "mountain-traffic": "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004",
    "city-traffic": "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af",
    "district-traffic": "3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2",
    "freeway-interior": "5fcb67d9983e29d24202d950702aa824480684de45917369d0528303a815af3a",
    "i15-north": "1465bd9aac0ab655d2488fdd69c6e16c95875becee72e4233747bde853e05284",
    "neighborhood-trips": "d8f90904f804b0bcc31dd05a28275d9d83919b0ca60dbb239d9588130dda7907",
    "district-visits": "0f850b0c84811803e1ff60a54513bccb95f35656242642d4e797cb51b61bdc4b",
    "county-errands": "7d76f8d88b262311a3a93a66b0b2561a6a879d18a473be275787a8ae3fc0f236",
}
TICK = 200


def sources(root, stops=False):
    """Yield Q64 chord families. VFR uses VFO and VFC, VHR uses VNH."""
    for name, pin in PINS.items():
        with (root / (name + ".bin")).open("rb") as f:
            data = f.read(48 << 20)
        if sha256(data).hexdigest() != pin:
            raise ValueError("Unregistered " + name)
        tag = data[:4]
        if tag == b"VFO1":
            a = np.frombuffer(data, "<i4", 4 * 508639, 2311772).reshape(-1, 4)
            rows = np.frombuffer(data, "<i4", 8 * 41663, 978556).reshape(-1, 8)
            reach = 21.0
            if stops:
                # Bound every smooth lateral transition on the route by
                # the largest offset used anywhere along it, both sides.
                layouts = np.frombuffer(data, "<i2", 173 * 8, 10494948).reshape(-1, 8)
                radius = np.max(abs(layouts[:, :6]), axis=1)
                width = np.maximum.reduceat(radius[a[:, 3] & 65535], rows[:, 0])
                reach = 6.5 + 0.1 * np.repeat(width, np.diff(np.r_[rows[:, 0], len(a)]))
            yield name, a, rows[:, 0], reach
        elif tag == b"VNH1":
            n, _, start = unpack_from("<III", data, 4)
            rows = np.frombuffer(data, "<i4", 10 * n, 32).reshape(-1, 10)
            yield (
                name,
                np.frombuffer(data, "<i4", offset=start).reshape(-1, 3),
                rows[:, :2].ravel(),
                6.5,
            )
        elif tag in (b"VUC1", b"VUD1", b"VFC1", b"VFI1"):
            pieces = []
            for i in range(unpack_from("<I", data, 8)[0]):
                at = 96 + 48 * i
                a = unpack_from("<I", data, at + 16)[0]
                n = unpack_from("<H", data, at + 40)[0]
                pieces.append(np.frombuffer(data, "<i4", 4 * n, a).reshape(-1, 4))
            starts = np.cumsum([0] + [len(p) for p in pieces[:-1]])
            yield name, np.concatenate(pieces), starts, 21.0 if tag == b"VFC1" else 6.5
        else:
            assert tag in (b"VDV1", b"VHE1")
            start, count, offset = (1092, 11, 24) if tag == b"VDV1" else (32, 2, 32)
            base = start + 64 * count
            legs = [
                p
                for j in range(count)
                for p in unpack_from("<2I", data, start + 64 * j + offset)
            ]
            yield (
                name,
                np.frombuffer(data, "<i4", offset=base).reshape(-1, 3),
                (np.array(legs) - base) // 12,
                6.5,
            )


def supplements():
    """Explicit SouthRoad paths use station then local decimetres."""
    src = Path(__file__).resolve().parents[3] / "src"
    paths = []
    for name, count in [
        ("southroadmap", 14),
        ("northroadmap", 5),
        ("westtrafficmap", 4),
        ("haciendatrafficmap", 4),
        ("durangomap", 2),
        ("beltmap", 4),
        ("alexandermap", 3),
        ("cliff215map", 2),
        ("valleycollege", 3),
        ("meadowspaint", 3),
        ("westbus", 2),
    ]:
        text = (src / (name + ".blood")).read_text()
        parts = re.findall(r"south_survey\(mut [\w.]+,\[(.*?)\]\)", text, re.DOTALL)
        if len(parts) != count:
            raise ValueError("Recheck " + name)
        for block in parts:
            body = re.sub("//[^\n]*", "", block).replace("i32", "").replace(" ", "")
            values = [int(x) for x in body.split(",") if x.strip()]
            station, east, north = np.array(values).reshape(-1, 3).T
            if len(station) < 2 or np.any(np.diff(station) <= 0):
                raise ValueError("Invalid station sequence in " + name)
            x = 830.8245 + (0.277079 * east - 0.267761 * north) / 10.0
            y = 513.8031 - (0.186376 * east + 0.195327 * north) / 10.0
            paths.append(np.column_stack((x, y)) * 64)
    return np.concatenate(paths), np.cumsum([0] + [len(p) for p in paths[:-1]])


def chords(p, starts):
    ok = np.ones(len(p), bool)
    ok[starts - 1] = False
    return np.flatnonzero(ok)


def lines(a, b):
    return sh.linestrings(np.column_stack((a, b)).view("f8").reshape(-1, 2, 2))


def conflicts(a, b, x, y, reach):
    """Conservative interval in the moving chord's longitudinal frame.

    Always reject a crossing. Only parallel tangents get the narrower
    bound from projecting both 5.2 x 2.1 m bodies onto the lane normal.
    Variable lateral layouts use 21 m for the complete offset envelope.
    """
    u = (b - a) / abs(b - a)
    c, d = (x - a) / u, (y - a) / u
    delta = d - c
    angle = abs(delta.imag) / np.maximum(1e-12, abs(delta))
    width = np.full(len(a), reach)
    if reach < 10:
        straight = (angle <= 0.18) & (abs(delta) > 0)
        width[straight] = 2.45 + 2.6 * angle[straight]
    # Intersect with the infinite strip before projection. Keep the
    # longitudinal clearance even for a near-perpendicular endpoint.
    slope = np.where(abs(delta.imag) < 1e-10, 1.0, delta.imag)
    s = (-width - c.imag) / slope
    t = (width - c.imag) / slope
    flat = abs(delta.imag) < 1e-10
    lo = np.where(flat, 0.0, np.maximum(0.0, np.minimum(s, t)))
    hi = np.where(flat, 1.0, np.minimum(1.0, np.maximum(s, t)))
    l = c.real + lo * delta.real
    h = c.real + hi * delta.real
    left = (np.minimum(l, h) - reach) / abs(b - a)
    right = (np.maximum(l, h) + reach) / abs(b - a)
    ok = (lo <= hi) & (left <= 1) & (right >= 0) & (~flat | (abs(c.imag) <= width))
    return ok, np.maximum(0.0, left[ok]), np.minimum(1.0, right[ok])


def swept(a, b, x, y, reach):
    """Where would a new stationary body obstruct a crossing?

    Sweep the other body the full length of its chord. Clip the centre
    of this 5 x 2 m car on the four separating axes. Parallel streams
    and shallow merges still need shared admission across fleets.
    """
    u = (b - a) / abs(b - a)
    length = abs(y - x)
    v = np.divide(y - x, length, out=1j * u, where=length > 0)
    left, right = np.zeros(len(u)), np.ones(len(u))
    ok = abs((u * v.conjugate()).imag) >= 0.35
    for axis in (u, 1j * u, v, 1j * v):
        w = axis.conjugate()
        r, s = u * w, v * w
        margin = (
            2.5 * abs(r.real)
            + abs(r.imag)
            + (2.5 + length / 2) * abs(s.real)
            + (1.0 + reach - 6.5) * abs(s.imag)
        )
        center = ((a - (x + y) * 0.5) * w).real
        slope = ((b - a) * w).real
        flat = abs(slope) < 1e-10
        ok &= ~flat | (abs(center) <= margin)
        slope = np.where(flat, 1.0, slope)
        lo, hi = (-margin - center) / slope, (margin - center) / slope
        left = np.maximum(left, np.where(flat, 0.0, np.minimum(lo, hi)))
        right = np.minimum(right, np.where(flat, 1.0, np.maximum(lo, hi)))
    ok &= left <= right
    return ok, left[ok], right[ok]


def clear(root, flow, select, verbose=False, stops=False):
    """A checked chord tree plus one difference array. No pair graph."""
    tick = 25 if stops else TICK
    test = swept if stops else conflicts
    r, p = flow.r, flow.p
    ids = np.repeat(np.arange(len(r), dtype="i4"), r["f2"])
    source = chords(p, r["f1"])
    at = source[select[ids[source]]]
    z = ground(p[:, 0], p[:, 1])
    tree = sh.STRtree(lines(z[at], z[at + 1]))
    lengths = np.where(select, flow.span // tick + 1, 0)
    base = np.cumsum(lengths) - lengths
    marks = np.zeros(int(lengths.sum()) + 1, dtype="i4")

    def exclude(points, other, reach, self_test):
        radius = 1.42 * np.max(reach)
        for start in range(0, len(other), 8192):
            index = other[start : start + 8192]
            x = ground(points[index, 0], points[index, 1])
            y = ground(points[index + 1, 0], points[index + 1, 1])
            # A square of half-width 'reach' sits inside this query disc.
            a, b = tree.query(lines(x, y), predicate="dwithin", distance=radius)
            j = at[b]
            if self_test:
                keep = ids[j] != ids[index[a]]
                j, a = j[keep], a[keep]
            width = reach[index[a]] if isinstance(reach, np.ndarray) else reach
            keep, lo, hi = test(z[j], z[j + 1], x[a], y[a], width)
            j = j[keep]
            off = base[ids[j]]
            t = p[j, 2]
            dt = p[j + 1, 2] - t
            np.add.at(marks, off + np.floor((t + lo * dt) / tick).astype("i4"), 1)
            np.add.at(marks, off + np.floor((t + hi * dt) / tick).astype("i4") + 1, -1)

    exclude(p, source, 6.5, True)
    points, starts = supplements()
    exclude(points, chords(points, starts), 36.0, False)
    for name, points, starts, reach in sources(root, stops):
        exclude(points, chords(points, starts), reach, False)
        if verbose:
            print(name, "checked", len(points) - len(starts), "chords", flush=True)
    free = np.cumsum(marks, dtype="i4") == 0
    for i in np.flatnonzero(select):
        row = free[base[i] : base[i] + lengths[i]]
        ends = np.flatnonzero(np.diff(np.r_[False, row, False])).reshape(-1, 2)
        yield (
            int(i),
            [(int(a) * tick, min(int(b) * tick, int(flow.span[i]))) for a, b in ends],
        )
