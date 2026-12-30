"""Q64 overlap in ground metres. Only a registered chain can set an owner bit."""
from math import cos, radians
from typing import NamedTuple

from ..outer_curves import ground
from .census import CITY, Q, VALLEY

MIN_METRES = .7
COS_LIMIT = cos(radians(12))


def delta(a, b):
    return ground((b[0] - a[0], b[1] - a[1])) / Q


def inside(p, box):
    return box[0] <= p[0] < box[2] and box[1] <= p[1] < box[3]


def regions(p, q):
    """Partition a packed chord under the runtime half-open city mask."""
    if inside(p, VALLEY) and inside(q, VALLEY):
        if (max(p[0], q[0]) < CITY[0] or min(p[0], q[0]) >= CITY[2] or
                max(p[1], q[1]) < CITY[1] or min(p[1], q[1]) >= CITY[3]):
            yield "rim", 0., 1.
            return
        if inside(p, CITY) and inside(q, CITY):
            yield "city", 0., 1.
            return
    cuts = {0., 1.}
    for box in CITY, VALLEY:
        for k, boundary in enumerate(box):
            a, b = p[k % 2], q[k % 2]
            if min(a, b) < boundary < max(a, b):
                cuts.add((boundary - a) / (b - a))
    cuts = sorted(cuts)
    for l, r in zip(cuts, cuts[1:]):
        mid = (l + r) / 2
        v = tuple(p[j] + mid * (q[j] - p[j]) for j in (0, 1))
        if inside(v, VALLEY):
            yield "city" if inside(v, CITY) else "rim", l, r


def merge_ranges(spans):
    out = []
    for a, b in sorted(spans):
        if b <= a:
            continue
        if out and a - out[-1][1] < 1e-10:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def fractions(spans):
    def fmt(x):
        return f"{x:.9f}".rstrip("0").rstrip(".")
    return ",".join(fmt(a) + ".." + fmt(b) for a, b in spans)


def split_owner(path, lo, hi, sign, a, b):
    """Project mask cuts onto the original source link, in increasing seq order."""
    direction = delta(a, b)
    if hi <= lo or not direction:
        return [], [], set()

    def station(k, t):
        if k == lo and t == 0:
            return 0. if sign > 0 else 1.
        if k + 1 == hi and t == 1:
            return 1. if sign > 0 else 0.
        p, q = path[k], path[k + 1]
        v = tuple(p[j] + t * (q[j] - p[j]) for j in (0, 1))
        return max(0., min(1., (delta(a, v) / direction).real))

    visible, held, grades = [], [], set()
    for k in range(lo, hi):
        p, q = path[k], path[k + 1]
        grades.add(bool(p[4] & 2))
        for zone, l, r in regions(p, q):
            if zone == "rim":
                x, y = station(k, l), station(k, r)
                (held if p[4] & 1 else visible).append((min(x, y), max(x, y)))
    return merge_ranges(visible), merge_ranges(held), grades


class Overlap(NamedTuple):
    sign: int
    f: tuple     # source fractions, increasing
    u: tuple     # owner fractions corresponding to f
    metres: float
    exact: bool


def overlap(a, b, p, q, radius):
    """A proximity hit is evidence for review only. Reject touches and crossings."""
    line = delta(a, b)
    length = abs(line)
    if not length or p == q:
        return None
    dx, dy = b[0] - a[0], b[1] - a[1]
    if all(dx * (v[1] - a[1]) == dy * (v[0] - a[0]) for v in (p, q)):
        axis = int(abs(dy) > abs(dx))
        d = b[axis] - a[axis]
        x, y = ((v[axis] - a[axis]) / d for v in (p, q))
        lo, hi = max(0., min(x, y)), min(1., max(x, y))
        if hi <= lo:
            return None
        u = (lo - x) / (y - x), (hi - x) / (y - x)
        return Overlap(1 if y > x else -1, (lo, hi), u, (hi - lo) * length, True)
    along = line.conjugate() / length
    chord = delta(p, q) * along
    if abs(chord.real) < abs(chord) * COS_LIMIT:
        return None
    start = delta(a, p) * along
    x, y = start.real, start.real + chord.real
    lo, hi = max(0., min(x, y)), min(length, max(x, y))
    if hi <= lo:
        return None
    u = tuple(min(1., max(0., (s - x) / chord.real)) for s in (lo, hi))
    if max(abs(start.imag + chord.imag * t) for t in u) > radius:
        return None
    return Overlap(1 if chord.real > 0 else -1, (lo / length, hi / length), u, hi - lo, False)


def warnings(index, a, b, bridge, lane_radius, skip, inactive):
    """Check remaining directions against VFO axes and already shifted VUC lanes."""
    for pack, rid, _, p, q in index.query(a, b, max(1.6, lane_radius)):
        if bool(p[4] & 2) != bridge:
            continue
        hit = overlap(a, b, p[:2], q[:2], 1.6 if pack.regional else lane_radius)
        if not hit or hit.sign in skip or hit.u[0] == hit.u[1]:
            continue
        for zone, l, r in regions(p, q):
            if pack.regional != (zone == "rim"):
                continue
            lo, hi = sorted((s - hit.u[0]) / (hit.u[1] - hit.u[0]) for s in (l, r))
            lo, hi = max(0., lo), min(1., hi)
            if hi <= lo or (not hit.exact and (hi - lo) * hit.metres <= MIN_METRES):
                continue
            label = "VFO" if pack.regional else "VUC"
            reason = "review-" + label
            if p[4] & 1:
                reason = "reserved"
            elif pack.regional and rid in inactive:
                reason = "inactive"
            f = tuple(hit.f[0] + s * (hit.f[1] - hit.f[0]) for s in (lo, hi))
            yield hit.sign, label, rid, reason, f
