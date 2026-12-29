"""Prepare complete VIB1 footprints with measured frontage and visible roofs."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import check_inner_depth as check, depth_clearance as depth, east_blocks
from . import east_clearance as clear, east_mask, gap_clearance, inner_blocks as blocks
from . import inner_clearance as survey, inner_edges, inner_gaps, inner_mask
from . import inner_source, inner_spans, lots


def prior_geometry(rings, heights, ids, initial):
    x, y, _, _ = clear.spans(initial)
    prior = x, y, inner_spans.records(initial)
    keep = inner_spans.recover(rings[ids], heights[ids], prior, check.previous.COUNTS[0])
    return ids[keep], prior


def physical(study, city, streets, infill, initial, mask, shade, solar, pavement, ground):
    audit = study.audit
    ids = audit.selected("remaining")
    shapes = study.rings[ids]
    ok, _, body = clear.encode(shapes, study.heights[ids])
    if not ok.all():
        raise ValueError("Unresolved outline")
    field = np.memmap(mask, mode="r", dtype="u1", shape=solar.shape)
    shadows = np.memmap(shade, mode="r", dtype="u1", shape=solar.shape)
    for name, hit in survey.obstructions(body, len(ids), field, solar):
        if name != "plant_or_shade":
            audit.reject(name, hit, ids)
    _, obstructed = gap_clearance.contacts(len(ids), body, shadows, field)
    audit.reject("vegetation_or_excess_shade", obstructed, ids)
    for name, grid in gap_clearance.materials(pavement, ground):
        hit = survey.sample(grid, body.x, body.y) != 0
        audit.reject(name, np.bincount(body.owner[hit], minlength=len(ids)) > 0, ids)
    del grid
    previous = survey.occupancy((initial,))
    legacy = survey.occupancy(((city / "lots.bin").read_bytes(), check.pins.read(infill, check.pins.VLB)))
    if np.any(legacy & ~previous):
        raise ValueError("Unregistered earlier house within the original map")
    hit = survey.sample(previous, body.x, body.y)
    overlaps = np.zeros(len(study.rings), bool)
    overlaps[ids[body.owner[hit]]] = True
    del previous, legacy
    paths = survey.paths(city, streets, shapes, body, audit.active[ids])
    audit.reject("route_or_light", ~paths, ids)
    del body
    possible = audit.selected("interior_clear")
    perimeter = field.copy()
    perimeter[~solar] |= 4
    audit.reject("foundation_edge", depth.edge_conflicts(study.rings[possible], perimeter), possible)
    return overlaps


def prepare(city, pbf, ranges, streets, infill, previous, mask, shade, pavement, ground):
    blocks.check_inputs(city, pbf, streets, mask)
    lots.checked(shade, *inner_mask.SHADE)
    initial = check.pins.read(previous, check.previous.EDITION)
    source = east_blocks.inventory(ranges, scope=survey.scope, minimum=0.)
    rings, osm, confidence, heights = (np.concatenate(part) for part in zip(*source))
    audit = blocks.Census(rings)
    solar = inner_mask.ground(city)
    relief = np.memmap(city / "ridge.bin", mode="r", dtype="u1").reshape(-1, 4)
    n, free, built = (np.concatenate(part) for part in zip(*survey.base(rings, solar, relief)))
    anchors = np.flatnonzero((osm | (confidence >= .90)) & (n >= 4))
    audit.reject("mapped_reference", osm)
    audit.reject("confidence", confidence < .90)
    audit.reject("resolution", n < 4)
    audit.reject("baked_base", n != free)
    previous, prior = prior_geometry(rings, heights, audit.selected("open_microsoft"), initial)
    audit.reject("retained", np.ones(len(previous), bool), previous)
    audit.reject("artwork_or_join", ~survey.outside_artwork(rings))
    audit.reject("stricter_confidence", confidence < .95)
    audit.reject("unsupplied_or_tall", (heights < 3) | (heights > 12))
    audit.reject("small_footprint", n < 10)
    area = sh.area(sh.transform(rings, lots.ground))
    audit.reject("house_size", (area < 70) | (area > 390))
    study = blocks.Study(rings, heights, prior, previous, None, anchors, None, audit)
    overlaps = physical(study, city, streets, infill, initial, mask, shade, solar, pavement, ground)
    candidates = audit.selected("physical")
    veto, home, near, ways = depth.context(pbf, rings[candidates])
    audit.reject("conflicting_zone", veto, candidates)
    audit.reject("no_street", ~near, candidates)
    vote = built * 4 >= n
    audit.reject("insufficient_frontage", ~home & ((ways < 0) | ~vote[candidates]), candidates)
    ids = audit.selected("review")
    use = np.searchsorted(candidates, ids)
    study.targets = ids
    study.corroborated = vote[ids]
    return study, overlaps[ids], home[use], ways[use]


def select(study, overlaps, home, ways, photos, pbf, ranges):
    ids, audit = study.targets, study.audit
    samples = inner_edges.observations(*blocks.projection(study), inner_source.survey(photos))
    seen, aligned, clean, edge, color, displaced, quality, codes = inner_gaps.evidence(
        study.corroborated, samples)
    audit.reject("no_window", ~seen, ids)
    audit.reject("unaligned", ~aligned, ids)
    audit.reject("occluded_core", ~clean, ids)
    audit.reject("displaced", displaced, ids)
    audit.reject("weak_perimeter", ~(edge | color), ids)
    audit.reject("unmeasured_color", codes == 0, ids)
    tested = audit.selected("photo_supported")
    shapes = study.rings[tested]
    ok, _, body = clear.encode(shapes, study.heights[tested])
    if not ok.all():
        raise ValueError("Unresolved candidate")
    for name, hit in gap_clearance.landscape(pbf, shapes, body):
        audit.reject(name, hit, tested)
    del body
    safe = audit.selected("clear_land")
    audit.reject("survey_overlap", depth.survey_conflicts(study.rings[safe], ranges), safe)
    centers = sh.centroid(sh.transform(study.rings[ids], lots.ground))
    support = study.corroborated & audit.active[ids]
    neighbors = depth.neighborhoods(centers, ways, support)
    audit.reject("isolated_frontage", ~home & ~neighbors, ids)
    # Keep open, explicitly residential sites under the previous edition's
    # criteria. This revision adds only new context or real depth overlap.
    audit.reject("unchanged_context", home & ~overlaps, ids)
    priority = (10000000 * ~overlaps + 1000000 * edge + 100000 * color +
                np.rint(10000 * quality).astype("i8"))
    proposed = audit.selected("proposed")
    use = np.searchsorted(ids, proposed)
    shapes = study.rings[proposed]
    _, _, body = clear.encode(shapes, study.heights[proposed])
    unique = depth.disjoint(shapes, body, priority[use])
    audit.reject("ground_overlap", ~unique, proposed)
    trial = proposed[unique]
    all_ids = np.r_[study.previous, trial]
    ok, _, body = clear.encode(study.rings[all_ids], study.heights[all_ids])
    if not ok.all():
        raise ValueError("Missing original or proposed building")
    visible = depth.visible(body, len(study.previous), priority[use[unique]])
    audit.reject("visibility", ~visible, trial)
    added = trial[visible]
    use = np.searchsorted(ids, added)
    audit.note("named_cluster", added[~home[use]])
    audit.note("projected_on_prior", added[overlaps[use]])
    return added, codes[use]


def build(city, pbf, ranges, streets, infill, previous, mask, shade, pavement, ground, photos, output,
          report=None):
    east_mask.private_output(output)
    if report:
        east_mask.private_output(report)
        if report.resolve() == output.resolve():
            raise ValueError("Expected separate census and pack")
    inputs = prepare(city, pbf, ranges, streets, infill, previous, mask, shade, pavement, ground)
    study = inputs[0]
    ids, codes = select(*inputs, photos, pbf, ranges)
    raw = inner_spans.build(study.rings[ids], study.heights[ids], codes,
                            study.prior, len(study.previous))
    if (len(raw), hashlib.sha256(raw).hexdigest()) != check.EDITION:
        raise ValueError("Unexpected VIB1 depth edition")
    study.audit.report(report)
    with output.open("xb") as stream:
        stream.write(raw)
    print(*check.EDITION)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("city", "pbf", "ranges", "streets", "infill", "previous", "mask", "shade",
                "pavement", "ground", "photos", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--report", type=Path)
    build(**vars(parser.parse_args()))
