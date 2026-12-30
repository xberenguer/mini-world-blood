"""Validate San Pedro Bay yard measurements and regenerate the compact Blood tables.

See PORTYARDS.md. Only the measured axes, widths and aggregate material
classes enter the renderer. Keep imagery and the Overpass reply local.
"""
import argparse
from collections import Counter
import hashlib
import json
from math import hypot
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image
import shapely as sh

if __package__:
    from . import harbor_osm, port_traffic
else:
    import harbor_osm
    import port_traffic


SOURCE = Path(__file__).resolve().parents[2] / "src" / "portyardmap.blood"
NAIP = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
# Same 2024 mosaics as the two published LA basin windows covering the bay.
SHEETS = (17459, 17461, 17462, 17463, 17464, 17465, 17467, 17469, 17470,
          17471, 17472, 17473, 17474, 17475, 17476, 17477, 17478, 17479)
# West and south edges relative to City Hall. Each observation spans 3 m.
WINDOWS = {
    "lan": (-4600, -34700, 1400, 1200, "025ccc39900ad48844edf97b1ae00b97ec0ae2b5f95192f0fe9272e03996e2de"),
    "las": (-3800, -37700, 1400, 1200, "e6e32facc2051540fe1eac7e8583d259367a9882194a56bfe2d637fbebfc5a0f"),
    "lbn": (-600, -34700, 1600, 1200, "60d276dcb25206081b4ba61fdf1fc83c1ee081d23741ce50cded752134e137c5"),
    "lbs": (800, -36500, 1600, 1200, "b9e613c1adc3f4130555d7ab38c8d61bcb966786a18f72dd8be29fcde743225a"),
}

# Mapped coast segments, in shoreline order with land to the left. The
# mobile crane stations are illustrative operating positions along the
# rails. Counts follow the published terminal inventories.
QUAYS = (
    # West Basin, China Shipping and TIL, then TraPac
    (1, -3210, -33601, -3580, -32935, [53, 97, 143, 220, 258, 393, 429, 569, 637, 683]),
    (2, -3599, -32681, -3419, -32448, [135, 208]),
    (2, -3419, -32448, -3810, -31610, [80, 184, 557]),
    (3, -3574, -31844, -2953, -31763, [349, 416, 510]),
    (3, -2953, -31763, -3278, -32735, [359, 446, 518, 579, 625, 691, 765]),
    # Yusen, Everport, Fenix and Pier 400
    (4, -1773, -32609, -2112, -33031, [62, 149, 303, 356, 424]),
    (4, -2112, -33031, -2550, -33491, [84, 188, 356, 479]),
    (4, -2550, -33491, -2917, -33807, [108, 163]),
    (5, -2917, -33807, -3369, -34680, [167, 320, 477, 532, 705, 783, 831, 928]),
    (6, -2056, -35747, -894, -35359,
     [94, 145, 194, 235, 288, 390, 459, 513, 561, 612, 654, 798, 865, 941, 1056, 1154]),
    (7, -319, -35489, -1854, -36003,
     [78, 124, 203, 342, 408, 464, 540, 768, 861, 965, 1062, 1134, 1293, 1364, 1432, 1495]),
    (7, -1854, -36003, -2068, -36535, [267, 438, 494]),
    # Long Beach Piers A, C, E, G, J and T
    (8, 52, -31753, 1101, -31475, [61, 106, 226, 337, 396, 540, 681, 739, 837, 975]),
    (9, 1769, -31612, 2269, -31382, [121, 185, 376]),
    (10, 2301, -32300, 2290, -33159, [177, 324, 390, 483, 539, 598, 640, 789, 843]),
    (10, 2290, -33159, 2290, -33601, [78, 214, 271, 338, 391]),
    (11, 3218, -34413, 3627, -34418, [67, 128, 191, 237, 278, 325, 371]),
    (11, 3870, -34421, 4256, -34426, [31, 80, 126, 162, 237, 275, 314, 356]),
    (12, 3950, -34775, 3332, -34766, [111, 188, 241, 403, 461, 499, 552]),
    (12, 4873, -35235, 4053, -35224, [132, 216, 266, 303, 474, 619, 733]),
    (13, -539, -33569, 906, -33081,
     [142, 207, 255, 300, 335, 386, 569, 670, 729, 815, 986, 1056, 1142, 1194, 1243, 1290]),
)

