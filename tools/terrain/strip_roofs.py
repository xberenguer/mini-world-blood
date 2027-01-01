"""Prepare SRF1 daylight roof measurements outside the checkout. See docs/STRIPROOFS.md."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
import io
import math
import os
from pathlib import Path
import re
import struct

import numpy as np
import shapely as sh
from pyproj import Transformer

from . import east_mask, east_naip, lots, roof_tones
from .check_roof_colors import crc32c

STAMP = 1798320081
NORTH_CRC = 0xd8ab8858
PACK_SHA256 = "f3f7821ec10576b11034943e996fdf54f87d562e5616fff9a78bf5bc219133b6"
RECOVERY_SHA256 = "e53e55b7d8277997e5ceaf3488b4b06f41913be2bd36e05d6364164dfdaa644c"
STEP = .9
X0, Y0, X1, Y1 = -53, -569, 1221, -1
FRAME = sh.box(X0 - .5, Y0 - .5, X1 + .5, Y1 + .5)
UTM = Transformer.from_crs(4326, 32611, always_xy=True)
EDITION = {
    "north.bin": (65667108, "dcb5806ba0e097acd6179ef9e17db59042e0a8e335dd707600251d3419750475"),
    "sun.bin": (21286668, "f20f3d95814a825a1114339e27ed5f7f9ca82f6e1fa15fcaab0ead93f0054fdf"),
    "roof-sun.bin": (49988288, "4ff58d6c881c228f770b1f4a17cffaa173ae0b1f5232300d1bd79c15db4134cc"),
}

# Reserve existing landmarks, event sites, raised decks, golf and garden artwork.
# These are conservative review exclusions, not new map geometry.
SITES = sh.union_all([
    sh.box(168, -570, 306, -426),     # STRAT and garage
    sh.box(343, -427, 484, -318),     # SAHARA
    sh.box(398, -286, 564, -151),     # Fontainebleau and Oasis pool
    sh.box(622, -374, 836, -237),     # Westgate
    sh.box(884, -368, 951, -327),     # Country Club practice area and registration
    sh.box(519, -252, 736, -82),      # LVCC West
    sh.box(703, -298, 1067, -111),    # LVCC exhibit halls
    sh.box(215, -261, 326, -161),     # Circus RV and parking
    sh.box(238, -169, 421, -74),      # Circus Circus and Adventuredome
    sh.box(307, -115, 492, 0),        # Resorts World
    sh.box(520, -24, 1039, 0),        # Wynn resort approach
    sh.Polygon([(650, 5), (814, -108), (838, -97), (1017, 32),
                (1003, 55), (843, 151), (821, 129), (785, 148),
                (747, 148), (690, 85), (675, 51)]).buffer(4),
])
SPECIAL = re.compile(r"wynn|encore|oasis|fontainebleau|sahara|westgate|circus circus|"
                     r"convention cent|lvcc|resorts world|stratosphere|the strat|"
                     r"turnberry|adventuredome|festival grounds|country club", re.I)
EXCLUDE = {"no", "roof", "tower", "hotel", "stadium", "sports_hall", "parking",
           "garage", "garages", "construction", "carport", "bridge", "transportation"}


@dataclass
class Building:
    way: int
    ring: sh.Polygon
    tags: dict


def native(lon, lat):
    e, n = (lon + 115.1728) * 90000, (lat - 36.1142) * 111000
    return 830.8245 + .277079*e - .267761*n, 513.8031 - .186376*e - .195327*n


def metric(xy):
    d = .277079*.195327 + .267761*.186376
    a, b = (xy - [830.8245, 513.8031]).T
    lon = -115.1728 + (.195327*a - .267761*b) / (90000*d)
    lat = 36.1142 + (-.186376*a - .277079*b) / (111000*d)
    return np.column_stack(UTM.transform(lon, lat))


def measure(text):
    """Match map_measure for positive measurements and decimal storeys."""
    m = re.match(r"([0-9]+)(?:\.([0-9]))?", text)
    if not m:
        return 0
    value = int(m[1]) + int((m[2] or "0") >= "5")
    if value > 10000:
        return 0
    return (value*3048 + 5000)//10000 if text.endswith(("ft", "'")) else value


def rise(building):
    """Return the map's integer vertical offset. Never treat a fallback as measured height."""
    t = building.tags
    metres = min(400, measure(t.get("height", "")))
    floors = min(100, measure(t.get("building:levels", "")))
    source = "height"
    if not metres:
        if floors:
            metres, source = (floors*35 + 5)//10, "levels"
        else:
            metres, source = 4 + building.way % 6, "type estimate"
    return min(225, max(1, (metres*55 + 50)//100)), source


def road_radius(t):
    """Native road radius with casing, before any additional review clearance."""
    name = t.get("highway", t.get("area:highway", ""))
    lanes = min(12, measure(t.get("lanes", "")))
    if t.get("railway"):
        width, edge = 4, 1.1
    elif name == "motorway":
        width, edge = 4*(lanes or 4) + 4, 2.5
    elif name.endswith("_link"):
        width, edge = 4*(lanes or 1) + 3, 1.75
    elif name in ("trunk", "primary", "secondary", "tertiary"):
        count = lanes or (3 if t.get("oneway") in ("yes", "1") else 4)
        width, edge = 4*count + 1, 2.5
    elif name in ("footway", "pedestrian", "path", "cycleway", "steps"):
        width, edge = 2, .5
    elif name == "service":
        width, edge = 5, .5
    else:
        width, edge = max(8, 4*lanes + 1), 1.75
    width = min(100, measure(t.get("width", ""))) or width
    return (.323*width + edge)/2


def geometry(pbf):
    """One pass of the pinned Nevada ways. Geometry outside the frame is never a target."""
    import osmium as osm
    lots.checked(pbf, *east_mask.PBF[1:])
    ways = osm.FileProcessor(str(pbf), osm.osm.NODE | osm.osm.WAY,
                             thread_pool=osm.io.ThreadPool(1))
    if ways.header.get("osmosis_replication_timestamp") != "2026-12-26T21:21:21Z":
        raise ValueError("Wrong Nevada survey time")
    ways.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    ways.with_filter(osm.filter.KeyFilter("building", "building:part", "highway", "area:highway",
                                         "railway", "natural", "leisure", "golf", "amenity"))
    # The Country Club strip above the practice area crosses adjacent footprints.
    # Preserve those projected taps without discarding an entire neighboring roof.
    buildings, roads, owners, lines, radii = [], [], [], [], []
    reserved = [SITES, sh.box(858, -454, 974, -370)]
    around = FRAME.buffer(24)
    for way in ways:
        if len(way.nodes) < 2:
            continue
        first = way.nodes[0]
        if not (first.location.valid() and 36.03 < first.lat < 36.23 and -115.26 < first.lon < -115.05):
            continue
        pts = [native(q.lon, q.lat) for q in way.nodes if q.location.valid()]
        if len(pts) != len(way.nodes):
            continue
        line = sh.LineString(pts)
        if not around.intersects(line.envelope):
            continue
        t = dict(way.tags)
        on_road = any(k in t for k in ("highway", "area:highway", "railway"))
        if on_road:
            radius = road_radius(t)
            lines.append(line)
            radii.append(radius)
            roads.append(line.buffer(radius + .707107/2))
        if not way.is_closed() or len(pts) < 4:
            continue
        ring = sh.Polygon(pts)
        if "building" in t or "building:part" in t:
            owners.append(ring if ring.is_valid else ring.envelope)
            if t.get("building") and FRAME.intersects(ring):
                buildings.append(Building(way.id, ring, t))
        if ("area:highway" in t or (on_road and t.get("area") == "yes") or
                t.get("leisure") in ("swimming_pool", "golf_course", "garden", "pitch") or
                t.get("natural") == "water" or "golf" in t or
                (t.get("amenity") == "parking" and "building" not in t)):
            reserved.append(ring if ring.is_valid else ring.envelope)
    if not roads or not buildings:
        raise ValueError("Missing OSM structures or streets")
    return buildings, sh.STRtree(roads + reserved), sh.STRtree(owners), (lines, radii)


def surfaces(city):
    """Return existing fully visible, level roof taps keyed by northern screen sample."""
    for name, pin in EDITION.items():
        lots.checked(city/name, *pin)
    north = np.memmap(city/"north.bin", dtype="<u4", mode="r")
    sun = np.memmap(city/"sun.bin", dtype="<u4", mode="r")
    roof = np.memmap(city/"roof-sun.bin", dtype="<u4", mode="r")
    if (tuple(north[:8]) != (0x4e4c574d, 2, 4224, 1664, 768, 1536, STAMP, 0)
            or north[-1] != NORTH_CRC or sun[3] != NORTH_CRC or sun[1] != STAMP
            or roof[0] != 0x31534652 or roof[5] != sun[-1] or not np.array_equal(roof[1:5], sun[1:5])):
        raise ValueError("Roof receivers and terrain belong to different surveys")
    # RFS1 uses the valley stride, MWLN uses the north stride. Never index one as the other.
    rows = roof[8:8 + int(roof[6])*2].reshape(-1, 2)
    grid = np.zeros((Y1-Y0+1, X1-X0+1), dtype="u1")
    for i in range(0, len(rows), 65536):
        q, h = rows[i:i+65536].T
        y, x = np.divmod(q.astype("i4"), 5760)
        x -= 867
        y -= 1664
        z = h & 255
        ok = ((x >= X0) & (x <= X1) & (y >= Y0) & (y <= Y1) &
              (z > 0) & (z < 255) & (h == z*0x01010101))
        grid[y[ok]-Y0, x[ok]-X0] = z[ok]
    cover = north[8:8+1664*4224].reshape(1664, 4224)[Y0+1664:Y1+1665, X0+867:X1+868]
    grid[cover >> 24 != 15] = 0
    return grid


# USDA NAIP 2024-05-16. Each key is (locked raster, UTM east, south, columns, rows).
# The two byte counts and SHA-256 digests pin the RGB and near-infrared exports.
WINDOWS = {
    (126250, 664200, 3999740, 1450, 1460): (
        (4225025, "4e8c86099d49b4649a66a2473fbfbfd42099af1dfd79dbfd5b8d29d579f7221e"),
        (1345812, "c48fbbdcc65c830a6e4334d3a983f60f7391c87094dc6f1b2ee1f490098fe75f")),
    (126250, 665145, 3999270, 1790, 1850): (
        (6208696, "f0675ddde4f166df3d7b3589ed289530e98dab5bf59cd2f73013528732c8a017"),
        (2015557, "967614f3feb295d992b26bdd3f8426d76d63aec1c1aac74c0050b6260b20de20")),
    (126250, 666515, 3999270, 1590, 1830): (
        (5696622, "5f6abc72490320034e49f1a090cb3edb0c593e7c1955706aff91b92fb518b556"),
        (1849111, "5f8181061321b05765a8664ea90ad866c87c4784d3cf943061b553331ac2cefa")),
    (126250, 664090, 4000750, 1690, 1850): (
        (6463421, "7bfe87ed938b50a58391047165622e70cd38debc8eb44390a1bbc1bef5fd51db"),
        (2050633, "c7c40c42288d129246518da315183c6f35437a16b5bef3a29d682e2ea5b13f7b")),
    (126250, 665160, 4000810, 1860, 2020): (
        (7603412, "7907c11021a3c6179b4343c6215806e16e8b990ca4ce9f546bb825c9654498dc"),
        (2441019, "876f04c576a4353b3ffaee69bc79ef4e9edc3ce9b05e68c36a634699fac79c72")),
    (126250, 666470, 4000680, 1160, 1330): (
        (3015404, "29620a96cd818371c49a693921f488acb4c2dd0120b12c8df38d36b1a19adcc3"),
        (977773, "cb1571fee28edc1c087c1a7531405fc4bef863942edb5af46efdd75597915633")),
    (126219, 665875, 3998850, 1400, 800): (
        (2204876, "6e624d3657e4bc124d67c1b3a8dbdb17f94589c723ceb49787d98158e7a09606"),
        (722581, "7564959f45791b6eea689642a69dd1e83cb39dfe1ac2a8a84f05f2594f993d20")),
}


def fetch(folder):
    """Optional acquisition only. Never fall back to a different mosaic or current imagery."""
    if folder.is_symlink() or folder.resolve().is_relative_to(east_mask.ROOT):
        raise ValueError("Keep imagery in a private directory outside Git")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    for key, pins in WINDOWS.items():
        for rgb, pin in zip((True, False), pins):
            east_naip.read(folder, key, rgb, pin, fetch=True, step=STEP)


def visible_centers(b, z, grid, obstacles, owners):
    """Check four quarter-sample centers at grade, and clearance at grade and roof."""
    a, t, c, d = b.ring.bounds
    x0, x1 = max(X0, math.ceil(a)), min(X1, math.floor(c))
    y0, y1 = max(Y0, math.ceil(t - z/2)), min(Y1, math.floor(d - z/2))
    if x1 < x0 or y1 < y0:
        return np.empty((0, 2), dtype="i4"), 0
    iy, ix = np.nonzero(grid[y0-Y0:y1-Y0+1, x0-X0:x1-X0+1] == z)
    x, y = ix+x0, iy+y0
    gy = y + z/2
    inside = np.ones(len(x), dtype=bool)
    for dx, dy in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)):
        inside &= sh.contains_xy(b.ring, x+dx, gy+dy)
    x, y, gy = x[inside], y[inside], gy[inside]
    keep = np.ones(len(x), dtype=bool)
    for yy in (gy, y):
        # The square covers the four taps, beyond the already padded OSM brush.
        cells = sh.box(x-.25, yy-.25, x+.25, yy+.25)
        hits = obstacles.query(cells, predicate="intersects")[0]
        keep[hits] = False
    # A projected tap can have several coincident footprint claims at the same rise.
    cells = sh.box(x-.25, gy-.25, x+.25, gy+.25)
    row, _ = owners.query(cells, predicate="intersects")
    keep[np.bincount(row, minlength=len(x)) != 1] = False
    return np.column_stack((x[keep], y[keep])).astype("i4"), len(x)


