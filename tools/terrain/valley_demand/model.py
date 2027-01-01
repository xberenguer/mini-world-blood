"""Bounded residual for an ordinary Pacific week. See the assumptions in README.md."""

from collections import defaultdict
from datetime import date
from itertools import pairwise

import numpy as np

from .lanes import PER, attend, ground, midnight, net
from .stations import portion

# NDOT 2025 AVMT book. 2024 HPMS, Clark County, by functional class.
# Entries are ANNUAL vehicle-miles. The last two columns are small urban/rural.
HPMS = np.array(
    [
        [3900961095, 107524127, 1025377178],
        [764488891, 0, 0],
        [2120782286, 28452296, 492054625],
        [4178079499, 86053857, 16659945],
        [4599605, 4562676, 103791843],
        [1705639409, 30775989, 23810676],
        [4503392629, 52486876, 94120889],
    ],
    dtype="i8",
)
assert HPMS.sum() == 19243614391
FC = np.array([3, 3, 2, 2, 1, 1, 0])
# Rank 2 in older schedules lacks a reliable subtype in the binary.
# Allocate its full exposure to the fast group as a conservative stress test.
BAND = np.array([0, 0, 3, 1, 2, 2, 3, 3])


def budget():
    # The urban column is a scale guard, not the geographical footprint
    # of the packet. Use 366 days as specified for HPMS 2024.
    return np.bincount(FC, weights=HPMS[:, 0], minlength=5) / 366


def groups(d):
    b = BAND[d.rank]
    b[np.isin(d.cls, ["service", "aisle", "alley"])] = 4
    b[np.isin(d.cls, ["primary_link", "secondary_link", "tertiary_link"])] = 2
    return b


def booked(fleets, home):
    base = np.bincount(BAND, weights=sum(f.totals() for f in fleets), minlength=5)
    base[0] += home
    return base


def peers(sites):
    out = defaultdict(list)
    for s in sites:
        c = s.cuts[0].highway
        if s.complete and all(c == other.highway for other in s.cuts):
            out[c].append(s.observed / len(s.lanes))
    return {k: np.median(v) for k, v in out.items()}


# Dedicated clocks in counters.blood, ARTERIALS, SOUTHROADS, NORTHROADS,
# WESTTRAFFIC, HACIENDATRAFFIC and BELTWAY. Exclude donor-only cuts.
DEDICATED = frozenset(
    [
        "0030061",
        "0030063",
        "0030067",
        "0030068",
        "0030270",
        "0030766",
        "0031064",
        "0037064",
        "0030576",
        "0030835",
        "0030052",
        "0030058",
        "0030262",
        "0030263",
        "0030264",
        "0030772",
        "0031020",
        "0031598",
        "0030297",
        "0030625",
        "0030627",
        "0030617",
        "0037191",
        "0031590",
        "0037049",
        "0030129",
        "0030126",
        "0030308",
    ]
)


def inside_city(z):
    x = 0.277079 * z.real - 0.267761 * z.imag
    y = -0.186376 * z.real - 0.195327 * z.imag
    l, t, r, b = net.CITY
    return (x >= l) & (x < r) & (y >= t) & (y < b)


def segment_covered(a, b, p, v):
    """Every point of the oriented chord must be supported by the same
    registered stream. Intersect its parameter interval with each
    compatible owner's expanded segment, then test the union for gaps.
    """
    delta = b - a
    if abs(delta) < 1e-8:
        return False
    u = v / abs(v)
    ok = (u.conjugate() * delta).real >= 0.985 * abs(delta)
    if not np.any(ok):
        return False
    x = (a - p[ok]) * u[ok].conjugate()
    dx = delta * u[ok].conjugate()
    lo = np.maximum(0.0, (-0.65 - x.real) / dx.real)
    hi = np.minimum(1.0, (abs(v[ok]) + 0.65 - x.real) / dx.real)
    fixed = abs(dx.imag) < 1e-10
    hi[fixed & (abs(x.imag) > 1.15)] = -1.0
    moving = ~fixed
    start = (-1.15 - x.imag[moving]) / dx.imag[moving]
    end = (1.15 - x.imag[moving]) / dx.imag[moving]
    lo[moving] = np.maximum(lo[moving], np.minimum(start, end))
    hi[moving] = np.minimum(hi[moving], np.maximum(start, end))
    edge = 0.0
    for i in np.argsort(lo):
        if lo[i] > edge + 1e-10:
            return False
        edge = max(edge, hi[i])
        if edge >= 1.0:
            return True
    return False


