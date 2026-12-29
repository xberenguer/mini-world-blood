"""Check TRB1 bytes, counts, geometry and nested LA data without GIS dependencies."""
import argparse
from collections import Counter
import gzip
import hashlib
import io
import json
from pathlib import Path
import struct

if __package__:
    from . import check_la_basin as basin, check_la_buildings as lab, check_la_roofs as roofs
else:
    import check_la_basin as basin
    import check_la_buildings as lab
    import check_la_roofs as roofs

SIZE = 4594230
DIGEST = "0e98b9a4bdaa3d7e2c2da11c52e873a276f184e426455581d25dc3a3f5ba0af3"
PACKED = 3142961
TRANSPORT = "234fbf8fd49a1e9ab5af864e1f0a4a81c3e43ce74835b1f4145fb214728a4e82"
CRC = 0x7c08a899
HEADER = (b"TRB1", SIZE, 32611, 380000, 3760000, 670000, 4005000, 250, 1160, 980, 2,
          800, 110032, 3593, 3538326, 4441982)
SOURCES = ("Los Angeles", "San Bernardino", "Overture")
EXPECTED = (71855, 33187, 4990)


def verified(path):
    if (path.is_symlink() or not path.is_file() or
            path.stat().st_size not in (SIZE, PACKED)):
        raise ValueError("Expected a registered TRB1 release")
    payload = path.read_bytes()
    if len(payload) == PACKED:
        if hashlib.sha256(payload).hexdigest() != TRANSPORT:
            raise ValueError("Unexpected TRB1 transport")
        with gzip.GzipFile(fileobj=io.BytesIO(payload)) as stream:
            payload = stream.read(SIZE+1)
    if (len(payload) != SIZE or hashlib.sha256(payload).hexdigest() != DIGEST
            or lab.crc32c(payload) != CRC):
        raise ValueError("Unregistered TRB1 release")
    return payload


def audit(raw):
    if len(raw) != SIZE or basin.HEADER.unpack_from(raw) != HEADER:
        raise ValueError("Incorrect TRB1 dimensions, counts or nested offsets")
    pos = 64+20*HEADER[13]
    last = -1
    totals = Counter()
    for i in range(HEADER[13]):
        p = 64+20*i
        key, = struct.unpack_from("<I", raw, p)
        offset, count, peak, *bounds = basin.TILE.unpack_from(raw, p+4)
        if (not last < key < 1160*980*4 or key % 4 == 3 or not 1 <= count <= 256
                or offset != pos or min(bounds) < -1000 or max(bounds) > 1500):
            raise ValueError("Invalid TRB1 tile key, source, order, count or offset")
        last = key
        totals[SOURCES[key % 4]] += count
        height, previous = 0, 255
        west = south = 65535
        east = north = -65535
        for _ in range(count):
            start = pos
            pos, previous, h, x0, y0, x1, y1 = basin.record(raw, pos, previous, totals)
            if not h or pos > HEADER[14] or key % 4 and raw[start+8:start+10] != b"\0\0":
                raise ValueError("Unexpected flat, tint or nested overlap")
            west, south = min(west, x0), min(south, y0)
            east, north = max(east, x1), max(north, y1)
            height = max(height, h)
        if peak != height or bounds != [west, south, east, north]:
            raise ValueError("Tile culling would miss roofs or their shadows")
    if pos != HEADER[14] or tuple(totals[k] for k in SOURCES) != EXPECTED:
        raise ValueError("Incorrect sparse counts or byte total")
    city, colors = raw[pos:HEADER[15]], raw[HEADER[15]:]
    if (hashlib.sha256(city).hexdigest() != lab.CITY.digest or
            hashlib.sha256(colors).hexdigest() != roofs.SHA):
        raise ValueError("Civic outlines, tier ordering or registered materials changed")
    bodies = lab.decode(city, lab.CITY)
    roofs.decode(colors)
    totals["Civic outlines"] = len(bodies)
    totals["Civic solids"] = sum(map(len, bodies))
    return totals


