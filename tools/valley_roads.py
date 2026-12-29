"""Prepare a VRD1 numeric road overlay from the pinned public Nevada extract.

© OpenStreetMap contributors, ODbL 1.0. See docs/MOUNTAINROADS.md.
Only the offline preparation uses pyosmium. No OSM IDs, names, routing
attributes or individual observations are included in the output.
"""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import math
from pathlib import Path
import re
import struct


SHA = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
OUTPUT_SHA = "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13"
STAMP = 1798320081
LEFT, TOP = -18944, -10752
COLS, ROWS, SIDE, Q = 128, 84, 256, 64
HIGHWAYS = {"motorway": 7, "trunk": 6, "primary": 5, "secondary": 4, "tertiary": 3}
HIGHWAYS.update({key + "_link": 2 for key in HIGHWAYS})
# Keep mapped access to Red Rock, Blue Diamond and Sloan through
# changes of road class. No blanket inclusion of residential streets.
LOCAL = {"unclassified": {"Scenic Loop Drive", "Red Rock Scenic Drive",
                          "Calico Basin Road", "Moenkopi Road", "South Las Vegas Boulevard",
                          "Sloan Road"},
         "service": {"Red Rock Visitor Center Road"},
         "residential": {"Sloan Road", "Village Boulevard"}}
# Named approaches and the unnamed paved ends at Hemenway and Callville.
# Public way selectors refer only to the pinned extract. Stop at the
# change to an unverified or unpaved surface, before any floating docks.
HARBOR = {"Callville Bay Road", "Hemenway Road", "Horsepower Cove"}
PAVED_ENDS = {392022905, 392022916, 302699707, 1335830689, 1218181323}
ROW = struct.Struct("<4hHBB")


def crc32c(data):
    table = []
    for i in range(256):
        n = i
        for _ in range(8):
            n = (n >> 1) ^ (0x82F63B78 if n & 1 else 0)
        table.append(n)
    value = 0xFFFFFFFF
    for b in data:
        value = table[(value ^ b) & 255] ^ (value >> 8)
    return value ^ 0xFFFFFFFF


def width(tags, kind):
    """Full pavement width in decimetres, with the basis for local statistics."""
    m = re.fullmatch(r"(\d{1,3}(?:\.\d+)?)\s*(m|ft|feet|')?", tags.get("width", "").strip())
    if m:
        value = float(m[1]) * (1 if m[2] in (None, "m") else 0.3048)
        if 2.5 <= value <= 48:
            return round(10 * value), "tagged width"
    text = tags.get("lanes", "")
    if re.fullmatch(r"[1-9]|1[0-2]", text):
        lanes, basis = int(text), "tagged lanes"
    else:
        one = tags.get("oneway") in ("yes", "1", "-1") or tags.get("junction") == "roundabout"
        lanes = 3 if kind == 7 else 1 if kind == 2 or (kind == 1 and one) else 2
        basis = "class width"
    lane, shoulder = {7: (36, 38), 6: (36, 20), 5: (35, 10), 2: (36, 20),
                      1: (31, 5)}.get(kind, (33, 8))
    return min(480, lanes * lane + shoulder), basis


def xy(node):
    # strip_xy, rounded once on the common grid before assigning sections.
    e = (node.lon + 115.1728) * 90000
    n = (node.lat - 36.1142) * 111000
    return (round((830.8245 + 0.277079 * e - 0.267761 * n) * Q),
            round((513.8031 - 0.186376 * e - 0.195327 * n) * Q))


