"""Prepare the optional VST1 subdivision survey against the published homes.

Only numerical strokes leave this conversion. No address, name, access
rule, vehicle or routing information is encoded. See docs/MOUNTAINSTREETS.md.
"""
import argparse
from collections import defaultdict
import hashlib
import os
from pathlib import Path
import struct

import numpy as np
import shapely as sh

from .. import valley_streets as streets
from . import lots
from .audit_lots import SUBDIVISIONS
from .export import HOMES, STREETS

base = streets.base
COUNT = base.COLS * base.ROWS
ORIGIN = np.array([base.LEFT, base.TOP])
CLEARANCE = .25


def footprints(folder, microsoft, ranges):
    # Keep the expensive Parquet reader out of geometry-only checks.
    from . import block_survey
    original = block_survey.baseline(folder, microsoft)
    shapes, heights = block_survey.combine(folder, ranges, original)
    raw = lots.encode(shapes, heights)
    if (len(raw), hashlib.sha256(raw).hexdigest()) != HOMES[1:]:
        raise ValueError("Expected the published expanded building edition")
    return shapes


def candidates(pbf):
    for way in streets.ways(pbf):
        if not streets.selected(way, subdivisions=True):
            continue
        dm, _, flags = streets.stroke(way.tags)
        for a, b in streets.edges(way):
            if a != b:
                yield (*a, *b, dm, flags)


def geometry(rows):
    endpoints = rows[:, :4].reshape(-1, 2, 2) / base.Q - ORIGIN
    return sh.linestrings(lots.ground(endpoints))


def clear_parts(row, line, obstacles):
    """Trim in metres, retaining endpoints on the original straight edge."""
    x, y, u, v, dm, _ = row
    # At radius <= 24.4 m the polygonal buffer can miss the circular
    # boundary by 0.030 m. Each Q64 rounding (cut, then subdivision)
    # shifts a point by < 0.036 m. Allow 0.15 m for all three errors.
    mask = sh.union_all(sh.buffer(obstacles, dm / 20 + CLEARANCE + .15, quad_segs=16))
    for part in sh.get_parts(sh.difference(line, mask)):
        if not sh.length(part):
            continue
        ends = sh.get_point(part, [0, -1])
        t = sh.line_locate_point(line, ends, normalized=True)
        a, b = np.rint([x, y] + np.sort(t)[:, None] * [u-x, v-y]).astype(int)
        if not np.array_equal(a, b):
            yield tuple(a.tolist()), tuple(b.tolist())


def additions(rows, buildings):
    lines = geometry(rows)
    tree = sh.STRtree(buildings)
    # Only a small fraction need a geometric cut. Include a margin for
    # Q64 subdivision even when an original segment almost clears a roof.
    i, j = tree.query(lines, predicate="dwithin", distance=rows[:, 4] / 20 + CLEARANCE + .05)
    hits = defaultdict(list)
    for a, b in zip(i, j):
        hits[a].append(b)
    bins = [[] for _ in range(COUNT)]
    fragments = 0
    for k, row in enumerate(rows.tolist()):
        x, y, u, v, dm, flags = row
        if k in hits:
            for start, end in clear_parts(row, lines[k], buildings[sorted(hits[k])]):
                base.append(bins, start, end, dm, 1, flags)
                fragments += 1
        else:
            base.append(bins, (x, y), (u, v), dm, 1, flags)
    streets.clear_city(bins)
    print(f"{len(hits)} source edges near {len(np.unique(j))} footprints, {fragments} clear fragments")
    return bins


def combine(original, extra):
    """Keep every old record intact and append new ones in source order."""
    if hashlib.sha256(original).hexdigest() not in (streets.OUTPUT_SHA, SUBDIVISIONS[2]):
        raise ValueError("Expected the original VST1 or verified subdivision survey")
    offsets = struct.unpack_from(f"<{COUNT + 1}I", original, 16 + 32)
    start = 16 + 32 + 4 * len(offsets)
    bins = []
    for i, entries in enumerate(extra):
        lo, hi = offsets[i:i+2]
        old = [original[k:k+base.ROW.size] for k in
               range(start + lo*base.ROW.size, start + hi*base.ROW.size, base.ROW.size)]
        bins.append(old + entries)
    payload = base.pack(bins)
    return original[:8] + payload[-4:] + struct.pack("<I", len(payload)) + payload


