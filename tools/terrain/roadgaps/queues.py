"""Certify local VLF1 queue spacing at full attendance, including the wrap.

Use the original checked Las Vegas packets. No media, live controller feed,
individual trips or camera samples are inputs. Road geometry © OpenStreetMap
contributors, ODbL 1.0.
"""

import argparse
import itertools
from collections import Counter
from hashlib import sha256
from math import ceil
from pathlib import Path
from struct import unpack_from

import numpy as np

PERIOD = 120000
FLOW = "ffe62eccc8fc619d46d635f2805c8d318a47ce81301da8e1f1bcb35f6151cacf"


def ground(x, y):
    """Signed Q64 strip coordinates to east and north metres."""
    return ((0.195327 * x - 0.267761 * y) - 1j * (0.186376 * x + 0.277079 * y)) / (
        64 * 0.104025233969
    )


class Flow:
    def __init__(self, root):
        with (root / "valley-flow.bin").open("rb") as f:
            data = f.read(45908609)
        if sha256(data).hexdigest() != FLOW:
            raise ValueError("Unregistered VLF1")
        runs, points, slots = unpack_from("<3I", data, 24)
        self.r = np.frombuffer(data, "<4i4,<i4,<u2,u1,u1,<i4,<i4,<i4,<i4", 214044, runs)
        self.p = np.frombuffer(data, "<i4", (slots - points) // 4, points).reshape(
            -1, 3
        )
        self.s = np.frombuffer(data, "<i4", offset=slots).reshape(-1, 3)
        self.span = self.p[self.r["f1"] + self.r["f2"] - 1, 2]

    def lane(self, i):
        a, n, m, _, b = (int(self.r["f" + str(k)][i]) for k in range(1, 6))
        x, y, t = self.p[a : a + n].T
        return ground(x, y), t, self.s[b : b + m].tolist()


def continuous(t, span, slot):
    """Continuous extension. Each integer trajectory differs by less than 1 ms."""
    entry, total, back = slot
    age = t - entry
    if not back or total == span:
        return min(age, span)
    at = span - back
    r = max(1, min(1300, back, at))
    x = age - at
    y = x - (total - span)

    def ramp(z):
        return z if z >= r else 0 if z <= -r else (z + r) ** 2 / (4 * r)

    return age - ramp(x) + ramp(y)


def breaks(span, slot):
    t, total, back = slot
    if not back or total == span:
        return (t + span,) if total > span else ()
    r = max(1, min(1300, back, span - back))
    return (
        t + span - back - r,
        t + span - back + r,
        t + total - back - r,
        t + total - back + r,
    )


def clearance(span, slots, advance=0):
    """Least projected clock difference for consecutive slots.

    Advance the follower's entire path for the adverse time displacement.
    Between ramp edges the difference is quadratic. Recover it in local
    coordinates at both ends and the midpoint, then test its vertex.
    Overlap ends when the leader leaves. Include both limiting points.
    """
    bound = span
    for j, (t, total, back) in enumerate(slots):
        a = slots[j - 1]
        b = (t - advance + (0 if j else PERIOD), total, back)
        end = a[0] + a[1]
        if end <= b[0]:
            continue

        def gap(x, a=a, b=b):
            return continuous(x, span, a) - continuous(x, span, b)

        edges = sorted(
            [b[0], end] + [x for v in (a, b) for x in breaks(span, v) if b[0] < x < end]
        )
        y = gap(edges[0])
        bound = min(bound, y)
        for left, right in itertools.pairwise(edges):
            z = gap(right)
            mid = gap((left + right) / 2)
            bound = min(bound, z)
            slope = (z - y) / 2
            curve = (y + z) / 2 - mid
            if curve > 0 and abs(slope) < 2 * curve:
                bound = min(bound, mid - slope * slope / (4 * curve))
            y = z
    # Rounding a ramp twice can move one pose by just under 1 ms.
    return bound - 2.001


def speeds(q, t):
    # A lower bound on straight-line pitch, including on curves.
    axis = q[-1] - q[0]
    rate = np.diff(q) / np.diff(t)
    low = 0.0 if not axis else float(np.min((rate * axis.conjugate()).real) / abs(axis))
    return low, float(np.max(abs(rate)))