def geometry(d, lane):
    start = d.pt[d.first[lane]]
    end = d.pt[d.first[lane + 1]] if lane + 1 < d.lanes else len(d.f.p)
    return d.f.p[start:end]


def covered(d, lane, rim, row, offset):
    """Only remove a direct regional duplicate along one fixed lane.
    Deliberately decline long paths, joins across gaps, holds, variable
    offsets, ambiguous lanes and any incursion into the original city.
    """
    if d.lane_mi[lane] > 5 or d.rank[lane] != rim.rank[row]:
        return False
    raw = geometry(d, lane)
    z = ground(*raw[:, :2].T)
    if (
        np.any((raw[1:, 2] == 0) & (np.diff(z) != 0))
        or inside_city(z).any()
        or np.any(portion(raw[:-1, :2], raw[1:, :2], net.CITY) > 0)
    ):
        return False
    end = rim.first[row + 1] if row + 1 < len(rim.first) else len(rim.p)
    p = rim.p[rim.first[row] : end]
    layout = rim.layout[p[:, 3] & 65535, : rim.streams[row]]
    if np.any(p[:, 3] >> 16) or not np.all((layout == offset).sum(axis=1) == 1):
        return False
    if not np.any((layout == offset).all(axis=0)):
        return False
    path = ground(*p[:, :2].T)
    v = np.diff(path)
    if not np.all(abs(v) > 0.01):
        return False
    pos = path[:-1] - 1j * offset * 0.1 * v / abs(v)
    return all(segment_covered(a, b, pos, v) for a, b in pairwise(z) if a != b)


def exclusions(d, rim):
    """A pending regional *piece* is not a ban on an entire OSM way.
    Check direction, both ends and geometry before transferring a hold.
    """
    held = np.zeros(d.lanes, bool)
    for row in rim.pending:
        p = rim.p[rim.first[row] : rim.first[row + 1]]
        path = ground(*p[:, :2].T)
        for lane in np.flatnonzero(abs(d.ways) == rim.origin_way[row]):
            raw = geometry(d, lane)
            z = ground(*raw[:, :2].T)
            if np.max(abs(z[[0, -1]] - path[[0, -1]])) > 2.2:
                continue
            v = np.diff(path)
            pos = path[:-1] - 1.5j * v / abs(v)
            if all(segment_covered(a, b, pos, v) for a, b in pairwise(z) if a != b):
                held[lane] = True
    if held.sum() != 6:
        raise ValueError("Recheck pending access against this geometry")
    return held


def sunset_profiles(files):
    text = files["src/measuredsunset.blood"].read_text()
    plans = []
    for name in ["WEST", "EAST"]:
        title = "const MEASURED_" + name + ":[u16;168]=["
        values = np.array(list(map(int, text.split(title)[1].split("]")[0].split(","))))
        plans.append(values)
    if [p.shape for p in plans] != [(168,)] * 2 or [int(p.sum()) for p in plans] != [
        51191,
        43767,
    ]:
        raise ValueError("Verify the Sunset source profile")
    return plans


