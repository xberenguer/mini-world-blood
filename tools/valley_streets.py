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


# A gate restricts who can enter the street. The road is still visible.
# Keep this selector OUT of outer_survey.selected and the movement graph.
# A drawing of a private road conveys no access or walking permission.
ACCESS_SHA = "416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e"
ACCESS_CLASSES = {"residential", "living_street", "unclassified", "tertiary", "tertiary_link"}


def residential_surface(tags):
    h = tags.get("highway")
    if h not in ACCESS_CLASSES or tags.get("surface") not in PAVED:
        return False
    controls = {tags.get(k) for k in ("access", "motor_vehicle", "vehicle", "motorcar")}
    if "private" not in controls or controls.intersection(EXCLUDE - {"private"}):
        return False
    if tags.get("location") in ("underground", "indoor", "underwater"):
        return False
    if any(tags.get(k, "no") not in ("no", "0", "false") for k in
           ("covered", "construction", "disused", "tunnel", "indoor", "area", "proposed")):
        return False
    if tags.get("service") or tags.get("smoothness") == "impassable" or tags.get("military"):
        return False
    # VRD1 retains the named access corridors unless marked private in one
    # of its own three access fields. Do not duplicate a motorcar-only tag.
    if h in base.HIGHWAYS or tags.get("name") in base.LOCAL.get(h, ()):
        return any(tags.get(k) == "private" for k in ("access", "vehicle", "motor_vehicle"))
    return True


def add_street(bins, tags, points):
    h = tags.get("highway")
    # Only the width comes from the mapped class. Non-public roads stay
    # in the local surface pass, including the few private collectors.
    dm, basis, flags = stroke(tags, base.HIGHWAYS.get(h, 1))
    start, hits = None, 0
    for end in points:
        if start is not None and end is not None and not interior(start, end):
            hits += base.append(bins, start, end, dm, 1, flags)
        start = end
    return hits, basis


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


def stroke(tags, rank=1):
    dm, basis = base.width(tags, rank)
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


def streets(pbf, residences=False):
    bins = [[] for _ in range(base.COLS * base.ROWS)]
    restricted = [[] for _ in bins] if residences else None
    extra = [("highway", h) for h in sorted(ACCESS_CLASSES - set(TYPES))] if residences else ()
    kinds, widths = Counter(), Counter()
    for way in ways(pbf, extra):
        public = selected(way)
        if not public and not (residences and residential_surface(way.tags)):
            continue
        points = (base.xy(n) if n.location.valid() else None for n in way.nodes)
        hits, basis = add_street(bins if public else restricted, way.tags, points)
        if hits:
            h = way.tags["highway"]
            kinds[h if public else "private " + h] += 1
            widths[basis] += 1
    clear_city(bins)
    print("candidate ways including fringe", dict(kinds), dict(widths))
    for x, y, expected in [(-8704, -1024, 499), (6144, 768, 492), (-768, -2560, 133),
                           (-3072, 5632, 29), (5632, 4608, 8), (6656, 10240, 0)]:
        i = (y - base.TOP) // base.SIDE * base.COLS + (x - base.LEFT) // base.SIDE
        if len(bins[i]) != expected:
            raise ValueError(f"Unexpected local street coverage at {x}, {y}")
    if residences:
        # Preserve the complete public edition as a checked subset of
        # the merged sections. No traffic or lamp index changes owners.
        clear_city(restricted)
        for i, section in enumerate(restricted):
            bins[i].extend(section)
    return bins


def companion(pbf, roads, residences=False):
    with roads.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != base.OUTPUT_SHA:
            raise ValueError("Expected mountain-roads.bin from the same VRD1 survey")
        source.seek(-4, 2)
        footer = source.read(4)
    payload = base.pack(streets(pbf, residences))
    return struct.pack("<4s4s4sI", b"VST1", footer, payload[-4:], len(payload)) + payload


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("roads", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--residences", action="store_true",
                        help="Also draw private residential streets. No traffic routing changes.")
    args = parser.parse_args()
    data = companion(args.pbf, args.roads, args.residences)
    digest = hashlib.sha256(data).hexdigest()
    if digest != (ACCESS_SHA if args.residences else OUTPUT_SHA):
        raise ValueError(f"Unexpected VST1 output SHA-256: {digest}")
    with args.output.open("xb") as f:
        f.write(data)
    print("bytes", len(data), "header", data[:16].hex(), "sha256", digest)
