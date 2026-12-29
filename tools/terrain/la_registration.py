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


def match(attrs, shapes, h, bodies):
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
    reserved = {1881600, 2054672, 2009969}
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


def registration(sources, bodies, park):
    attrs, shapes, h, base = la_sources.buildings(sources, park)
    place, levels = match(attrs, shapes, h, bodies)
    points, offsets = la_sources.measurements(sources, shapes, h, base, park)
    score(attrs, h, base, bodies, place, levels, points, offsets)
