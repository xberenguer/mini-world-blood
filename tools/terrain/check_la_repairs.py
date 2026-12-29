"""Match decoded LAP1 geometry to the original full-precision County outlines."""
import argparse
from collections import Counter
from pathlib import Path
import struct

import numpy as np
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_basin_color as reader,
                   la_basin_repairs as repairs, la_orange_buildings as region)
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import la_basin_repairs as repairs
    import la_orange_buildings as region


def outlines(raw):
    for i in range(wire.REPAIRS.populated):
        entry = 64+20*i
        tile, = struct.unpack_from("<I", raw, entry)
        x, y = tile % 512, tile//512
        east, north = 320000+250*x, 3712000+250*y
        for shape, dm, single, color in reader.records(raw, entry+4, east, north, False):
            if single or not color:
                raise ValueError("Repair lacks multiple usable color samples")
            yield sh.transform(shape, lambda xy: xy/2), dm, x//16+32*(y//16)


def distances(measured, trial):
    """Measure reciprocal coverage of each court, including narrow openings."""
    if not trial.is_valid or trial.is_empty or len(sh.get_parts(measured)) != len(sh.get_parts(trial)):
        raise ValueError("Lost an exterior part")
    source = repairs.courtyards(measured)
    target = repairs.courtyards(trial)
    if len(source) != len(target):
        raise ValueError("Lost or added a courtyard")
    agreement = 1.
    for hole in source:
        pairs = [p.intersection(hole).area / max(p.area, hole.area) for p in target]
        agreement = min(agreement, max(pairs))
        target.pop(int(np.argmax(pairs)))
    delta = measured.centroid.distance(trial.centroid)
    shift = sh.hausdorff_distance(trial.boundary, measured.boundary, densify=.25)
    area = measured.symmetric_difference(trial).area / measured.area
    if agreement <= .75 or delta > .4 or shift > .95 or area > .03:
        raise ValueError("Changed courtyard, centroid, boundary or area")
    return delta, shift, area, 1-agreement


def audit(raw, folder, atlas):
    wire.audit(raw, wire.REPAIRS)
    measured = repairs.records(folder)
    terminal = repairs.polygon(measured.pop(repairs.TERMINAL))
    keys = sorted(measured)
    original = np.array([repairs.polygon(measured[k]) for k in keys])
    shapes, heights, sectors = zip(*outlines(raw))
    shapes = np.array(shapes)
    centers = sh.STRtree(sh.centroid(original))
    seen = set()
    residuals = []
    stats = Counter()
    for shape, dm in zip(shapes, heights):
        nearby = centers.query(shape.centroid, predicate="dwithin", distance=.4)
        if len(nearby) != 1 or nearby[0] in seen:
            raise ValueError("Missing, duplicate or ambiguous match")
        i = int(nearby[0])
        seen.add(i)
        source = original[i]
        attributes = measured[keys[i]]["attributes"]
        if round((attributes["HEIGHT"] or 0)*3.048) != dm:
            raise ValueError("Unexpected building height")
        residuals.append(distances(source, shape))
        stats["bodies"] += 1
        stats["courtyards"] += len(repairs.courtyards(source))
        stats["with courtyards"] += bool(repairs.courtyards(source))
        stats["flat"] += not dm
    if len(seen) != len(measured):
        raise ValueError("Missing reviewed outline")
    if repairs.prior_hits(shapes, atlas, terminal).any():
        raise ValueError("Overlap with earlier building geometry")
    a, b = sh.STRtree(shapes).query(shapes, predicate="intersects")
    if np.any(a != b):
        raise ValueError("Intersecting repair geometry")
    network = region.streets(atlas / "la-regional-roads.bin", set(sectors))
    if len(region.road_conflicts(network, sh.transform(shapes, lambda xy: xy*2))):
        raise ValueError("Through street at repaired building")
    print("Maximum centroid m, sampled boundary m, symmetric area and court loss fractions",
          np.max(residuals, axis=0).round(6).tolist())
    print("Original area m2", round(float(sh.area(original).sum()), 1))
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("county", type=Path, help="Pinned LA County sources")
    parser.add_argument("atlas", type=Path, help="Raw LAB1, LAH1 and LRS1 files")
    args = parser.parse_args()
    raw = wire.verified(args.path, wire.REPAIRS)
    print(args.path.name, audit(raw, args.county, args.atlas))


if __name__ == "__main__":
    main()
