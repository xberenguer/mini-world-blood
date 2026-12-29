"""Recover measured houses on empty ground and small, exact landscape shadows."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import check_inner_gaps as check, east_blocks, east_clearance as clear, east_mask
from . import gap_clearance as gaps, inner_blocks as blocks, inner_clearance as survey
from . import inner_edges, inner_mask, inner_source, inner_spans, lots


def localized(obs, i):
    """A clean, unique roof color with two wall runs and a balanced perimeter."""
    _, edge, sides, _, contrast = np.rint(obs["scores"][:, i] * 10000).astype("i8").T
    codes = obs["codes"]
    support = obs["strength"][:, i]
    other = np.delete(obs["strength"], i, axis=1).max(axis=1)
    good = obs["cores"][:, i] & (codes[:, i] != 0) & (np.count_nonzero(codes, axis=1) == 1)
    good &= (sides >= 20000) & (edge >= 2600) & (contrast >= 330000)
    return good & (support >= 42) & (support >= other + 10) & (obs["imbalance"][:, i] <= 45)


def evidence(strong, observations):
    """Use the first aligned placement for every test, including controls."""
    n = len(strong)
    visited = np.zeros(n, bool)
    color = np.zeros((n, 5), bool)
    displaced = np.zeros(n, bool)

    def controls():
        for ids, obs in observations:
            if obs is not None:
                first = ~visited[ids]
                take = ids[first]
                visited[ids] = True
                for i in range(5):
                    color[take, i] = localized(obs, i)[first]
                    if i:
                        edge = obs["cores"][:, i] & east_blocks.supported(obs["scores"], i)
                        other = inner_edges.color_match(obs["scores"], obs["cores"], obs["codes"],
                                                        obs["strength"], obs["imbalance"], strong[ids], i)
                        displaced[take] |= (edge | other)[first]
            yield ids, obs

    seen, aligned, clean, edge, paint, score, code = inner_edges.evidence(strong, controls())
    print("Localized perimeter and four displaced controls", *color.sum(axis=0))
    return seen, aligned, clean, edge | paint, color[:, 0], displaced, score, code


def recover(rings, heights, ids, initial):
    """Match every first-edition span and use its exact colors when writing."""
    x, y, _, _ = clear.spans(initial)
    prior = x, y, inner_spans.records(initial)
    keep = inner_spans.recover(rings[ids], heights[ids], prior, check.homes.COUNTS[0])
    return ids[keep], prior


def study(city, pbf, ranges, streets, infill, first, mask, shade, pavement, ground):
    blocks.check_inputs(city, pbf, streets, mask)
    lots.checked(shade, *inner_mask.SHADE)
    initial = check.pins.read(first, check.homes.EDITION)
    older = check.pins.read(infill, check.pins.VLB)
    records = east_blocks.inventory(ranges, scope=survey.scope, minimum=0.)
    rings, osm, confidence, heights = (np.concatenate(c) for c in zip(*records))
    audit = blocks.Census(rings)
    solar = inner_mask.ground(city)
    field = np.memmap(mask, mode="r", dtype="u1", shape=solar.shape)
    shadows = np.memmap(shade, mode="r", dtype="u1", shape=solar.shape)
    relief = np.memmap(city / "ridge.bin", mode="r", dtype="u1").reshape(-1, 4)
    n, free, built = (np.concatenate(c) for c in zip(*survey.base(rings, solar, relief)))
    vote = built * 4 >= n
    anchors = np.flatnonzero((osm | (confidence >= .90)) & (n >= 4))
    audit.reject("reference", osm)
    audit.reject("confidence", confidence < .90)
    audit.reject("resolution", n < 4)
    audit.reject("baked_base", n != free)
    previous, prior = recover(rings, heights, audit.selected("open_microsoft"), initial)
    audit.reject("retained", np.ones(len(previous), bool), previous)
    audit.reject("artwork_or_join", ~survey.outside_artwork(rings))
    ids = audit.selected("remaining")
    shapes = rings[ids]
    ok, _, body = clear.encode(shapes, heights[ids])
    if not ok.all():
        raise ValueError("Unresolved building")
    earlier = survey.occupancy(((city / "lots.bin").read_bytes(), older))
    for name, hit in survey.obstructions(body, len(ids), field, solar, earlier):
        if name != "plant_or_shade":
            audit.reject(name, hit, ids)
    del earlier

    def block(name, grid):
        occupied = survey.sample(grid, body.x, body.y) != 0
        audit.reject(name, np.bincount(body.owner[occupied], minlength=len(ids)) > 0, ids)

    block("existing_body", survey.occupancy((initial,)))
    for name, grid in gaps.materials(pavement, ground):
        block(name, grid)
    audit.reject("prior_polygon", clear.conflict(shapes, np.r_[rings[osm], rings[previous]]), ids)
    changed, obstructed = gaps.contacts(len(ids), body, shadows, field)
    audit.note("vegetation_only", ids[audit.active[ids] & (changed > 0)])
    audit.reject("plants_or_excess_shade", obstructed, ids)
    area = sh.area(sh.transform(shapes, lots.ground))
    audit.reject("house_size", (area < 70) | (area > 390), ids)
    audit.reject("stricter_confidence", confidence < .95)
    audit.reject("height", heights > 12)
    audit.reject("route_or_light", ~survey.paths(city, streets, shapes, body, audit.active[ids]), ids)
    del body
    usable = audit.selected("physical")
    home, street = survey.context(pbf, rings[usable])
    audit.reject("land_use", ~home, usable)
    audit.reject("no_street", ~street, usable)
    targets = audit.selected("review")
    strong = vote[targets] & (heights[targets] > 0)
    shaded = changed[np.searchsorted(ids, targets)] > 0
    return blocks.Study(rings, heights, prior, previous, targets, anchors, strong, audit), shaded


def select(study, shaded, photos, pbf):
    audit, ids = study.audit, study.targets
    observations = inner_edges.observations(*blocks.projection(study), inner_source.survey(photos))
    seen, aligned, clean, edge, color, shifted, quality, codes = evidence(study.corroborated, observations)
    audit.reject("no_window", ~seen, ids)
    audit.reject("alignment", ~aligned, ids)
    audit.reject("occluded_core", ~clean, ids)
    audit.reject("displaced", shifted, ids)
    audit.reject("shade_unverified", shaded & ~(edge & ((codes > 0) | study.corroborated)), ids)
    audit.reject("perimeter_unverified", ~shaded & ~(color & (codes > 0)), ids)
    trial = audit.selected("photo_supported")
    use = np.searchsorted(ids, trial)
    rings, heights = study.rings[trial], study.heights[trial]
    ok, _, body = clear.encode(rings, heights)
    if not ok.all():
        raise ValueError("Unresolved candidate")
    for name, hit in gaps.landscape(pbf, rings, body):
        audit.reject(name, hit, trial)
    rank = np.where(shaded[use], 4, 2) + (heights > 0) + quality[use]
    unique = clear.distinct(rings, body, audit.active[trial], rank)
    audit.reject("mutual_overlap", ~unique, trial)
    added = trial[unique]
    tones = codes[use[unique]]
    audit.note("shade_added", added[shaded[use[unique]]])
    audit.note("clear_added", added[~shaded[use[unique]]])
    audit.note("supplied_height", added[study.heights[added] != 0])
    audit.note("measured_color", added[tones > 0])
    return added, tones


def build(city, pbf, ranges, streets, infill, first, mask, shade, pavement, ground, photos, output, report=None):
    east_mask.private_output(output)
    if report:
        east_mask.private_output(report)
        if report.resolve() == output.resolve():
            raise ValueError("Expected separate report and pack")
    subject, shaded = study(city, pbf, ranges, streets, infill, first, mask, shade, pavement, ground)
    ids, codes = select(subject, shaded, photos, pbf)
    data = inner_spans.build(subject.rings[ids], subject.heights[ids], codes,
                             subject.prior, check.homes.COUNTS[0])
    if (len(data), hashlib.sha256(data).hexdigest()) != check.EDITION:
        raise ValueError("Unexpected VIB1 revision")
    subject.audit.report(report)
    with output.open("xb") as stream:
        stream.write(data)
    print(*check.EDITION)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("city", "pbf", "ranges", "streets", "infill", "first", "mask",
                "shade", "pavement", "ground", "photos", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--report", type=Path)
    build(**vars(parser.parse_args()))