def candidates(scene, grid):
    buildings, obstacles, owners, _ = scene
    audit, controls, samples = {}, [], {}
    for b in buildings:
        t = b.tags
        if not b.ring.is_valid or not FRAME.covers(b.ring):
            continue
        controls.append(b)
        z, source = rise(b)
        item = dict(way=b.way, building=t["building"], height_source=source,
                    rise=z, status="reserved", matched=0, clear=0, records=0, varied=0)
        audit[b.way] = item
        if (t["building"] in EXCLUDE or t.get("building:part") or t.get("roof:colour")
                or t.get("roof:color") or t.get("parking") == "multi-storey"
                or t.get("tourism") in ("hotel", "resort") or t.get("layer", "0") != "0"
                or t.get("location") == "underground" or t.get("min_height") or t.get("highway")
                or SPECIAL.search(t.get("name", "")) or z > 16):
            continue
        lifted = sh.transform(b.ring, lambda p: p - [0, z/2])
        if not FRAME.covers(lifted):
            item["status"] = "cut roof"
            continue
        if SITES.intersects(b.ring) or SITES.intersects(lifted):
            item["status"] = "protected site"
            continue
        centers, matched = visible_centers(b, z, grid, obstacles, owners)
        item.update(matched=matched, clear=len(centers))
        if not len(centers):
            item["status"] = "occluded or wrong rise" if not matched else "street or overlap"
            continue
        item["status"] = "no registered window"
        samples[b.way] = centers
    return controls, samples, audit


