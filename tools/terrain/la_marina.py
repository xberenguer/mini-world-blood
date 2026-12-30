#!/usr/bin/env python3
"""Prepare Marina del Rey from pinned public inputs. See docs/la/MARINADELREY.md.

The raw photos, returns and source geometry stay outside the repository.
The renderer needs only a pair of words per fitted hull and per track knot.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import laspy
import numpy as np
import shapely as sh
from PIL import Image
from pyproj import Transformer
from scipy import ndimage
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon, box
from shapely.ops import linemerge, unary_union

from la_coast import DIGEST, coords, feature, geometry

PHOTO = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
EPT = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/"
PHOTO_SHA = "15e495eed9bf3d592c35f567d15f3b06926ff7f6f5866ada685c28a2f072f989"
EPT_SHA = "191c6f88cb080fae59863aeca00f9da6805e8547ba76c5e43eb8833d0ffc7bbb"
INVENTORY_SHA = "ee70235636f6c85b7a51a44fc59b02cfeb24d60a7a7499ea70de84893bae62f5"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def cached(path, url, fetch):
    if not path.exists() and fetch:
        with urlopen(Request(url, headers={"User-Agent": "MiniWorldBlood/0.1"}), timeout=90) as response:
            raw = response.read(35000000)
        if len(raw) == 35000000:
            raise ValueError("Oversized survey response")
        path.write_bytes(raw)
    return path.read_bytes()


def photo(cache, fetch):
    # Match the source mosaic order in tools/la_basin_inputs.txt.
    tiles = [16250,16251,16252,16253,16254,16255,16256,16257,17478,17492,17493,17494,17495]
    rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": tiles}
    q = dict(bbox="365200,3759414,367000,3761394", bboxSR=32611, imageSR=32611,
             size="3000,3300", format="png24", bandIds="0,1,2",
             mosaicRule=json.dumps(rule, separators=(",", ":")),
             interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
    raw = cached(cache / "basin.png", PHOTO + "?" + urlencode(q), fetch)
    if digest(raw) != PHOTO_SHA:
        raise ValueError("Changed NAIP image. Review the source and refit before accepting.")
    return np.asarray(Image.open(io.BytesIO(raw)))


def returns(cache, basin, fetch):
    """Use a bounded 3DEP sample through EPT depth 10, some 4.7M returns."""
    raw = cached(cache / "ept.json", EPT + "ept.json", fetch)
    if digest(raw) != EPT_SHA:
        raise ValueError("Changed 3DEP metadata")
    (cache / "ept").mkdir(exist_ok=True)
    bounds = json.loads(raw)["bounds"]
    conv = Transformer.from_crs(32611, 3857, always_xy=True)
    inv = Transformer.from_crs(3857, 32611, always_xy=True)
    a = (*conv.transform(365200, 3759414), -12)
    b = (*conv.transform(367000, 3761394), 57)

    def hierarchy(key):
        name = key + ".json"
        raw = cached(cache / "ept" / name, EPT + "ept-hierarchy/" + name, fetch)
        for node, count in json.loads(raw).items():
            depth, *indices = map(int, node.split("-"))
            step = (bounds[3] - bounds[0]) / 2**depth
            if depth > 10 or any(bounds[j]+(i+1)*step < a[j] or bounds[j]+i*step > b[j]
                                 for j, i in enumerate(indices)):
                continue
            if count == -1:
                yield from hierarchy(node)
            else:
                yield node, count

    inventory = {}
    points = []
    sh.prepare(basin)
    for node, count in hierarchy("0-0-0-0"):
        name = node + ".laz"
        raw = cached(cache / "ept" / name, EPT + "ept-data/" + name, fetch)
        las = laspy.read(io.BytesIO(raw))
        inventory[node] = [count, digest(raw)]
        x, y, z = map(np.asarray, (las.x, las.y, las.z))
        sel = ((x >= a[0]) & (x <= b[0]) & (y >= a[1]) & (y <= b[1]) & (z > 4.5) & (z < 48)
               & ~np.isin(np.asarray(las.classification), [7,18]))
        u, v = inv.transform(x[sel], y[sel])
        q = np.array([u-385288, v-3768814, z[sel]], dtype=np.float32)
        points.append(q[:, sh.contains_xy(basin, q[0], q[1])])
    if digest(json.dumps(inventory, sort_keys=True).encode()) != INVENTORY_SHA:
        raise ValueError("Changed 3DEP acquisition or coverage")
    x, y, z = np.hstack(points)
    return x, y, z, cKDTree(np.column_stack((x, y)))


def water(path):
    rows = sorted(json.loads(path.read_text())["elements"], key=lambda r: (r["type"], r["id"]))
    raw = json.dumps(rows, separators=(",", ":"), sort_keys=True).encode()
    if digest(raw) != DIGEST:
        raise ValueError("Use the dated LA coast query")
    lines = linemerge([LineString(coords(r)) for r in rows if feature(r) == "coastline"])
    main, *islands = sorted(lines.geoms, key=lambda p: -p.length)
    sea = Polygon([*main.coords, (2000,-51000), (-76000,-51000), (-76000,5000)])
    sea = sh.make_valid(sea).difference(unary_union([Polygon(i) for i in islands]))
    basin = next(geometry(r) for r in rows if r["id"] == 27624580)
    window = box(-21190, -11100, -18160, -7400)
    piers, rocks = [], []
    for row in rows:
        kind = feature(row)
        if kind not in ("pier", "breakwater", "groyne", "seawall"):
            continue
        g = geometry(row)
        if not g.intersects(window):
            continue
        if not g.area:
            g = g.buffer(1.2 if kind == "pier" else 5.5, quad_segs=1, cap_style="square", join_style="bevel")
        (piers if kind == "pier" else rocks).append(g)
    docks = unary_union(piers)
    wet = sea.union(basin).simplify(0.68).difference(unary_union([docks, unary_union(rocks)]))
    return basin, wet, docks


def detect(rgb, basin, wet, lidar):
    """Find separate bright deck silhouettes, excluding the dock timber."""
    image = rgb.mean(axis=2)
    valid = wet.intersection(basin).buffer(-.22, quad_segs=2)
    sh.prepare(valid)
    row, col = np.nonzero((image > 85) & (rgb.min(axis=2) > 42))
    mask = np.zeros(image.shape, bool)
    mask[row, col] = sh.contains_xy(valid, -20088+.6*(col+.5), -7420-.6*(row+.5))
    for threshold in (203,194,216,176,145,188,224,157):
        labels, _ = ndimage.label(mask & (image > threshold), np.ones((3,3), int))
        for i, (rows, cols) in enumerate(ndimage.find_objects(labels)):
            m = labels[rows, cols] == i+1
            if not (14 <= m.sum() <= 900 and max(m.shape) >= 8):
                continue
            r, c = np.nonzero(m)
            v = np.column_stack((-20088+.6*(c+cols.start+.5), -7420-.6*(r+rows.start+.5)))
            center = v.mean(axis=0)
            _, axes = np.linalg.eigh(np.cov(v.T))
            d, s = axes[:,1], axes[:,0]
            u, w = (v-center) @ d, (v-center) @ s
            lo, hi = np.percentile(u, [2,98])
            left, right = np.percentile(w, [5,95])
            length, beam = hi-lo+.85, right-left+.65
            density = len(r)*.36/(length*beam)
            if not (4.9 <= length <= 38 and 1.55 <= beam <= 8.7 and 1.85 <= length/beam <= 5.7
                    and .54 <= density < 1.5):
                continue
            center += (lo+hi)*.5*d + (left+right)*.5*s
            # The tapered end is the likely bow.
            if np.ptp(w[u < lo+.26*length]) < np.ptp(w[u > hi-.26*length]):
                d = -d
            x, y, z, tree = lidar
            ids = tree.query_ball_point(center, min(length*.38, 5.75))
            mast = 0
            if ids:
                pts = np.column_stack((x[ids], y[ids])) - center
                heights = z[ids][(abs(pts @ d) < length*.32) & (abs(pts @ s) < beam*.45+.30)]
                if len(heights) >= 2 and max(5.8,length*.7) < heights.max() < length*2.4+1:
                    mast = float(heights.max())
            value = image[rows, cols][m].mean()
            # Broad low-threshold returns often bridge several parallel
            # dayboats or a run of dock fingers. Prefer separate detections.
            if length > 14 and value < 202 and not mast:
                continue
            if beam > 5.4 and length/beam < 2.8 and density < .90 and not mast:
                continue
            if mast or value >= 184:
                yield (*center, math.atan2(d[1], d[0]), length, beam, mast, value, density)


def footprint(x, y, angle, length, beam):
    axis = np.array([math.cos(angle), math.sin(angle)])
    side = axis[::-1]*[-1,1]
    return Polygon([(x,y) + axis*(u*length) + side*(w*beam)
                    for u,w in [(-.5,.41),(-.18,.5),(.22,.44),(.5,0),(.22,-.44),(-.18,-.5),(-.5,-.41)]])


def fitted(records, wet, docks):
    # Quantize before validating the complete footprint. The clearance
    # allows for coast simplification and the final eighth-metre rounding.
    valid = wet.buffer(-.48, quad_segs=2)
    near = docks.buffer(8, quad_segs=2)
    sh.prepare(valid)
    sh.prepare(near)
    for x,y,angle,length,beam,mast,value,density in records:
        x = round(x*8)/8
        y = round(y*8)/8
        angle = round(angle/math.tau*256)%256*math.tau/256
        if not sh.contains_xy(near, x, y):
            continue
        # Allow up to one subpixel registration correction, never a new slip.
        for u,v in [(0,0),(-.5,0),(.5,0),(0,-.5),(0,.5)]:
            e = x + round((math.cos(angle)*u-math.sin(angle)*v)*8)/8
            n = y + round((math.sin(angle)*u+math.cos(angle)*v)*8)/8
            for scale in (1,.91,.82,.73):
                a = round(length*(.65+.35*scale)*10)/10
                b = round(min(length*.37,beam)*scale*10)/10
                if a < 4.7 or b < 1.5:
                    continue
                g = footprint(e,n,angle,a,b)
                if valid.contains(g):
                    score = -int(u != 0 or v != 0) + 6*(mast>0) + 8*scale + min(12,a)/2 - abs(2.8-a/b) + min(.95,density)*5
                    yield (e,n,angle,a,b,mast,value,g,score)
                    break
            else:
                continue
            break


def unique(pool):
    tree = sh.STRtree([p[-2] for p in pool])
    used = set()
    # Greedy nonmaximum suppression favours intact signatures and rigging.
    for i, p in sorted(enumerate(pool), key=lambda pair: -pair[1][-1]):
        if i not in used:
            used.update(tree.query(p[-2].buffer(.48, quad_segs=2), predicate="intersects"))
            yield p



# Modelled centre lines in metres, keeping the sail-only channel between
# the two power lanes. The dated parade uses a separate inner circuit.
MOTOR = [
    (-19148,-7988),(-19156,-8180),(-19154,-8910),(-19275,-9285),(-19550,-9454),
    (-20155,-9786),(-20323,-9880),(-20407,-9870),(-20436,-9710),(-20545,-9440),
    (-20980,-9310),(-21640,-9580),(-21830,-10540),(-21160,-11370),(-20350,-11340),
    (-20032,-10920),(-20110,-10300),(-20262,-10130),(-20262,-10043),(-20140,-9970),
    (-19950,-9860),(-19550,-9624),(-19250,-9441),(-19047,-9280),(-19000,-9010),
    (-19010,-8110),(-19010,-7988),(-19030,-7939),(-19079,-7919),(-19128,-7939),
]
SAIL = [
    (-19095,-8100),(-19093,-8180),(-19090,-8900),(-19210,-9314),(-19550,-9510),
    (-20155,-9850),(-20332,-9950),(-20444,-9931),(-20525,-9720),(-20623,-9600),
    (-20900,-9550),(-21380,-9810),(-21510,-10310),(-21040,-11000),(-20530,-10970),
    (-20342,-10794),(-20188,-10378),(-20187,-10286),(-20328,-10120),(-20305,-10014),
    (-20174,-9920),(-19960,-9800),(-19550,-9570),(-19218,-9350),(-19108,-9229),
    (-19050,-8960),(-19050,-8190),(-19047,-8100),(-19054,-8083),(-19071,-8076),
    (-19088,-8083),
]
HOLIDAY = [
    (-19148,-7988),(-19151,-8130),(-19158,-8880),(-19260,-9280),(-19538,-9444),
    (-19710,-9540),(-19738,-9660),(-19624,-9665),(-19459,-9562),(-19250,-9441),
    (-19047,-9280),(-19000,-9010),(-19010,-8110),(-19010,-7988),(-19030,-7939),
    (-19079,-7919),(-19128,-7939),
]


def circuit(pts):
    a = np.array(pts+[pts[0]])
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))))
    curve = CubicSpline(s, a, bc_type="periodic")
    line = LineString(curve(np.linspace(0, s[-1], round(s[-1]/2)))).simplify(.29)
    return LineString(np.round(line.coords, 1))


def table(name, pairs):
    a = list(pairs)
    rows = [f"const MARINA_{name}:[(u32,u32);{len(a)}]=["]
    items = [f"(0x{x:08x},0x{y:08x})," for x,y in a]
    rows += ["    "+"".join(items[i:i+4]) for i in range(0,len(items),4)]
    return "\n".join(rows+["]"])


def roof(rgb, x, y, angle, length, beam):
    # Reduce the dark middle-deck sample to one of four canvas classes.
    # Omit the extremes so a single shadow or glint cannot set the color.
    u, w = np.meshgrid(np.linspace(-.31,.14,11), np.linspace(-.26,.26,7))
    col = (x+20088+math.cos(angle)*u*length-math.sin(angle)*w*beam)/.6
    row = (-7420-y-math.sin(angle)*u*length-math.cos(angle)*w*beam)/.6
    patch = rgb[row.astype(int),col.astype(int)].reshape(-1,3)
    samples = patch[np.argsort(patch.mean(axis=1),kind="stable")[6:26]]
    r, g, b = samples.mean(axis=0)
    if b-r > 19:
        return 1
    if r-b > 12:
        return 2
    return 3 if r+g+b < 485 else 0


def pack_hulls(boats, rgb):
    for x,y,angle,length,beam,mast,value,*_ in sorted(boats, key=lambda p: -.186376*p[0]-.195327*p[1]):
        e, n = round((x+20100)*8), round((y+9400)*8)
        theta, l, b, h = round(angle*256/math.tau), round(length*10), round(beam*10), round(mast*5)
        shade = int(np.clip(round((value-191)/15),0,3))
        tone = 4*roof(rgb,x,y,angle,length,beam) + shade
        assert 0 <= e < 16384 and 0 <= n < 16384
        assert 0 <= theta < 256 and 0 < l < 512 and 0 < b < 128 and 0 <= h < 256
        yield (tone<<28) | (e<<14) | n, (theta<<24) | (l<<15) | (b<<8) | h


def pack_path(line):
    length = 0
    last = None
    for x,y in line.coords:
        if last:
            length += math.hypot(x-last[0], y-last[1])
        last = (x,y)
        e, n = round((x+22000)*10), round((y+11700)*10)
        assert 0 <= e < 65536 and 0 <= n < 65536
        yield (e<<16) | n, round(length*10)


def prepare(coast, cache, fetch):
    basin, wet, docks = water(coast)
    rgb = photo(cache, fetch)
    lidar = returns(cache, basin, fetch)
    pool = list(fitted(detect(rgb,basin,wet,lidar),wet,docks))
    boats = list(unique(pool))
    shapes = [p[-2] for p in boats]
    tree = sh.STRtree(shapes)
    assert all(len(tree.query(g, predicate="dwithin", distance=.4)) == 1 for g in shapes)
    print("Detections", len(pool), "hulls", len(boats), "tall returns", sum(bool(p[5]) for p in boats))
    print("Size percentiles", np.percentile([[p[3],p[4]] for p in boats],[10,50,90],axis=0))
    paths = [circuit(a) for a in (MOTOR,SAIL,HOLIDAY)]
    gap = paths[0].distance(paths[1])
    assert gap > 26
    print("Power/sail separation", round(gap,2))
    parts = ["""namespace projector

