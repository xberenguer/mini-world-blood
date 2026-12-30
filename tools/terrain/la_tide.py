#!/usr/bin/env python3
"""Rebuild 2026–27 Santa Monica MSL harmonic approximation from NOAA JSON."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

HASHES = [
    "164f05479baa32c405e7bdab468c226593da7a1440254c5ba86da7a3ff669d98",
    "1602ad931695617e25ff265cc2df3872c4cc924b4773c387dd92b11655ef055a",
    "e139f06a7ab5ddc0847c60124f183d0b92108a03a3ab2e2db30f885f61d7e44a",
]


def verify(rows, key):
    raw = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(raw).hexdigest() != HASHES[key]:
        raise ValueError("NOAA series changed. Recheck the station, units, datum and fit.")


def generate(folder):
    meta = json.loads((folder / "station.raw").read_text())["HarmonicConstituents"]
    verify([(h["name"], h["speed"], h["amplitude"]) for h in meta], 2)
    used = [h for h in meta if h["amplitude"] >= .001]
    speed = np.deg2rad([h["speed"] for h in used])
    heights = []
    for j, year in enumerate((2026, 2027)):
        rows = json.loads((folder / f"tides{year}.json").read_text())["predictions"]
        verify(rows, j)
        for i, row in enumerate(rows):
            stamp = dt.datetime(year, 1, 1) + dt.timedelta(hours=i)
            if stamp.strftime("%Y-%m-%d %H:%M") != row["t"]:
                raise ValueError("Missing or unordered UTC prediction")
            heights.append(float(row["v"]))
    hours = np.arange(len(heights)) - 8760
    angle = hours[:, None] * speed
    model = np.column_stack([np.ones(len(hours)), np.cos(angle), np.sin(angle)])
    train = np.abs(hours) % 4 != 0
    water = np.asarray(heights)
    coef = np.linalg.lstsq(model[train], water[train], rcond=1e-7)[0]
    err = abs(model[~train] @ coef - water[~train])
    if len(err) != 4380 or err.mean() > .008 or err.max() > .029:
        raise ValueError("Excessive errors against withheld predictions")
    print(f"{len(err)} withheld hours, mean absolute {err.mean():.5f} m, worst {err.max():.5f} m")
    out = ["namespace projector", "", "// NOAA 9410840. See tools/terrain/LA-COAST.md.",
           "// Angular speed per hour, cosine metres, sine metres, relative to 2027-01-01 UTC.",
           "priv fn coast_level(hour:f64)->f64 {", f"    let m={coef[0]:.10f}".replace("=-", "= -")]
    for j, (h, w) in enumerate(zip(used, speed)):
        a, b = coef[1+j], coef[1+j+len(speed)]
        out.append(f"    let p{j}=hour*{w:.14f} // {h['name']}")
        out.append(f"    m+=std.f64.cos(p{j})* {a:.10f}+std.f64.sin(p{j})* {b:.10f}")
    out += ["    m", "}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(generate(args.folder))
