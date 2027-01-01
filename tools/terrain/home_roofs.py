"""Prepare or check HRF1 daylight pigments for the original Las Vegas plate offline.

Use python -B -m tools.terrain.home_roofs prepare PBF CITY NAIP FILE [--audit CSV].
Replace prepare with check for a full replay against an existing file. PBF is the
pinned Nevada extract. CITY contains the original daylight, SUN1 and RFS1. NAIP
contains the local, locked Strip RGB and near-infrared windows from May 16, 2024.
Keep observations, maps, diagnostic CSV and home-roofs.bin outside the checkout.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import os
from pathlib import Path
import re
import struct

import numpy as np
from scipy import ndimage as ndi
import shapely as sh

from . import east_edges, east_mask, east_naip, lots, roof_tones
from . import strip_ground as ground
from . import strip_roofs as roofs
from .check_roof_colors import crc32c

W, H = ground.W, ground.H
FRAME = sh.box(-.5, -.5, W-.5, H-.5)
STEP = ground.STEP
MAGIC = b"HRF1"
HEADER = struct.Struct("<4sIII")
WINDOWS = ground.WINDOWS | roofs.WINDOWS
SRC = east_mask.ROOT / "src"


def geometry(pbf):
    """Read complete ways, including roads and parts whose vertices are outside the view."""
    import osmium as osm
    lots.checked(pbf, *east_mask.PBF[1:])
    ways = osm.FileProcessor(str(pbf), osm.osm.NODE | osm.osm.WAY,
                             thread_pool=osm.io.ThreadPool(1))
    if ways.header.get("osmosis_replication_timestamp") != "2026-12-26T21:21:21Z":
        raise ValueError("Unexpected Nevada extract")
    ways.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    ways.with_filter(osm.filter.KeyFilter(
        "building", "building:part", "highway", "area:highway", "railway", "natural",
        "leisure", "golf", "amenity", "waterway", "aeroway", "man_made", "landuse",
        "bridge", "advertising", "parking"))
    # Include adjacent northern controls for the overlapping NAIP windows. Only
    # buildings intersecting FRAME can become candidates for this file.
    around = sh.box(-65, -615, 1295, 925)
    nearby = FRAME.buffer(42)
    structures, obstacles = [], []
    for way in ways:
        if len(way.nodes) < 2:
            continue
        first = way.nodes[0]
        if not (first.location.valid() and 36.03 < first.lat < 36.23 and -115.26 < first.lon < -115.05):
            continue
        pts = [roofs.native(p.lon, p.lat) for p in way.nodes if p.location.valid()]
        if len(pts) != len(way.nodes):
            continue
        line = sh.LineString(pts)
        close = nearby.intersects(line.envelope)
        if not close and not around.intersects(line.envelope):
            continue
        t = dict(way.tags)
        road = any(k in t for k in ("highway", "area:highway", "railway", "bridge", "aeroway"))
        if close and road:
            obstacles.append(line.buffer(roofs.road_radius(t), quad_segs=8))
        if close and ("waterway" in t or "advertising" in t or
                      t.get("man_made") in ("pier", "tower", "bridge", "mast")):
            obstacles.append(line.buffer(1.5))
        if not way.is_closed() or len(pts) < 4:
            continue
        ring = sh.Polygon(pts)
        if not ring.is_valid:
            if close:
                obstacles.append(ring.envelope)
            continue
        if "building" in t or "building:part" in t:
            structures.append(roofs.Building(way.id, ring, t))
        if close and ("area:highway" in t or (road and t.get("area") == "yes") or
                      "golf" in t or "parking" in t or
                      t.get("natural") in ("water", "wetland", "wood", "scrub", "grassland") or
                      t.get("leisure") in ("park", "swimming_pool", "garden", "golf_course", "pitch") or
                      t.get("landuse") in ("grass", "meadow", "forest", "cemetery", "recreation_ground") or
                      t.get("amenity") in ("parking", "parking_space", "fountain")):
            obstacles.append(ring)
    if not structures or not obstacles:
        raise ValueError("Incomplete building or street survey")
    return structures, obstacles


def surfaces(city):
    """Only four identical positive RFS1 taps can support a roof at this resolution."""
    rgb, opened = ground.ground(city)
    raw = np.memmap(city/"roof-sun.bin", dtype="<u4", mode="r")
    rows = raw[8:8+int(raw[6])*2].reshape(-1, 2)
    grid = np.zeros((H, W), dtype="u1")
    for start in range(0, len(rows), 65536):
        q, h = rows[start:start+65536].T
        y, x = np.divmod(q.astype("i4"), 5760)
        x -= 867
        y -= 1664
        z = h & 255
        ok = ((x >= 0) & (x < W) & (y >= 0) & (y < H) &
              (z > 0) & (z < 255) & (h == z*0x01010101))
        grid[y[ok], x[ok]] = z[ok]
    if np.any(opened & (grid != 0)):
        raise ValueError("Roof overlaps open ground")
    sun = np.memmap(city/"sun.bin", dtype="<u2", mode="r", offset=32, shape=(2432, 2880))
    return rgb, grid, sun

# Coordinates below describe existing registered art on the original plate.
# The 5 by 7 printable fit can share a sample with an adjacent surface.
ART = [
    (278, 0, 539, 114), (470, 33, 541, 76),      # Resorts World, Sands
    (498, 0, 1020, 192), (282, 108, 445, 214),   # Wynn gardens, Sphere, Trump
    (377, 155, 932, 481), (439, 434, 1016, 594), # Fashion Show through Caesars
    (638, 454, 1126, 703), (756, 599, W, H),     # Bellagio, Paris and CityCenter
    (985, 471, W, 637), (1186, 366, W, 493),     # Harmon, MGM, Topgolf, paddock
    (1060, 403, W, 503), (1077, 188, 1141, 262), # paddock approach, Park Towers
    (254, 613, 455, 749), (199, 734, 341, H),    # Rio and Gold Coast
    (415, 549, 477, 650), (636, 597, 801, 711),  # ramps and painted approaches
    (227, 354, 323, 410), (1154, 270, 1182, 290),  # Spring Mountain and Howard Hughes
    (182, 271, 188, 277), (745, 144, 751, 150), (918, 592, 924, 598),  # loader
    (132, 80, 133, 81), (1050, 450, 1051, 451),  # sun_artwork anchors off the spine
]
SPECIAL = re.compile(r"wynn|encore|sphere|cosmopolitan|caesars|venetian|bellagio|"
                     r"palazzo|resorts world|mgm grand|signature at|grand chateau|"
                     r"park towers|panorama tower|the martin|desert blue|area ?15|"
                     r"fashion show|treasure island|gold coast|rio all|topgolf|flamingo las vegas|trump|harmon corner", re.I)
ORDINARY = {"yes", "industrial", "warehouse", "retail", "office", "apartments", "residential",
            "house", "commercial", "public", "hotel", "fire_station", "outbuilding", "hospital"}


def registrations():
    """Read the same half-open registration bounds as both material passes."""
    for module, function, count in (("homearchitecture", "home_elevation", 20),
                                    ("eastarchitecture", "east_site", 10)):
        text = (SRC/(module+".blood")).read_text()
        boxes = re.findall(function + r"\(\.\w+,(\d+),(\d+),(\d+),(\d+),", text)
        if len(boxes) != count:
            raise ValueError(f"Review changed {module} registration")
        for box in boxes:
            yield tuple(map(int, box))


def shared_cells(mask):
    """Include a source tap if either of its two rows or columns shares a protected glyph.

    The central fit starts at physical y = -1. Pad both clipped end rows,
    test each complete 5 by 7 cell, then return to the 1280 by 832 source.
    """
    pixels = np.repeat(np.repeat(mask, 2, axis=0), 2, axis=1)
    cells = np.pad(pixels, ((1, 1), (0, 0))).reshape(238, 7, 512, 5).any(axis=(1, 3))
    pixels = np.repeat(np.repeat(cells, 7, axis=0), 5, axis=1)[1:-1]
    return pixels.reshape(H, 2, W, 2).any(axis=(1, 3))


def protection():
    """Leave the joins, registration crops, signs, road relief and window faces intact."""
    reserved = np.zeros((H, W), bool)

    def block(x0, y0, x1, y1):
        reserved[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True

    for box in ART:
        block(*box)
    reserved[:17] = reserved[H-31:] = True  # maximum join_profile blend depths
    reserved[:, :2] = reserved[:, -2:] = True
    for box in registrations():
        block(*box)

    text = (SRC/"stripcasts.blood").read_text().split('\ntest "')[0]
    sites = re.findall(r"cast_site\((\d+),(\d+),(\d+),(\d+),(-?\d+),(-?\d+),", text)
    if len(sites) != 22:
        raise ValueError("Review changed strip cast and reference registrations")
    for site in sites:
        x, y, u, v, dx, dy = map(int, site)
        block(x+min(dx, 0), y+min(dy, 0), u+max(dx, 0), v+max(dy, 0))

    text = (SRC/"homesites.blood").read_text().split("fn home_sites()")[1].split("{", 1)[1].split("}")[0]
    data = re.sub(r"//[^\n]*", "", text).replace("i32", "")
    entries = list(map(int, re.findall(r"-?\d+", data)))
    if len(entries) != 810:
        raise ValueError("Review changed residential window masks")
    for x, y, dx, dy, rows, cols in np.reshape(entries, (-1, 6)):
        for j in range(cols):
            for row in range(rows):
                u = x+int(dx*j/(cols-1))
                v = y+int(dy*j/(cols-1))+3*row
                block(u-1, v-1, u+2, v+2)  # houses.blood, including the lamp's edge
    for x, y in ((154, 287), (624, 640), (816, 776)):
        block(x-22, y-22, x+23, y+23)
    return shared_cells(reserved)


def unclaimed(c):
    """Exact zero sun_material from stripsun. All strip_keep regions are excluded spatially."""
    r, g, b = np.moveaxis(c, -1, 0)
    paving = (g >= 76) & (r-g >= 4) & (r-g <= 29) & (g-b >= -3) & (g-b < 24)
    green = (g-r >= 4) & (g-b > 10) & (g < 146)
    water = (b-r >= 10) & (g-r >= 12) & (b >= 57) & (g-b >= -9) & (g-b <= 40) & (r < 129)
    return (g < 50) | (g > 171) | ~(paving | green | water)


def pale(c):
    """Keep castbalance's pale_cap membership, including its green channel limits."""
    r, g, b = np.moveaxis(c, -1, 0)
    return (g >= 149) & (g <= 228) & (r-g >= -2) & (r-g <= 27) & (b-g >= -25) & (b-g <= 4)


