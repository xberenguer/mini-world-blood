"""Rebuild the east VLB1 and extend it on measured outer residential streets."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import east_blocks as east
from . import east_clearance as clear
from . import east_mask, east_naip, lots, rim_clearance as rim, rim_mask, rim_source
from .rim_audit import Ledger


EDITION = (536028, "b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e")
MAX_BYTES = 1 << 20


def reproduce(city, microsoft, ranges, streets, east_map, east_images):
    """Recover all prior polygons and both height editions under their pins."""
    from . import block_survey
    from .export import HOMES

    east.check_inputs(city, streets, east_map)
    before = block_survey.baseline(city, microsoft)
    first = lots.encode(before)
    homes, elevations = block_survey.combine(city, ranges, before)
    second = lots.encode(homes, elevations)
    if (len(second), hashlib.sha256(second).hexdigest()) != HOMES[1:]:
        raise ValueError("Unexpected expanded VLT1")
    blocks, h = east.selection(city, ranges, streets, east_map, east_images, homes)
    signed = east.verify(blocks, h, city, streets, east_map)
    if (len(signed), hashlib.sha256(signed).hexdigest()) != east.EDITION:
        raise ValueError("Unexpected original VLB1")
    return homes, blocks, h, (("old_body", first), ("expanded_body", second), ("east_body", signed))


def samples(city):
    basin = np.memmap(city / "basin.bin", mode="r", dtype="u1")
    relief = np.memmap(city / "ridge.bin", mode="r", dtype="u1").reshape(-1, 4)
    return basin, relief


def initial(city, pbf, catalog, homes, blocks):
    shapes, mapped, confidence, height = catalog
    audit = Ledger(shapes)
    audit.existing("existing_vlt", homes)
    audit.existing("existing_vlb", blocks)
    total, baked, wet, built = [np.concatenate(c) for c in zip(*rim.footprint_samples(shapes, *samples(city)))]
    present = clear.conflict(shapes, homes)
    audit.reject("existing_polygon", present)
    audit.reject("east_polygon", clear.conflict(shapes, blocks))
    # Other registered Overture outlines serve as image controls only.
    anchors = present | ((total > 0) & (baked * 100 >= total * 35))
    audit.reject("baked_foot", baked > 0)
    audit.reject("mapped_reference", mapped)
    audit.reject("resolution", (total < 4) | (total > 90))
    audit.note("at_confidence", audit.active & (confidence == .95))
    audit.reject("source_confidence", confidence < .95)
    audit.reject("water", wet > 0)
    # This study covers gaps left by the old built-land and height rule.
    # A plausible height or recent built vote selects the existing survey.
    audit.reject("previous_support", (built * 4 >= total) | (height != 0))
    ids = np.flatnonzero(audit.active)
    audit.reject("other_land", ~rim.residential(shapes[ids], *rim.landuse(pbf)), ids)
    ids = np.flatnonzero(audit.active)
    audit.reject("mapped_overlap", clear.conflict(shapes[ids], shapes[mapped]), ids)
    return audit, anchors


def check_existing(city, streets, previous, mask, audit, ids, shapes, body):
    basin, relief = samples(city)
    for key, flags in rim.registered(body, len(ids), basin, relief, previous):
        audit.reject(key, flags, ids)
    for name, features in clear.mapped(city, streets, region=True):
        active = audit.active[ids]
        ok = clear.clear_paths(shapes, body, active, [(name, features)])
        audit.reject(name, ~ok, ids)
        if name == "VST1":
            distance = rim.distance(shapes, features[0])
            audit.note("at_frontage", ids[audit.active[ids] & (distance == 45)])
            audit.reject("frontage", distance >= 45, ids)
    selected = audit.active[ids]
    audit.note("before_foreground", ids[selected])
    checks = rim.foreground(body, selected, mask, basin, relief)
    for name, flags in checks.items():
        audit.note(f"touch_{name}", ids[flags])
    glow = checks.pop("low_glow")
    for name, flags in checks.items():
        audit.reject(name, flags, ids)
    return glow


def choose(audit, ids, shapes, body, references, photos):
    take = audit.active[ids]
    passed = ids[take]
    observed = np.zeros(len(passed), dtype=bool)
    clean, features = east_naip.evidence(photos, shapes[take], references,
                                        registry=rim_source.windows(), observed=observed)
    audit.note("tested", passed[observed])
    audit.reject("unregistered", ~observed, passed)
    audit.reject("core", ~clean, passed)
    for i in range(1, 5):
        audit.note(f"control_{i}", passed[clean & east.supported(features, i)])
    audit.reject("edges", ~east.supported(features), passed)
    quality = np.zeros(len(shapes))
    quality[take] = features[:, 0, 0]
    audit.accept("image_matches")
    chosen = clear.distinct(shapes, body, audit.active[ids], quality)
    audit.reject("mutual_overlap", ~chosen, ids)
    return chosen


def survey(city, pbf, ranges, streets, mask, photos, known):
    from . import block_survey
    houses, blocks, _, previous = known
    batches = east.inventory(ranges, scope=block_survey.visible, minimum=0.)
    catalog = [np.concatenate(c) for c in zip(*batches)]
    audit, anchors = initial(city, pbf, catalog, houses, blocks)
    ids = audit.accept("possible")
    shapes, _, _, h = catalog
    ok, _, body = clear.encode(shapes[ids], h[ids])
    if not np.all(ok):
        raise ValueError("Missing registered candidate")
    glow = check_existing(city, streets, previous, mask, audit, ids, shapes[ids], body)
    audit.accept("cleared")
    audit.note("cleared_with_halo", ids[audit.active[ids] & glow])
    if np.any(anchors & audit.active):
        raise ValueError("Candidate used for its own alignment")
    chosen = choose(audit, ids, shapes[ids], body, shapes[anchors], photos)
    audit.note("added_with_halo", ids[chosen & glow])
    audit.finish()
    return shapes[ids[chosen]], h[ids[chosen]], audit


def packed(raw):
    """Compare whole records with their tile numbers, including material."""
    index = np.frombuffer(raw, "<u4", 10753, 32)
    rows = np.frombuffer(raw, "<u8", offset=clear.RECORDS)
    keys = np.empty(len(rows), dtype=[("tile", "<u2"), ("span", "<u8")])
    keys["tile"] = np.repeat(np.arange(10752), np.diff(index))
    keys["span"] = rows
    return keys


def extension(previous, output):
    if len(output) > MAX_BYTES or output[:4] != b"VLB1":
        raise ValueError("Outside VLB1 budget")
    before, after = packed(previous), packed(output)
    if not np.array_equal(before, after[np.isin(after, before)]):
        raise ValueError("Changed original VLB1 record or tile")


def verify(city, streets, mask, known, shapes, heights):
    homes, blocks, old_heights, previous = known
    ok, _, body = clear.encode(shapes, heights)
    if not np.all(ok) or np.any(clear.conflict(shapes, np.concatenate((homes, blocks)))):
        raise ValueError("Overlapping or unresolved new structure")
    verify = Ledger(shapes)
    check_existing(city, streets, previous, mask, verify, np.arange(len(shapes)), shapes, body)
    if not np.all(verify.active):
        raise ValueError("Occupied surface or conflicting street")
    all_shapes = np.concatenate((blocks, shapes))
    ok, encoded, full = clear.encode(all_shapes, np.r_[old_heights, heights])
    extension(previous[-1][1], encoded)
    a, b = sh.STRtree(all_shapes).query(all_shapes, predicate="intersects")
    pair = a < b
    if np.any(sh.area(sh.intersection(all_shapes[a[pair]], all_shapes[b[pair]])) > 0):
        raise ValueError("Shared footprint area")
    keys = full.keys()
    order = np.argsort(keys)
    repeated = (np.diff(keys[order]) == 0) & (np.diff(full.owner[order]) != 0)
    if not ok.all() or repeated.any() or len(np.unique(keys[full.foot])) != full.foot.sum():
        raise ValueError("Shared body or duplicate ground sample")
    print(f"{len(np.unique(keys))} distinct projected samples")
    return encoded


def build(city, pbf, microsoft, ranges, streets, east_map, east_images, mask, photos, output, grid=None):
    east_mask.private_output(output)
    if grid is not None:
        east_mask.private_output(grid)
        if grid.resolve() == output.resolve():
            raise ValueError("Choose distinct map and grid paths")
    lots.checked(pbf, *east_mask.PBF[1:])
    lots.checked(mask, *rim_mask.MASK)
    field = np.memmap(mask, mode="r", dtype="u1").reshape(-1, 1024, 1024)
    known = reproduce(city, microsoft, ranges, streets, east_map, east_images)
    new, heights, report = survey(city, pbf, ranges, streets, field, photos, known)
    encoded = verify(city, streets, field, known, new, heights)
    pin = len(encoded), hashlib.sha256(encoded).hexdigest()
    if pin != EDITION:
        raise ValueError(f"Different outer VLB1 edition {pin}")
    with output.open("xb") as stream:
        stream.write(encoded)
    if grid is not None:
        report.write(grid)
    print(*pin)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("city", "pbf", "microsoft", "ranges", "streets", "east_map",
                     "east_images", "mask", "photos", "output"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("--grid", type=Path)
    build(**vars(parser.parse_args()))