def detail(image, clear, local_ring, offset, median, centers, rise_code, key):
    """Carry only supported local chroma. Equal weighted luma rules out a stored shade field."""
    # Invert the actual RFS1 lift, not the height of a neighboring building.
    coords = metric(centers + [0, rise_code/2])
    origin = np.array([key[1], key[2] + key[4]*STEP])
    uv = np.rint((coords-origin) / [STEP, -STEP] - .5).astype("i4")
    dy, dx = np.mgrid[-2:3, -2:3]
    u = uv[:, 0, None] + dx.ravel()
    v = uv[:, 1, None] + dy.ravel()
    interior = sh.contains_xy(local_ring.buffer(-2.1/STEP), u, v)
    u += offset[0]
    v += offset[1]
    rgb = image[v, u, :3].astype("i4")
    # No edge or dark-neighbor sample can contribute a patch of cast shadow.
    good = interior & clear[v, u] & (np.abs(rgb-median).max(axis=2) <= 22)
    n = good.sum(axis=1)
    rgb[~good] = 256
    ordered = np.sort(rgb, axis=1)
    i = np.arange(len(n))
    local = ordered[i, n//2]
    spread = ordered[i, 3*n//4] - ordered[i, n//4]
    trusted = (n >= 16) & (spread.max(axis=1) <= 13)
    # Remove common brightness. Keep small, measurable red/green and blue/green differences.
    delta = local - median
    red = np.clip(np.rint((delta[:, 0]-delta[:, 1])/4), -3, 3).astype("i4")
    blue = np.clip(np.rint((delta[:, 2]-delta[:, 1])/4), -3, 3).astype("i4")
    residual = np.column_stack((2*red, -red-blue, 2*blue))
    colors = median + residual
    trusted &= (colors.min(axis=1) > 0) & (colors.max(axis=1) < 255)
    colors[~trusted] = median
    return colors


REASONS = {2: "too few samples", 3: "obstructed", 4: "unstable",
           5: "weak edges", 6: "outside palette", 7: "accepted"}


def observations(controls, samples, audit, read_image):
    """Assign one measurement per outline. Check repeat observations independently."""
    # Every intact building in the crop can constrain registration, even one whose
    # appearance is protected. The opposite half of the controls measures each offset.
    rings = sh.transform(np.array([b.ring for b in controls]), metric)
    bounds = sh.bounds(rings)
    choices = {}
    alignments = []
    for window, key in enumerate(WINDOWS):
        image = read_image(key)
        if image.shape != (key[4], key[3], 4) or image.dtype != np.uint8:
            raise ValueError("Unexpected NAIP band dimensions")
        ids = np.flatnonzero(east_naip.contained(bounds, key))
        shapes = roof_tones.position(rings[ids], key, STEP)
        offsets = roof_tones.alignment(image, shapes, STEP)
        if offsets is None:
            raise ValueError(f"Unregistered NAIP window {window}")
        alignments.append(offsets[:2].tolist())
        eligible = np.array([controls[j].way in samples for j in ids], dtype=bool)
        if not eligible.any():
            continue
        ids, shapes, offsets = ids[eligible], shapes[eligible], offsets[eligible]
        clear = roof_tones.unobstructed(image)
        reasons, medians, _ = roof_tones.classify(image, clear, shapes, STEP, offsets)
        for i, j in enumerate(ids):
            uid = controls[j].way
            rec = audit[uid]
            if reasons[i] != 7:
                if uid not in choices:
                    rec["status"] = REASONS[reasons[i]]
                continue
            median = medians[i]
            if uid in choices:
                previous = np.array([rec[c] for c in ("r", "g", "b")])
                if np.max(np.abs(median-previous)) > 24:
                    rec["status"] = "conflicting windows"
                    choices[uid] = None
                continue
            centers = samples[uid]
            colors = detail(image, clear, shapes[i], offsets[i], median, centers, rec["rise"], key)
            rec.update(status="accepted", window=window, raster=key[0],
                       dx=offsets[i, 0], dy=offsets[i, 1], r=median[0], g=median[1], b=median[2])
            choices[uid] = colors
    return choices, alignments


def encode(choices, samples, audit, grid):
    """Serialize only supported screen samples. A second claimant invalidates the run."""
    chunks = []
    for uid, colors in choices.items():
        if colors is None:
            continue
        rec = audit[uid]
        xy = samples[uid]
        x, y = xy.T
        median = np.array([rec[k] for k in ("r", "g", "b")])
        if (np.any(grid[y-Y0, x-X0] != rec["rise"]) or not np.all((colors > 0) & (colors < 255))
                or np.any((colors - median) @ [1, 2, 1] != 0)):
            raise ValueError("Unsupported height, channel value or directional shading")
        index = (y+1664)*4224 + x + 867
        rgb = colors @ [65536, 256, 1]
        chunks.append(np.column_stack([index, rgb]))
        rec.update(records=len(index), varied=int(np.any(colors != median, axis=1).sum()),
                   first_index=int(index.min()), last_index=int(index.max()))
    if not chunks:
        raise ValueError("Empty roof survey")
    entries = np.concatenate(chunks)
    entries = entries[entries[:, 0].argsort()]
    if np.any(entries[1:, 0] <= entries[:-1, 0]):
        raise ValueError("Competing claims to a projected roof sample")
    header = struct.pack("<4sIII", b"SRF1", STAMP, NORTH_CRC, len(entries))
    raw = header + entries.astype("<u4").tobytes()
    return raw + struct.pack("<I", crc32c(raw))


def verify(raw, grid):
    if not 28 <= len(raw) <= 20 + grid.size*8:
        raise ValueError("Incorrect companion length")
    magic, stamp, crc, count = struct.unpack_from("<4sIII", raw)
    if ((magic, stamp, crc) != (b"SRF1", STAMP, NORTH_CRC) or len(raw) != 20 + 8*count
            or crc32c(raw[:-4]) != struct.unpack_from("<I", raw, len(raw)-4)[0]):
        raise ValueError("Incorrect SRF1 header, count or checksum")
    index, colors = np.frombuffer(raw, "<u4", 2*count, 16).reshape(-1, 2).T
    y, x = np.divmod(index.astype("i8"), 4224)
    x -= 867
    y -= 1664
    if (np.any(index[1:] <= index[:-1]) or np.any(colors > 0xffffff)
            or np.any((x < X0) | (x > X1) | (y < Y0) | (y > Y1))):
        raise ValueError("Unordered, invalid or out-of-view record")
    if np.any(grid[y-Y0, x-X0] == 0) or np.any(sh.intersects_xy(SITES, x, y)):
        raise ValueError("Uncovered or protected roof")
    if hashlib.sha256(raw).hexdigest() not in (PACK_SHA256, RECOVERY_SHA256):
        raise ValueError("Unreviewed SRF1 edition")
    return count


def report(audit):
    fields = ("way", "building", "height_source", "rise", "status", "matched", "clear",
              "window", "raster", "dx", "dy", "r", "g", "b", "records", "varied",
              "first_index", "last_index")
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for uid in sorted(audit):
        writer.writerow(audit[uid])
    return text.getvalue().encode("utf-8")


def check_streets(raw, grid, roads):
    """Test each full one-sample square against exact road radii at both elevations."""
    indices = np.frombuffer(raw, "<u4", offset=16, count=(len(raw)-20)//4)[::2]
    y, x = np.divmod(indices.astype("i4"), 4224)
    x -= 867
    y -= 1664
    grade = y + grid[y-Y0, x-X0]/2
    lines, radii = roads
    for row in (y, grade):
        cells = sh.STRtree(sh.box(x-.5, row-.5, x+.5, row+.5))
        pairs = cells.query(lines, predicate="dwithin", distance=radii)
        if pairs.shape[1]:
            raise ValueError("Roof cell would touch a road casing")


def pack(scene, grid, read_image):
    controls, samples, audit = candidates(scene, grid)
    choices, alignments = observations(controls, samples, audit, read_image)
    raw = encode(choices, samples, audit, grid)
    count = verify(raw, grid)
    check_streets(raw, grid, scene[3])
    print("Window alignment in pixels", alignments)
    print("Whole buildings", len(audit), "eligible", len(samples),
          Counter(r["status"] for r in audit.values()))
    print("Samples", count, "local color differences", sum(r["varied"] for r in audit.values()))
    print("SRF1", len(raw), hashlib.sha256(raw).hexdigest())
    return raw, report(audit)


def write_private(folder, raw, diagnostics):
    if not folder.is_dir() or folder.is_symlink() or folder.resolve().is_relative_to(east_mask.ROOT):
        raise ValueError("Select a private output directory outside the checkout")
    targets = ((folder/"strip-roofs.csv", diagnostics), (folder/"strip-roofs.bin", raw))
    for path, data in targets:
        if path.is_symlink() or (path.exists() and
                (not path.is_file() or path.stat().st_size != len(data) or path.read_bytes() != data)):
            raise ValueError(f"Will not replace a different {path.name}")
    for path, data in targets:
        if not path.exists():
            with path.open("xb") as dest:
                dest.write(data)
        if path.read_bytes() != data:
            raise ValueError(f"Incomplete {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    get = modes.add_parser("fetch", help="Download or check the seven pinned RGB/NIR pairs")
    get.add_argument("windows", type=Path)
    make = modes.add_parser("prepare", help="Offline join of the prepared north terrain and NAIP")
    for name in ("pbf", "city", "windows", "output"):
        make.add_argument(name, type=Path)
    check = modes.add_parser("check", help="Check SRF1, bounds and registered height taps offline")
    check.add_argument("city", type=Path)
    check.add_argument("file", type=Path)
    args = parser.parse_args()
    if args.mode == "fetch":
        fetch(args.windows)
        return
    grid = surfaces(args.city)
    if args.mode == "check":
        if args.file.is_symlink() or not args.file.is_file() or args.file.stat().st_size > 20+8*grid.size:
            raise ValueError("Expected a bounded companion file")
        print("Verified SRF1 samples", verify(args.file.read_bytes(), grid))
        return

    def image(key):
        return east_naip.observation(args.windows, key, WINDOWS[key])

    raw, diagnostics = pack(geometry(args.pbf), grid, image)
    write_private(args.output, raw, diagnostics)


if __name__ == "__main__":
    os.umask(0o077)
    main()
