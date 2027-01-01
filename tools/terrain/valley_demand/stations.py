"""Debit existing rosters and check oriented, lane-specific station cuts.

VFO1 contributions include the reviewed Anthem correction, access holds
and percent carry. Do not debit the superseded Knight Ranch timetable.
VFC1 contributes only its central distance, never another departure.
"""

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from itertools import pairwise
from struct import unpack_from

import numpy as np

from .inputs import table
from .lanes import MILE, fit, ground, midnight, net, seed


def portion(a, b, box):
    # Parameter length inside the specified world-sample rectangle.
    lo = np.zeros(len(a))
    hi = np.ones(len(a))
    for axis in range(2):
        p = a[:, axis]
        d = b[:, axis] - p
        left = 64 * box[axis]
        right = 64 * box[axis + 2]
        hi[(d == 0) & ((p < left) | (p >= right))] = 0.0
        den = np.where(d == 0, 1, d)
        x, y = (left - p) / den, (right - p) / den
        lo = np.maximum(lo, np.where(d == 0, 0, np.minimum(x, y)))
        hi = np.minimum(hi, np.where(d == 0, 1, np.maximum(x, y)))
    return np.clip(hi - lo, 0.0, 1.0)


def path_miles(points, first, outer=False):
    a, b = points[:-1, :2], points[1:, :2]
    length = abs(ground(*(b - a).T)) / MILE
    length[first[1:] - 1] = 0
    if outer:
        length *= np.maximum(0.0, portion(a, b, net.OUTER) - portion(a, b, net.CITY))
    return np.add.reduceat(length, first)


@dataclass
class Fleet:
    name: str
    rank: np.ndarray
    first: np.ndarray
    p: np.ndarray
    week: np.ndarray
    owner: list
    miles: np.ndarray
    layout: np.ndarray | None = None
    streams: np.ndarray | None = None
    pending: list | None = None
    origin_way: list | None = None

    def totals(self):
        return np.bincount(
            self.rank, weights=self.week.sum(1) * self.miles / 7, minlength=8
        )