// Generated with tools/terrain/la_marina.py. See docs/la/MARINADELREY.md.
// © OpenStreetMap contributors (ODbL 1.0), USDA NAIP and USGS 3DEP.
// Hull pairs store canvas/shade and two 1/8 m offsets in 4/14/14 bits, then
// direction, length dm, beam dm and rig in 20 cm in 8/9/7/8 bits.
"""+table("HULLS", pack_hulls(boats, rgb))]
    for name, line in zip(("MOTOR","SAIL","HOLIDAY"), paths):
        clearance = min(line.distance(wet.boundary), line.distance(shapes[tree.nearest(line)]))
        print(name, len(line.coords), "knots, length", round(line.length,1), "clearance", round(clearance,2))
        assert line.is_simple and line.is_ring and wet.contains(line) and clearance > 27
        parts.append("// East and north offsets in dm, then distance along the course in dm.\n"
                     + table(name, pack_path(line)))
    return "\n\n".join(parts)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coast", type=Path, help="Saved la_coast.osmql response")
    parser.add_argument("cache", type=Path, help="Local data directory outside Git")
    parser.add_argument("--fetch", action="store_true", help="Download missing NAIP and EPT inputs")
    parser.add_argument("--out", type=Path, help="Write regenerated Blood source instead of comparing")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    raw = prepare(args.coast, args.cache, args.fetch).encode()
    if args.out:
        args.out.write_bytes(raw)
    elif raw != (Path(__file__).resolve().parents[2] / "src/lamarinadata.blood").read_bytes():
        raise SystemExit("Marina geometry differs")
    print("Marina geometry sha256", digest(raw))


if __name__ == "__main__":
    main()