def roof_paint(c):
    """Allow light caps and warm tiles. Neither can be an old_ground or old_cap candidate."""
    r, g, b = np.moveaxis(c, -1, 0)
    light = (g >= 149) & (r-g >= -12) & (r-g <= 45) & (g-b >= -8) & (g-b <= 42)
    tile = (g >= 95) & (r-g >= 31) & (r-g <= 95) & (g-b >= 13) & (g-b <= 53)
    return (light | tile) & unclaimed(c)


def reference_rays(rgb, sun):
    """Reserve the eight possible 16-sample search rays of a shaded roof.

    An open road plane cannot intersect a raised RFS1 sample. Protect roof
    sources even when a later color or ownership test might stop the search.
    """
    r, g, b = np.moveaxis(rgb, -1, 0)
    y, x = np.nonzero((g >= 74) & (g <= 142) & (r-g >= -10) & (r-g <= 10) &
                      (b-g >= 9) & (b-g <= 34) & unclaimed(rgb))

    def height(u, v):
        return sun[(v+1664)//2, (u+867)//2] & 255

    z = np.zeros(x.size, "i4")
    taps = np.zeros(x.size, "u1")
    for s in range(1, 12):
        h = height(x, y+s)
        match = (h+1)//2 == s
        z[match] = h[match]
        taps += match
    keep = taps == 1
    x, y, z = x[keep], y[keep], z[keep]
    base = y+(z+1)//2
    shadow = np.zeros(len(x), bool)
    for d in range(2, 128):
        a = height(x+d, base-(d+1)//3)
        b = height(x+d, base-(d+5)//10)
        shadow |= np.maximum(a, b) >= 2*d+z
    x, y, z = x[shadow], y[shadow], z[shadow]
    reserved = np.zeros((H, W), bool)
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        path = np.ones(len(x), bool)
        for d in range(1, 17):
            u, v = x+d*dx, y+d*dy
            path &= (u >= 0) & (u < W) & (v >= 0) & (v < H)
            path &= height(u, v+(z+1)//2) == z
            reserved[v[path], u[path]] = True
    return reserved

def materials(rgb, grid, sun):
    """Match the illustrated roof plane as well as the projected survey footprint."""
    valid = roof_paint(rgb) & (grid > 0) & (grid <= 12)
    # Keep the entire native ASCII cell off any open ground tap. This also
    # prevents shared glyphs with the pavement pack and moving road marks.
    y, x = np.ogrid[:H, :W]
    cover = sun[(y+1664)//2, (x+867)//2]
    opened = ((cover >> (8+(x+867)%2+2*(y%2))) & 1) != 0
    valid &= ~(protection() | shared_cells(opened) | reference_rays(rgb, sun))
    y, x = np.nonzero(valid)
    z = grid[y, x].astype("i4")
    grade = sun[(y+1664+(z+1)//2)//2, (x+867)//2]
    good = (grade & 255) == z
    # A small neighborhood of like-colored taps rejects isolated ink and trim.
    near = np.zeros(len(x), "u1")
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            diff = np.abs(rgb[y+dy, x+dx]-rgb[y, x]).max(axis=1)
            near += (grid[y+dy, x+dx] == z) & (diff <= 24)
    valid[y, x] = good & (near >= 4)
    return valid


def reserve(tags):
    if (tags.get("building") not in ORDINARY or "building:part" in tags or
            tags.get("location") == "underground" or tags.get("layer", "").startswith("-") or
            any(k in tags for k in ("min_height", "parking", "roof:colour", "roof:color",
                                    "highway", "railway", "bridge", "advertising", "construction"))):
        return True
    return bool(SPECIAL.search(tags.get("name", "")))


def positions(b, z, grid, valid, obstacles, owners, audit):
    """Reject every competing claim at grade or in the illustration."""
    a, t, c, d = b.ring.bounds
    x0, x1 = max(0, int(np.ceil(a))), min(W, int(np.floor(c))+1)
    y0, y1 = max(0, int(np.ceil(t-z/2))), min(H, int(np.floor(d-z/2))+1)
    if x1 <= x0 or y1 <= y0:
        return None
    iy, ix = np.nonzero(grid[y0:y1, x0:x1] == z)
    x, y = ix+x0, iy+y0
    cells = sh.box(x-.5, y+z/2-.5, x+.5, y+z/2+.5)
    inside = sh.covers(b.ring, cells)
    audit["matched"] = int(inside.sum())
    keep = inside & valid[y, x]
    audit["paint"] = int(keep.sum())
    x, y = x[keep], y[keep]
    if len(x) < 3 or audit["matched"] < 6:
        return None
    free = np.ones(len(x), bool)
    for v in (y, y+z/2):
        # Reserve the whole sample, plus a 0.35 sample uncertainty margin
        # from lanes, footpaths, parking, elevated decks and other structures.
        squares = sh.box(x-.85, v-.85, x+.85, v+.85)
        blocked = obstacles.query(squares, predicate="intersects")[0]
        free[blocked] = False
        rows, ids = owners.query(squares, predicate="intersects")
        free[rows[ids != audit["owner"]]] = False
    audit["clear"] = int(free.sum())
    return np.column_stack((x[free], y[free]))


def candidates(structures, exclusions, rgb, grid, sun):
    valid = materials(rgb, grid, sun)
    obstacles = sh.STRtree(exclusions + ground.traffic())
    owners = sh.STRtree([b.ring for b in structures])
    registered = sh.union_all([sh.box(*box) for box in registrations()])
    targets, audit = {}, {}
    for owner, b in enumerate(structures):
        if not FRAME.intersects(b.ring):
            continue
        z, source = roofs.rise(b)
        rec = dict(way=b.way, owner=owner, building=b.tags.get("building", "part"),
                   rise=z, height_source=source, status="reserved", matched=0, paint=0,
                   clear=0, records=0)
        audit[b.way] = rec
        if z > 12 or reserve(b.tags):
            continue
        # A broad deck can extend outside its own treatment. Keep its entire way.
        if registered.intersects(b.ring) and registered.intersection(b.ring).area > b.ring.area/2:
            continue
        rec["status"] = "registration or protected art"
        points = positions(b, z, grid, valid, obstacles, owners, rec)
        if points is None:
            continue
        if len(points) < 3:
            rec["status"] = "street or overlap"
            continue
        rec["status"] = "incomplete window"
        targets[b.way] = points
    return targets, audit

def registration(image, shapes, ids):
    """Cross-register against the opposite half of the small building controls."""
    area = sh.area(shapes)*STEP**2
    controls = (area >= 50) & (area < 1700)
    group = ids % 2
    group[controls] = np.arange(controls.sum()) % 2
    shifts = [east_edges.registration(image, shapes[controls & (group != side)]) for side in (0, 1)]
    if (any(s is None or max(map(abs, s))*STEP > 5.5 for s in shifts) or
            np.max(np.abs(np.subtract(*shifts))) > 1):
        raise ValueError("Registration controls disagree")
    return np.array(shifts, dtype="i4")[group]


def observations(structures, targets, audit, folder):
    """Match entire outlines in the pinned windows. Do not stitch partial roof samples."""
    controls = [b for b in structures if "building" in b.tags and "building:part" not in b.tags]
    rings = sh.transform(np.array([b.ring for b in controls]), roofs.metric)
    bounds = sh.bounds(rings)
    ways = np.array([b.way for b in controls], dtype="i8")
    selected = np.isin(ways, list(targets))
    seen, failed = {}, set()
    for key, pins in WINDOWS.items():
        inside = east_naip.contained(bounds, key)
        if not np.any(inside & selected):
            continue
        image = east_naip.observation(folder, key, pins)
        local = roof_tones.position(rings[inside], key, STEP)
        offsets = registration(image, local, ways[inside])
        pick = selected[inside]
        shapes, offsets = local[pick], offsets[pick]
        clear = roof_tones.unobstructed(image)
        reason, medians, _ = roof_tones.classify(image, clear, shapes, STEP, offsets)
        for i, uid in enumerate(ways[inside & selected]):
            rec = audit[uid]
            if reason[i] != 7:
                failed.add(uid)
                rec["status"] = roofs.REASONS[reason[i]]
                continue
            median = medians[i]
            if uid in seen:
                if np.max(np.abs(median-seen[uid][0])) > 15:
                    rec["status"] = "conflicting windows"
                continue
            offset = offsets[i]
            rec.update(status="measured", tile="-".join(map(str, key)), dx=offset[0], dy=offset[1],
                       red=median[0], green=median[1], blue=median[2])
            # The neighboring 5 by 5 patch can supply a small chroma residual
            # only. roofs.detail removes all common brightness from that signal.
            local_color = roofs.detail(image, clear, shapes[i], offset, median, targets[uid], rec["rise"], key)
            if np.any((local_color-median) @ [1, 2, 1]):
                raise ValueError("Directional lighting in local roof measurement")
            seen[uid] = (median, local_color)
    for uid in failed.intersection(seen):
        audit[uid]["status"] = "conflicting windows"
    return {i: item for i, item in seen.items() if audit[i]["status"] == "measured"}

def connected(xy, changed):
    """Retain groups of at least three four-connected samples on the same roof."""
    p = xy-xy.min(axis=0)
    labels = np.zeros((p[:, 1].max()+1, p[:, 0].max()+1), bool)
    x, y = p.T
    labels[y, x] = changed
    groups = ndi.label(labels)[0]
    return changed & (np.bincount(groups.ravel())[groups[y, x]] >= 3)


def tint(original, median, detail):
    """Shift the roof's existing paint towards the observed pigment.

    Use one correction vector per material, retaining the local painted relief
    and allowing a small measured chroma departure. Neither shadows in the
    observation nor the infrared intensity are copied onto the illustration.
    """
    center = np.median(original, axis=0)
    same = np.abs(original-center).max(axis=1) <= 30
    # Preserve headroom on bright caps. The font fit adds its own contrast.
    level = center @ [54, 183, 19]/256
    blend = .54-.24*np.clip((level-190)/40, 0, 1)
    base = (median-center)*blend
    scale = max(1., np.abs(base).max()/19, abs(base @ [54, 183, 19])/(14*256))
    shift = base/scale + (detail-median)*.45
    # Never take a channel past its measured target, even on a local highlight.
    limit = detail-original
    shift = np.clip(shift, np.minimum(limit, 0), np.maximum(limit, 0))
    shift = np.clip(shift, -19, 19)
    shift = np.minimum(shift, np.maximum(251-original, 0))
    result = original.copy()
    prior = pale(original)
    # Stop before any unclaimed tap becomes a receiver or a cap changes class.
    for step in range(16, 0, -1):
        new = original+np.rint(shift*(step/16)).astype("i4")
        keep = same & roof_paint(new) & (pale(new) == prior)
        result[keep] = new[keep]
        same[keep] = False
        if not same.any():
            break
    return result


def contested(targets, observations):
    """Reject shared printable cells before applying either building's color."""
    left = np.full((238, 512), np.iinfo("i8").max, "i8")
    right = np.zeros_like(left)
    for uid in observations:
        x, y = targets[uid].T
        for a in (2*x//5, (2*x+1)//5):
            for b in ((2*y+1)//7, (2*y+2)//7):
                np.minimum.at(left, (b, a), uid)
                np.maximum.at(right, (b, a), uid)
    pixels = np.repeat(np.repeat(left < right, 7, axis=0), 5, axis=1)[1:-1]
    return pixels.reshape(H, 2, W, 2).any(axis=(1, 3))


def correct(rgb, grid, targets, observations, audit):
    result = rgb.copy()
    owner = np.zeros((H, W), "i8")
    mixed = contested(targets, observations)
    for uid, (median, detail) in observations.items():
        rec = audit[uid]
        xy = targets[uid]
        x, y = xy.T
        old = rgb[y, x].astype("i4")
        new = tint(old, median, detail)
        good = connected(xy, (old != new).any(axis=1) & ~mixed[y, x])
        if good.sum() < 3:
            rec["status"] = "insufficient contiguous paint"
            continue
        x, y = x[good], y[good]
        if np.any(owner[y, x]) or np.any(grid[y, x] != rec["rise"]):
            raise ValueError("Competing or incorrect roof height")
        before = np.abs(old[good]-detail[good])
        after = np.abs(new[good]-detail[good])
        if np.any(after > before) or after.sum() >= before.sum():
            raise ValueError("Roof correction diverges from measured color")
        owner[y, x] = uid
        result[y, x] = new[good]
        rec.update(status="accepted", records=len(x), first_index=int((y*W+x).min()),
                   last_index=int((y*W+x).max()), old_error=round(float(before.mean()), 3),
                   new_error=round(float(after.mean()), 3))
    return result, owner


def encode(result, owner):
    indices = np.flatnonzero(owner)
    if not len(indices):
        raise ValueError("No supported roof samples")
    colors = result.reshape(-1, 3)[indices]
    if colors.min() < 0 or colors.max() > 255:
        raise ValueError("Roof channel out of range")
    records = np.column_stack((indices, colors @ [65536, 256, 1])).astype("<u4")
    raw = HEADER.pack(MAGIC, ground.STAMP, ground.NORTH_CRC, len(indices)) + records.tobytes()
    return raw + struct.pack("<I", crc32c(raw))


def verify(raw, rgb, grid, sun, owner):
    if not 28 <= len(raw) <= 20+8*W*H:
        raise ValueError("Incorrect HRF1 size")
    magic, stamp, crc, n = HEADER.unpack_from(raw)
    if ((magic, stamp, crc) != (MAGIC, ground.STAMP, ground.NORTH_CRC) or
            len(raw) != 20+8*n or crc32c(raw[:-4]) != struct.unpack_from("<I", raw, len(raw)-4)[0]):
        raise ValueError("Incorrect HRF1 edition, count or checksum")
    i, c = np.frombuffer(raw, "<u4", 2*n, HEADER.size).reshape(-1, 2).T
    if np.any(i[1:] <= i[:-1]) or i[-1] >= W*H or np.any(c > 0xffffff):
        raise ValueError("Expected ordered unique sample addresses and RGB colors")
    if not np.array_equal(i, np.flatnonzero(owner)) or not materials(rgb, grid, sun).ravel()[i].all():
        raise ValueError("Unmatched or protected roof tap")
    new = ((c[:, None] >> np.array([16, 8, 0])) & 255).astype("i4")
    old = rgb.reshape(-1, 3)[i].astype("i4")
    diff = np.abs(new-old).max(axis=1)
    if (np.any(diff == 0) or np.any(diff > 19) or not roof_paint(new).all() or
            not np.array_equal(pale(old), pale(new))):
        raise ValueError("Excessive or redundant correction, or changed solar classes")
    print("HRF1", n, "samples on", len(np.unique(owner.ravel()[i])), "roofs,",
          len(raw), "bytes", f"CRC32C {crc32c(raw[:-4]):08x}", hashlib.sha256(raw).hexdigest())


def prepare(pbf, city, windows):
    ground.private(windows)
    rgb, grid, sun = surfaces(city)
    structures, obstacles = geometry(pbf)
    targets, audit = candidates(structures, obstacles, rgb, grid, sun)
    measured = observations(structures, targets, audit, windows)
    result, owner = correct(rgb, grid, targets, measured, audit)
    raw = encode(result, owner)
    verify(raw, rgb, grid, sun, owner)
    print("Footprints", len(audit), dict(Counter(r["status"] for r in audit.values())))
    out = io.StringIO(newline="")
    fields = ("way", "building", "rise", "height_source", "status", "matched", "paint", "clear",
              "tile", "dx", "dy", "red", "green", "blue", "records", "first_index", "last_index",
              "old_error", "new_error")
    writer = csv.DictWriter(out, fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(audit[i] for i in sorted(audit))
    return raw, out.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "check"])
    for arg in ("pbf", "city", "windows", "file"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--audit", type=Path, help="Optional private per-way CSV")
    args = parser.parse_args()
    if args.file.name != "home-roofs.bin" or (args.audit and args.audit.suffix != ".csv"):
        raise ValueError("Choose a private home-roofs.bin and optional .csv diagnostics")
    for path in (args.file, args.audit):
        if path:
            ground.private(path.parent)
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise ValueError("Expected a regular private file")
    raw, csv_data = prepare(args.pbf, args.city, args.windows)
    for path, data in ((args.file, raw), (args.audit, csv_data)):
        if path is None:
            continue
        if args.mode == "prepare" and not path.exists():
            with path.open("xb") as dest:
                dest.write(data)
        if not path.is_file() or path.stat().st_size != len(data) or path.read_bytes() != data:
            raise ValueError(f"{path.name} differs from the offline reconstruction or is missing")
    print("Matched complete offline HRF1 reconstruction")


if __name__ == "__main__":
    os.umask(0o077)
    main()