def upstream(flow, i, q, low, span, slots):
    """Prove clearance to the car still approaching the entry seam.

    In the leader's projected frame both runs must move forwards and
    have exactly one common endpoint. Find a time by which the leader is
    5.2 m past it and before which its follower is 5.2 m short of it.
    The follower's exit ramp is immutable, even for two repaired runs.
    """
    r = flow.r
    if int(r["f8"][i]) & 1:
        return True
    if not i or r["f6"][i - 1] != r["f6"][i]:
        return False
    z, t, other = flow.lane(i - 1)
    if z[-1] != q[0] or len(other) != len(slots):
        return False
    axis = (q[-1] - q[0]) / abs(q[-1] - q[0])
    dist = ((z[-1] - z) * axis.conjugate()).real
    if np.any(np.diff(dist) >= 0) or dist[0] < 6:
        return False
    prev = int(t[-1])
    for j, slot in enumerate(slots):
        start, _, back = slot
        if span - back >= 1300 + 5.2 / low:
            continue
        k = (j + 1) % len(slots)
        gap = (slots[k][0] - start) % PERIOD
        prior = other[k]
        if int(r["f7"][i - 1]) + prior[0] + prior[1] != int(r["f7"][i]) + slots[k][0]:
            return False
        for tail in (800, 600, 1000, 1200, 1400):
            if tail >= prior[1] or gap < tail:
                continue
            after = continuous(start + gap - tail, span, slot) - 1
            before = continuous(prior[0] + prior[1] - tail, prev, prior) + 1
            if low * after >= 5.2 and np.interp(before, t, dist) >= 5.2:
                break
        else:
            return False
    return True


def free_entry(flow, i, q, low, span, slots):
    """A short free feeder may be just the end of a longer approach.

    Follow at most two uninterrupted pieces, or stop at the verified
    origin. The lead must be clear as soon as the next driver can be
    within 5.2 m of the join. Round the lookback outwards.
    """
    axis = (q[-1] - q[0]) / abs(q[-1] - q[0])
    tail = 0
    for j in (i - 1, i - 2):
        if j < 0 or flow.r["f6"][j] != flow.r["f6"][i]:
            return False
        z, t, queue = flow.lane(j)
        if (
            z[-1] != q[0]
            or len(queue) != len(slots)
            or any(total != t[-1] for _, total, _ in queue)
        ):
            return False
        d = ((z[-1] - z) * axis.conjugate()).real
        if np.any(np.diff(d) >= 0):
            return False
        if j == i - 1:
            distance = d
            times = t
        else:
            distance = np.r_[d[:-1] + distance[0], distance]
            times = np.r_[t[:-1], t[-1] + times]
        if distance[0] >= 5.2 or int(flow.r["f8"][j]) & 1:
            tail = min(
                int(times[-1]),
                ceil(times[-1] - np.interp(5.2, distance[::-1], times[::-1])) + 2,
            )
            break
        q = z
    if not tail:
        return False
    for j, s in enumerate(slots):
        gap = (slots[(j + 1) % len(slots)][0] - s[0]) % PERIOD
        if gap < tail or low * (continuous(s[0] + gap - tail, span, s) - 1) < 5.2:
            return False
    return True


