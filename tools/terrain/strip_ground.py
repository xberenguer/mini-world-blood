"""Build SGD1, a private daylight material correction for the original illustrated Strip."""
import argparse
import hashlib
import os
import re
from pathlib import Path
import struct

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import shapely as sh

from . import east_mask, east_naip, lots, strip_roofs as roofs
from .check_roof_colors import crc32c

W, H = 1280, 832
STAMP, NORTH_CRC = 1798320081, 0xd8ab8858
PLATE = (2428945, "1aa81f6661085ad159f6c9eca9bd275110d56002546052d4bde03240193f37af")
STEP = .9
HEADER = struct.Struct("<4sIII")

# Each window is a locked 2024-05-16 USDA tile in UTM 11N. See STRIPGROUND.md.
WINDOWS = {
    (126219, 663060, 3998000, 2000, 1580): (
        (6135483, "e6a013ce7c98389cecd247f889ae8d886560f218e336447282e856852bcfa440"),
        (1945499, "fd9f95b659ea3029282bb2f1935f6b80bd35c9c7223728e9c7e5f9d627e82e69")),
    (126219, 664815, 3998000, 2040, 1580): (
        (6285255, "9000eec5a2638c2a18ee80a44c4c065befefbf86c6bb654f4c058525f02ea1c6"),
        (2043528, "140d21844929e26698e6608cefedac376e848fc8ee1dc34d8514e76b8f9b264b")),
    (126219, 663060, 3996480, 2000, 1740): (
        (6655097, "63e29058814379d1898aa08eca8df28a0e2c8c0a9f4267f756bc557a32c2c796"),
        (2091336, "e9f318ee94ac18b6cdb9820ab6583b120563ac1a578b884815400b63e0a4816d")),
    (126219, 664815, 3996480, 1750, 1740): (
        (5711683, "937fd68316ce84ab720fb714cbd62c1320570980ba54ea76d85b953b88fd2779"),
        (1818187, "7274279cd9b40ebe0941dc83d37b60bbcec661de3259697b8b08b8316c7bf7a0")),
    (126220, 662040, 3997740, 1260, 1810): (
        (4499958, "e85ea3e31e6ba4acdc5e532c0ac962e7e00f205d1e5b0a27888ad4cb0eac98bb"),
        (1454683, "aab3a5e246902229d3a2f36a348ce381e3d21c2d129a12465da3155f885bd0fc")),
    (126251, 662550, 3999290, 650, 680): (
        (822815, "a4afc0806b371dff61074f7e45fc318e7bd9e5221f17366899a08b0580b6c2e8"),
        (261376, "cb71c9fe01d1d9baac68480d769e146384b357bc40b7ea04bd48370313802bbf")),
    (126250, 663060, 3999300, 2000, 1940): (
        (7536327, "ef1eca522081767fb85fe6b920c4754e81bed6da69adc5959ada18ca7434270d"),
        (2388062, "7d2971d1267f259de3ba597151c6554c96c92268403ed025b27d79cf1acf1cdf")),
    (126250, 664810, 3999300, 1310, 1450): (
        (3615963, "7b5daa43e2ae9c0418672acf6dca59cf74e3f1456a75ec5b604deb90365169e4"),
        (1165246, "5a2dc246746455cd9171634320dfb885f8c60dc5e80c09cc4b2353d3649ebcb4")),
}


def private(folder):
    if folder.is_symlink() or folder.resolve().is_relative_to(east_mask.ROOT):
        raise ValueError("Keep the observations and map outside the checkout")


def fetch(folder):
    private(folder)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    for key, pins in WINDOWS.items():
        for rgb, pin in zip((True, False), pins):
            east_naip.read(folder, key, rgb, pin, fetch=True, step=STEP)


