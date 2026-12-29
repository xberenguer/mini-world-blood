"""Optional outer street companion for the pinned VRD1 mountain road pack.

© OpenStreetMap contributors, ODbL 1.0. See docs/MOUNTAINSTREETS.md.
Only the offline selector reads tags. Emit numerical geometry only.
"""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from pathlib import Path
import re
import struct

import osmium

if __package__:
    from . import valley_roads as base
else:
    import valley_roads as base


TYPES = ("residential", "unclassified", "living_street", "service")
OUTPUT_SHA = "009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59"
# M, the registered street map, in strip_xy source samples.
LEFT, TOP, RIGHT, BOTTOM = -6243, -1664, 4893, 3200
Q = base.Q
PAVED = {None, "paved", "asphalt", "concrete", "concrete:plates", "concrete:lanes",
         "paving_stones", "cobblestone", "sett", "bricks", "chipseal", "metal"}
EXCLUDE = {"no", "military", "private", "emergency", "delivery", "agricultural",
           "forestry", "customers", "permit"}


def exposed(t):
    if t.get("surface") not in PAVED or t.get("location") in ("underground", "indoor", "underwater"):
        return False
    return all(t.get(k, "no") in ("no", "0", "false") for k in ("tunnel", "indoor", "covered", "area"))


def selected(way, *, subdivisions=False):
    t = way.tags
    h, name = t["highway"], t.get("name", "").strip()
    if h not in TYPES or (h == "service" and not name):
        return False
    if t.get("service") in ("parking_aisle", "driveway", "drive-through", "emergency_access", "alley"):
        return False
    if name in base.LOCAL.get(h, ()) or way.id in base.PAVED_ENDS:
        return False
    if h == "unclassified" and name in base.HARBOR and t.get("surface") == "asphalt":
        return False
    if not exposed(t):
        return False
    restrictions = {t.get(k) for k in ("access", "motor_vehicle", "vehicle", "motorcar")} & EXCLUDE
    if subdivisions:
        # A mapped street can exist behind a gate. Keep this separate
        # from the original selection and from any notion of permission.
        return h != "service" and restrictions == {"private"}
    return not restrictions


def interior(a, b):
    # Keep all possible shoulders and halos near M. Long cuts across
    # edges retain their complete endpoints, just as for major roads.
    pad = 12 * Q
    return (LEFT * Q + pad <= min(a[0], b[0]) and max(a[0], b[0]) < RIGHT * Q - pad and
            TOP * Q + pad <= min(a[1], b[1]) and max(a[1], b[1]) < BOTTOM * Q - pad)


def ways(pbf, extra=()):
    with pbf.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != base.SHA:
            raise ValueError("Expected the pinned 2026-12-26 Nevada PBF")
    reader = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY,
                                  thread_pool=osmium.io.ThreadPool(1))
    reader.with_locations("sparse_mem_array").with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
    reader.with_filter(osmium.filter.TagFilter(*[("highway", h) for h in TYPES], *extra))
    return reader


def stroke(tags):
    dm, basis = base.width(tags, 1)
    if basis == "class width" and tags["highway"] in ("service", "living_street"):
        dm = min(dm, 50)
    bridge = tags.get("bridge", "no") not in ("no", "0", "false", "low_water_crossing")
    layer = tags.get("layer", "")
    layer = int(layer) if re.fullmatch(r"-?\d{1,2}", layer) else int(bridge)
    flags = max(-5, min(6, layer)) + 8 + 16 * bridge
    return dm, basis, flags


def edges(way):
    start = None
    for node in way.nodes:
        end = base.xy(node) if node.location.valid() else None
        if start is not None and end is not None and not interior(start, end):
            yield start, end
        start = end


def clear_city(bins):
    for i, section in enumerate(bins):
        x = base.LEFT + i % base.COLS * base.SIDE
        y = base.TOP + i // base.COLS * base.SIDE
        if LEFT <= x <= RIGHT - base.SIDE and TOP <= y <= BOTTOM - base.SIDE:
            section.clear()


def streets(pbf):
    bins = [[] for _ in range(base.COLS * base.ROWS)]
    kinds, widths = Counter(), Counter()
    for way in ways(pbf):
        if not selected(way):
            continue
        tags = way.tags
        h = tags["highway"]
        dm, basis, flags = stroke(tags)
        hits = 0
        for start, end in edges(way):
            hits += base.append(bins, start, end, dm, 1, flags)
        if hits:
            kinds[h] += 1
            widths[basis] += 1
    clear_city(bins)
    print("candidate ways including fringe", dict(kinds), dict(widths))
    for x, y, expected in [(-8704, -1024, 499), (6144, 768, 492), (-768, -2560, 133),
                           (-3072, 5632, 29), (5632, 4608, 8), (6656, 10240, 0)]:
        i = (y - base.TOP) // base.SIDE * base.COLS + (x - base.LEFT) // base.SIDE
        if len(bins[i]) != expected:
            raise ValueError(f"Unexpected local street coverage at {x}, {y}")
    return bins


def companion(pbf, roads):
    with roads.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != base.OUTPUT_SHA:
            raise ValueError("Expected mountain-roads.bin from the same VRD1 survey")
        source.seek(-4, 2)
        footer = source.read(4)
    payload = base.pack(streets(pbf))
    return struct.pack("<4s4s4sI", b"VST1", footer, payload[-4:], len(payload)) + payload


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("roads", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = companion(args.pbf, args.roads)
    digest = hashlib.sha256(data).hexdigest()
    if digest != OUTPUT_SHA:
        raise ValueError(f"Unexpected VST1 output SHA-256: {digest}")
    with args.output.open("xb") as f:
        f.write(data)
    print("bytes", len(data), "header", data[:16].hex(), "sha256", digest)
