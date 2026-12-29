#!/usr/bin/env python3
"""Reproduce hourly means from two small public FHWA TMAS selections."""

from argparse import ArgumentParser
from collections import defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean


STATIONS = [
    ("PRIMM", 2, 310, "6000dcb5d18363ac4c2572af2ef0448f4cd213e35cb81e0ec70a298247cdc0b6"),
    ("JEAN", 3, 332, "9d9c4deedf211bd46e20242fe46e583b6d3f097350ef639f5a753d0c18655509"),
]


def hours(path, lanes, complete, digest):
    records = json.loads(path.read_bytes())
    records.sort(key=lambda r: (r["month"], r["day"], r["lane"], r["hours"]))
    wire = json.dumps(records, sort_keys=True, separators=(",", ":")).encode()
    if sha256(wire).hexdigest() != digest:
        raise ValueError(f"{path} does not match the public 2023 selection")
    days = defaultdict(dict)
    for r in records:
        d = date(2023, int(r["month"]), int(r["day"]))
        h, lane, count = int(r["hours"][:2]), int(r["lane"]), int(r["veh_count"])
        if (h not in range(24) or r["hours"] != f"{h:02}:00" or
                not 1 <= lane <= lanes or (h, lane) in days[d] or count < 0 or
                (d.weekday() + 1) % 7 != int(r["day_of_week"]) - 1):
            raise ValueError(f"unexpected count at {d} hour {h} lane {lane}")
        days[d][h, lane] = count
    groups = [[] for _ in range(7)]
    for d, values in days.items():
        if len(values) == 24 * lanes:
            groups[(d.weekday() + 1) % 7].append(values)
    if sum(map(len, groups)) != complete or not all(groups):
        raise ValueError("missing complete days")
    totals = [[sum(d[h, lane] for d in dates) for lane in range(1, lanes + 1)]
              for dates in groups for h in range(24)]
    return list(map(len, groups)), totals


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("primm", type=Path, help="031110 northbound TMAS 2023 JSON")
    ap.add_argument("jean", type=Path, help="035440 northbound TMAS 2023 JSON")
    args = ap.parse_args()
    print("namespace projector")
    print("\n// FHWA TMAS 2023 northbound. See docs/world/OPPOSING.md.")
    print("// Complete-day counts Sunday to Saturday, then hourly lane sums")
    print("// from right to left. Regenerate with tools/terrain/check_i15_hours.py.")
    for path, (name, lanes, complete, digest) in zip((args.primm, args.jean), STATIONS):
        n, totals = hours(path, lanes, complete, digest)
        print(f"const TRIP_{name}_DAYS:[i32;7]={str(n).replace(' ', '')}")
        for lane in range(lanes):
            mean = fmean(row[lane] / n[i // 24] for i, row in enumerate(totals))
            print(f"const TRIP_{name}_MEAN_{lane}:f64={mean:.9f}")
        print(f"const TRIP_{name}:[i32;{len(totals)*lanes}]=[")
        for i in range(0, len(totals), 6):
            line = ",".join(str(v) for row in totals[i:i + 6] for v in row)
            print(f"    {line}" + ("," if i + 6 < len(totals) else ""))
        print("]")


if __name__ == "__main__":
    main()
