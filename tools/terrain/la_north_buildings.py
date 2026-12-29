"""Restore verified regional roofs and raise measured LAH1 flats without editing the originals."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_repairs as previous,
                   la_basin_buildings as model, la_basin_county as county,
                   la_basin_repairs as repairs, la_basin_stage as stage,
                   la_buildings, la_north_lidar as lidar, la_orange_buildings as region)
else:
    import check_la_basin as wire
    import check_la_repairs as previous
    import la_basin_buildings as model
    import la_basin_county as county
    import la_basin_repairs as repairs
    import la_basin_stage as stage
    import la_buildings
    import la_north_lidar as lidar
    import la_orange_buildings as region

RING = 1 << 31


@dataclass
class Site:
    sector: int
    packet: bytes
    address: int = 0

    @property
    def span(self):
        return self.packet[stage.STAGE.size]


def flat_records(atlas):
    """Index every LAH1 flat by exact tile and complete vertex stream."""
    matches = {}
    for name, edition in (("la-basin-buildings.bin", wire.CORE),
                          ("la-basin-ring.bin", wire.RING)):
        raw = region.pinned(atlas / name, edition.size, edition.sha256)
        nx, ny = edition.header()[10:12]
        for tile in range(nx*ny):
            pos, count, *_ = wire.TILE.unpack_from(raw, 64+16*tile)
            for _ in range(count):
                start = pos
                _, vertices, bits, x, y, _ = wire.BUILDING.unpack_from(raw, pos)
                pos += wire.BUILDING.size
                if not vertices:
                    rings, = struct.unpack_from("<H", raw, pos)
                    vertices = sum(struct.unpack_from(f"<{rings}H", raw, pos+2))
                    pos += 2+2*rings
                pos += vertices*(4 if bits & 32768 else 2)
                if not bits & 4095:
                    east = edition.extent[0]+250*(tile % nx)
                    north = edition.extent[1]+250*(tile//nx)
                    key = east, north, x, y, raw[start+10:pos]
                    if key in matches:
                        raise ValueError("Repeated flat identity")
                    matches[key] = start | (RING if edition == wire.RING else 0)
    if len(matches) != wire.CORE.flat + wire.RING.flat:
        raise ValueError("Missing flat observations")
    return matches


def sites(folder, atlas):
    matches = flat_records(atlas)
    groups = defaultdict(list)
    for page in county.pages(folder):
        for item in json.loads(page):
            # Preserve all County heights, including withheld tall anomalies.
            if item["attributes"]["HEIGHT"]:
                continue
            candidate = stage.feature(item, set())
            if isinstance(candidate, str):
                continue
            sector, packet = candidate
            _, _, tile, _ = stage.STAGE.unpack_from(packet)
            east = 320000+4000*(sector % 32)+250*(tile % 16)
            north = 3712000+4000*(sector//32)+250*(tile//16)
            _, _, _, x, y, _ = wire.BUILDING.unpack_from(packet, stage.STAGE.size)
            key = east, north, x, y, packet[stage.STAGE.size+10:]
            groups[sector].append(Site(sector, packet, matches.pop(key, 0)))
    if len(matches) != 5:
        raise ValueError("Unexpected flat ownership")

    records, shapes = [], []
    for sector, group in groups.items():
        rows, local = model.parse(b"".join(r.packet for r in group))
        valid = model.clean(rows, local, Counter())
        records.extend(r for r, keep in zip(group, valid) if keep)
        origin = [320000+4000*(sector % 32), 3712000+4000*(sector//32)]
        shapes.append(sh.transform(local[valid], lambda xy: xy/2+origin))
    if len(records) != 112088 or sum(bool(r.address) for r in records) != 11714:
        raise ValueError("Unexpected recoverable inventory")
    return records, np.concatenate(shapes)


def overlaps(shapes):
    """Allow a zero-area party wall between two newly surveyed outlines."""
    a, b = sh.STRtree(shapes).query(shapes, predicate="intersects")
    keep = a < b
    a, b = a[keep], b[keep]
    bad = sh.area(sh.intersection(shapes[a], shapes[b])) > 0
    return np.unique(np.r_[a[bad], b[bad]])


def guard(records, shapes, folder, atlas, initial):
    flat = np.array([bool(r.address) for r in records])
    terminal = repairs.polygon(repairs.records(folder)[repairs.TERMINAL])
    blocked = np.zeros(len(records), bool)
    blocked[~flat] = repairs.prior_hits(shapes[~flat], atlas, terminal)
    blocked[flat] = repairs.prior_hits(shapes[flat], atlas, terminal, existing=True)
    old = sh.STRtree([shape for shape, _, _ in previous.outlines(initial)])
    hit, _ = old.query(shapes, predicate="intersects")
    blocked[hit] = True
    print("Earlier building conflicts", int(blocked.sum()), flush=True)
    new = np.flatnonzero(~flat & ~blocked)
    shared = new[overlaps(shapes[new])]
    blocked[shared] = True
    network = region.streets(atlas / "la-regional-roads.bin", {r.sector for r in records})
    roads = region.road_conflicts(network, sh.transform(shapes, lambda xy: xy*2))
    blocked[roads] = True
    print("Mutual overlaps", len(shared), "through roads", len(roads),
          "eligible flat / new", int((~blocked & flat).sum()), int((~blocked & ~flat).sum()),
          flush=True)
    return ~blocked


def original_tiles(raw):
    """Preserve the 204 earlier bodies verbatim, including order for ties."""
    wire.audit(raw, wire.REPAIRS)
    tiles = defaultdict(list)
    for i in range(wire.REPAIRS.populated):
        tile, pos, count, *_ = repairs.ENTRY.unpack_from(raw, 64+i*repairs.ENTRY.size)
        for _ in range(count):
            start = pos
            pos, span, height, *bounds = wire.record(raw, pos, 255, Counter())
            tiles[tile].append((span, 0, height, bounds, raw[start:pos]))
    return tiles


def add_new(tiles, group, sector):
    raw = b"".join(site.packet for site, _ in group)
    rows, shapes = model.parse(raw)
    heights = np.asarray([dm for _, dm in group])
    rows[:, 8] = (rows[:, 8] & 32768) | heights
    rows[:, 6] = np.maximum(rows[:, 6], (heights+9)//10)
    active = np.ones(len(rows), bool)
    colors = np.zeros(len(rows), np.uint16)
    local = model.encode(raw, rows, active, sh.bounds(shapes), colors, active, Counter())
    for tile, bodies in local.items():
        col = 16*(sector % 32)+tile % 16
        row = 16*(sector//32)+tile//16
        tiles[col+512*row].extend(bodies)


def pack(initial, records, heights):
    tiles = original_tiles(initial)
    lifts = {}
    groups = defaultdict(list)
    for site, dm in zip(records, heights, strict=True):
        dm = int(dm)
        if not dm:
            continue
        if not 23 <= dm <= 650:
            raise ValueError("Unregistered measured height")
        if site.address:
            if dm > 10*site.span or site.address in lifts:
                raise ValueError("Unstable extent or repeated lift")
            lifts[site.address] = dm
        else:
            groups[site.sector].append((site, dm))
    for sector, group in groups.items():
        add_new(tiles, group, sector)
    start = wire.HEADER.size+repairs.ENTRY.size*len(tiles)
    directory = bytearray()
    payload = bytearray()
    count = 0
    for tile, bodies in sorted(tiles.items()):
        bodies.sort(key=lambda r: (-r[0], r[1]))
        count += len(bodies)
        peak = max(r[2] for r in bodies)
        bounds = [(min if j < 2 else max)(r[3][j] for r in bodies) for j in range(4)]
        directory.extend(repairs.ENTRY.pack(tile, start+len(payload), len(bodies), peak, *bounds))
        payload.extend(b"".join(r[4] for r in bodies))
    first = start+len(payload)
    for address, dm in sorted(lifts.items()):
        payload.extend(wire.LIFT.pack(address, dm))
    payload.extend(wire.FOOTER.pack(b"LAU1", wire.CORE.crc, wire.RING.crc, first,
                               len(lifts), max(lifts.values())))
    header = wire.HEADER.pack(b"LAP1", start+len(payload), *wire.COORDINATES, *stage.AREA,
                              250, 512, 384, 2, count, len(tiles), 3)
    print("Total outlines, populated tiles, lifts, peak dm, address table",
          count, len(tiles), len(lifts), max(lifts.values()), first)
    return header+directory+payload


def build(folder, north, atlas, initial):
    files = lidar.nodes(folder, north)
    records, shapes = sites(folder, atlas)
    keep = guard(records, shapes, folder, atlas, initial)
    selected = [r for r, ok in zip(records, keep) if ok]
    readings = lidar.measure(shapes[keep], files)
    valid = readings[:, 0] > 0
    print("Median usable cells, median split, P90 split",
          np.median(readings[valid, 1:], axis=0).round(3))
    for site, result in zip(selected, readings):
        if site.address and result[0] > site.span*10:
            result[0] = 0
    return pack(initial, selected, readings[:, 0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("county", type=Path)
    parser.add_argument("north", type=Path)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("initial", type=Path, help="Verified 204-outline LAP1 input")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep generated files outside the checkout")
    initial = wire.verified(args.initial, wire.REPAIRS)
    raw = build(args.county, args.north, args.atlas, initial)
    if hashlib.sha256(raw).hexdigest() != wire.NORTH.sha256:
        raise ValueError("Unexpected northern edition")
    wire.audit(raw, wire.NORTH)
    args.output.mkdir(parents=True, exist_ok=True)
    la_buildings.write_pack(args.output / "la-basin-repairs.bin", raw)


if __name__ == "__main__":
    main()