def northern(raw):
    """Extract just the ODbL database. Vertices are absolute UTM half-metres."""
    for i in range(HEADER[13]):
        p = 64+20*i
        key, = struct.unpack_from("<I", raw, p)
        if key % 4 != 2:
            continue
        pos, count, *_ = basin.TILE.unpack_from(raw, p+4)
        west = 2*(380000+250*((key//4) % 1160))
        south = 2*(3760000+250*((key//4)//1160))
        for _ in range(count):
            _, n, flags, dx, dy, _ = basin.BUILDING.unpack_from(raw, pos)
            pos += 10
            lengths = (n,)
            if not n:
                rings, = struct.unpack_from("<H", raw, pos)
                lengths = struct.unpack_from(f"<{rings}H", raw, pos+2)
                pos += (1+rings)*2
            stride = basin.WIDE if flags & 32768 else basin.NARROW
            paths = []
            for size in lengths:
                end = pos+stride.size*size
                paths.append([[west+dx+x, south+dy+y]
                              for x, y in stride.iter_unpack(raw[pos:end])])
                pos = end
            yield {"height_dm": flags & 4095, "utm11n_half_m": paths}


def clearance(raw, route):
    """Independent brute distance check, including every lower Civic floor."""
    import numpy as np
    import shapely as sh
    if __package__:
        from . import la_registration, trip_building_sources
    else:
        import la_registration
        import trip_building_sources
    xy, tags = trip_building_sources.alignment(route)
    groups = [sh.MultiLineString(np.stack((xy[:-1], xy[1:]), axis=1)[tags[:-1] == j].tolist())
              for j in range(8)]
    centerline = sh.LineString(xy)
    shapes = []
    for i in range(HEADER[13]):
        p = 64+20*i
        key, = struct.unpack_from("<I", raw, p)
        pos, n, *_ = basin.TILE.unpack_from(raw, p+4)
        x = 380000+250*((key//4) % 1160)
        y = 3760000+250*((key//4)//1160)
        for _ in range(n):
            _, count, bits, a, b, _ = basin.BUILDING.unpack_from(raw, pos)
            pos += 10
            lengths = (count,)
            if not count:
                rings, = struct.unpack_from("<H", raw, pos)
                lengths = struct.unpack_from(f"<{rings}H", raw, pos+2)
                pos += 2+2*rings
            pair = basin.WIDE if bits & 32768 else basin.NARROW
            loops = []
            for count in lengths:
                end = pos+pair.size*count
                points = [(x+(a+u)/2, y+(b+v)/2) for u, v in pair.iter_unpack(raw[pos:end])]
                loops.append(points+points[:1])
                pos = end
            shapes.append(sh.Polygon(loops[0]) if len(loops) == 1
                          else sh.build_area(sh.MultiLineString(loops)))
    plans = np.asarray(shapes)
    centers = sh.centroid(sh.envelope(plans))
    # A simplified alignment shortlists only borderline cases. Its Hausdorff
    # bound never replaces the exact distance at either clearance threshold.
    guide = centerline.simplify(8)
    boundary = sh.distance(centers, guide) > 790
    if np.any(sh.distance(centers[boundary], centerline) > 800):
        raise ValueError("Footprint centre outside the driving corridor")
    city = lab.decode(raw[HEADER[14]:HEADER[15]], lab.CITY)
    civic = np.asarray([la_registration.floorplan(level[0][-1]) for level in city])
    civic = sh.transform(civic, lambda xy: xy+[385288, 3768814])
    all_sites = np.r_[plans, civic]
    if not sh.is_valid(all_sites).all() or sh.is_empty(all_sites).any():
        raise ValueError("Invalid or empty packed floor plan")
    border = plans[sh.distance(plans, guide) < 26]
    if np.any(sh.distance(border, centerline) < 12):
        raise ValueError("A sparse building intrudes on the ordinary driving envelope")
    from shapely.ops import substring
    for a, b in ((1343, 3090), (9200, 11365), (72977, 73162), (374105, 376255),
                 (393110, 397720), (420320, 422301)):
        if np.any(sh.distance(border, substring(centerline, a-30, b+30)) < 15.5):
            raise ValueError("A sparse building intrudes on a six-lane approach")
    candidates = civic[sh.distance(civic, guide) < 20]
    for segment, limit in zip(groups, (4, 6, 10, 6, 10, 10, 6, 4)):
        if np.any(sh.distance(candidates, segment) < limit):
            raise ValueError("A registered building intersects a road exclusion")
    return len(all_sites)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("--route", type=Path, help="Also check registration with I15A (GIS extras)")
    p.add_argument("--northern", type=Path, help="Extract independent ODbL outlines to new JSONL")
    args = p.parse_args()
    data = verified(args.path)
    print("TRB1", audit(data))
    if args.route:
        print("Registered solids plus lower Civic floors", clearance(data, args.route))
    if args.northern:
        if args.northern.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError("Keep extracted packs outside the checkout")
        with args.northern.open("x", encoding="ascii") as output:
            for row in northern(data):
                output.write(json.dumps(row, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    main()