# Stack block axes and full widths in the four source windows, measured
# separately from the quay. Thus a perpendicular automated yard and a
# conventional yard can meet at a single berth without rotating the port.
# Each tuple is operator, window, first pixel, last pixel, full width.
BANDS = (
    (1, "lan", 187, 715, 236, 804, 31), (1, "lan", 228, 697, 284, 801, 38),
    (1, "lan", 281, 698, 338, 801, 35), (1, "lan", 317, 662, 355, 732, 25),
    (1, "lan", 361, 749, 396, 814, 30), (1, "lan", 24, 701, 137, 673, 47),
    (2, "lan", 261, 280, 320, 403, 51), (2, "lan", 226, 362, 267, 450, 34),
    (2, "lan", 134, 530, 295, 455, 31), (2, "lan", 50, 606, 196, 539, 36),
    (3, "lan", 369, 170, 533, 148, 57), (3, "lan", 546, 294, 644, 326, 34),
    (3, "lan", 583, 243, 652, 266, 43), (3, "lan", 562, 353, 529, 446, 29),
    (3, "lan", 510, 473, 485, 530, 14), (4, "lan", 970, 520, 1049, 491, 24),
    (4, "lan", 989, 561, 1069, 531, 39), (4, "lan", 1014, 595, 1080, 572, 19),
    (4, "lan", 839, 713, 962, 558, 34), (4, "lan", 882, 726, 985, 596, 31),
    (4, "lan", 717, 821, 810, 732, 41), (5, "lan", 617, 962, 532, 1133, 26),
    (5, "lan", 715, 926, 600, 1156, 30), (5, "las", 316, 108, 290, 167, 36),
    (6, "las", 512, 189, 555, 121, 29), (6, "las", 553, 228, 611, 135, 37),
    (6, "las", 591, 261, 656, 158, 34), (6, "las", 642, 375, 852, 305, 53),
    (6, "las", 600, 477, 740, 430, 35), (6, "las", 756, 421, 873, 382, 32),
    (7, "las", 678, 689, 1147, 532, 55), (7, "las", 650, 781, 1076, 638, 66),
    (7, "las", 656, 930, 716, 910, 55), (7, "las", 664, 854, 692, 845, 45),
    (8, "lbn", 218, 135, 395, 88, 46), (8, "lbn", 398, 53, 446, 40, 66),
    (8, "lbn", 252, 333, 408, 293, 48), (8, "lbn", 430, 291, 568, 254, 44),
    (9, "lbn", 798, 122, 878, 84, 27), (10, "lbn", 971, 341, 1065, 342, 40),
    (10, "lbn", 1017, 406, 1090, 407, 63), (10, "lbn", 1018, 480, 1111, 481, 72),
    (10, "lbn", 1018, 549, 1045, 550, 39), (10, "lbn", 1017, 614, 1108, 615, 48),
    (10, "lbn", 1017, 684, 1092, 685, 69), (11, "lbs", 817, 249, 1007, 252, 24),
    (11, "lbs", 888, 300, 886, 413, 17), (11, "lbs", 916, 297, 914, 414, 18),
    (11, "lbs", 814, 440, 928, 442, 36), (11, "lbs", 945, 298, 1017, 299, 35),
    (11, "lbs", 1033, 453, 1123, 454, 26), (12, "lbs", 865, 675, 1035, 677, 39),
    (12, "lbs", 877, 733, 992, 735, 19), (12, "lbs", 1100, 634, 1171, 564, 20),
    (12, "lbs", 1163, 668, 1249, 670, 31), (12, "lbs", 1088, 807, 1215, 809, 13),
    (12, "lbs", 1272, 853, 1342, 854, 32), (13, "lbn", 22, 748, 217, 683, 48),
    (13, "lbn", 245, 678, 446, 611, 40), (13, "lbn", 477, 618, 570, 587, 27),
    (13, "lbn", 315, 561, 405, 531, 22), (13, "lbn", 71, 639, 196, 597, 31),
    (13, "lbn", 460, 536, 579, 496, 20),
)


