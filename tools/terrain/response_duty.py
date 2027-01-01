"""Reproduce the supplemental moving-response scenario from --service-audit.

Use counts of occupied milliseconds rather than counting every short section
as a dispatched vehicle. The anchors and limitations are in SERVICE-COUNTS.md.
The arrays contain Pacific two-hour blocks, midnight first.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

# Public Metro Calls for Service 2026 layer, Year=2026 and Month in 1..11.
# Group by Hour, sum count(Year) in pairs. A published call can be routine.
METRO = (
    44415,
    32864,
    26699,
    37431,
    62206,
    69678,
    71497,
    75311,
    72011,
    65966,
    65237,
    57329,
)
# ICMA study of Las Vegas Fire & Rescue, July 2011 through June 2012,
# table 50. Pair the warning response counts and weight the travel time
# in each pair by the original hourly denominators. Seconds are rounded.
WARNING = (3928, 3208, 2794, 3648, 5504, 6655, 6720, 7109, 7057, 6635, 5984, 4987)
TRAVEL_S = (285, 288, 285, 264, 237, 234, 237, 240, 246, 243, 249, 266)
# Scenario choices. No real-time police priority count is available.
PATROL_FRACTION = 0.10
RESCUE_FRACTION = 64229 / 85226
METRO_CALLS = 276076 + 442638
COUNTY_INITIAL = 149819
CITY_CALLS = 129413
COUNTY_SECONDS = 331
CITY_SECONDS = 252
DAYS = 365
BLOCK_MS = 7200000


def targets(role):
    """Mean concurrent moving response units attributed to each start block."""
    if role == 1:
        seconds = METRO_CALLS * PATROL_FRACTION * COUNTY_SECONDS
        shape = METRO
    elif role == 2:
        seconds = (
            COUNTY_INITIAL * COUNTY_SECONDS + CITY_CALLS * CITY_SECONDS
        ) * RESCUE_FRACTION
        shape = [n * t for n, t in zip(WARNING, TRAVEL_S, strict=True)]
    else:
        raise ValueError("No circulating emergency duty for this role")
    return [seconds * x / sum(shape) / DAYS / (BLOCK_MS / 1000) for x in shape]


def entries(lines):
    rows = {}
    daily = {}
    for row in csv.reader(lines):
        if len(row) < 2 or row[0] not in {"shift", "dense"}:
            continue
        if row[1] == "day_ms":
            continue
        date, role = map(int, row[1:3])
        if role == 0:
            continue
        if role not in (1, 2, 3):
            raise ValueError("Unknown role")
        if row[0] == "dense":
            key = (date, role)
            if key in daily or len(row) != 18:
                raise ValueError("Expected one daily result for each role")
            daily[key] = int(row[10]), int(row[17])
            continue
        slot, wall, active = map(int, row[3:])
        key = (date, role, slot)
        if key in rows or not 0 <= slot < 12 or not 0 <= active <= wall:
            raise ValueError("Invalid origin block")
        if role == 3 and active:
            raise ValueError("Warning bar assigned to a routine pickup")
        rows[key] = wall, active
    dates = sorted({r[0] for r in rows})
    if not dates or len(rows) != 36 * len(dates) or len(daily) != 3 * len(dates):
        raise ValueError("Need twelve blocks per day per role")
    result = defaultdict(lambda: [0, 0])
    for date in dates:
        for role in (1, 2, 3):
            blocks = [rows[date, role, j] for j in range(12)]
            if tuple(map(sum, zip(*blocks))) != daily.get((date, role)):
                raise ValueError("Origin blocks disagree with occupied time")
            for j, (wall, active) in enumerate(blocks):
                result[role, j][0] += wall
                result[role, j][1] += active
    return len(dates), result


def rates(lines):
    days, totals = entries(lines)
    for role in (1, 2):
        for k, target in enumerate(targets(role)):
            wall, active = totals[role, k]
            if not wall:
                raise ValueError("No eligible assignments in a target block")
            occupied = wall / (days * BLOCK_MS)
            ppm = round(target / occupied * 1000000)
            if not 0 < ppm <= 1000000:
                raise ValueError("Duty exceeds the admitted fleet")
            yield role, k, ppm, occupied, active / (days * BLOCK_MS), target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    with args.audit.open() as f:
        rows = list(rates(f))
    print("role,block,ppm,eligible,active,target")
    for role, block, ppm, eligible, active, target in rows:
        print(f"{role},{block},{ppm},{eligible:.6f},{active:.6f},{target:.6f}")


if __name__ == "__main__":
    main()