def reserve(d, sites, rim, plans):
    """Bounds are daily whole-path expectations, not hourly quotas.
    A path can cross more than one counter. Apply the smallest allowance
    once. Never add those counters or combine independent retention draws.
    """
    limit = np.full(d.lanes, np.inf)
    kind = np.full(d.lanes, "", dtype="U24")
    protect = np.zeros(d.lanes, bool)
    duplicate = np.zeros(d.lanes, bool)
    claims = np.zeros(d.lanes, bool)

    def cap(lane, rate, reason, strong=True):
        if rate < limit[lane]:
            limit[lane] = rate
            kind[lane] = reason
        protect[lane] |= strong

    for s in sites:
        if not s.lanes or s.ambiguous:
            continue
        n = sum(len(c.offsets) for c in s.cuts)
        if not n:
            continue
        per = s.observed / n
        if s.sid in DEDICATED:
            for lane in s.lanes:
                cap(lane, 0.02 * per, "dedicated")
            continue
        if (
            s.confirmed
            and s.target_owner == "VFO1"
            and 0.98 * s.observed <= s.booked <= 1.02 * s.observed
        ):
            for group, refs in zip(s.dense, s.bycut):
                row = refs[0][1]
                for lane, run, off, actual, _ in group:
                    # Never turn a point constraint into an all-day gap.
                    # Long chains often extend far beyond this owner's span.
                    cap(
                        lane,
                        (0.02 if d.lane_mi[lane] > 5 else 0.005) * per,
                        "regional_guard",
                    )
                    if (
                        s.complete
                        and abs(off / 10 - actual) <= 0.35
                        and covered(d, lane, rim, row, off)
                    ):
                        duplicate[lane] = True
            continue
        if s.confirmed and s.target_owner == "VUC1":
            # The measured position is already in the owner roster. Leave
            # only a small allowance on through chains extending beyond it.
            for lane in s.near:
                cap(lane, 0.01 * per, "city_guard")
            rest = set(s.lanes) - set(s.near)
            if s.complete and len(s.near) == len(s.cuts) and rest:
                remaining = max(0.0, s.observed - s.booked - 0.01 * per * len(s.near))
                share = max(0.02 * per, min(1.20 * per, remaining / len(rest)))
                for lane in rest:
                    cap(lane, share, "city_residual")
                    claims[lane] = True
                if s.sid == "0031572":
                    # The independent measured west and east curves constrain
                    # a second position. A scalar must protect quiet hours.
                    sunday = midnight(date(2027, 1, 10)) // PER
                    bins = (
                        attend(sunday + np.arange(7 * 720), False)
                        .reshape(168, 30)
                        .sum(1)
                        / 1000.0
                    )
                    for group, refs in zip(s.dense, s.bycut):
                        idx = {79: 0, 62: 1}[refs[0][1]]
                        (lane,) = [a[0] for a in group if a[0] in rest]
                        rate = 0.65 * min(plans[idx] / (bins * d.n[lane]))
                        cap(lane, rate * d.lane_load[lane], "sunset_envelope")
            else:
                for lane in rest:
                    cap(lane, 0.05 * per, "city_review")
            continue
        if s.complete:
            # Only a ceiling. Geometric crossings can include independent
            # chains and uncertain timing, so never zero or raise from this.
            residual = max(0.05 * per, (s.observed - s.booked) / n)
            for lane in s.lanes:
                cap(lane, residual, "shared_ceiling", False)
        elif s.target_owner:
            for lane in s.lanes:
                cap(lane, 0.05 * per, "unresolved_guard")
    return limit, kind, protect, duplicate, claims


def apply_sunset(fleet, plans):
    if fleet.name != "VUC1":
        raise ValueError("Expected city packet")
    for row, profile in zip((79, 62), plans):
        if "0031572" not in fleet.owner[row]:
            raise ValueError("Unexpected Sunset position")
        fleet.week[row] = profile
    if fleet.week.sum() != 3121916:
        raise ValueError("Unexpected revised city total")


