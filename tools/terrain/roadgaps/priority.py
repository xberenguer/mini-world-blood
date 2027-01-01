"""Propose within-lane VLF1 response time margins, never a signal grant.

At full demand the worst case is a yielding leader followed by an
advancing car. Move the entire second booking earlier by the sum of
both bounds. Recheck all adjacent pairs, including the two-minute wrap.
Geometry © OpenStreetMap contributors, ODbL 1.0.
"""

import argparse
from collections import Counter
from pathlib import Path

if __package__:
    from .queues import Flow, clearance, speeds, table
    from .space import TICK, clear
else:
    from queues import Flow, clearance, speeds, table
    from space import TICK, clear


def eligible(flow):
    r = flow.r
    x, y, u, v = r["f0"].T
    # Exclude the illustrated core and its edges, airport and resort
    # approaches, special closures, local service aisles and freeways.
    excluded = (x < 2520) & (u > -1150) & (y < 2130) & (v > -1950)
    excluded |= (x < 4310) & (u > 1770) & (y < 3000) & (v > 80)
    return (
        ~excluded
        & (r["f8"] < 4)
        & (r["f4"] >= 2)
        & (r["f4"] <= 5)
        & (flow.span >= 6000)
        & (r["f3"] >= 2)
    )


def region(flow, i, arms):
    span = int(flow.span[i])
    options = []
    q, t, slots = flow.lane(i)
    low, high = speeds(q, t)
    if low < max(0.005, 0.85 * high) or high > 0.017:
        return
    # A stop must still have a full, unmodified approach and release
    # at both section boundaries. Stay away from all mapped contacts.
    for a, b in arms:
        start = max(a // TICK + 1, 6)
        end = min(b // TICK - 1, (span - 1200) // TICK)
        if end - start < 24:
            continue
        stops = 0
        for _, total, back in slots:
            pos = span - back
            if (
                total - span >= 7000
                and back > 0
                and start * TICK + 1200 < pos < end * TICK - 1200
            ):
                stops += 1
        options.append((stops, end - start, start, end))
    if not options:
        return
    # Queue repairs only apply below 5.02 m in the ordinary timetable.
    # Require original clearance independently of the setback table.
    if clearance(span, slots) * low < 5.75:
        return
    stops, width, start, end = max(options)
    for ms in (3000, 2500, 2000, 1650, 1450, 1250, 1050, 850, 650, 450):
        if ms > width * TICK // 10 + 350:
            continue
        if clearance(span, slots, ms) * low < 5.75:
            continue
        return start, end, ms, stops


def encode(flow, i, start, end, ms):
    r = flow.r[i]
    check = (
        int(r["f6"]) + 37 * int(flow.span[i]) + 191 * int(r["f3"]) + 13 * int(r["f4"])
    ) % 65521
    assert 0 <= i < 1 << 18 and 0 < start < end < 1 << 12
    assert ms % 50 == 0 and 0 < ms < 3200
    return (i << 46) | (check << 30) | (start << 18) | (end << 6) | (ms // 50)


def compile_rows(flow, intervals):
    rows, stats = [], Counter()
    for i, arms in intervals:
        stats["screened"] += 1
        if not arms:
            continue
        chosen = region(flow, i, arms)
        if not chosen:
            continue
        a, b, ms, stops = chosen
        rows.append(encode(flow, i, a, b, ms))
        stats["certified"] += 1
        stats["with holds"] += int(stops > 0)
        stats["hold slots"] += stops
    return rows, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    flow = Flow(args.root)
    rows, stats = compile_rows(flow, clear(args.root, flow, eligible(flow), True))
    with args.output.open("x") as out:
        out.write(table("RESPONSE_INTERVALS", rows))
    print(dict(stats))
