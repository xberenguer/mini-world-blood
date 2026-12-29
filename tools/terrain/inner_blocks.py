"""Prepare verified VIB1 spans for residential blocks inside the original map."""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import east_blocks, east_clearance as clear, east_edges, east_mask, export
from . import inner_clearance as survey, inner_edges, inner_mask, inner_spans, lots
from . import check_roof_colors as pins


class Census:
    """Assign each omission to the first failed gate on its original sheet."""

    def __init__(self, rings):
        self.sheet = survey.plates(rings)
        self.active = np.ones(len(rings), bool)
        self.ledger = {}
        self.reasons = []
        self.note("surveyed", self.active)

    def note(self, name, ids):
        if name in self.ledger:
            raise ValueError("Duplicate census field")
        self.ledger[name] = np.bincount(self.sheet[ids], minlength=len(inner_mask.SHEETS))

    def reject(self, name, veto, ids=None):
        if ids is None:
            ids = np.arange(len(self.sheet))
        if veto.shape != ids.shape or veto.dtype != bool:
            raise ValueError("Unregistered veto")
        removed = ids[self.active[ids] & veto]
        self.note(name, removed)
        self.active[removed] = False
        self.reasons.append(name)

    def selected(self, name):
        self.note(name, self.active)
        return np.flatnonzero(self.active)

    def report(self, path=None):
        self.note("added", self.active)
        total = self.ledger["added"] + sum(self.ledger[name] for name in self.reasons)
        if not np.array_equal(total, self.ledger["surveyed"]):
            raise ValueError("Census does not reconcile")
        table = [["centers", *(row[0] for row in inner_mask.SHEETS), "total"]]
        for name, counts in self.ledger.items():
            table.append([name, *counts, counts.sum()])
        for row in table:
            print(*row)
        if path:
            with path.open("x", newline="", encoding="ascii") as stream:
                csv.writer(stream).writerows(table)


@dataclass
class Study:
    rings: np.ndarray
    heights: np.ndarray
    prior: tuple
    previous: np.ndarray
    targets: np.ndarray
    anchors: np.ndarray
    corroborated: np.ndarray
    audit: Census


def check_inputs(city, pbf, streets, mask):
    for name, size, digest in (*inner_mask.CITY, export.SURVEY[1], export.SURVEY[3],
                               export.HOMES, *export.SUPPLEMENTS, export.DETAILS):
        lots.checked(city / name, size, digest)
    lots.checked(streets, *east_blocks.STREETS)
    lots.checked(pbf, *east_mask.PBF[1:])
    lots.checked(mask, *inner_mask.MASK)


def prepare(city, pbf, ranges, streets, infill, colors, mask):
    check_inputs(city, pbf, streets, mask)
    prior = inner_spans.previous(infill, colors)
    records = east_blocks.inventory(ranges, scope=survey.scope, minimum=0.)
    rings, osm, confidence, h = (np.concatenate(c) for c in zip(*records))
    audit = Census(rings)
    solar = inner_mask.ground(city)
    field = np.memmap(mask, mode="r", dtype="u1").reshape(solar.shape)
    relief = np.memmap(city / "ridge.bin", mode="r", dtype="u1").reshape(-1, 4)
    n, free, built = (np.concatenate(c) for c in zip(*survey.base(rings, solar, relief)))
    vote = built * 4 >= n
    anchors = np.flatnonzero((osm | (confidence >= .90)) & (n >= 4))
    audit.note("open_base", (n == free) & (n >= 4))
    audit.reject("mapped_reference", osm)
    audit.reject("confidence", confidence < .90)
    audit.reject("resolution", n < 4)
    audit.reject("baked_base", n != free)
    audit.selected("open_microsoft")
    east = np.flatnonzero(audit.active & clear.in_scope(rings))
    previous = east[inner_spans.recover(rings[east], h[east], prior)]
    audit.reject("retained", np.ones(len(previous), bool), previous)
    audit.reject("illustration_or_join", ~survey.outside_artwork(rings))
    ids = audit.selected("possible")
    shapes = rings[ids]
    good, _, body = clear.encode(shapes, h[ids])
    if not good.all():
        raise ValueError("Unresolved input")
    earlier = survey.occupancy(((city / "lots.bin").read_bytes(), pins.read(infill, pins.VLB)))
    for name, blocked in survey.obstructions(body, len(ids), field, solar, earlier):
        audit.reject(name, blocked, ids)
    audit.reject("prior_polygon", clear.conflict(shapes, np.r_[rings[osm], rings[previous]]), ids)
    safe = survey.paths(city, streets, shapes, body, audit.active[ids])
    audit.reject("route_or_light", ~safe, ids)
    del body, earlier
    usable = audit.selected("clear")
    homes, street = survey.context(pbf, rings[usable])
    audit.reject("land_use", ~homes, usable)
    audit.reject("no_street", ~street, usable)
    audit.reject("weak_2021_vote", ~vote & (confidence < .95))
    targets = audit.selected("eligible")
    strong = vote[targets] & (confidence[targets] >= .95) & (h[targets] > 0)
    return Study(rings, h, prior, previous, targets, anchors, strong, audit)


