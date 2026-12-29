"""Audit the northern roof supplement against earlier plates, outlines and lidar."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_basin_color as reader,
                   check_la_repairs as previous,
                   la_basin_county as county, la_basin_repairs as repairs,
                   la_basin_stage as stage, la_north_buildings as pack,
                   la_north_lidar as lidar, la_orange_buildings as region)
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import check_la_repairs as previous
    import la_basin_county as county
    import la_basin_repairs as repairs
    import la_basin_stage as stage
    import la_north_buildings as pack
    import la_north_lidar as lidar
    import la_orange_buildings as region

CHECK_PIN = "e9b90759889204bca2530b21f89ff49e5a8000a531f733af777c27bc9015c5ef"


def additions(raw, initial):
    """Each earlier body must survive verbatim in the same absolute tile."""
    totals = wire.audit(raw, wire.NORTH)
    prior = Counter((t, b[-1]) for t, bodies in pack.original_tiles(initial).items()
                    for b in bodies)
    records = {}
    for i in range(wire.NORTH.populated):
        entry = 64+i*repairs.ENTRY.size
        tile, pos, *_ = repairs.ENTRY.unpack_from(raw, entry)
        e, n = 320000+250*(tile % 512), 3712000+250*(tile//512)
        for shape, h, single, rgb in reader.records(raw, entry+4, e, n, False):
            start = pos
            pos, _, _, x, y, *_ = wire.record(raw, pos, 255, Counter())
            if rgb:
                prior[tile, raw[start:pos]] -= 1
                continue
            key = e, n, x, y, raw[start+10:pos]
            if key in records or single or not 23 <= h <= 650:
                raise ValueError("Duplicate or unsupported new building")
            records[key] = sh.transform(shape, lambda xy: xy/2), h
    if any(prior.values()) or len(records) != totals["buildings"]-wire.REPAIRS.buildings:
        raise ValueError("Lost or changed earlier outlines")
    return records


def observations(raw, atlas):
    """Resolve only signed addresses found in the original flat inventory."""
    _, _, _, first, _, _ = wire.FOOTER.unpack_from(raw, len(raw)-wire.FOOTER.size)
    lifts = wire.lifts(raw, wire.NORTH, first)
    plates = {0: (atlas / "la-basin-buildings.bin").read_bytes(),
              1: (atlas / "la-basin-ring.bin").read_bytes()}
    records = {}
    for key, address in pack.flat_records(atlas).items():
        if address not in lifts:
            continue
        h = lifts.pop(address)
        plate = plates[address >> 31]
        start = address & 0x7fffffff
        end, span, dm, *_ = wire.record(plate, start, 255, Counter())
        if dm or h > 10*span:
            raise ValueError("Attempt to change a raised roof or size rank")
        # Use a single-body view and the independent ring decoder.
        body = wire.TILE.pack(16, 1, 0, 0, 0, 0, 0)+plate[start:end]
        shape, _, _, color = next(reader.records(body, 0, *key[:2], False))
        if not color:
            raise ValueError("Unregistered flat observation")
        records[key] = sh.transform(shape, lambda xy: xy/2), h
    if lifts or len(records) != wire.NORTH.lifted:
        raise ValueError("Unknown LAH1 body address")
    return records


def check_sources(wanted, folder):
    """Look for every decoded vertex stream among County's zero-height records."""
    found = Counter()
    years = Counter()
    for page in county.pages(folder):
        for item in json.loads(page):
            if item["attributes"]["HEIGHT"]:
                continue
            result = stage.feature(item, set())
            if isinstance(result, str):
                continue
            sector, blob = result
            _, year, tile, _ = stage.STAGE.unpack_from(blob)
            e = 320000+4000*(sector % 32)+250*(tile % 16)
            n = 3712000+4000*(sector//32)+250*(tile//16)
            _, _, _, x, y, _ = wire.BUILDING.unpack_from(blob, stage.STAGE.size)
            key = e, n, x, y, blob[stage.STAGE.size+10:]
            if key in wanted:
                found[key] += 1
                years[year] += 1
    if set(found) != wanted or max(found.values()) != 1:
        raise ValueError("Missing or ambiguous measured outline")
    print("Matched County years", years, flush=True)


def separate(shapes, existing, folder, atlas):
    if len(pack.overlaps(shapes)):
        raise ValueError("Mutual floor overlap")
    terminal = repairs.polygon(repairs.records(folder)[repairs.TERMINAL])
    for sub, same in ((shapes[:existing], True), (shapes[existing:], False)):
        if repairs.prior_hits(sub, atlas, terminal, existing=same).any():
            raise ValueError("Overlap with another earlier building")
    center = sh.bounds(shapes)
    section = np.floor(((center[:, :2]+center[:, 2:])/2-[320000, 3712000])/4000)
    sectors = set((section[:, 0]+32*section[:, 1]).astype(int))
    roads = region.streets(atlas / "la-regional-roads.bin", sectors)
    if len(region.road_conflicts(roads, sh.transform(shapes, lambda xy: xy*2))):
        raise ValueError("Street crossing in measured outline")


def coarse(shape, cloud, index):
    """Use an independent D8 node, no D9 neighbours or fitted D9 ground."""
    box = np.asarray(shape.bounds)
    center = (box[:2]+box[2:])*.5
    radius = max(32, np.linalg.norm(box[2:]-box[:2])*.5+16)
    take = index.query_ball_point(center, radius, return_sorted=True)
    if len(take) < 24:
        return None
    q = cloud[take]
    ground = (q[:, 3] == 2) & ~sh.contains_xy(shape, q[:, 0], q[:, 1])
    if ground.sum() < 12:
        return None
    offset = q[ground, :2]-center
    m = np.column_stack((offset, np.ones(len(offset))))
    z = q[ground, 2]
    plane = np.linalg.lstsq(m, z, rcond=None)[0]
    if np.linalg.norm(plane[:2]) > .18 or np.quantile(abs(m@plane-z), .8) > .50:
        return None
    inside = sh.contains_xy(sh.buffer(shape, -.85), q[:, 0], q[:, 1])
    if np.count_nonzero(inside) < 6:
        return None
    delta = q[inside, 2]-plane[2]
    return len(delta), np.quantile(delta, .9), np.median(delta)


def holdout(folder, shapes, dm, download=False):
    box = sh.bounds(shapes)
    xy = np.column_stack(lidar.MERCATOR.transform(*((box[:, :2]+box[:, 2:])*.5).T))
    paired = np.floor((xy-lidar.CORNER)/(lidar.SIDE*2)).astype(int)
    tests = []
    for key, size, sha in county.inventory("la_north_checks.txt", CHECK_PIN):
        depth, i, j, _ = map(int, key.split("-"))
        if depth != 8:
            raise ValueError("Holdout must not reuse a production node")
        path = folder / "b23" / (key+".laz")
        county.source(path, int(size), sha, download=download)
        cloud = lidar.tile(path, int(size), sha)
        index = cKDTree(cloud[:, :2])
        for k in np.flatnonzero((paired[:, 0] == i) & (paired[:, 1] == j)):
            result = coarse(shapes[k], cloud, index)
            if result is not None:
                tests.append((dm[k]*.1, *result))
    h, count, p90, middle = np.asarray(tests).T
    error = abs(h-p90)
    print("Independent roofs, returns, median absolute and mean absolute error m, within 1/2/3 m",
          len(h), int(count.sum()), round(float(np.median(error)), 4),
          round(float(error.mean()), 4), [int((error <= n).sum()) for n in (1, 2, 3)])
    print("Holdout medians below 2 m", int((middle < 2).sum()))
    if len(h) != 1200 or int(count.sum()) != 12599 or np.median(error) > .31:
        raise ValueError("Changed independent elevation agreement")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("county", type=Path)
    parser.add_argument("north", type=Path)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("initial", type=Path)
    parser.add_argument("--download-checks", action="store_true")
    args = parser.parse_args()
    raw = wire.verified(args.path, wire.NORTH)
    initial = wire.verified(args.initial, wire.REPAIRS)
    added = additions(raw, initial)
    raised = observations(raw, args.atlas)
    if set(raised) & set(added):
        raise ValueError("Duplicated flat surface")
    shapes, dm = zip(*raised.values(), *added.values())
    shapes, dm = np.asarray(shapes), np.asarray(dm)
    previous_bodies = sh.STRtree([s for s, _, _ in previous.outlines(initial)])
    if previous_bodies.query(shapes, predicate="intersects").shape[1]:
        raise ValueError("Changed an earlier LAP1 building")
    holdout(args.north, shapes, dm, args.download_checks)
    separate(shapes, len(raised), args.county, args.atlas)
    check_sources(set(raised) | set(added), args.county)
    survey = lidar.nodes(args.county, args.north)
    measured = lidar.measure(shapes, survey)
    if np.any(measured[:, 0] != dm):
        raise ValueError("Height disagrees with interior 3DEP observations")
    print("New, lifted and total area m2", len(added), len(raised), float(sh.area(shapes).sum()))


if __name__ == "__main__":
    main()