def append(bins, start, end, dm, kind, flags):
    a, b = start
    c, d = end
    length = max(abs(c - a), abs(d - b))
    unit = Q * SIDE
    # At most 24 m half-width plus a 1.5 m fringe, projected along
    # each axis. Add one source sample of lookahead on every side.
    r = dm / 20 + 1.5
    px = math.ceil(Q * (0.386 * r + 1))
    py = math.ceil(Q * (0.271 * r + 1))
    if (max(a, c) + px < LEFT * Q or min(a, c) - px >= (LEFT + COLS * SIDE) * Q or
            max(b, d) + py < TOP * Q or min(b, d) - py >= (TOP + ROWS * SIDE) * Q):
        return 0
    # Limit both the signed offset and the cost of shading long diagonals.
    # Subdivide before binning so adjacent sections see identical endpoints.
    count = (length + 64 * Q - 1) // (64 * Q)
    x, y = a, b
    saved = 0
    for i in range(1, count + 1):
        z = a + ((c - a) * i + count // 2) // count
        w = b + ((d - b) * i + count // 2) // count
        x0 = max(0, (min(x, z) - px - LEFT * Q) // unit)
        x1 = min(COLS - 1, (max(x, z) + px - LEFT * Q) // unit)
        y0 = max(0, (min(y, w) - py - TOP * Q) // unit)
        y1 = min(ROWS - 1, (max(y, w) + py - TOP * Q) // unit)
        if x0 <= x1 and y0 <= y1:
            saved += 1
            for row in range(y0, y1 + 1):
                sy = TOP * Q + unit * row
                for col in range(x0, x1 + 1):
                    sx = LEFT * Q + unit * col
                    bins[row * COLS + col].append(ROW.pack(x - sx, y - sy, z - sx, w - sy,
                                                         dm, kind, flags))
        x, y = z, w
    return saved


def roads(pbf):
    import osmium
    with pbf.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise ValueError("Expected the pinned 2026-12-26 Nevada PBF")
    reader = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY,
                                  thread_pool=osmium.io.ThreadPool(1))
    if reader.header.get("osmosis_replication_timestamp") != "2026-12-26T21:21:21Z":
        raise ValueError("Unexpected survey time")
    reader.with_locations("sparse_mem_array").with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
    reader.with_filter(osmium.filter.TagFilter(*[("highway", h) for h in (*HIGHWAYS, *LOCAL)]))
    bins = [[] for _ in range(COLS * ROWS)]
    stats, kinds = Counter(), Counter()
    for way in reader:
        tags = way.tags
        h = tags["highway"]
        kind = HIGHWAYS.get(h, 1)
        if kind == 1 and tags.get("name") not in LOCAL[h]:
            harbor = (h == "unclassified" and tags.get("name") in HARBOR) or way.id in PAVED_ENDS
            if not harbor or tags.get("surface") != "asphalt":
                continue
        if any(tags.get(k, "no") not in ("no", "0", "false") for k in
               ("tunnel", "indoor", "covered", "area")):
            continue
        if tags.get("location") in ("underground", "indoor", "underwater"):
            continue
        if any(tags.get(k) in ("private", "no", "military") for k in
               ("access", "motor_vehicle", "vehicle")):
            continue
        bridge = tags.get("bridge", "no") not in ("no", "0", "false")
        layer = tags.get("layer", "")
        layer = int(layer) if re.fullmatch(r"-?\d{1,2}", layer) else int(bridge)
        flags = max(-5, min(6, layer)) + 8 + 16 * bridge
        dm, basis = width(tags, kind)
        prev, hits = None, 0
        for node in way.nodes:
            point = xy(node) if node.location.valid() else None
            if prev is not None and point is not None:
                hits += append(bins, prev, point, dm, kind, flags)
            prev = point
        if hits:
            stats[basis] += 1
            stats["bridge"] += int(bridge)
            kinds[kind] += hits
    print("ways", dict(stats), "unique pieces by class", dict(sorted(kinds.items())))
    return bins


def pack(bins):
    offsets = [0]
    for entries in bins:
        # Lower layers first, then same-layer bridges above open cuts.
        # Stable sorting keeps source order identical in every section.
        entries.sort(key=lambda r: (r[11] & 15, r[11] >> 4, r[10]))
        offsets.append(offsets[-1] + len(entries))
    if len(bins) != COLS * ROWS or not 0 < offsets[-1] <= 524288 or max(map(len, bins)) > 1024:
        raise ValueError("Oversized or empty road map")
    data = bytearray(struct.pack("<4s7I", b"VRD1", STAMP, -LEFT, -TOP, COLS, ROWS, SIDE, offsets[-1]))
    data.extend(struct.pack(f"<{len(offsets)}I", *offsets))
    for entries in bins:
        data.extend(b"".join(entries))
    data.extend(struct.pack("<I", crc32c(data)))
    print("sections", len(bins), "occupied", sum(map(bool, bins)),
          "peak", max(map(len, bins)), "records", offsets[-1])
    return data


def verify_survey(bins):
    """A few independent junction checks before pinning the complete result."""
    for name, x, y, a, b in (
        ("Scenic Loop exit", -5973, 5218, 1, 5),
        ("SR 159 and SR 160", -1455, 5354, 5, 6),
        ("Sloan ramp", 5792, 4840, 2, 7),
        ("Jean ramp", 6925, 10518, 2, 7),
        ("Callville Bay", 9073, -7680, 1, 4),
        ("Hemenway", 12908, -3807, 1, 4),
    ):
        col, u = divmod(x - LEFT, SIDE)
        row, v = divmod(y - TOP, SIDE)
        kinds = set()
        for record in bins[row * COLS + col]:
            x0, y0, x1, y1, _, kind, _ = ROW.unpack(record)
            for ex, ey in ((x0, y0), (x1, y1)):
                if max(abs(ex - u * Q), abs(ey - v * Q)) <= Q:
                    kinds.add(kind)
        if not {a, b} <= kinds:
            raise ValueError(f"Missing junction near {name}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sections = roads(args.pbf)
    verify_survey(sections)
    payload = pack(sections)
    digest = hashlib.sha256(payload).hexdigest()
    if digest != OUTPUT_SHA:
        raise ValueError(f"Unexpected VRD1 output SHA-256: {digest}")
    with args.output.open("xb") as f:
        f.write(payload)
    print("bytes", len(payload), "sha256", digest)