def projection(study):
    refs = study.anchors
    selected = np.searchsorted(refs, study.targets)
    if not np.array_equal(refs[selected], study.targets):
        raise ValueError("Missing independent registration")
    metric = np.concatenate([east_edges.metric(study.rings[refs[i:i + 16000]])
                             for i in range(0, len(refs), 16000)])
    return metric, selected


def select(study, observations):
    ids = study.targets
    audit = study.audit
    result = inner_edges.evidence(study.corroborated, observations)
    seen, aligned, clean, edge, paint, quality, colors = result
    audit.reject("no_window", ~seen, ids)
    audit.reject("unaligned", ~aligned, ids)
    audit.reject("occluded_core", ~clean, ids)
    audit.note("wall_support", ids[edge])
    audit.note("additional_color_support", ids[paint])
    audit.reject("weak_edge", ~(edge | paint), ids)
    take = np.flatnonzero(audit.active[ids])
    trial = ids[take]
    shapes = study.rings[trial]
    heights = study.heights[trial]
    ok, _, body = clear.encode(shapes, heights)
    if not ok.all():
        raise ValueError("Unresolved image candidate")
    priority = 4 * edge[take] + 2 * (heights > 0) + quality[take]
    chosen = clear.distinct(shapes, body, ok, priority)
    audit.reject("mutual_overlap", ~chosen, trial)
    added = trial[chosen]
    assigned = colors[take[chosen]]
    audit.note("added_colored", added[assigned != 0])
    audit.note("added_supplied_height", added[study.heights[added] != 0])
    return added, assigned


def verify(study, added, assigned, city, streets, mask):
    ids = np.r_[study.previous, added]
    rings = study.rings[ids]
    if not (survey.scope(rings) & survey.outside_artwork(rings)).all():
        raise ValueError("Building encroaches on artwork or exceeds survey bounds")
    data, body = inner_spans.verify(study.rings[study.previous], study.rings[added],
                                    study.heights[ids], assigned, study.prior)
    solar = inner_mask.ground(city)
    field = np.memmap(mask, mode="r", dtype="u1").reshape(solar.shape)
    for label, hit in survey.obstructions(body, len(ids), field, solar):
        if np.any(hit):
            raise ValueError(f"Overlay conflicts with {label}")
    if not survey.paths(city, streets, rings, body, np.ones(len(ids), bool)).all():
        raise ValueError("Overlay crosses a mapped route or light")
    return data


def build(city, pbf, ranges, streets, infill, colors, mask, photos, output, report=None):
    from . import inner_source, check_inner_blocks as release
    east_mask.private_output(output)
    if report:
        east_mask.private_output(report)
        if output.resolve() == report.resolve():
            raise ValueError("Expected separate report and pack")
    study = prepare(city, pbf, ranges, streets, infill, colors, mask)
    samples = inner_edges.observations(*projection(study), inner_source.survey(photos))
    data = verify(study, *select(study, samples), city, streets, mask)
    pin = len(data), hashlib.sha256(data).hexdigest()
    if pin != release.EDITION:
        raise ValueError(f"Unexpected VIB1 edition {pin}")
    study.audit.report(report)
    with output.open("xb") as stream:
        stream.write(data)
    print(*pin)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("city", "pbf", "ranges", "streets", "infill", "colors", "mask", "photos", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--report", type=Path)
    build(**vars(parser.parse_args()))