def vfo(files):
    data = files["mountain-traffic.bin"].read_bytes()
    r = np.frombuffer(data, "<i4", 41663 * 8, 978556).reshape(-1, 8)
    b = r.view("u1")
    rank = b[:, 27]
    flags = b[:, 28]
    lanes = b[:, 26]
    dates = np.frombuffer(data, "<u2", 121968 // 2, 10497716).reshape(-1, 168)
    index = b[:, 24].astype(int) + 256 * b[:, 25].astype(int)
    week = dates[index].copy()
    owners = []
    origin_way = []
    for i, row in enumerate(table(files["regional"])):
        assert (i, rank[i], lanes[i], index[i], flags[i]) == tuple(
            int(row[k]) for k in ("id", "rank", "n", "profile", "flags")
        )
        owners.append({row["counter"]} if row["counter"] else set())
        origin_way.append(int(row["first"]))
    assert len(owners) == 41663
    for i in np.flatnonzero(flags & 2):
        week[i] = dates[index[i] : index[i] + lanes[i]].sum(0)
    anthem = (
        files["src/anthem.blood"]
        .read_text()
        .split("let week=if west")[1]
        .split("week[index]")[0]
        .replace("i32", "")
    )
    replacement = np.array(list(map(int, re.findall(r"\d+", anthem)))).reshape(2, 168)
    for j, key in enumerate([1489270602, 294934084]):
        (i,) = np.flatnonzero(r[:, 4] == key)
        owners[i] = {"0031546"}
        week[i] = replacement[j]
    raw = int(week.sum())
    assert raw == 90921037
    access = files["src/rimaccess.blood"].read_text().split("_=>")[0]
    holds = re.findall(r"(\d+)=>key==(\d+)", access)
    assert len(holds) == 10
    for i, k in holds:
        i = int(i)
        assert flags[i] == 8 and r[i, 4] == int(k)
        week[i] = 0
    # The two Knight Ranch paths reuse other trips. Do not charge their obsolete baseline.
    week[[28187, 28188]] = 0
    shares = files["src/rimpercent.blood"].read_text().split("_=>")[0]
    factors = re.findall(r"(\d+)=>(\d+)", shares)
    assert len(factors) == 124
    for token, p in factors:
        i = int(token)
        assert flags[i] == 8 and rank[i] == 1
        for dow in range(7):
            h = midnight(date(2027, 1, 10 if dow == 0 else 3 + dow)) // 3600000
            src = week[i, 24 * dow : 24 * dow + 24]
            # Match rim_count cumulative fractional carry by direction/day.
            initial = seed(np.array([997 * int(r[i, 4]) + h]), 1481)[0] // 10000
            src[:] = np.diff(
                (np.r_[0, np.cumsum(src, dtype="i8")] * int(p) + int(initial)) // 100
            )
    p = np.frombuffer(data, "<i4", 4 * 508639, 2311772).reshape(-1, 4)
    fleet = Fleet("VFO1", rank, r[:, 0], p, week, owners, path_miles(p, r[:, 0], True))
    fleet.layout = np.frombuffer(data, "<i2", 2768 // 2, 10494948).reshape(-1, 8)
    fleet.streams = lanes
    fleet.pending = [int(i) for i, _ in holds]
    fleet.origin_way = origin_way
    return fleet


def city(files, district=False):
    data = files[("district" if district else "city") + "-traffic.bin"].read_bytes()
    n = unpack_from("<I", data, 8)[0]
    sources = {} if district else {int(r["key"]): r for r in table(files["city"])}
    rank = []
    parts = []
    owner = []
    weeks = []
    for i in range(n):
        q = 96 + 48 * i
        a, _, idx, key = unpack_from("<4I", data, q + 16)
        count = unpack_from("<H", data, q + 40)[0]
        parts.append(np.frombuffer(data, "<i4", 4 * count, a).reshape(-1, 4))
        rank.append(data[q + 45])
        weeks.append(np.frombuffer(data, "<u2", 168, idx))
        if not district:
            row = sources[key]
            assert int(row["week"]) == weeks[-1].sum()
            owner.append(set(row["stations"].split(",")))
        else:
            owner.append(set())
    p = np.concatenate(parts)
    first = np.cumsum([0] + [len(v) for v in parts[:-1]])
    week = np.array(weeks)
    assert int(week.sum()) == (9280122 if district else 3125658)
    return Fleet(
        "VUD1" if district else "VUC1",
        np.array(rank),
        first,
        p,
        week,
        owner,
        path_miles(p, first),
    )


@dataclass
class Cut:
    site: str
    road: str
    fit: str
    rank: int
    way: int
    origin: complex
    axis: complex
    offsets: tuple
    highway: str
    aadt: int
    layers: tuple
    valid: bool
    source: str


# Only the city ledger is expanded here. The regional fits are already registered.
def urban_anchors(files):
    saved = fit.stream, fit.expansion

    def inside(e, n):
        x, y = fit.screen(e, n)
        l, t, r, b = net.CITY
        return l + 42 <= x < r - 42 and t + 42 <= y < b - 42

    def roads(path):
        with path.open("rb") as f:
            for line in f:
                wid, tile, rank, t, pts = json.loads(line)
                if tile & 1 and rank in (3, 4, 5) and t.get("name"):
                    yield wid, rank, t, pts

    fit.stream = roads
    fit.expansion = inside
    try:
        targets = fit.targets(files["stations"])
        fit.collect(targets.values(), files["ways"])
        found = {
            sid: (o, fit.main_fit(o))
            for sid, o in targets.items()
            if o.s.role == "main"
        }
        fit.conflicts(found)
        for sid, (_, f) in found.items():
            for h in f.picks:
                for sign in (h.travel,) if h.travel else (1, -1):
                    yield {
                        "station": sid,
                        "rank": h.rank,
                        "way": h.wid,
                        "sign": sign,
                        "east_m": h.e,
                        "north_m": h.n,
                        "fit": f.kind,
                    }
    finally:
        fit.stream, fit.expansion = saved


def cuts(files):
    stations = {
        f["attributes"]["Name"]: f["attributes"]
        for f in json.loads(files["stations"].read_text())["features"]
    }
    assert len(stations) == 1449
    regional = list(table(files["anchors"]))
    regional.extend(dict(a, rank=2, fit="ramp") for a in table(files["ramps"]))
    cityrows = list(urban_anchors(files))
    targets = {int(row["way"]) for row in regional + cityrows}
    ways = {}
    with files["ways"].open("rb") as f:
        for line in f:
            if int(line[1 : line.index(b",")]) in targets:
                wid, _mask, _rank, t, p = json.loads(line)
                ways[wid] = (t, p)
    assert len(ways) == len(targets)
    result = []
    for source, group in [("outer", regional), ("city", cityrows)]:
        for a in group:
            sid, sign, wid, rank = (
                a["station"],
                int(a["sign"]),
                int(a["way"]),
                int(a["rank"]),
            )
            attrs = stations[sid]
            t, p = ways[wid]
            z = complex(float(a["east_m"]), float(a["north_m"]))
            q = [complex(*fit.ground(x, y)) for _, x, y in p]
            found = []
            for x, y in pairwise(q):
                if x == y:
                    continue
                u = y - x
                foot = x + min(1, max(0, ((z - x) / u).real)) * u
                found.append((abs(foot - z), u / abs(u)))
            gap, vec = min(found, key=lambda r: r[0])
            assert gap < 0.003, (sid, wid, gap)
            axis = vec * sign
            dirs = net.directions(t)
            offsets = net.lanes(t, sign, len(dirs) == 1, rank)[1]
            signed = sign * wid
            structure = tuple(
                t[k]
                for k in ("bridge", "tunnel", "layer")
                if t.get(k) not in (None, "0", "no", "false")
            )
            hit = Cut(
                sid,
                attrs["ROUTE_NAME"],
                a["fit"],
                rank,
                signed,
                z,
                axis,
                offsets,
                t["highway"],
                int(attrs["AADT_2025"]),
                structure,
                bool(offsets and sign in dirs),
                source,
            )
            result.append(hit)
    # City selected positions must replay against the signed VUC1 source list.
    selected = defaultdict(set)
    for r in table(files["city"]):
        for sid in r["stations"].split(","):
            selected[sid].update(map(int, r["signed_ways"].split(",")))
    assert len(selected) == 85
    pinned = [v for v in result if v.site in selected]
    assert len(pinned) == 170 and all(v.way in selected[v.site] for v in pinned)
    return result


BASE = ground(830.8245 * 64, 513.8031 * 64)


def contacts(cuts, points, first, rank, dense):
    """Cross the oriented survey normal, excluding coincident end vertices.
    Half-open along the trajectory. Accept VLF1 only at the expected physical
    through offset. An exactly coincident lane may have only one path owner.
    """
    # Compact index over survey cuts, so the memory budget does not
    # depend on the number of registered road vertices. Long chords
    # fall back to direct radius checks over the 1,644 oriented cuts.
    width = 120
    origin = np.array([r.origin for r in cuts])
    bins = defaultdict(list)
    for i, z in enumerate(origin):
        cell = int(z.real // width) * 10000 + int(z.imag // width)
        for dy in (-1, 0, 1):
            for dx in (-10000, 0, 10000):
                bins[cell + dx + dy].append(i)
    keys = np.array(sorted(bins))
    candidates = defaultdict(list)
    for k in range(0, len(points) - 1, 45000):
        heads = ground(*points[k : k + 45001, :2].T) - BASE
        a, b = heads[:-1], heads[1:]
        mid = (a + b) / 2
        radius = abs(b - a) * 0.5 + 23
        # Skip the non-road jump between the ends of two independent paths.
        joins = first[(first > k) & (first <= k + len(a))] - 1 - k
        radius[joins] = 0
        cell = np.floor(mid.real / width).astype(int) * 10000 + np.floor(
            mid.imag / width
        ).astype(int)
        nearby = keys[np.minimum(np.searchsorted(keys, cell), len(keys) - 1)] == cell
        which = np.flatnonzero((nearby | (radius > width)) & (radius > 0))
        rows = np.searchsorted(first, k + which, side="right") - 1
        for j, row in zip(which, rows):
            if radius[j] == 0:
                continue
            if radius[j] > width:
                group = np.flatnonzero(abs(origin - mid[j]) <= radius[j])
            else:
                group = bins[cell[j]]
            delta = b[j] - a[j]
            if radius[j] == 0 or abs(delta) < 0.02:
                continue
            for i in group:
                if abs(origin[i] - mid[j]) > radius[j]:
                    continue
                cut = cuts[i]
                if not cut.valid:
                    continue
                # VLF1 stores the maximum rank over a chain. The other
                # packets can use a different representative rank.
                if dense and rank[row] < cut.rank:
                    continue
                rel = (a[j] - cut.origin) / cut.axis
                step = delta / cut.axis
                if step.real < 0.985 * abs(step):
                    continue
                frac = -rel.real / step.real
                if not 0 <= frac < 1:
                    continue
                off = -(rel + frac * step).imag
                if dense:
                    lane = min(cut.offsets, key=lambda x: abs(off - x / 10))
                    if abs(off - lane / 10) > 0.85:
                        continue
                else:
                    if abs(off) > max(map(abs, cut.offsets)) / 10 + 2:
                        continue
                    lane = 0
                ms = points[k + j, 2] + frac * (points[k + j + 1, 2] - points[k + j, 2])
                candidates[i].append((int(row), lane, float(off), float(ms)))
    return candidates


def vfc(parent, files):
    """The continuation has no separate roster. Only charge its central distance."""
    data = files["freeway-interior.bin"].read_bytes()
    pieces = []
    ranks = []
    miles = []
    weeks = []
    for i in range(12):
        q = 96 + 48 * i
        first, _, src, _key, _, duration, n = unpack_from("<6IH", data, q + 16)
        parent_id = src if i < 8 else 14567 if i < 10 else 14568
        p = np.frombuffer(data, "<i4", 4 * n, first).reshape(-1, 4)
        lo = 140303 if i == 5 else 0
        hi = 471438 if i == 4 else duration
        mask = (p[:-1, 2] >= lo) & (p[:-1, 2] < hi)
        assert (p[:, 2] == lo).any() and (p[:, 2] == hi).any()
        z = abs(ground(*np.diff(p[:, :2], axis=0).T)) / MILE
        miles.append((z * mask * portion(p[:-1, :2], p[1:, :2], net.CITY)).sum())
        weeks.append(parent.week[parent_id])
        ranks.append(data[q + 45])
        pieces.append(p)
    first = np.cumsum([0] + [len(p) for p in pieces[:-1]])
    return Fleet(
        "VFC1",
        np.array(ranks),
        first,
        np.concatenate(pieces),
        np.array(weeks),
        [set() for _ in weeks],
        np.array(miles),
    )


def home_proxy(files):
    # Existing VNH1 base residential geometry × household stock, not the
    # private driver schedule. Skip all 387 optional estate routes.
    data = files["neighborhood-trips.bin"].read_bytes()
    pairs, _, base = unpack_from("<3I", data, 4)
    assert pairs == 50603
    raw = np.frombuffer(data, "<u4", 10 * pairs, 32).reshape(-1, 10)
    p = np.frombuffer(data, "<i4", offset=base).reshape(-1, 3)
    mass = np.maximum(1, (raw[:50216, 7].astype("i8") * 9424 + 5000) // 10000) / 1000
    length = np.empty(50216)
    # Bound temporaries by processing blocks of 512 pairs.
    for k in range(0, len(mass), 512):
        j = min(len(mass), k + 512)
        legs = raw[k:j, :2].ravel()
        span = p[legs[0] : raw[j, 0]]
        miles = path_miles(span, legs - legs[0])
        length[k:j] = miles.reshape(-1, 2).sum(1)
    return mass.sum(), (mass @ length) / mass.sum(), (mass @ length) * 1.53


@dataclass
class Site:
    sid: str
    cuts: list
    dense: list
    by_owner: dict
    observed: float
    complete: bool
    confirmed: bool
    target_owner: str
    loose: int
    ambiguous: bool
    near: list
    bycut: list

    @property
    def booked(self):
        return sum(self.by_owner.values())

    @property
    def lanes(self):
        return sorted({v[0] for way in self.dense for v in way})


def survey(flow, files, fleets):
    cs = cuts(files)
    hits = contacts(cs, flow.f.p, flow.pt, flow.r["f4"], True)
    owners = [contacts(cs, g.p, g.first, g.rank, False) for g in fleets]
    named = defaultdict(set)
    for g in fleets:
        for k, keys in enumerate(g.owner):
            for sid in keys:
                named[sid].add((g.name, k))
    groups = defaultdict(list)
    for i, c in enumerate(cs):
        groups[c.site].append(i)
    result = []
    for sid, ix in sorted(groups.items()):
        cuts_here = [cs[i] for i in ix]
        ways = []
        debit = defaultdict(float)
        loose = 0
        complete = True
        ambiguous = False
        actual = set()
        near = []
        per_direction = []
        bycut = []
        for i in ix:
            cut = cs[i]
            offsets = Counter(h[1] for h in hits[i])
            if not cut.valid or offsets != Counter(cut.offsets):
                complete = False
            if any(n > 1 for n in offsets.values()):
                ambiguous = True
            ways.append([(int(flow.li[k]), k, l, o, ms) for k, l, o, ms in hits[i]])
            loose += sum(abs(off - lane / 10) > 0.35 for _, lane, off, _ in hits[i])
            before = len(actual)
            bycut.append([])
            for f, bycut_hits in zip(fleets, owners):
                for idx, _, off, ms in bycut_hits[i]:
                    if f.name == "VUC1":
                        # VUC points include the actual physical lateral offset.
                        vals = sorted((abs(h[3] - off), h[0]) for h in ways[-1])
                        if (
                            vals
                            and vals[0][0] < 1.1
                            and (len(vals) == 1 or vals[1][0] > 2.3)
                        ):
                            near.append(vals[0][1])
                    if (f.name, idx) in actual:
                        ambiguous = True
                    else:
                        actual.add((f.name, idx))
                        bycut[-1].append((f.name, idx))
                        debit[f.name] += float(f.week[idx].sum()) / 7
            per_direction.append(len(actual) - before)
        if len({v[0] for row in ways for v in row}) != sum(map(len, ways)):
            ambiguous = True
        if any(v.layers for v in cuts_here):
            ambiguous = True
        complete &= not ambiguous
        confirmed = (
            bool(named[sid])
            and named[sid] == actual
            and all(k == 1 for k in per_direction)
        )
        owners_at_site = {name for name, _ in named[sid]}
        if len(owners_at_site) > 1:
            raise ValueError(f"Multiple registered fleets claim {sid}")
        registered = next(iter(owners_at_site), "")
        result.append(
            Site(
                sid,
                cuts_here,
                ways,
                dict(debit),
                cuts_here[0].aadt,
                complete,
                confirmed,
                registered,
                loose,
                ambiguous,
                near,
                bycut,
            )
        )
    return result