def pieces(data, skip=0):
    """Recover each packed centreline once, independent of section copies."""
    offsets = np.frombuffer(data, "<u4", COUNT + 1, skip + 32)
    tiles = np.repeat(np.arange(COUNT, dtype="i4"), np.diff(offsets).astype("i4"))
    pos = skip + 32 + offsets.nbytes
    rows = np.frombuffer(data, "<i2", len(tiles) * 6, pos).astype("i4").reshape(-1, 6)
    x = (base.LEFT + tiles % base.COLS * base.SIDE) * base.Q
    y = (base.TOP + tiles // base.COLS * base.SIDE) * base.Q
    rows[:, :4:2] += x[:, None]
    rows[:, 1:4:2] += y[:, None]
    return np.unique(rows, axis=0)


def kilometres(rows):
    lines = sh.linestrings(rows[:, :4].reshape(-1, 2, 2) / base.Q - ORIGIN)
    area = sh.difference(sh.box(0, 0, lots.WIDTH, lots.HEIGHT), sh.box(*lots.OLD))
    clipped = sh.intersection(lines, area)
    return sh.length(sh.transform(clipped, lots.ground)).sum() / 1000


def distant(centres, roads):
    """Compare to both the physical centreline and the modeled road edge."""
    lines = geometry(roads)
    tree = sh.STRtree(lines)
    far = centres[sh.distance(centres, lines[tree.nearest(centres)]) > 100]
    # The widest road can win even if a narrower centreline is closer.
    radius = roads[:, 4] / 20
    i, j = tree.query(far, predicate="dwithin", distance=100 + radius.max())
    near_edge = sh.distance(far[i], lines[j]) <= 100 + radius[j]
    return len(far), len(far) - len(np.unique(i[near_edge]))


def measure(folder, original, data, source, buildings):
    """Recheck the decoded, rounded streets against continuous polygons."""
    main = pieces((folder / "mountain-roads.bin").read_bytes())
    before, after = pieces(original, 16), pieces(data, 16)
    lines = geometry(after)
    i, _ = sh.STRtree(buildings).query(lines, predicate="dwithin",
                                      distance=after[:, 4] / 20 + CLEARANCE)
    if len(i):
        raise ValueError("Decoded street core conflicts with an outer footprint")
    print(f"{len(after) - len(before):,} additional pieces, {kilometres(source):,.3f} km "
          f"before cuts, {kilometres(after) - kilometres(before):,.3f} km retained")
    centres = sh.centroid(buildings)
    for name, rows in (("original", before), ("expanded", after)):
        line, edge = distant(centres, np.concatenate((main, rows)))
        print(f"{name} >100 m from a centreline {line:,}, from pavement {edge:,}")


def generate(folder, pbf, shapes, circuits=False):
    rows = np.asarray(list(candidates(pbf)), dtype=np.int64)
    buildings = sh.transform(shapes, lots.ground)
    extra = additions(rows, buildings)
    original = (folder / "mountain-streets.bin").read_bytes()
    data = combine(original, extra)
    if (len(data), hashlib.sha256(data).hexdigest()) != SUBDIVISIONS[1:]:
        raise ValueError("Unexpected subdivision survey")
    if circuits:
        from . import circuits as networks
        main = pieces((folder / "mountain-roads.bin").read_bytes())
        old = np.concatenate((main, pieces(data, 16)))
        inputs = networks.survey(pbf, old)
        local = networks.select(inputs, buildings, geometry(old), geometry, CLEARANCE)
        data = combine(data, additions(local, buildings))
        rows = np.concatenate((rows, local))
    measure(folder, original, data, rows, buildings)
    return data


def build(folder, pbf, microsoft, ranges, output, circuits=False):
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep survey files outside the checkout")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    shapes = footprints(folder, microsoft, ranges)
    data = generate(folder, pbf, shapes, circuits)
    digest = hashlib.sha256(data).hexdigest()
    print("bytes", len(data), "header", data[:16].hex(), "sha256", digest)
    expected = STREETS if circuits else SUBDIVISIONS
    if (len(data), digest) != expected[1:]:
        raise ValueError("Unexpected street survey")
    with output.open("xb") as dest:
        dest.write(data)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path, help="Original five verified regional layers")
    parser.add_argument("pbf", type=Path)
    parser.add_argument("microsoft", type=Path)
    parser.add_argument("ranges", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--circuits", action="store_true",
                        help="Include the supported residential service networks")
    args = parser.parse_args()
    build(args.region, args.pbf, args.microsoft, args.ranges, args.output, args.circuits)
