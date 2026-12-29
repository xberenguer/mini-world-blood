"""Recover reviewed Los Angeles buildings whose half-metre rings collapsed."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import itertools
import json
from pathlib import Path
import struct

import numpy as np
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_basin_color as reader,
                   check_la_buildings as detail, la_basin_buildings as model,
                   la_basin_county as county, la_basin_heights as heights,
                   la_basin_stage as stage, la_buildings, la_orange_buildings as region,
                   la_registration)
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import check_la_buildings as detail
    import la_basin_buildings as model
    import la_basin_county as county
    import la_basin_heights as heights
    import la_basin_stage as stage
    import la_buildings
    import la_orange_buildings as region
    import la_registration

INVENTORY = "3e6c4b2802065123225abaa0e48c43ea37e3aed15d5821e220964be544383c92"
TERMINAL = 1654917
ENTRY = struct.Struct("<IIHH4h")


def keys():
    values = [int(k) for (k,) in county.inventory("la_basin_repairs.txt", INVENTORY)]
    if (len(values) != wire.REPAIRS.buildings or values != sorted(set(values))
            or TERMINAL in values or not 1 <= values[0] <= values[-1] <= county.LAST):
        raise ValueError("Unregistered repair inventory")
    return values


def records(folder):
    requested = set(keys()) | {TERMINAL}
    needed = {(key-1)//county.STEP*county.STEP+1 for key in requested}
    found = {}
    for start, count, size, sha in county.survey():
        if start in needed:
            path = folder / "county" / f"{start:07}.json.gz"
            page = county.source(path, size, sha, (start, count))
            for item in json.loads(page):
                key = item["attributes"]["OBJECTID"]
                if key in requested:
                    found[key] = item
    if set(found) != requested:
        raise ValueError("Incomplete repair source")
    return found


def polygon(item):
    shape = sh.build_area(sh.MultiLineString(item["geometry"]["rings"]))
    if shape.is_empty or not shape.is_valid:
        raise ValueError("Invalid source polygon")
    return shape


def courtyards(shape):
    return [sh.Polygon(r) for part in sh.get_parts(shape) for r in part.interiors]


def difference(original, snapped):
    """Return a symmetric area difference fraction only for matching plans."""
    if (not snapped.is_valid or snapped.is_empty or
            len(sh.get_parts(snapped)) != len(sh.get_parts(original))):
        return None
    old, new = courtyards(original), courtyards(snapped)
    if len(old) != len(new):
        return None
    for void in old:
        if max(void.intersection(p).area/max(void.area, p.area) for p in new) <= .75:
            return None
    # Measure against the source at full precision. Do not silently snap
    # its coordinates as part of a Boolean or distance operation.
    trial = sh.set_precision(snapped, 0.)
    if original.centroid.distance(trial.centroid) > .4:
        return None
    if sh.hausdorff_distance(original.boundary, trial.boundary, densify=.25) > .95:
        return None
    loss = original.symmetric_difference(trial).area/original.area
    return loss if loss <= .03 else None


def rounding_plans(shape):
    # Move the rounding threshold by one eighth metre on either axis.
    # Output coordinates always lie on the common half-metre UTM lattice.
    for dx, dy in itertools.product((0, -.125, .125), repeat=2):
        yield sh.transform(shape, lambda xy: xy+[dx, dy]) if dx or dy else shape
    for tolerance in (.15, .25, .35, .45, .60, .75):
        yield sh.simplify(shape, tolerance, preserve_topology=True)


@dataclass
class Candidate:
    key: int
    sector: int
    packet: bytes
    shape: object
    loss: float
    rgb: int = 0


def choices(item):
    baseline = stage.feature(item, set())
    if isinstance(baseline, str) or model.clean(*model.parse(baseline[1]), Counter())[0]:
        raise ValueError("Only previously unusable rings can be recovered")
    original = polygon(item)
    key = item["attributes"]["OBJECTID"]
    seen = set()
    for plan in rounding_plans(original):
        rounded = sh.normalize(sh.set_precision(plan, .5))
        code = rounded.wkb
        if code in seen:
            continue
        seen.add(code)
        loss = difference(original, rounded)
        if loss is None:
            continue
        loops = [list(r.coords) for p in sh.get_parts(rounded) for r in sh.get_rings(p)]
        updated = dict(attributes=item["attributes"], geometry={"rings": loops})
        result = stage.feature(updated, set())
        if isinstance(result, str):
            continue
        sector, packet = result
        rows, shapes = model.parse(packet)
        if not model.clean(rows, shapes, Counter())[0]:
            continue
        east, north = 320000+4000*(sector % 32), 3712000+4000*(sector//32)
        shape = sh.transform(shapes[0], lambda xy: xy/2+[east, north])
        x0, y0, x1, y1 = shapes[0].bounds
        dm = int(rows[0, 8]) & 4095
        if shape.equals(rounded) and not heights.requires_check(dm, x1-x0, y1-y0):
            yield Candidate(key, sector, packet, shape, loss)


def prior_hits(plans, folder, terminal, *, existing=False):
    """Check all seven existing surveys, including zero-height and upper floors."""
    index = sh.STRtree(plans)
    hits = np.zeros(len(plans), bool)
    matches = np.zeros(len(plans), np.int32)

    def reserve(polygons, regional=False):
        if not len(polygons):
            return
        source, positions = index.query(polygons, predicate="intersects")
        if existing and regional:
            # An LAU1 correction refers to exactly one existing exterior.
            # Keep any zero-area party walls. Withhold it if even a narrow
            # sliver coincides with another building in the older edition.
            a, b = np.asarray(polygons)[source], np.asarray(plans)[positions]
            same = sh.equals(a, b)
            np.add.at(matches, positions[same], 1)
            positions = positions[~same][sh.area(sh.intersection(a[~same], b[~same])) > 0]
        hits[positions] = True

    for filename, edition in (("la-basin-buildings.bin", wire.CORE),
                              ("la-basin-ring.bin", wire.RING),
                              ("la-orange-buildings.bin", wire.ORANGE)):
        raw = region.pinned(folder / filename, edition.size, edition.sha256)
        cols, rows = edition.header()[10:12]
        tiles = np.frombuffer(raw, dtype="<i2", count=rows*cols*8, offset=64).reshape(-1, 8)
        active = np.flatnonzero(tiles[:, 2] > 0)
        x = (active % cols)*250 + edition.extent[0]
        y = (active//cols)*250 + edition.extent[1]
        box = tiles[active, 4:8].astype("f8")/2
        box[:, [0, 2]] += x[:, None]
        box[:, [1, 3]] += y[:, None]
        a, _ = index.query(sh.box(*box.T), predicate="intersects")
        for i in np.unique(a):
            rows = reader.colored(raw, int(active[i]), int(x[i]), int(y[i]), observed_only=False)
            reserve(sh.transform([r[0] for r in rows], lambda xy: xy/2), regional=True)
    for filename, edition in (("la-buildings.bin", detail.CITY),
                              ("la-echo-buildings.bin", detail.PARK),
                              ("la-south-buildings.bin", detail.SOUTH)):
        bodies = detail.decode(detail.verified(folder / filename, edition), edition)
        floors = [la_registration.floorplan(level[-1]) for body in bodies for level in body]
        reserve(sh.transform(floors, lambda xy: xy+detail.ANCHOR))
    # The separate LAX building simplifies by 50 cm then snaps to 25 cm.
    # Reserve a full metre around the original terminal and its courts.
    reserve([terminal.buffer(1)])
    if existing and np.any(matches != 1):
        raise ValueError("Missing or ambiguous original flat")
    return hits


def select(features, survey, atlas):
    terminal = polygon(features[TERMINAL])
    alternatives = [trial for key in keys() for trial in choices(features[key])]
    plans = np.array([r.shape for r in alternatives])
    candidates = np.flatnonzero(~prior_hits(plans, atlas, terminal))
    roads = region.streets(atlas / "la-regional-roads.bin", {r.sector for r in alternatives})
    blocked = region.road_conflicts(roads, sh.transform(plans[candidates], lambda xy: xy*2))
    candidates = np.delete(candidates, blocked)
    observations = model.Observations(survey)
    chosen = {}

    # Group 4 km sectors by their 16 km imagery window to bound memory.
    def window_order(trial):
        return trial.sector//128, trial.sector % 32//4, trial.key, trial.loss

    for trial in sorted((alternatives[i] for i in candidates), key=window_order):
        if trial.key in chosen and chosen[trial.key].loss <= trial.loss:
            continue
        sector = trial.sector
        image = observations.samples(sector % 32//4, sector//128)
        rows, shapes = model.parse(trial.packet)
        rgb, multiple = model.color(rows, shapes, np.ones(1, bool), sector, image, Counter())
        if multiple[0]:
            trial.rgb = int(rgb[0])
            chosen[trial.key] = trial
    if set(chosen) != set(keys()):
        raise ValueError(f"Unresolved repair keys {sorted(set(keys())-set(chosen))}")
    shapes = np.array([r.shape for r in chosen.values()])
    a, b = sh.STRtree(shapes).query(shapes, predicate="intersects")
    if np.any(a != b):
        raise ValueError("Repair outlines touch")
    print("Source keys", len(chosen), "largest area difference", max(r.loss for r in chosen.values()))
    return list(chosen.values())


def pack(chosen):
    bins = defaultdict(list)
    for trial in chosen:
        bins[trial.sector].append(trial)
    tiles = {}
    totals = Counter()
    for sector, group in bins.items():
        raw = b"".join(r.packet for r in group)
        rows, shapes = model.parse(raw)
        colors = np.array([r.rgb for r in group], np.uint16)
        mask = np.ones(len(group), bool)
        local = model.encode(raw, rows, mask, sh.bounds(shapes), colors, mask, totals)
        for tile, buildings in local.items():
            col = 16*(sector % 32)+tile % 16
            row = 16*(sector//32)+tile//16
            tiles[col+512*row] = sorted(buildings, key=lambda item: (-item[0], item[1]))
    start = wire.HEADER.size+ENTRY.size*len(tiles)
    directory = bytearray()
    payload = bytearray()
    for tile, records in sorted(tiles.items()):
        peak = max(r[2] for r in records)
        bounds = [(min if j < 2 else max)(r[3][j] for r in records) for j in range(4)]
        directory.extend(ENTRY.pack(tile, start+len(payload), len(records), peak, *bounds))
        payload.extend(b"".join(r[4] for r in records))
    header = wire.HEADER.pack(b"LAP1", start+len(payload), *wire.COORDINATES, *stage.AREA,
                              250, 512, 384, 2, len(chosen), len(tiles), 3)
    raw = header+directory+payload
    print("Checked sparse directory", wire.audit(raw, wire.REPAIRS))
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("county", type=Path, help="Pinned LA County source cache")
    parser.add_argument("regional", type=Path, help="Verified 2024 regional observations")
    parser.add_argument("atlas", type=Path, help="Raw LAH1, LAB1 and LRS1 layers")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.destination.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep generated repairs outside the checkout")
    args.destination.mkdir(parents=True, exist_ok=True)
    raw = pack(select(records(args.county), args.regional, args.atlas))
    if hashlib.sha256(raw).hexdigest() != wire.REPAIRS.sha256:
        raise ValueError("Changed LAP1 geometry or color")
    la_buildings.write_pack(args.destination / "la-basin-repairs.bin", raw)


if __name__ == "__main__":
    main()