def model(d, sites, fleets, stock, local, plans):
    # Daily directional priors. The measured samples are sparse and
    # through-biased. Their medians are scenarios, never observed local flow.
    rates = peers(sites)
    for h in ("local", "living_street"):
        rates[h] = rates["residential"]
    for h in ("link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"):
        rates[h] = rates["motorway_link"]
    rates["service"] = rates["residential"] * 0.30
    rates["aisle"] = rates["alley"] = rates["residential"] * 0.10
    aim = np.array([rates[k] for k in d.cls])
    reason = np.full(d.lanes, "class_prior", dtype="U24")
    ids, home, rim = local
    terminal = (d.cls == "residential") & d.dead
    density = stock[0] / (0.5 * d.lane_mi[ids].sum())
    aim[terminal] = np.minimum(aim[terminal], density * 1.53 * d.lane_mi[terminal])
    reason[terminal] = "terminal"
    # Two of three cross-sections must agree. Do not suppress healthy
    # paths outright from inferred homes, frontage or route proximity.
    spent = np.median(home + rim, axis=1)
    reason[ids[spent > 0]] = "local_balance"
    aim[ids] = np.maximum(0.10 * aim[ids], aim[ids] - spent)
    limit, kind, protect, duplicate, claims = reserve(d, sites, fleets[0], plans)
    pending = exclusions(d, fleets[0])
    aim[claims] = np.minimum(limit[claims], d.lane_load[claims])
    reason[claims] = kind[claims]
    aim[duplicate | pending] = 0
    # Use the NDOT HPMS aggregates only to limit the unclaimed inventory.
    # Keep 20% of the remainder for dedicated and unmeasured traffic.
    group = groups(d)
    headroom = 0.80 * np.maximum(0.0, budget() - booked(fleets, stock[2]))
    desired = np.minimum(d.lane_load, aim)
    anchor = np.bincount(group, weights=d.lane_mi * desired * claims, minlength=5)
    # Solve the class envelope after individual caps. Counting capped
    # volume at the uncapped rate would debit other paths twice.
    scale = np.ones(5)
    for band in range(4):
        sel = (group == band) & ~claims
        miles = d.lane_mi[sel]
        maximum = desired[sel]
        bound = limit[sel]
        available = headroom[band] - anchor[band]
        if miles @ np.minimum(maximum, bound) > available:
            lo, hi = 0.0, 1.0
            for _ in range(38):
                mid = (lo + hi) / 2
                if miles @ np.minimum(maximum * mid, bound) > available:
                    hi = mid
                else:
                    lo = mid
            scale[band] = lo
    desired[~claims] *= scale[group[~claims]]
    binding = limit < desired
    desired[binding] = limit[binding]
    reason[binding] = kind[binding]
    # A small positive modeled source may be quiet for a day. Preserve a
    # chance on short paths without filling every three-hour test window.
    reason[(desired < 1.0) & ~(pending | duplicate)] = "quiet_floor"
    desired = np.minimum(d.lane_load, np.maximum(1.0, desired))
    keep = np.floor(1e6 * desired / d.lane_load + 1e-9).astype("<i4")
    zero = np.full(d.lanes, "", dtype="U24")
    zero[duplicate] = "full_regional_overlap"
    zero[pending] = "pending_access"
    reason[duplicate | pending] = ""
    keep[duplicate | pending] = 0
    protect |= pending | duplicate
    if np.any((keep == 0) != (zero != "")) or np.any((keep > 0) != (reason != "")):
        raise ValueError("Missing or contradictory admission reason")
    if keep.max() > 1000000 or keep.min() < 0 or np.any(duplicate & (d.lane_mi > 5)):
        raise ValueError("Unexpected bound or removal on a long path")
    return {
        "keep_ppm": keep,
        "rank": d.rank,
        "ranks": d.rank,
        "class": d.cls,
        "dead": d.dead & (d.rank == 1),
        "protected": protect,
        "positive_reason": reason,
        "zero_reason": zero,
        "station": kind,
    }
