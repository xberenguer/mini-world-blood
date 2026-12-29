"""Optional independent LAB1 positional and height checks on verified sources."""
from collections import Counter

import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

if __package__:
    from . import la_sources
else:
    import la_sources


def floorplan(rings):
    paths = [np.asarray(path + path[:1], dtype=float) / 16 for path in rings]
    polygon = sh.build_area(sh.MultiLineString(paths))
    if not polygon.is_valid or polygon.is_empty:
        raise ValueError("Invalid decoded LAB1 polygon")
    return polygon


def unsupported(attrs, base, points, offsets):
    """Check the two omitted south towers on withheld metre squares.

    Both have median holdout returns within 0.5 m of ground. Fewer
    than one in ten reach even 2.3 m above it.
    """
    expected = {1164837: (616, 95, 2), 1865765: (119, 12, 1)}
    checked = set()
    for i, a in enumerate(attrs):
        key = a["OBJECTID"]
        if key not in expected:
            continue
        p = points[offsets[i]:offsets[i + 1]]
        hold = ((p[:, 0] // 1000 * 97 ^ p[:, 1] // 1000 * 173) % 7) == 0
        z = p[hold, 2] / 100 - base[i]
        high = int(np.count_nonzero((p[hold, 3] != 2) & (z >= 2.3)))
        if ((len(p), len(z), high) != expected[key] or high * 10 >= len(z)
                or abs(float(np.median(z))) >= .5):
            raise ValueError("Review unsupported County tower")
        checked.add(key)
    if checked != set(expected):
        raise ValueError("Missing south tower observation")
    return checked


def match(attrs, shapes, h, bodies, rejected=()):
    levels = [[floorplan(r[-1]) for r in group] for group in bodies]
    foot = np.asarray([stack[0] for stack in levels])
    # Thin sub-cell appendages can collapse during precision reduction.
    # Compare the whole quantized polygon, not just a loose bounding box.
    wire = sh.set_precision(sh.set_precision(shapes, 1 / 256), 1 / 16)
    errors, place = cKDTree(sh.bounds(wire)).query(sh.bounds(foot), p=np.inf)
    if (np.max(errors) != 0 or len(np.unique(place)) != len(bodies)
            or not np.all(sh.equals(foot, wire[place]))):
        raise ValueError("LAB1 placement conflict")
    omitted = set(range(len(attrs))) - set(place)
    # The older overlapping 2008 record, the upper station and the
    # boathouse are the three exceptions to the area and height filters.
    reserved = {1881600, 2054672, 2009969}.union(rejected)
    if any(attrs[i]["OBJECTID"] in reserved for i in place):
        raise ValueError("Repeated or reserved geometry")
    if any(attrs[i]["OBJECTID"] not in reserved and h[i] >= 2 and shapes[i].area >= 15.01
           for i in omitted):
        raise ValueError("Missing eligible footprint")
    delta = sh.area(sh.symmetric_difference(foot, shapes[place])) / sh.area(shapes[place])
    extents = np.max(np.abs(sh.bounds(foot) - sh.bounds(shapes[place])), axis=1)
    print("Original bounds changed over 12 cm", int(np.sum(extents > .12)),
          "max m", round(float(extents.max()), 4), "symmetric difference %",
          np.round(np.percentile(delta, [50, 95, 100]) * 100, 4).tolist())
    print("Source year counts", sorted(Counter(attrs[i]["DATE_"] for i in place).items()))
    # Report residuals from both preparation and wire rounding. Courtyards
    # are present in the source building polygon before any levels are fit.
    highest = 0.
    total = 0
    for stack in levels:
        for below, above in zip(stack, stack[1:]):
            total += 1
            area = above.difference(below).area
            highest = max(highest, area)
            if area > .0001 and not sh.covers(sh.buffer(below, .12), above):
                raise ValueError("An upper level falls outside its supporting footprint")
    print("Added tiers", total, "maximum rounding overhang m2", round(highest, 3))
    return place, levels


def score(attrs, h, base, bodies, place, levels, points, offsets):
    # Deliberately independent of the fitting implementation. Withhold
    # one complete square metre out of seven via the registered XY hash.
    rows = []
    for group, i, shapes in zip(bodies, place, levels):
        if h[i] <= 15:
            continue
        data = points[offsets[i]:offsets[i + 1]]
        x, y, z, classes = data.T
        sample = (((x // 1000 * 97) ^ (y // 1000 * 173)) % 7 == 0)
        sample &= (classes != 2) & (z / 100 - base[i] >= 2.3)
        if not sample.any():
            continue
        xy = data[sample, :2] / 1000.
        target = z[sample] / 100 - base[i]
        pred = np.full(len(target), group[0][0] / 10.)
        for record, shape in zip(group[1:], shapes[1:]):
            pred[sh.contains_xy(shape, *xy.T)] = record[0] / 10
        old, new = abs(target - h[i]), abs(target - pred)
        rows.append((len(old), old.sum(), new.sum(), np.median(old), np.median(new),
                     bool(group[0][2] & 4), attrs[i]["OBJECTID"] == 2231107))
    report = np.asarray(rows)
    for name, selected in (("all", report), ("adjusted", report[report[:, 5] == 1]),
                           ("City Hall", report[report[:, 6] == 1])):
        if not len(selected):
            continue
        n, before, after = selected[:, :3].sum(axis=0)
        typical = np.median(selected[:, 3:5], axis=0)
        print(name, len(selected), "buildings", int(n), "withheld returns, MAE m",
              np.round([before / n, after / n], 3).tolist(), "median building median m",
              np.round(typical, 3).tolist())
        if after >= before:
            raise ValueError("Measured profiles did not improve holdout error")


def registration(sources, bodies, district):
    attrs, shapes, h, base = la_sources.buildings(sources, district)
    points, offsets = la_sources.measurements(sources, shapes, h, base, district)
    rejected = unsupported(attrs, base, points, offsets) if district == la_sources.SOUTH else ()
    place, levels = match(attrs, shapes, h, bodies, rejected)
    score(attrs, h, base, bodies, place, levels, points, offsets)
