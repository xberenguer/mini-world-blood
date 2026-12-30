"""Audit port architecture and derive compact finishes for existing LAH1 records.

See HARBORBUILDINGS.md for credits, assumptions and reproduction. Do not
commit surveys, photos, intermediate observations or the downloaded JSON.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import urllib.parse
import urllib.request

import numpy as np
from PIL import Image
import shapely as sh
from shapely.affinity import affine_transform, translate

if __package__:
    from . import check_la_basin as wire, check_la_basin_color as reader
    from .harbor_osm import elements
    from .port_traffic import line
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    from harbor_osm import elements
    from port_traffic import line

LONG_BEACH = "https://services6.arcgis.com/yCArG7wGXGyWLqav/arcgis/rest/services/Zoning/FeatureServer/0/query"
LB_SHA = "3678afaf19caa286a5b2c494c2f4f0d9858f2a72383dcda05f99e6d529337ea0"
BUILDINGS_SHA = "b2bb22f3005e90fc221221adec4a42bb343fd7cec3797481f9b3750738124c4c"
NAIP = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
IDS = (17459, 17461, 17462, 17463, 17464, 17465, 17467, 17469, 17470, 17471, 17472,
       17473, 17474, 17475, 17476, 17477, 17478, 17479)
WINDOWS = {
    (0, 0): "2fef03651d70cce2309f80d9df77112735c0133594428ad6439050ce3c413394",
    (0, 1): "7ff686db2418778d095c2fbc6687f124b58409ce47e18a1fd5082f109a42df25",
    (0, 2): "bdcf3556f124cdefe8c5cf8e55b04fa064ec96d4f1042a91c06a1abeef20002a",
    (1, 0): "78b11cee8b91ca8003e23fade966948d46f05f5ed9930b3718de958723c91aa1",
    (1, 1): "e36a7a7eb514ae518fd1d6f64b0d9e61596199d3a5a49fa1632921850c9581f4",
    (1, 2): "cae80eb235296120a3fd75416cabdaad67568ab5249421bdc89a9836680561ef",
    (2, 1): "5401ebba587540bf75a878567d8aaa7d84b89fb58b016ceb15a2507b4d0864fb",
    (2, 2): "596134c23b36953ecffefa357ccab6eaf73030abf2040a6cfc822e072e4314c9",
}


def encoded(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Review changed survey input {path.name}")


def acquire(url, **query):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(query), headers={
        "User-Agent": "MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)"})
    with urllib.request.urlopen(req, timeout=100) as stream:
        return stream.read()


def observations(folder, fetch):
    # Each roof needs the source on both sides of the observation window
    # boundaries. Keep the common metre grid, including that shared phase.
    pixels = np.zeros((9000, 10200, 3), dtype=np.uint8)
    for (i, j), digest in WINDOWS.items():
        path = folder / f"harbor_{i}_{j}.png"
        if fetch and not path.exists():
            x, y = 385288-5100+3400*i, 3768814-39000+3000*j
            rule = dict(mosaicMethod="esriMosaicLockRaster", lockRasterIds=IDS)
            raw = acquire(NAIP, bbox=f"{x},{y},{x+3400},{y+3000}", bboxSR=32611, imageSR=32611,
                          size="3400,3000", format="png24", bandIds="0,1,2",
                          mosaicRule=json.dumps(rule, separators=(",", ":")),
                          interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Review changed NAIP input {path.name}")
            path.write_bytes(raw)
        checked(path, digest)
        with Image.open(path) as image:
            if image.size != (3400, 3000):
                raise ValueError("Wrong NAIP dimensions")
            pixels[3000*j:3000*(j+1), 3400*i:3400*(i+1)] = np.asarray(image.convert("RGB"))[::-1]
    return pixels


def boundaries(folder, fetch):
    harbor = elements(folder / "harbor.json")
    polygon = line(next(r for r in harbor if r["type"] == "way" and r["id"] == 703209962))
    la = sh.Polygon(polygon.coords)
    path = folder / "lb.json"
    if fetch and not path.exists():
        raw = acquire(LONG_BEACH, f="json", where="ZONING_SYMBOL='IP'", outSR=32611,
                      outFields="OBJECTID,ZONING_SYMBOL", geometryPrecision=2)
        value = encoded(json.loads(raw)["features"])
        if hashlib.sha256(value).hexdigest() != LB_SHA:
            raise ValueError("Review newer Long Beach zoning")
        path.write_bytes(value)
    checked(path, LB_SHA)
    boundary = json.loads(path.read_bytes())[0]["geometry"]["rings"][0]
    lb = translate(sh.Polygon(boundary), -385288, -3768814)
    if not la.is_valid or not lb.is_valid:
        raise ValueError("Unexpected port boundary")
    return la, lb


def local_roofs(raw, edition):
    cols, lines = edition.header()[10:12]
    totals = Counter()
    for i in range(edition.populated if edition.sparse else cols*lines):
        pos = 64+i*(20 if edition.sparse else 16)
        tile = i
        if edition.sparse:
            tile, = struct.unpack_from("<I", raw, pos)
            pos += 4
        e = edition.extent[0]+250*(tile % cols)-385288
        n = edition.extent[1]+250*(tile // cols)-3768814
        if not (-6000 < e < 6600 and -41000 < n < -27750):
            continue
        offset, _, *_ = wire.TILE.unpack_from(raw, pos)
        previous = 255
        for shape, height, _, rgb in reader.records(raw, pos, e, n, False):
            polygon = affine_transform(shape, [.5, 0, 0, .5, 0, 0])
            yield offset, height, polygon, rgb
            offset, previous, *_ = wire.record(raw, offset, previous, totals)


def osm_buildings(path):
    doc = json.loads(path.read_bytes())
    rows = sorted(doc["elements"], key=lambda r: (r["type"], r["id"]))
    if "remark" in doc or hashlib.sha256(encoded(rows)).hexdigest() != BUILDINGS_SHA:
        raise ValueError("Review changed independent OSM building survey")
    for entry in rows:
        if entry["type"] == "relation":
            members = [line(m) for m in entry["members"] if m["type"] == "way"]
            if not members:
                continue
            poly = sh.build_area(sh.MultiLineString(members))
        else:
            path = line(entry)
            if not path.is_closed:
                continue
            poly = sh.Polygon(path)
        if poly.is_valid and poly.area > 5:
            yield entry["id"], poly


def audit(districts, county, independent):
    roofs = [p for _, _, p, _ in county]
    index = sh.STRtree(roofs)
    for name, region in zip(("Los Angeles", "Long Beach"), districts):
        sh.prepare(region)
        found = [r for r in county if region.contains(r[2].centroid)]
        candidates = [(i, p) for i, p in independent if region.contains(p.centroid)]
        discrepancies = []
        area = shared = 0.0
        for ident, p in candidates:
            cover = p.intersection(sh.union_all([roofs[i] for i in index.query(p)])).area
            area += p.area
            shared += cover
            if cover < .25*p.area:
                discrepancies.append((p.area, ident))
        print(name, "County", len(found), "heights", sum(h > 0 for _, h, _, _ in found),
              "regional colors", sum(c > 0 for *_, c in found), "OSM", len(candidates),
              "overlap", round(shared), "/", round(area), "m²", "<25%", len(discrepancies))
        print("Review above 500 m²", [i for s, i in sorted(discrepancies, reverse=True) if s > 500])


def bearing(shape):
    """Long straight wall tangent, clockwise or counterclockwise in UTM."""
    pts = np.asarray(shape.exterior.coords)
    edges = np.diff(pts, axis=0)
    x, y = edges[np.argmax(np.sum(edges**2, axis=1))]
    if x < 0 or (x == 0 and y < 0):
        x, y = -x, -y
    ratio = min(abs(x), abs(y))/max(abs(x), abs(y))
    code = (int(y < 0) << 9) + (int(abs(y) > abs(x)) << 8) + round(ratio*255)
    a, b = 255.0, float(code & 255)
    if code & 256:
        a, b = b, a
    if code & 512:
        b = -b
    size = math.hypot(a, b)
    return code, a/size, b/size


def rectangle(mask):
    """Largest solid rectangular material change with both sides at least 12 m."""
    best = (0, None)
    height = [0]*(mask.shape[1]+1)
    for y, row in enumerate(mask):
        stack = []
        for x in range(len(height)):
            height[x] = height[x]+1 if x < len(row) and row[x] else 0
            first = x
            while stack and stack[-1][1] > height[x]:
                first, h = stack.pop()
                size = (x-first)*h
                if min(x-first, h) >= 3 and size > best[0]:
                    best = size, (first, x, y+1-h, y+1)
            if height[x] and (not stack or stack[-1][1] < height[x]):
                stack.append((first, height[x]))
    return best


def sections(offset, x, y, values, center, a, b):
    """Fit up to three independent contiguous patches, not an image."""
    u, v = np.floor((a*x+b*y)/4).astype(int), np.floor((a*y-b*x)/4).astype(int)
    west, low = int(u.min()), int(v.min())
    w, h = int(u.max())+1-west, int(v.max())+1-low
    cells = (v-low)*w + u-west
    count = np.bincount(cells, minlength=w*h)
    sums = np.bincount(cells, weights=values-center, minlength=w*h)
    diff = np.where(count >= 11, sums/np.maximum(1, count), 0).reshape(h, w)
    for _ in range(3):
        score, bounds = max(rectangle(diff > 23), rectangle(diff < -23), key=lambda pair: pair[0])
        if score < 15:
            return
        u0, u1, v0, v1 = bounds
        # Keep only placement, dimensions and a signed coarse contrast class.
        low_u, low_v = 2*(u1+u0+2*west), 2*(v1+v0+2*low)
        x0, y0 = round((a*low_u-b*low_v)/2), round((b*low_u+a*low_v)/2)
        dx, dy = 2*(u1-u0), 2*(v1-v0)
        delta = round(float(np.median(diff[v0:v1, u0:u1]))/4)
        if not (0 <= x0 < 512 and 0 <= y0 < 512 and 0 < dx < 256 and 0 < dy < 256):
            raise ValueError("Port roof section exceeds its local range")
        yield ((offset//2 << 42) | (x0 << 33) | (y0 << 24) | (dx << 16) |
               (dy << 8) | (128+delta))
        diff[v0:v1, u0:u1] = 0


def sample(shape, height, pixels):
    # One-metre observations taken strictly inside an eroded footprint.
    # Higher structures get a bigger guard against parallax and eaves.
    inset = shape.buffer(-min(5, 1.25+height/100))
    if inset.is_empty or inset.area < 12:
        return None
    east, north, _, _ = shape.bounds
    lo, bottom, hi, top = inset.bounds
    yy, xx = np.mgrid[math.floor(bottom):math.ceil(top), math.floor(lo):math.ceil(hi)]
    inside = sh.contains_xy(inset, xx+.5, yy+.5)
    x, y = xx[inside], yy[inside]
    if np.any((x < -5100) | (x >= 5100) | (y < -39000) | (y >= -30000)):
        raise ValueError("Observation outside harbor grid")
    samples = pixels[y+39000, x+5100].astype(np.int32)
    tone = samples.mean(axis=1)
    good = (tone > 54) & (np.ptp(samples, axis=1) <= 68)
    if good.sum() < max(12, .75*len(tone)):
        return None
    rgb = np.median(samples[good], axis=0)
    r, g, b = [round(float(c)*scale/255) for c, scale in zip(rgb, (31, 63, 31))]
    return (r << 11) | (g << 5) | b, x[good]+.5-east, y[good]+.5-north, tone[good]


def finish(record, pixels):
    offset, height, shape, _ = record
    if (not 0 < height < 1024 or offset%2 or offset >= 1 << 23 or
            shape.geom_type != "Polygon" or not shape.is_valid):
        raise ValueError("Unreviewed LAH1 port roof")
    angle, a, b = bearing(shape)
    west, south, east, north = shape.bounds
    roundness = 4*math.pi*shape.area/shape.length**2
    if roundness > .91:
        kind = 3
        # A round cap has no preferred axis. Store mean diameter in quarters.
        angle = round(2*(east-west+north-south))
        if not 0 < angle < 1024:
            raise ValueError("Check round roof dimensions")
    elif shape.area >= 400 and height <= 260:
        pts = np.asarray(shape.exterior.coords)
        length = np.ptp(a*pts[:, 0]+b*pts[:, 1])
        width = np.ptp(a*pts[:, 1]-b*pts[:, 0])
        kind = 2 if length >= 2.4*width else 1
    else:
        kind = 0
    result = sample(shape, height, pixels)
    patches, rgb, spread = [], 0, 0
    if result is not None:
        rgb, x, y, values = result
        q20, q50, q80 = np.percentile(values, [20, 50, 80])
        spread = min(3, int((q80-q20)//14))
        if kind != 3 and len(values) >= 600:
            patches = list(sections(offset, x, y, values, q50, a, b))
    key = (offset//2 << 10) + height
    finish = (rgb << 16) | (angle << 6) | (kind << 4) | (spread << 2) | len(patches)
    return key << 32 | finish, patches


def source(records, pixels):
    roofs, panels = [], []
    for record in sorted(records, key=lambda r: r[0]):
        key, pieces = finish(record, pixels)
        roofs.append(key)
        panels.extend(pieces)
    if len(roofs) != 1749 or len(set(v >> 42 for v in roofs)) != len(roofs):
        raise ValueError("Review changed port building inventory")
    print("Unique profiles", len(roofs), "sampled", sum(bool(v & 0xffff0000) for v in roofs),
          "section count", len(panels), "families", Counter((v >> 4) & 3 for v in roofs),
          "section roofs", sum(bool(v & 3) for v in roofs))
    lines = ["namespace projector", "",
             "// Generated by tools/terrain/harbor_buildings.py. LAH1 indices and material",
             "// classes only. See tools/terrain/HARBORBUILDINGS.md for sources and limits.",
             f"const HARBOR_RING_CRC:u32=0x{wire.RING.crc:08x}"]
    for name, seq in (("HARBOR_FINISHES", roofs), ("HARBOR_SECTIONS", panels)):
        lines.append(f"const {name}:[u64;{len(seq)}]=[")
        for start in range(0, len(seq), 4):
            lines.append("    " + ",".join(f"0x{v:016x}" for v in seq[start:start+4]) + ",")
        lines.append("]")
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", type=Path)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    districts = boundaries(args.scratch, args.fetch)
    area = sh.union_all(districts)
    sh.prepare(area)
    county = list(local_roofs(wire.verified(args.maps/"la-basin-ring.bin", wire.RING), wire.RING))
    repairs = wire.verified(args.maps/"la-basin-repairs.bin", wire.NORTH)
    if any(area.contains(r[2].centroid) for r in local_roofs(repairs, wire.NORTH)):
        raise ValueError("Review additional LAP1 port records")
    rows = [r for r in county if area.contains(r[2].centroid)]
    if args.audit:
        audit(districts, county, list(osm_buildings(args.scratch/"buildings.json")))
    text = source(rows, observations(args.scratch, args.fetch))
    if args.write:
        args.write.write_text(text)
    elif text != (Path(__file__).resolve().parents[2]/"src/harborfinishes.blood").read_text():
        raise ValueError("Port roof finishes do not match the pinned observations")


if __name__ == "__main__":
    main()