def ground(city):
    """Require open SUN1 quads, no raised RFS1 taps and the exact original daylight art."""
    lots.checked(city/"strip.png", *PLATE)
    for name in ("sun.bin", "roof-sun.bin"):
        lots.checked(city/name, *roofs.EDITION[name])
    with Image.open(city/"strip.png") as image:
        if image.size != (W, H) or image.mode != "RGB":
            raise ValueError("Expected the unmodified illustrated day plate")
        rgb = np.array(image, dtype="i2")
    sun = np.memmap(city/"sun.bin", dtype="<u4", mode="r")
    roof = np.memmap(city/"roof-sun.bin", dtype="<u4", mode="r")
    if (sun[1] != STAMP or sun[3] != NORTH_CRC or roof[0] != 0x31534652 or
            roof[5] != sun[-1] or not np.array_equal(sun[1:5], roof[1:5])):
        raise ValueError("Wrong receivers for this edition")
    grid = sun[8:8+2880*2432//2].view("<u2").reshape(2432, 2880)
    y, x = np.ogrid[:H, :W]
    open_ground = grid[(y+1664)//2, (x+867)//2] == 0x0f00
    rows = roof[8:8+int(roof[6])*2].reshape(-1, 2)
    for start in range(0, len(rows), 65536):
        y, x = np.divmod(rows[start:start+65536, 0].astype("i4"), 5760)
        x -= 867
        y -= 1664
        here = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        open_ground[y[here], x[here]] = False
    return rgb, open_ground


def geometry(pbf):
    """Reserve complete ways including crossings with no vertex inside the view."""
    import osmium as osm
    lots.checked(pbf, *east_mask.PBF[1:])
    ways = osm.FileProcessor(str(pbf), osm.osm.NODE | osm.osm.WAY,
                             thread_pool=osm.io.ThreadPool(1))
    if ways.header.get("osmosis_replication_timestamp") != "2026-12-26T21:21:21Z":
        raise ValueError("Wrong Nevada extract")
    ways.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    ways.with_filter(osm.filter.KeyFilter("building", "building:part", "highway", "area:highway",
                                         "railway", "natural", "leisure", "golf", "amenity",
                                         "waterway", "aeroway", "man_made", "landuse", "bridge"))
    bounds = sh.box(-25, -25, W+25, H+140)
    roads, buildings, reserved, controls = [], [], [], []
    for way in ways:
        if len(way.nodes) < 2:
            continue
        first = way.nodes[0]
        if not (first.location.valid() and 36.03 < first.lat < 36.23 and -115.26 < first.lon < -115.05):
            continue
        pts = [roofs.native(q.lon, q.lat) for q in way.nodes if q.location.valid()]
        if len(pts) != len(way.nodes):
            continue
        line = sh.LineString(pts)
        if not bounds.intersects(line.envelope):
            continue
        t = dict(way.tags)
        road = any(k in t for k in ("highway", "area:highway", "railway", "bridge", "aeroway"))
        if road:
            roads.append(line.buffer(roofs.road_radius(t), quad_segs=8))
        if "waterway" in t or "natural" in t or t.get("man_made") in ("pier", "tower", "bridge"):
            reserved.append(line.buffer(1.5))
        if not way.is_closed() or len(pts) < 4:
            continue
        ring = sh.Polygon(pts)
        valid = ring.is_valid
        if not valid:
            ring = ring.envelope
        if "building" in t or "building:part" in t:
            buildings.append(ring)
            if valid and "building" in t and "building:part" not in t:
                controls.append(ring)
        if ("area:highway" in t or (road and t.get("area") == "yes") or "golf" in t or
                t.get("natural") in ("water", "wetland", "wood", "scrub", "grassland") or
                t.get("leisure") in ("park", "swimming_pool", "garden", "golf_course", "pitch") or
                t.get("landuse") in ("grass", "meadow", "forest", "cemetery", "recreation_ground") or
                t.get("amenity") in ("parking", "parking_space", "fountain")):
            reserved.append(ring)
    if not roads or not buildings or not reserved:
        raise ValueError("Incomplete OSM exclusion set")
    return roads, buildings, reserved, controls


def exclude(mask, features):
    """Check the entire native square with an extra 0.35 sample registration margin."""
    mask = mask.copy()
    for objects in features:
        y, x = np.nonzero(mask)
        squares = sh.box(x-.85, y-.85, x+.85, y+.85)
        rows = sh.STRtree(objects).query(squares, predicate="intersects")[0]
        mask[y[rows], x[rows]] = False
    return mask



def plain(rgb, opened):
    """Use a coherent warm tan interior in the original, before any exposure or shading."""
    r, g, b = rgb.transpose(2, 0, 1)
    warm = ((r >= 155) & (r < 234) & (r-g >= 12) & (r-g <= 42) &
            (g-b >= 6) & (g-b <= 33))
    for c, limit in ((r, 12), (g, 10), (b, 12)):
        warm &= ndi.maximum_filter(c, 3) - ndi.minimum_filter(c, 3) <= limit
    keep = warm & opened
    keep[:3] = keep[-3:] = False
    keep[:, :3] = keep[:, -3:] = False
    # Registration-sensitive local art, active venues, garden, skyline, water,
    # credit, and the two existing pavement corrections. Bounds are half-open.
    for x0, y0, x1, y1 in [
        (470, 33, 541, 76), (495, 0, 1030, 230), (348, 108, 444, 208),
        (282, 152, 369, 211), (439, 192, 950, 470), (471, 466, 825, 550),
        (568, 460, 1125, 611), (813, 595, 1197, 810), (770, 598, 820, 725),
        (1059, 584, 1128, 639), (1190, 805, W, H), (265, 616, 455, 749),
        (1040, 338, W, 454), (890, 700, 1247, 725), (671, 603, 797, 704),
        (1010, 145, 1112, 252), (425, 545, 471, 645), (1150, 166, W, 329)
    ]:
        keep[y0:y1, x0:x1] = False
    return keep


def coherent(mask, minimum):
    labels, _ = ndi.label(mask)
    enough = np.bincount(labels.ravel()) >= minimum
    enough[0] = False
    return enough[labels]


def chips(image, u, v):
    """Median ground pigment and registration controls, at the original ground coordinate."""
    # The roof parallax in a tile need not be the ground offset. Veto a
    # material edge on either side rather than moving the observation.
    dx = np.arange(-5, 6)
    dy = np.arange(-2, 3)
    block = image[v[:, None, None] + dy[None, :, None],
                  u[:, None, None] + dx[None, None, :]].astype("i2")
    r, g, b, ir = block.transpose(3, 0, 1, 2)
    lit = ((r >= 128) & (g >= 112) & (b >= 82) & (ir >= 103) &
           (r <= 244) & (g <= 239) & (b <= 232) & (ir <= 245))
    # Reject shadows and wet, planted, clipped or asphalt-like samples.
    soil = (lit & (r-g >= 0) & (r-g <= 39) & (g-b >= 6) & (g-b <= 36) &
            (r-b >= 12) & (ir-r <= 6) & (r-ir <= 45))
    center = block[:, :, 3:8].reshape(-1, 25, 4)
    left = np.median(block[:, :, :3], axis=(1, 2))
    right = np.median(block[:, :, -3:], axis=(1, 2))
    q = np.sort(center, axis=1)
    median = q[:, 12]
    clean = (lit[:, :, 3:8].all(axis=(1, 2)) &
             (soil[:, :, 3:8].sum(axis=(1, 2)) >= 21) &
             (soil[:, :, :3].sum(axis=(1, 2)) >= 9) &
             (soil[:, :, -3:].sum(axis=(1, 2)) >= 9) &
             ((q[:, 18]-q[:, 6]).max(axis=1) <= 18) &
             (np.abs(left-median).max(axis=1) <= 23) &
             (np.abs(right-median).max(axis=1) <= 23) &
             (median[:, 0]-median[:, 1] >= 3) &
             (median[:, 1]-median[:, 2] >= 10))
    return median, clean


def observations(windows, mask, controls):
    from . import east_edges, roof_tones
    rings = sh.transform(np.asarray(controls), roofs.metric)
    bounds = sh.bounds(rings)
    y, x = np.nonzero(mask)
    coords = roofs.metric(np.column_stack([x, y]))
    raw = np.zeros((H, W, 4), dtype="i2")
    accepted = np.zeros_like(mask)
    seen = np.zeros_like(mask)
    for key, pins in WINDOWS.items():
        image = east_naip.observation(windows, key, pins)
        local = roof_tones.position(rings[east_naip.contained(bounds, key)], key, STEP)
        area = sh.area(local) * STEP**2
        small = local[(area >= 50) & (area < 1700)]
        offset = east_edges.registration(image, small)
        if offset is None or abs(offset[0]) > 4 or abs(offset[1]) > 1:
            raise ValueError(f"Check registration of {key} before use")
        # Pixel centers in metres. The tiles overlap only inside the same
        # locked acquisition. Fail closed if a repeated test disagrees.
        origin = [key[1], key[2] + key[4]*STEP]
        uv = np.rint((coords-origin)/[STEP, -STEP] - .5).astype("i4")
        inside = ((uv >= 6) & (uv < np.array(key[3:])-6)).all(axis=1)
        u, v = uv[inside].T
        if not len(u):
            continue
        py, px = y[inside], x[inside]
        sample, good = chips(image, u, v)
        prior = seen[py, px]
        agrees = np.abs(raw[py, px]-sample).max(axis=1) <= 12
        good &= ~prior | (accepted[py, px] & agrees)
        raw[py[~prior], px[~prior]] = sample[~prior]
        accepted[py, px] = good
        seen[py, px] = True
        print(key[:3], "edge check", offset, "samples", len(u), "accepted", int(good.sum()))
    print("Geometric candidates", len(x), "covered", int(seen.sum()), "clean", int(accepted.sum()))
    return raw, accepted


def traffic():
    """Reserve the illustrated running lines in addition to the geodetic road survey."""
    result = []
    for name, radius in (("freeway", 9), ("north", 7), ("flamingo", 7),
                         ("east", 7), ("sands", 7), ("strip", 9)):
        source = "sands" if name == "sands" else "cars"
        text = (east_mask.ROOT/"src"/(source+".blood")).read_text()
        m = re.search(r"fn " + name + r"_path\(\)->\[i32;(\d+)\] \{(.*?)\n\}", text, re.S)
        if not m:
            raise ValueError(f"Review changed {name} route")
        data = re.sub(r"//[^\n]*", "", m[2]).strip().strip("[]").replace("i32", "")
        p = np.array([int(x) for x in data.split(",") if x.strip()])
        if len(p) != int(m[1]):
            raise ValueError(f"Incomplete {name} control points")
        result.append(sh.LineString(p.reshape(-1, 3)[:, :2]).buffer(radius))
    return result


def material(rgb, sample, clean):
    """Fit broad, locally centered soil variation inside each contiguous plain patch."""
    # Open out single-sample spurs before measuring. Do not add any pixels
    # outside a passing chip, even when adjacent fields are very similar.
    interior = ndi.binary_opening(clean, np.ones((2, 2), bool))
    support = coherent(interior, 20)
    labels, _ = ndi.label(support)
    corrected = rgb.copy()
    for k, sl in enumerate(ndi.find_objects(labels), 1):
        region = labels[sl] == k
        obs = sample[sl].astype(float)
        original = rgb[sl][region].astype(float)
        # Only average accepted samples of the same component. Ground texture
        # spans several native samples instead of one character per raw fleck.
        total = ndi.gaussian_filter(region.astype(float), 1.05, mode="constant")
        summed = ndi.gaussian_filter(obs*region[:, :, None], (1.05, 1.05, 0), mode="constant")
        local = summed[region]/total[region, None]
        # Clip the local variation about this site's robust median. IR contributes
        # to the aggregate material value but never becomes a display channel.
        level = local @ [.2, .4, .2, .2]
        center = np.median(level)
        old = np.median(original, axis=0)
        bias = np.clip((center - old @ [.25, .5, .25])*.18, -3, 3)
        relief = np.clip((level-center)*1.15, -11, 11) + bias
        chroma = local[:, :3]-local[:, 1:2]-(old-old[1])
        hue = np.clip(chroma*.18, -4, 4)
        # Taper contributions at partial edges and preserve local grain.
        weight = np.clip(total[region]*1.16, .45, 1)
        delta = np.clip(np.rint((relief[:, None]+hue)*weight[:, None]), -14, 14)
        corrected[sl][region] = original + delta
    changed = np.any(corrected != rgb, axis=2)
    keep = coherent(changed, 12)
    corrected[~keep] = rgb[~keep]
    return corrected


def encode(rgb, result):
    indices = np.flatnonzero(np.any(rgb != result, axis=2))
    if not len(indices):
        raise ValueError("No supported ground change")
    colors = result.reshape(-1, 3)[indices].astype("i4")
    if colors.min() < 0 or colors.max() > 255:
        raise ValueError("Daylight channel out of range")
    rows = np.column_stack((indices, colors @ [65536, 256, 1])).astype("<u4")
    raw = HEADER.pack(b"SGD1", STAMP, NORTH_CRC, len(rows)) + rows.tobytes()
    return raw + struct.pack("<I", crc32c(raw))


def verify(raw, rgb, eligible):
    if not 28 <= len(raw) <= 20+8*W*H:
        raise ValueError("Incorrect SGD1 size")
    magic, stamp, crc, n = HEADER.unpack_from(raw)
    if ((magic, stamp, crc) != (b"SGD1", STAMP, NORTH_CRC) or len(raw) != 20+8*n
            or crc32c(raw[:-4]) != struct.unpack_from("<I", raw, len(raw)-4)[0]):
        raise ValueError("Incorrect SGD1 edition, count or checksum")
    i, c = np.frombuffer(raw, "<u4", 2*n, HEADER.size).reshape(-1, 2).T
    if np.any(i[1:] <= i[:-1]) or i[-1] >= W*H or np.any(c > 0xffffff):
        raise ValueError("Expected ordered, unique, in-bounds daylight samples")
    if not eligible.ravel()[i].all():
        raise ValueError("Protected sample")
    colors = ((c[:, None] >> np.array([16, 8, 0])) & 255).astype("i2")
    d = np.abs(colors - rgb.reshape(-1, 3)[i]).max(axis=1)
    if np.any(d == 0) or np.any(d > 14):
        raise ValueError("Redundant or excessive correction")
    changed = np.zeros((H, W), bool)
    changed.ravel()[i] = True
    if not np.array_equal(changed, coherent(changed, 12)):
        raise ValueError("Isolated sample group")
    print("SGD1", n, "samples in", ndi.label(changed)[1], "regions",
          len(raw), "bytes", f"CRC32C {crc32c(raw[:-4]):08x}", hashlib.sha256(raw).hexdigest())
    return changed


def prepare(pbf, city, windows):
    private(windows)
    rgb, opened = ground(city)
    roads, buildings, reserved, controls = geometry(pbf)
    candidates = plain(rgb, opened)
    eligible = exclude(candidates, (roads, buildings, reserved, traffic()))
    print("Plain original", int(candidates.sum()), "eligible", int(eligible.sum()))
    sample, clean = observations(windows, eligible, controls)
    corrected = material(rgb, sample, clean)
    raw = encode(rgb, corrected)
    changed = verify(raw, rgb, clean)
    for name, sl in (("Spring Mountain", np.s_[266:431, 130:394]),
                     ("Flamingo", np.s_[617:753, 450:675])):
        print(name, "corrected", int(changed[sl].sum()))
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    get = modes.add_parser("fetch", help="Check or acquire eight pinned RGB/NIR pairs")
    get.add_argument("windows", type=Path)
    for mode in ("prepare", "check"):
        cmd = modes.add_parser(mode, help="Recompute the complete offline ground join")
        for name in ("pbf", "city", "windows", "file"):
            cmd.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.mode == "fetch":
        fetch(args.windows)
        return
    path = args.file
    private(path.parent)
    if path.is_symlink() or path.name != "strip-ground.bin":
        raise ValueError("Select a private strip-ground.bin destination")
    expected = prepare(args.pbf, args.city, args.windows)
    if args.mode == "prepare" and not path.exists():
        with path.open("xb") as dest:
            dest.write(expected)
    if not path.is_file() or path.stat().st_size != len(expected) or path.read_bytes() != expected:
        raise ValueError("SGD1 differs from the measured ground or is missing")
    print("Matched full offline reconstruction")


if __name__ == "__main__":
    os.umask(0o077)
    main()