def checked_pair(a, b, t, distance, low, high):
    """Use the clock bound first. A slow bend can make it too loose.

    Only then compare the two projected positions at every integer ms.
    Both entries are already unwrapped. The pair test includes the wrap
    back to a as well, a conservative extra check.
    """
    span = int(t[-1])
    gap = clearance(span, [a, b])
    if gap * low >= 5.02:
        return True
    if (gap + 3) * high < 5.02:
        return False
    ticks = np.arange(b[0], a[0] + a[1])

    def position(slot):
        start, total, back = slot
        age = ticks - start
        if back > 0 and total > span:
            r = max(1, min(1300, back, span - back))
            x = age - (span - back)

            def ramp(v):
                return np.where(v >= r, v, np.clip(v + r, 0, 2 * r) ** 2 // (4 * r))

            age = age - ramp(x) + ramp(x - total + span)
        return np.interp(np.minimum(span - 1, age), t, distance)

    return bool(np.all(position(a) - position(b) >= 5.02))


def storage(flow, i, q, t, slots, low, high, arms):
    """Keep the head of each burst. Repack only its saturated tail."""
    span = int(t[-1])
    cap = span * 4 // 5
    if low <= 0 or not arms:
        return
    exits = [t0 + n for t0, n, _ in slots]
    gap = [(x - exits[j - 1]) % PERIOD for j, x in enumerate(exits)]
    start = gap.index(max(gap))
    groups = []
    for k in range(len(slots)):
        j = (start + k) % len(slots)
        if not k or gap[j] != 1950:
            groups.append([])
        groups[-1].append(j)
    bursts = [g for g in groups if len(g) > 1 and slots[g[-1]][2] == cap]
    # Leave the entire last 5.2 m unchanged. Check the entry separately.
    margin = 1300 + ceil(5.2 / low)
    if not bursts or cap < margin:
        return
    distance = ((q - q[0]) / (q[-1] - q[0])).real * abs(q[-1] - q[0])

    def available(value):
        return any(a <= span - value < b for a, b in arms)

    def entry(plan):
        return upstream(flow, i, q, low, span, plan) or free_entry(
            flow, i, q, low, span, plan
        )

    def pair(plan, j):
        curr = plan[j].copy()
        if not j:
            curr[0] += PERIOD
        return checked_pair(plan[j - 1], curr, t, distance, low, high)

    def clear(plan, partial):
        for j in range(len(plan)):
            if partial and plan[j] == slots[j] and plan[j - 1] == slots[j - 1]:
                continue
            if not pair(plan, j):
                return False
        return entry(plan)

    # Prefer the original 6.8 m pitches up to the cap. Retain the
    # smallest change when the extra tail fits in the unoccupied strip.
    for target in (5.65, 5.4, 5.2, 5.08):
        pitch = ceil(target / low) + 3
        proposed = [s.copy() for s in slots]
        valid = True
        for group in bursts:
            prev = 0
            for k, j in enumerate(group):
                old = slots[j][2]
                room = span - ceil(6.2 / low) - (len(group) - 1 - k) * pitch
                value = min(room, max(prev + pitch, old))
                if value != old and (
                    min(old, value) < margin
                    or value - prev < pitch
                    or not available(value)
                ):
                    valid = False
                    break
                proposed[j][2] = value
                prev = value
        if valid and clearance(span, proposed) * low >= 5.02 and entry(proposed):
            return proposed, False

    # Work back from several tail limits, skipping crossed pavement.
    # If a full solution is impossible, move only an independently
    # checked suffix. Both neighbours of every changed slot must clear.
    best, count = None, 0
    limits = (ceil(6.2 / low), margin, max(margin, span - cap), ceil(5.3 / low))
    for rate in (low, abs(q[-1] - q[0]) / span):
        for target in (5.65, 5.4, 5.2, 5.08):
            pitch = ceil(target / rate) + 3
            for tail in limits:
                proposed = [s.copy() for s in slots]
                valid = True
                for group in bursts:
                    room = span - tail
                    for j in reversed(group):
                        old = slots[j][2]
                        value = min(room, old) if old < cap else room
                        if value != old and not available(value):
                            value = max(
                                (
                                    min(value, span - a)
                                    for a, b in arms
                                    if span - b < value
                                ),
                                default=0,
                            )
                        if old <= room and value < old:
                            value = old
                        if value != old and min(old, value) < margin:
                            valid = False
                            break
                        proposed[j][2] = value
                        room = value - pitch
                if valid and clear(proposed, False):
                    return proposed, False
                for j, s in enumerate(proposed):
                    if s[2] < slots[j][2]:
                        proposed[j] = slots[j].copy()
                for j, s in enumerate(proposed):
                    if s != slots[j] and not pair(proposed, j):
                        proposed[j] = slots[j].copy()
                n = sum(a != b for a, b in zip(proposed, slots))
                if n > count and clear(proposed, True):
                    best, count = proposed, n
    if best:
        return best, True


def solve(flow, root):
    if __package__:
        from .space import clear
    else:
        from space import clear

    owners = np.repeat(np.arange(len(flow.r)), flow.r["f3"])
    capped = np.zeros(len(flow.r), bool)
    capped[
        owners[(flow.s[:, 2] == flow.span[owners] * 4 // 5) & (flow.s[:, 2] > 0)]
    ] = True
    stats = Counter(capped=int(capped.sum()))
    changes = {}
    for i, arms in clear(root, flow, capped, stops=True):
        q, t, slots = flow.lane(i)
        span = int(t[-1])
        low, high = speeds(q, t)
        if clearance(span, slots) * low >= 5.02:
            stats["already clear"] += 1
            continue
        result = storage(flow, i, q, t, slots, low, high, arms)
        if result is None:
            stats["no certificate"] += 1
            continue
        proposed, partial = result
        stats["suffix" if partial else "full"] += 1
        first = int(flow.r["f5"][i])
        for j, (a, b) in enumerate(zip(slots, proposed)):
            if a != b:
                assert a[:2] == b[:2] and a[1] > span and 0 < b[2] < span
                assert any(lo <= span - b[2] < hi for lo, hi in arms)
                changes[first + j] = b[2]
    return changes, stats


def table(name, rows):
    lines = [
        "namespace projector",
        "",
        "// Generated from the registered Nevada schedules. OSM contributors, ODbL 1.0.",
        f"const {name}:[u64;{len(rows)}]=[",
    ]
    for i in range(0, len(rows), 4):
        lines.append("    " + ",".join(f"0x{v:016x}" for v in rows[i : i + 4]) + ",")
    return "\n".join(lines + ["]", ""])


def emit(flow, changes):
    rows = []
    for j, new in sorted(changes.items()):
        old = int(flow.s[j, 2])
        assert 0 < old < 1 << 20 and 0 < new < 1 << 20
        rows.append((j << 40) | (old << 20) | new)
    return table("ROADGAP_SLOTS", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    flow = Flow(args.root)
    changes, stats = solve(flow, args.root)
    with args.output.open("x") as out:
        out.write(emit(flow, changes))
    print(dict(stats), len(changes), "slots")
