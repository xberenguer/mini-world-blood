"""Prepare the independent VLB1 east-side footprint supplement offline.

The input city contains the original VST1, the expanded VLT1 and the
regional supplements. Supply the later VST1 separately to check both
the old outlines and their compatibility with the added streets.
"""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import east_clearance as clear
from . import east_mask, east_naip, export, lots


CITY = (("valley.bin", 87012388, "d8daff2dac9dadd4f1afdcbb5be219bc4b41874eace0c2890f8b3618275f3f47"),
        ("sun.bin", 21286236, "d1c777b9809fc24ebb6658866bb61b2df0fc88cab52f58324ca83c361e3f1d23"))
STREETS = (2567228, "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f")
EDITION = (422276, "1c12935caaad23dff412d47237c35677d8d647aa3b22ddb606ab3ba84457e10c")
SKIP = ("construction", "demolished", "proposed", "roof", "shelter", "ruins", "carport", "shed")


def inventory(folder, *, scope=clear.in_scope, minimum=.90):
    from . import block_survey, outer_source
    for group in outer_source.groups(folder):
        rings = sh.from_wkb(group["geometry"].to_numpy(zero_copy_only=False))
        polygons = sh.transform(rings, lots.project)
        ids = np.flatnonzero(scope(polygons))
        if not len(ids):
            continue
        subset = group.take(ids)
        sources = subset["sources"].to_pylist()
        if any(not v or v[0]["property"] != "" or v[0]["license"] != "ODbL-1.0" or
               v[0]["dataset"] not in ("OpenStreetMap", "Microsoft ML Buildings") for v in sources):
            raise ValueError("Unexpected building source")
        osm = np.array([v[0]["dataset"] == "OpenStreetMap" for v in sources])
        score = np.array([v[0]["confidence"] or 0 for v in sources])
        h = block_survey.observed(subset["height"].to_numpy(zero_copy_only=False))
        ok = ~subset["is_underground"].fill_null(False).to_numpy(zero_copy_only=False)
        ok &= ~subset["has_parts"].fill_null(False).to_numpy(zero_copy_only=False)
        ok &= subset["min_height"].fill_null(0).to_numpy(zero_copy_only=False) <= 0
        ok &= ~np.isin(subset["class"].to_numpy(zero_copy_only=False), SKIP)
        ok &= osm | ((score >= minimum) & (score <= 1))
        yield polygons[ids[ok]], osm[ok], score[ok], h[ok]


def check_inputs(city, streets, mask):
    # Older local surveys may have the 207,613-stroke street sheet.
    # Keep both source pins independent of the clearance sheet below.
    size = (city / "mountain-streets.bin").stat().st_size
    survey = export.FOOTPRINT_SURVEY if size == export.FOOTPRINT_SURVEY[2][1] else export.SURVEY
    for name, size, digest in (*CITY, *survey[:5], export.HOMES, *export.SUPPLEMENTS, export.DETAILS):
        lots.checked(city / name, size, digest)
    lots.checked(streets, *STREETS)
    lots.checked(mask, *east_mask.MASK[1:])


def obstacles(city, mask):
    marks = np.fromfile(mask, "u1").reshape(3200, 1536)
    sun = np.memmap(city / "sun.bin", mode="r", dtype="u1")
    previous = clear.previous_keys((city / "lots.bin").read_bytes())
    basin = np.memmap(city / "basin.bin", mode="r", dtype="u1")
    relief = np.memmap(city / "ridge.bin", mode="r", dtype="u1").reshape(-1, 4)
    return marks, sun, previous, basin, relief


def supported(scores, which=0):
    """The same edge test can also be run at each displaced control."""
    # Compare rounded units so an exact threshold has the same meaning
    # on both sides of a decimal conversion.
    q = np.rint(scores * 10000).astype("i8")
    run, edge, sides, balance, contrast = q[:, which].T
    others = np.sort(np.delete(q, which, axis=1), axis=1)
    pair = others[:, 1] + others[:, 2]
    ok = (run >= 2500) & (edge >= 3600) & (sides >= 30000)
    ok &= (balance <= 8000) & (contrast >= 300000)
    # At least ten percentage points of extra wall support and 20%
    # greater contrast than the median of the other four placements.
    ok &= (2 * run >= pair[:, 0] + 2000) & (10 * contrast >= 6 * pair[:, 4])
    return ok