def observation(folder, name, fetch):
    e, n, width, height, digest = WINDOWS[name]
    path = folder / (name + ".png")
    if not path.exists() and fetch:
        x, y = e + 385288, n + 3768814
        rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": SHEETS}
        params = dict(bbox=f"{x},{y},{x + width*3},{y + height*3}", bboxSR=32611,
                      imageSR=32611, size=f"{width},{height}", format="png24", bandIds="0,1,2",
                      mosaicRule=json.dumps(rule, separators=(",", ":")),
                      interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
        req = Request(NAIP + "?" + urlencode(params), headers={"User-Agent": "MiniWorldBlood/0.1"})
        with urlopen(req, timeout=60) as response:
            raw = response.read(5000000)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Different NAIP mosaic")
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected yard observation")
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def axis(row, obs):
    """Sample only the interior of the measured stack block."""
    ident, tile, x, y, u, v, width = row
    east, north, _, height, _ = WINDOWS[tile]
    line = sh.LineString([(east + x*3, north + 3*(height-y)), (east + u*3, north + 3*(height-v))])
    extent = line.buffer(width * 1.5, cap_style="flat")
    i, j = np.mgrid[min(y,v)-width:max(y,v)+width, min(x,u)-width:max(x,u)+width]
    inside = sh.contains_xy(extent, east + 3*(j+.5), north + 3*(height-i-.5))
    sample = obs[tile][i[inside], j[inside]]
    # Sparse red or blue streaks and dense stacks should not read alike.
    # This is a material proxy, never a freight or throughput count.
    fraction = np.mean(np.ptp(sample, axis=1) >= 33)
    density = max(25, min(97, round(21 + 179 * fraction)))
    # Mixed paint and deep gaps between containers usually produce both
    # color and brightness variation. Preserve the actual spatial contrast
    # within each mapped block as a four-bit class per bank of slots.
    end_on = ident == 7
    columns = max(1, round(line.length / (17 if end_on else 47)))
    rows = max(1, round(width*3 / (42 if end_on else 16)))
    dx, dy = u-x, v-y
    dist = hypot(dx,dy)
    cx, cy = j[inside]+.5-x, i[inside]+.5-y
    across = .5 + (cx*dy - cy*dx) / (dist*width)
    along = (cx*dx + cy*dy) / (dist*dist)
    cell = np.clip((across*rows).astype(int),0,rows-1)*columns + np.clip((along*columns).astype(int),0,columns-1)
    n = np.bincount(cell, minlength=columns*rows)
    if len(n) != columns*rows or not n.min():
        raise ValueError("Empty stack observation")
    bright = sample.mean(axis=1)
    chroma = np.ptp(sample, axis=1)
    fraction = np.bincount(cell, weights=(chroma >= 33)) / n
    mean = np.bincount(cell, weights=bright) / n
    sigma = np.sqrt(np.maximum(0, np.bincount(cell, weights=bright**2)/n - mean**2))
    # Grays and whites alone do not indicate an occupied bay. Retain
    # some evidence from high-contrast neutral stacks beside colored ones.
    score = np.clip(20*fraction + .14*(sigma-15), 0, 15)
    return ident, line, width*3, density, columns, rows, np.rint(score).astype(int).tolist()


def fronts(rows):
    shore = sh.line_merge(sh.MultiLineString([
        port_traffic.line(r) for r in rows if r["tags"].get("natural") == "coastline"
    ]))
    edges = []
    for path in sh.get_parts(shore):
        p = list(path.simplify(4).coords)
        edges.extend(sh.LineString([a, b]) for a, b in zip(p,p[1:]) if hypot(a[0]-b[0], a[1]-b[1]) > 180)
    for ident, x, y, u, v, stations in QUAYS:
        near = sh.LineString([(x,y), (u,v)])
        found, = [edge for edge in edges if sh.hausdorff_distance(edge, near) < 1]
        if sh.Point(x,y).distance(sh.Point(found.coords[0])) > 1:
            raise ValueError("Shore orientation changed")
        yield ident, found, stations


def pack(x, y):
    a, b = round((x + 5500)*4), round((y + 39000)*4)
    if a not in range(65536) or b not in range(65536):
        raise ValueError("Port point out of range")
    return a << 16 | b


def check_transfer_lanes(quays, sea, walls):
    """Sweep every chassis bay in the same quarter-metre coordinates as Blood."""
    from shapely.affinity import affine_transform

    bays = []
    lanes = []
    coast_gap = roof_gap = float("inf")
    for index, (ident, front, stations) in enumerate(quays):
        a, b = ([round(t*4)/4 for t in point] for point in front.coords)
        length = hypot(b[0]-a[0], b[1]-a[1])
        dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
        transform = [dx, -dy, dy, dx, *a]
        for j, center in enumerate(stations):
            left = (stations[j-1]+center)/2 if j else 3.5
            right = (stations[j+1]+center)/2 if j+1 < len(stations) else length-3.5
            incoming = min(37, center-left-9.5)
            outgoing = min(37, right-center-9.5)
            if min(incoming, outgoing) < 4 or (ident in (3, 7) and incoming < 13):
                raise ValueError(f"Too little room at {ident}, station {center}")
            # Half-length includes front cab and tail. The 6 m strip
            # also covers the full width of a straddle carrier.
            box = sh.box(center-incoming-8.5, 15, center+outgoing+8.5, 21)
            path = affine_transform(box, transform)
            coast_gap = min(coast_gap, path.distance(sea))
            roof_gap = min(roof_gap, path.distance(walls.geometries[walls.nearest(path)]))
            if coast_gap < 4 or roof_gap < 1 or any(path.distance(other) < 1 for other in bays):
                raise ValueError(f"Check transfer clearance at {ident}, station {center}")
            bays.append(path)
        # Stop before intersecting aprons. Split around the three sheds
        # beside the LA TiL crane rails, as in portyard_run.
        if index == 1:
            spans = [(45, 235)]
        elif index == 2:
            spans = [(59, 661), (750, length-45)]
        else:
            spans = [(45, length-45)]
        for start, end in spans:
            for y in (40.8, 47.5):
                bounds = sh.box(start-8.5, y-2.6, end+8.5, y+2.6)
                lanes.append(affine_transform(bounds, transform))
    print(f"{len(bays)} vehicle bays, minimum shore gap {coast_gap:.2f} m, roof gap {roof_gap:.2f} m")
    coast_gap = roof_gap = float("inf")
    for i, lane in enumerate(lanes):
        coast_gap = min(coast_gap, lane.distance(sea))
        roof_gap = min(roof_gap, lane.distance(walls.geometries[walls.nearest(lane)]))
        if coast_gap < 4 or roof_gap < 1 or any(lane.distance(p) < 1 for p in bays + lanes[:i]):
            raise ValueError(f"Review terminal vehicle lane {i}")
    print(f"{len(lanes)} haul lanes, minimum shore gap {coast_gap:.2f} m, roof gap {roof_gap:.2f} m")


def check_yards(folder, rows, quays, blocks):
    from struct import unpack_from
    from shapely.affinity import affine_transform
    if __package__:
        from . import check_la_basin as wire, check_la_basin_color as reader
    else:
        import check_la_basin as wire
        import check_la_basin_color as reader

    roofs = []
    for name, edition in [("la-basin-buildings.bin", wire.CORE),
                          ("la-basin-repairs.bin", wire.NORTH),
                          ("la-basin-ring.bin", wire.RING)]:
        raw = (folder / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != edition.sha256:
            raise ValueError("Check the new building edition")
        columns, lines = edition.header()[10:12]
        for i in range(edition.populated if edition.sparse else columns * lines):
            pos = 64 + i * (20 if edition.sparse else 16)
            tile = i
            if edition.sparse:
                tile, = unpack_from("<I", raw, pos)
                pos += 4
            e = edition.extent[0] + 250*(tile % columns) - 385288
            n = edition.extent[1] + 250*(tile // columns) - 3768814
            if -5200 < e < 5900 and -39000 < n < -29600:
                for shape, *_ in reader.records(raw, pos, e, n, False):
                    roofs.append(affine_transform(shape, [.5, 0, 0, .5, 0, 0]))
    walls = sh.STRtree(roofs)
    sea = port_traffic.water(rows)
    check_transfer_lanes(quays, sea, walls)
    margins = []
    for ident, front, stations in quays:
        margins.append(front.buffer(56, single_sided=True, cap_style="flat"))
        a, b = front.coords
        dx, dy = (b[0]-a[0])/front.length, (b[1]-a[1])/front.length
        for along in stations:
            for across in (5,17,30,44):
                p = sh.Point(a[0]+along*dx-across*dy, a[1]+along*dy+across*dx)
                if p.distance(roofs[walls.nearest(p)]) < 8 or sea.intersects(p):
                    raise ValueError(f"Review gantry clearance at {ident}, station {along}")
    area = 0
    for ident, row, width, *_ in blocks:
        zone = row.buffer(width/2, cap_style="flat")
        if zone.intersects(sea) or zone.distance(roofs[walls.nearest(zone)]) < 1:
            raise ValueError(f"Water or building in yard for {ident}")
        if any(zone.intersects(other) for other in margins):
            raise ValueError(f"Overlapping storage in yard for {ident}")
        area += zone.area
        margins.append(zone)
    print("Stack blocks in square metres", round(area), "nearby roofs checked", len(roofs))


def table(name, words):
    out = [f"priv fn {name}()->[u32;{len(words)}] {{", "    ["]
    for i in range(0, len(words), 6):
        out.append("        " + ",".join(f"0x{w:08x}" for w in words[i:i+6]) + ",")
    return "\n".join(out + ["    ]", "}", ""])


def build(survey, folder, maps, fetch):
    rows = harbor_osm.elements(survey)
    imagery = {name: observation(folder, name, fetch) for name in WINDOWS}
    quays = list(fronts(rows))
    blocks = [axis(row, imagery) for row in BANDS]
    check_yards(maps, rows, quays, blocks)
    rails, cranes, yards = [], [], []
    counts = Counter()
    for ident, line, stations in quays:
        if min(stations) < 16 or max(stations) > line.length-16 or any(
                b-a < 32 for a,b in zip(stations,stations[1:])):
            raise ValueError("Review crane spacing")
        rails.extend([*(pack(*p) for p in line.coords), ident << 24 | len(stations) << 16 | len(cranes)])
        cranes.extend(stations)
        counts[ident] += len(stations)
    texture = []
    for ident, line, width, density, columns, lines, samples in blocks:
        lump = columns << 24 | lines << 16 | len(texture)
        yards.extend([*(pack(*p) for p in line.coords), ident << 24 | density << 16 | width, lump])
        for i in range(0,len(samples),8):
            texture.append(sum(n << (4*j) for j,n in enumerate(samples[i:i+8])))
    print("Classification", sorted(Counter(v for b in blocks for v in b[-1]).items()))
    print("Quay faces", len(quays), "yard blocks", len(blocks), "cranes", len(cranes), sorted(counts.items()))
    source = [
        "namespace projector", "",
        "// Berth geometry © OpenStreetMap contributors, ODbL 1.0.",
        "// Yard measurements from USDA NAIP. See tools/terrain/PORTYARDS.md.",
        "// Generated by tools/terrain/port_yard.py.",
        table("portyard_quays", rails), table("portyard_blocks", yards),
        table("portyard_density", texture),
        f"priv fn portyard_slots()->[u16;{len(cranes)}] {{", "    [",
    ]
    for i in range(0, len(cranes), 16):
        source.append("        " + ",".join(map(str,cranes[i:i+16])) + ",")
    return "\n".join(source + ["    ]", "}", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("maps", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = build(args.survey, args.observations, args.maps, args.download)
    if args.write:
        SOURCE.write_text(result)
    elif result != SOURCE.read_text():
        raise SystemExit("Port survey geometry differs")
