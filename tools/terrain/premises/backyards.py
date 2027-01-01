"""Inferred daytime pool water. Keep the manual Mesa Vista pass last."""

from collections import Counter

import shapely as sh

from . import districtsurvey as ds
from .layers import project
from .mesapools import TONES, expose
from .poolplans import MESA

PIN = "01ef5efbf1f862984b5e475467da5c68347874029071df6f871fd3fb4992e9a8"


def validated(rows):
    for key, tone, wkt in rows:
        p = sh.from_wkt(wkt)
        if (
            not p.is_valid
            or p.geom_type != "Polygon"
            or not 5 < p.area <= 3001
            or p.intersects(MESA)
        ):
            raise ValueError(f"Unexpected pool plan {key}")
        q = project(p)
        a, b, c, d = q.bounds
        if c - a > 160 or d - b > 160:
            raise ValueError(key)
        yield key, TONES[tone], q


def add(layer, survey, root):
    return apply(layer, survey, ds.read(root, "catchments", PIN))


def apply(layer, survey, rows):
    plans = list(validated(rows))
    if not plans:
        return {"plans": 0, "exposed": 0, "samples": 0, "sources": {}}
    count, seen = expose(layer, survey, plans, True)
    selected = Counter()
    for (name, _, _), size in zip(plans, seen, strict=True):
        if size > 0:
            selected[name.split("#")[0] if "#" in name else "mapped"] += 1
    return {
        "plans": len(plans),
        "exposed": sum(selected.values()),
        "samples": count,
        "sources": dict(selected),
    }


def merge(detail, archive, extra=()):
    """Always prefer fine aerial shapes, then coarse, then legacy ways."""
    from .valleypools import data

    yield from (p for p in data(detail) if not p[0].startswith("way"))
    yield from extra
    yield from data(archive)
    yield from (p for p in data(detail) if p[0].startswith("way"))


def main():
    import argparse
    from pathlib import Path

    from .poolplans import store, unique

    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("detail", type=Path)
    arg.add_argument("archive", type=Path)
    arg.add_argument("output", type=Path)
    args = arg.parse_args()
    digest, counts = store(args.output, unique(merge(args.detail, args.archive)))
    print(digest, sum(counts.values()))


if __name__ == "__main__":
    main()