def baseline(city, microsoft, ranges):
    from . import block_survey
    old = block_survey.baseline(city, microsoft)
    shapes, heights = block_survey.combine(city, ranges, old)
    data = lots.encode(shapes, heights)
    if (len(data), hashlib.sha256(data).hexdigest()) != export.HOMES[1:]:
        raise ValueError("Original or expanded registration differs")
    return shapes


def selection(city, ranges, streets, mask, photos, existing):
    rings, osm, confidence, height = [np.concatenate(col) for col in zip(*inventory(ranges))]
    # The OSM buildings are already represented on the original sheets.
    # Use them for alignment and as physical blockers, never paint twice.
    mapped = rings[osm]
    shapes = rings[~osm]
    ok, _, body = clear.encode(shapes, height[~osm])
    shapes = shapes[ok]
    height = height[~osm][ok]
    confidence = confidence[~osm][ok]
    reserved = obstacles(city, mask)
    eligible, vote = clear.ground(body, len(shapes), *reserved)
    eligible &= ~clear.conflict(shapes, np.concatenate((existing, mapped)))
    eligible = clear.clear_paths(shapes, body, eligible, clear.mapped(city, streets))
    print(f"{eligible.sum()} individually clear of existing map features")

    controls = np.concatenate((mapped, shapes[~eligible]))
    clean, scores = east_naip.evidence(photos, shapes[eligible], controls)
    # WorldCover 2021 can predate a roof. Require the stronger source
    # confidence in such cases, plus the same independent edge checks.
    clean &= vote[eligible] | (confidence[eligible] >= .95)
    print("Edge test at source and four displaced controls",
          [int((clean & supported(scores, i)).sum()) for i in range(5)])
    quality = np.zeros(len(shapes))
    quality[eligible] = 2 * (height[eligible] != 0) + scores[:, 0, 0]
    eligible[eligible] = clean & supported(scores)
    chosen = clear.distinct(shapes, body, eligible, quality)
    inside = sh.get_x(sh.centroid(shapes)) < clear.Z
    print(f"{np.sum(inside & chosen)} in M, {np.sum(~inside & chosen)} outside, "
          f"{np.sum(chosen & (height > 0))} with a supplied height, "
          f"{np.sum(chosen & ~vote)} without the 2021 built vote")
    return shapes[chosen], height[chosen]


def verify(shapes, heights, city, streets, mask):
    ok, data, body = clear.encode(shapes, heights)
    if not np.all(ok):
        raise ValueError("Lost a selected footprint")
    keys = body.keys()
    if len(np.unique(keys[body.foot])) != body.foot.sum():
        raise ValueError("Duplicate ground samples")
    i, j = sh.STRtree(shapes).query(shapes, predicate="intersects")
    pair = i < j
    if np.any(sh.area(sh.intersection(shapes[i[pair]], shapes[j[pair]])) > 0):
        raise ValueError("Overlapping source polygons")
    order = np.argsort(keys)
    if np.any((np.diff(keys[order]) == 0) & (np.diff(body.owner[order]) != 0)):
        raise ValueError("Overlapping raised bodies")
    accepted, _ = clear.ground(body, len(shapes), *obstacles(city, mask))
    accepted = clear.clear_paths(shapes, body, accepted, clear.mapped(city, streets))
    if not np.all(accepted):
        raise ValueError("Output crosses a reserved sample or mapped feature")
    print(f"{len(np.unique(keys))} independent ground, wall and roof samples")
    return data


def build(city, microsoft, ranges, streets, mask, photos, output):
    east_mask.private_output(output)
    check_inputs(city, streets, mask)
    previous = baseline(city, microsoft, ranges)
    shapes, heights = selection(city, ranges, streets, mask, photos, previous)
    data = verify(shapes, heights, city, streets, mask)
    actual = len(data), hashlib.sha256(data).hexdigest()
    if actual != EDITION:
        raise ValueError(f"Unexpected VLB1 edition {actual}")
    with output.open("xb") as stream:
        stream.write(data)
    print(*actual)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("city", "microsoft", "ranges", "streets", "mask", "photos", "output"):
        parser.add_argument(arg, type=Path)
    build(**vars(parser.parse_args()))
