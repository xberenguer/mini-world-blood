"""Offline grade and height pass for the supplied El Camino camera.

Run at repository root with the survey Python environment.

  python -B -m tools.terrain.camino.prepare INPUTS FROZEN EPT OUTPUT

INPUTS has camino.json, the RGB+NIR panels and OSM/Overture JSON Lines.
FROZEN contains the original registered Las Vegas plates. EPT has the
B22 ept.json and laz/ cache. OUTPUT is a separate private review directory.
Use --check to repeat all measurements and compare without writing.
"""

import argparse
import json
import resource
import tempfile
from pathlib import Path

from . import audit, buildings, campuses, ground
from .masks import registrations
from .plate import Patch
from .sources import aerial, features, np, point_controls


def measure(inputs, frozen, ept):
    ph = aerial(inputs)
    pts = point_controls(ept)
    ways, footprints = features(inputs)
    plan = Patch(registrations(frozen, ways))
    buildings.apply(plan, footprints, pts, ph)
    roofs = ground.apply(plan, ph, ways, footprints)
    campuses.apply(plan, ph, ways, roofs, footprints)
    ground.reject_obstacles(plan, pts)
    rows = plan.rows()
    stats = audit.validate(rows, plan, ways, ph, pts)
    return rows, stats


def verify(directory, rows, stats, check):
    stats["sha256"] = audit.read_back(directory / "camino.tsv", rows)
    report = json.dumps(stats, indent=2, sort_keys=True) + "\n"
    name = directory / "review.json"
    if check:
        if name.read_text() != report:
            raise ValueError("Review statistics differ")
    else:
        name.write_text(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "frozen", "ept", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled")
    rows, stats = measure(args.inputs, args.frozen, args.ept)
    dest = args.output
    if args.check:
        verify(dest, rows, stats, True)
    else:
        dest.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            directory = Path(temp)
            np.savetxt(directory / "camino.tsv", rows, fmt="%d", delimiter="\t")
            verify(directory, rows, stats, False)
            for name in ("camino.tsv", "review.json"):
                (directory / name).replace(dest / name)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(
        f"{len(rows)} cells, {sum(stats['rise_histogram'][1:])} raised, "
        f"{stats['protected_conflicts']} conflicts, {peak} peak RSS (KiB on Linux)"
    )
    print(stats["sha256"])


if __name__ == "__main__":
    main()
