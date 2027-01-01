"""Local scale cross-check using three transverse probes per residential path.
Never treat proximity as measured occupancy, a route right or a new counter.
"""

from struct import unpack_from

import numpy as np

from .lanes import MILE, ground, net


def probes(d, ids):
    p = d.f.p
    leg = np.diff(ground(*p[:, :2].T))
    dist = abs(leg)
    dist[p[1:, 2] == 0] = 0
    cum = np.r_[0.0, np.cumsum(dist)]
    starts = np.r_[d.pt[d.first], len(p) - 1]
    start = cum[starts[ids]]
    length = cum[starts[ids + 1]] - start
    assert np.max(abs(length - d.lane_mi[ids] * MILE)) < 0.01
    target = (start[:, None] + length[:, None] * [0.2, 0.5, 0.8]).ravel()
    ix = np.searchsorted(cum, target, side="right") - 1
    vec = leg[ix] / abs(leg[ix])
    pos = ground(*p[ix, :2].T) + vec * (target - cum[ix])
    return pos, vec


def index(points):
    # A probe is a point on a lane path with a known heading.
    # Include adjacent bins to retain matches across index boundaries.
    jumps = np.array([i + j for i in (-10000, 0, 10000) for j in (-1, 0, 1)])
    keys = (cells(points)[:, None] + jumps).ravel().astype("i4")
    order = np.argsort(keys)
    return keys[order], (order // 9).astype("i4")


def cells(z):
    return np.floor(z.real / 20).astype("i4") * 10000 + np.floor(z.imag / 20).astype(
        "i4"
    )


def pass_vol(pos, unit, bins, p, first, mass, limit, outer=False):
    """Intersect VNH1 or VFO1 at the local probes. Count an owner leg once
    per probe even if its trajectory touches several chords at the cut.
    """
    keys, order = bins
    codes = []
    for k in range(0, len(p) - 1, 40000):
        z = ground(*p[k : k + 40001, :2].T)
        delta = np.diff(z)
        size = np.ceil(abs(delta) / 30).astype(int)
        size[first[(first > k) & (first <= k + len(delta))] - 1 - k] = 0
        j = np.repeat(np.arange(len(size)), size)
        f = (np.arange(len(j)) - np.repeat(np.cumsum(size) - size, size) + 0.5) / size[
            j
        ]
        center = z[j] + delta[j] * f
        group = cells(center)
        lo = np.searchsorted(keys, group)
        n = np.searchsorted(keys, group, side="right") - lo
        nz = np.flatnonzero(n)
        if not len(nz):
            continue
        ix = np.repeat(nz, n[nz])
        same = lo[ix] + np.arange(len(ix)) - np.repeat(np.cumsum(n[nz]) - n[nz], n[nz])
        target = order[same]
        chord = j[ix]
        step = delta[chord] * unit[target].conjugate()
        rel = (pos[target] - z[chord]) * unit[target].conjugate()
        ok = (step.real >= 0.985 * abs(step)) & (rel.real >= 0) & (rel.real < step.real)
        hit = np.flatnonzero(ok)
        off = abs((rel[hit] - (rel[hit].real / step[hit].real) * step[hit]).imag)
        hit = hit[off <= limit]
        r = np.searchsorted(first, k + chord[hit], side="right") - 1
        codes.append(target[hit].astype("i8") * len(first) + r)
    flat = np.unique(np.concatenate(codes))
    at, ref = divmod(flat, len(first))
    result = np.bincount(at, weights=mass[ref], minlength=len(pos))
    if outer:
        x = 0.277079 * pos.real - 0.267761 * pos.imag
        y = -0.186376 * pos.real - 0.195327 * pos.imag
        l, t, r, b = net.CITY
        result[(x >= l) & (x < r) & (y >= t) & (y < b)] = 0.0
    return result.reshape(-1, 3)


def compare(d, files, regional):
    ids = np.flatnonzero(d.cls == "residential")
    pos, unit = probes(d, ids)
    bins = index(pos)
    packet = files["neighborhood-trips.bin"]
    with packet.open("rb") as f:
        header = f.read(32)
    pairs, _, base = unpack_from("<3I", header, 4)
    raw = np.memmap(packet, dtype="<u4", mode="r", offset=32, shape=(pairs, 10))
    knots = np.memmap(packet, dtype="<i4", mode="r", offset=base).reshape(-1, 3)
    mass = np.maximum(1, (raw[:50216, 7].astype("i8") * 9424 + 5000) // 10000) / 1000
    legs = raw[:50216, :2].ravel()
    home = pass_vol(
        pos, unit, bins, knots[: raw[50216, 0]], legs, np.repeat(mass * 1.53, 2), 1.25
    )
    weight = regional.week.sum(1) / 7 * (regional.rank == 1)
    rim = pass_vol(pos, unit, bins, regional.p, regional.first, weight, 2.5, True)
    return ids, home, rim
