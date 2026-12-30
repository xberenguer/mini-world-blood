#!/usr/bin/env python3
"""Compare simulated I-15 passages and arrival bursts. No network access.

Run in a prepared desktop map directory. See docs/I15FLOW.md for dates,
sources and the distinction between observed hours and modeled headways.
"""

import argparse
import csv
import subprocess
from pathlib import Path

HOUR = 3_600_000
FIRST = 1760979600000  # Oct 20 2025, 10:00 PDT
SITES = ("0030074", "0030067", "0030061", "0031021")
# Six complete dates in the overlapping NDOT reports, Oct 21-26, 2025.
# Use NB and SB separately. One vehicle can be recorded at multiple sites.
SURVEY = {"0030074": (923148, 950351), "0031021": (651885, 557736)}
PEAK = 1798592400000
NIGHT = 1798538400000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(program, *args):
    run = subprocess.run([program, *map(str, args)], text=True,
                         check=True, stderr=subprocess.PIPE)
    rows = csv.DictReader(run.stderr.splitlines())
    for row in rows:
        require(None not in row and None not in row.values(), "Bad diagnostic row")
        yield row


def counts(rows):
    hours = {}
    for r in rows:
        station = r["station"]
        key = int(r["utc_hour_ms"]), station
        require(key not in hours, f"Repeated hour at {key}")
        values = []
        for direction in ("NB", "SB"):
            n = int(r[direction])
            split = [int(r[f"{direction}_{lane}"])
                     for lane in ("outer", "inner", "middle")]
            require(min(split) >= 0 and sum(split) == n, f"Bad lane totals at {key}")
            values.append(n)
        hours[key] = values
    require(set(hours) == {(FIRST+i*HOUR, s) for s in SITES for i in range(166)},
            "Expected all 166 hours at each of four stations")
    for station, observed in SURVEY.items():
        for index, direction in enumerate(("NB", "SB")):
            simulated = sum(hours[FIRST+i*HOUR, station][index] for i in range(14, 158))
            require(simulated > 0, f"No traffic at {station} {direction}")
            actual = observed[index]
            print(f"{station} {direction}   {simulated:,} / {actual:,} "
                  f"({100*simulated/actual:.2f}%)")


def windows(rows):
    bins = {}
    for r in rows:
        key = int(r["utc_start_ms"]), r["direction"]
        require(key not in bins, f"Repeated window at {key}")
        bins[key] = (int(r["control"]), int(r["groups"]))
        require(min(bins[key]) >= 0, f"Negative traffic at {key}")
    require(set(bins) == {(h+i*10000, d) for h in (PEAK, NIGHT)
                          for i in range(360) for d in ("S", "N")},
            "Expected two full hours of contiguous ten-second windows each way")
    for direction in ("S", "N"):
        for hour, label in ((PEAK, "17:00"), (NIGHT, "02:00")):
            old, new = zip(*(bins[hour+i*10000, direction] for i in range(360)))
            require(min(sum(old), sum(new)) > 0, "Missing traffic")
            if hour == PEAK:
                require(sum(n >= 9 for n in new) > sum(n >= 9 for n in old),
                        f"Missing arrival groups at {label} {direction}")
            else:
                require(min(new) == 0, f"Missing late-night gap {direction}")
            for name, series in (("control", old), ("groups", new)):
                print(f"{label} {direction} {name:7} {sum(series):,}   "
                      f"range {min(series)}-{max(series)} per 10 s   "
                      f"empty {series.count(0)}   nine or more {sum(n >= 9 for n in series)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projector", type=Path)
    binary = parser.parse_args().projector.resolve(strict=True)
    counts(records(binary, "--i15-lines", FIRST, 166))
    windows(records(binary, "--i15-flow", "--windows", PEAK, NIGHT))
