"""Extend the first survey with verified, registered, non-overlapping pool plans.

Input geometry and survey manifests are private. This is an offline bake.
The installed material contains only sampled pigment. No network at runtime.
"""

import argparse
import json
import re
from itertools import chain
from pathlib import Path

import shapely as sh

from . import backyards, poolplans, valleypools
from . import districtsurvey as ds
from .mesapools import TONES

PIN = "ffc5f925ba09b7c12a764e70c47bbb875ed64f304f391b63d9b0c36b9ce303b5"
PANEL = re.compile(r"valley-(\d{6})-(\d{7})")


def panel_plans(folder, row):
    name = row["key"]
    match = PANEL.fullmatch(name)
    if not match or not re.fullmatch("[a-f0-9]{64}", row["sha"]):
        raise ValueError("Unregistered survey panel")
    x, y = map(int, match.groups())
    if (
        (row["x"], row["y"]) != (x - 25, y - 25)
        or row["s"] not in (1, 1.25)
        or row["s"] * row["size"] != 2050
    ):
        raise ValueError("Unexpected panel registration")
    bounds = sh.box(x - 25, y - 25, x + 2025, y + 2025)
    count = 0
    for key, tone, wkt in ds.read(folder, name, row["pin"]):
        if not key.startswith(name + "#") or tone not in TONES:
            raise ValueError("Unexpected panel source")
        p = sh.from_wkt(wkt)
        if (
            not p.is_valid
            or p.geom_type != "Polygon"
            or not 7.99 <= p.area <= 500.01
            or not bounds.covers(p)
        ):
            raise ValueError(f"Unexpected water footprint {key}")
        count += 1
        yield key, tone, p
    if count != row["n_water"]:
        raise ValueError("Incomplete pool survey")


def patch(folder, survey):
    """Prefer the finer grid and make the result independent of worker order."""
    records = {}
    with (folder / "fetched.log").open() as fp:
        for line in fp:
            row = json.loads(line)
            name = row["key"]
            if name in records:
                raise ValueError(f"Repeated survey panel {name}")
            records[name] = row
    if len(survey) != len(records) or set(records) != {r["key"] for r in survey}:
        raise ValueError("Missing or extra survey panels")
    for panel in sorted(survey, key=lambda r: (r["s"], r["key"])):
        row = records[panel["key"]]
        if any(row[k] != v for k, v in panel.items()):
            raise ValueError(f"Unexpected source for {panel['key']}")
        yield from panel_plans(folder, row)


def additional(tree, previous, records):
    """Retain earlier water and exclude the hand-reviewed Mesa Vista window."""
    new = valleypools.outside(tree, records)
    for key, tone, p in poolplans.unique(chain(previous, new)):
        if key.startswith("valley-"):
            rounded = sh.set_precision(p, 0.001)
            if (
                rounded.geom_type == "Polygon"
                and rounded.is_valid
                and rounded.area >= 7.5
                and not poolplans.MESA.intersects(rounded)
            ):
                yield key, tone, rounded


def add(layer, survey, root):
    return backyards.apply(layer, survey, ds.read(root, "infill-pools", PIN))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("buildings", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    folder = args.inputs
    survey = json.loads((folder / "coverage.json").read_text())
    tree = valleypools.buildings(args.buildings)
    previous = (
        (k, t, sh.from_wkt(wkt))
        for k, t, wkt in ds.read(folder, "catchments", backyards.PIN)
    )
    digest, counts = poolplans.store(
        args.output, additional(tree, previous, patch(folder / "more", survey))
    )
    print(digest, len(survey), sum(counts.values()))


if __name__ == "__main__":
    main()
