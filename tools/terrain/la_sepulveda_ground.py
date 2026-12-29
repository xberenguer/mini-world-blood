"""Recover local ground around the Sepulveda replay. See docs/la/SEPULVEDAGROUND.md."""
from hashlib import sha256
import argparse
import json
import math
import re
from pathlib import Path
import struct

import laspy
import numpy as np
from PIL import Image
from pyproj import Transformer
import scipy.ndimage as nd
from scipy.spatial import cKDTree
from scipy.stats import binned_statistic_2d
import shapely as sh
from shapely.affinity import scale, translate

if __package__:
    from . import check_la_basin_color as roofs
else:
    import check_la_basin_color as roofs

ORIGIN = np.array([364807., 3781071.])
LIMIT = sh.box(-215., -215., 215., 215.)
BOUNDARY = sh.box(-224., -224., 224., 224.)
BBOX = "364557,3780821,365057,3781321"
LIGHT = "https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0"
WALKS = "https://services5.arcgis.com/7nsPwEMP38bSkCjy/arcgis/rest/services/Sidewalks_Mapped_Areas/FeatureServer"
COUNTY = "https://image.gis.lacounty.gov/image/rest/services/LARIAC"
CLOUD = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept-data/"
PROJECT = Transformer.from_crs(4326, 32611, always_xy=True)
UTM = Transformer.from_crs(3857, 32611, always_xy=True)
HERE = Path(__file__).resolve().parent


def sources(keys):
    for name, part, count in [("cover", "6/LANDCOVER_2020", 2000), ("canopy", "7/TREE_CANOPY_2024", 500)]:
        yield f"{name}.tif", (f"{COUNTY}{part}/ImageServer/exportImage?bbox={BBOX}&bboxSR=32611&imageSR=32611"
                               f"&size={count},{count}&format=tiff&interpolation=RSP_NearestNeighbor&pixelType=U8&f=image")
    for i in [2, 3, 4, 5, 6, 7]:
        url = LIGHT if i == 7 else f"{WALKS}/{i}"
        extra = ",STATUS,POSTDESC,LAMPA,LAMPB" if i == 7 else ""
        name = "light.json" if i == 7 else f"sw-{i}.json"
        yield name, (f"{url}/query?f=json&geometry={BBOX}&geometryType=esriGeometryEnvelope&inSR=32611"
                     f"&outSR=32611&outFields=OBJECTID{extra}&geometryPrecision={3 if i==7 else 2}"
                     "&spatialRel=esriSpatialRelIntersects&orderByFields=OBJECTID")
    for key in sorted(keys):
        yield key+".laz", CLOUD+key+".laz"


def digest(data):
    if isinstance(data, bytes):
        return sha256(data).hexdigest()
    return digest(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def regions(features):
    return sh.union_all(features).buffer(0)


def structures(root):
    shapes = []
    for edition, name in [(roofs.wire.CORE, "buildings"), (roofs.wire.NORTH, "repairs")]:
        data = (root/f"la-basin-{name}.bin").read_bytes()
        require(digest(data) == edition.sha256, f"changed {name}")
        west, south = edition.extent[:2]
        cols = edition.header()[10]
        if edition.sparse:
            entries = ((struct.unpack_from("<I", data, p)[0], p+4)
                       for p in range(64, 64+edition.populated*20, 20))
        else:
            x, y = ((ORIGIN-[west, south])//250).astype(int)
            entries = [(k, 64+16*k) for j in range(y-4, y+5) for k in range(j*cols+x-4, j*cols+x+5)]
        for tile, at in entries:
            x, y = west+250*(tile % cols), south+250*(tile//cols)
            if np.max(np.abs(ORIGIN-[x, y])) > 1080:
                continue
            for shape, *_ in roofs.records(data, at, x, y, False):
                local = translate(scale(shape, .5, .5, origin=(0, 0)), *(-ORIGIN))
                if local.intersects(BOUNDARY):
                    shapes.append(local)
    print(len(shapes), "building exclusions")
    return regions(shapes)


def roadways(root):
    raw = (root/"la-regional-roads.bin").read_bytes()
    require(digest(raw) == "1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7", "check LRS1")
    result = []
    for j in range(768):
        xyz = [320000+(j%32)*4000, 3712000+(j//32)*4000]-ORIGIN
        if not sh.box(*xyz, *(xyz+4000)).intersects(BOUNDARY):
            continue
        for kind, width in enumerate([11., 11., 9., 6., 7., 6.]):
            start, end = struct.unpack_from("<II", raw, 64+4*(6*j+kind))
            for i in range(start, end):
                word = int.from_bytes(raw[18500+6*i:18506+6*i], "little")
                e, n, x, y = [2*((word >> (11*r)) & 2047) for r in range(4)]
                line = sh.LineString(([e, n]+xyz, [x, y]+xyz))
                if line.distance(BOUNDARY) < width:
                    result.append(line.buffer(width))
    return regions(result)


def load_geo(data):
    # City polygon rings can have a common edge or internal gaps.
    layers = {}
    for i in range(2, 7):
        features = data[f"sw-{i}.json"]
        shapes = []
        for feature in features:
            rings = feature["geometry"]["rings"]
            body = sh.build_area(sh.MultiLineString([np.array(p)-ORIGIN for p in rings]))
            shapes.append(body.intersection(LIMIT))
        layers[i] = regions(shapes)
    lines = []
    for way in data['ways.json']:
        points = [PROJECT.transform(a["lon"], a["lat"])-ORIGIN for a in way["geometry"]]
        if way["tags"].get("waterway") == "river":
            stream = sh.LineString(points)
        kind = way["tags"].get("highway")
        if kind not in ("footway", "path", "steps", "cycleway", "service"):
            continue
        if way["tags"].get('bridge') == "yes" or way["tags"].get('tunnel') == "yes":
            continue
        subtype = way["tags"].get("service", kind)
        style = {"service": 0, "parking_aisle": 1, "alley": 2, "emergency_access": 3,
                 "footway": 4, "cycleway": 5, "steps": 4, "path": 4}.get(subtype)
        if style is None:
            continue
        if way["tags"].get("surface") in ("dirt", "unpaved", "ground"):
            style = 3 if style <= 3 else 6
        shape = sh.LineString(points).intersection(LIMIT)
        if not shape.is_empty:
            lines.append((style, way["id"], shape))
    return layers, lines, stream


def cloud(raw, pins):
    out = []
    for key, value in sorted(pins.items()):
        path = raw/(key+".laz")
        require(digest(path.read_bytes()) == value, "B23 input changed "+key)
        las = laspy.read(path, laz_backend=laspy.LazBackend.Lazrs)
        z = np.asarray(las.z)
        take = (z >= 190) & (z <= 245)
        e, n = UTM.transform(np.asarray(las.x)[take], np.asarray(las.y)[take])
        q = np.c_[e-ORIGIN[0], n-ORIGIN[1], z[take], np.asarray(las.classification)[take],
                  np.asarray(las.intensity)[take]]
        out.append(q[(np.abs(q[:, :2]) <= 225).all(axis=1)])
    return np.concatenate(out).astype(np.float32)


def model(a):
    bare = a[a[:, 3] == 2]
    high = a[a[:, 3] == 1]
    tree = cKDTree(bare[:, :2])
    distance, index = tree.query(high[:, :2], k=5)
    height = high[:, 2]-np.median(bare[index, 2], axis=1)
    keep = (distance[:, -1] < 8.) & (height > .40)
    return bare, np.c_[high[keep, :2], height[keep]]


def materials(cover, canopy, bare):
    # Land-cover classes are votes over 4x4 quarter-metre cells. Only
    # returns classified as ground contribute to the paving brightness.
    z = cover[104:1896, 104:1896].reshape(448, 4, 448, 4)
    def votes(codes):
        return np.isin(z, codes).sum(axis=(1, 3))
    brush = votes([1, 2, 7])
    grass = votes([3])
    soil = votes([4])
    water = votes([6])
    hits = votes([5])
    grid = np.arange(-224, 225)
    intensity = binned_statistic_2d(bare[:, 0], bare[:, 1], bare[:, 4],
                                    statistic='median', bins=(grid, grid))[0].T[::-1]
    def spread(x):
        return nd.gaussian_filter(x, 1.4)
    weight = spread(np.isfinite(intensity).astype(float))
    avg = spread(np.nan_to_num(intensity))/np.maximum(1e-6, weight)
    paved = np.digitize(avg, [22500, 26500, 29500, 32500, 35500, 39000, 43000, 47500, 50000])+6
    out = np.where(weight > .11, paved, 11)
    out[(soil >= 8) & (hits < 9)] = 5
    out[(grass >= 6) & (hits < 9)] = 3
    out[(grass >= 12) & (brush < 3)] = 4
    out[(brush >= 5) & (hits < 9)] = 2
    out[(brush >= 6) & (canopy[26:-26, 26:-26] == 1)] = 1
    out[water >= 7] = 0
    return out.astype("u1")


def crowns(canopy, tops, exclusion, stream):
    y, x = np.floor(225-tops[:, 1]).astype(int), np.floor(225+tops[:, 0]).astype(int)
    layer = np.zeros((450, 450), dtype="f")
    np.maximum.at(layer, (y.clip(0,449), x.clip(0,449)), tops[:, 2])
    layer *= (canopy[25:-25, 25:-25] == 1)
    mask = layer > 2.4
    density = nd.gaussian_filter(np.clip(layer, 0, 21), 1.35)
    cells = (density > 1.9) & (density == nd.maximum_filter(density, 7)) & mask
    centres = []
    for j, i in np.column_stack(np.where(cells)):
        east, north = i-224.5, 224.5-j
        if max(abs(east), abs(north)) > 207:
            continue
        p = sh.Point(east, north)
        if p.distance(exclusion) < 1. or p.distance(stream) < 41:
            continue
        samples = layer[j-4:j+5, i-4:i+5][mask[j-4:j+5, i-4:i+5]]
        if len(samples) < 13:
            continue
        height = np.percentile(samples, 87)
        if not 3.1 <= height <= 25.4:
            continue
        radius = min(5.1, math.sqrt(len(samples)/np.pi))
        centres.append((int(east*100), int(north*100), round(10*height), round(radius*10)))
    return sorted(centres, key=lambda t: -.186376*t[0]-.195327*t[1])


def local_car_rows(ways, tops, blocked):
    # The public map has four transverse parking aisles in this lot.
    # Look for a separate oblong cluster perpendicular to an aisle, on
    # either side. Do not populate a space from regular spacing alone.
    from scipy.signal import find_peaks
    spots = []
    key = {w['id']: w for w in ways}
    front, rear = -.186376, -.195327
    for number in [724303362, 1185532043, 1185532044, 1185532045]:
        way = key[number]
        knots = [PROJECT.transform(a["lon"], a["lat"])-ORIGIN for a in way["geometry"]]
        a, b = max(zip(knots[:-1], knots[1:]), key=lambda q: q[1][0]-q[0][0])
        distance = np.linalg.norm(b-a)
        require(41 < distance < 43, "transverse aisle changed")
        unit = (b-a)/distance
        normal = np.array([-unit[1], unit[0]])
        close = tops[(np.abs(tops[:, :2]-(a+b)/2) <= [24,11]).all(axis=1)]
        u = (close[:, :2]-a) @ unit
        v = (close[:, :2]-a) @ normal
        for sign in [-1, 1]:
            window = (v*sign >= 2.7) & (v*sign <= 7.55)
            vehicle = window & (close[:, 2] >= .7) & (close[:, 2] <= 2.3)
            edges = np.arange(3., distance-2.9, .15)
            support = nd.gaussian_filter1d(np.histogram(u[vehicle], edges)[0].astype(float), 2.0)
            peaks, _ = find_peaks(support, prominence=1.5, distance=16)
            for x in edges[peaks]+.075:
                footprint = np.abs(u-x) < 1.22
                mask = vehicle & footprint
                if mask.sum() < 23 or np.count_nonzero(window & footprint & (close[:,2] > 2.5)) > 3:
                    continue
                left, right = np.percentile(u[mask], [3, 97])
                low, high = np.percentile(v[mask]*sign, [2, 98])
                width, length = right-left, high-low
                h = np.percentile(close[mask, 2], 92)
                if not (1.08 <= width <= 2.25 and 2.60 <= length <= 4.88 and 1.08 <= h <= 2.15):
                    continue
                col = (left+right)*.5
                row = np.clip((low+high)*.5, 4.9, 5.6)
                e, n = a+col*unit+sign*row*normal
                if blocked.distance(sh.Point(e,n)) < 2.9:
                    continue
                de, dn = -sign*normal
                spots.append((round(100*e), round(100*n), round(10000*de), round(10000*dn),
                              round(10*np.clip(length+.6, 4.1, 5.0)), round(10*np.clip(width+.24,1.7,2.0)),
                              round(10*np.clip(h+.04,1.35,2.05))))
    spots.sort(key=lambda t: front*t[0]+rear*t[1])
    # Keep the measured gaps between closely spaced candidate centres.
    unique = []
    for site in spots:
        if all(math.dist(site[:2], p[:2]) > 240 for p in unique):
            unique.append(site)
    return unique


def mesh(shape, kind):
    parts = sh.get_parts(sh.constrained_delaunay_triangles(shape.simplify(.045)))
    rows = []
    for tri in parts:
        if tri.area < .006:
            continue
        p = np.rint(np.array(tri.exterior.coords)[:3]*100).astype(int)
        j = min(range(3), key=lambda k: tuple(p[k]))
        rows.append((kind, *np.roll(p, -j, axis=0).ravel()))
    return sorted(rows)


def grouped(mapdata, shapes, lines, stream, buildings, streets):
    # The concrete channel, its bridge and all public through roads load
    # above this layer. The existing painted footbridge stays untouched.
    river = stream.buffer(9.)
    forbidden = river.union(buildings.buffer(.25))
    hard = forbidden.union(streets)
    # Buffer whole polylines. Triangulate the union so translucent
    # pavement gets a single coat even at short chords and corners.
    widths = [2.85, 2.10, 2.30, 1.74, .83, 1.45, .85]
    asphalt = [[] for _ in widths]
    links = 0
    for kind, _, path in sorted(lines, key=lambda q: (q[0], q[1])):
        forbid = forbidden
        if kind >= 4:
            forbid = forbid.union(shapes[6].buffer(.65))
        half = widths[kind]
        free = path.difference(forbid.buffer(half+.05))
        for part in sh.get_parts(free.simplify(.08)):
            if not isinstance(part, sh.LineString) or part.length < 2.:
                continue
            links += len(part.coords)-1
            asphalt[kind].append(part.buffer(half, quad_segs=2))
    links_mesh = []
    triangles = []
    claimed = sh.Polygon()
    for kind, areas in enumerate(asphalt):
        outline = regions(areas).difference(forbidden).difference(claimed)
        links_mesh.extend(mesh(outline, kind))
        claimed = claimed.union(outline)
    for cls in [5, 2, 6, 4, 3]:
        shape = shapes[cls].difference(forbidden)
        triangles.extend(mesh(shape, cls))
    print("eligible links", links)
    lamps = []
    for f in mapdata["light.json"]:
        a = f["attributes"]
        if a["STATUS"] != "AsBuilt" or a["POSTDESC"] == "Soffit":
            continue
        m = re.fullmatch(r"(\d+)W LED", a["LAMPA"])
        p = np.array([f["geometry"]["x"], f["geometry"]["y"]])-ORIGIN
        if not m or (np.abs(p) > 206).any() or sh.Point(p).distance(forbidden) < .5:
            continue
        lamps.append((*np.rint(p*100).astype(int), int(m.group(1))))
    print("survey", len(triangles), "triangles",len(links_mesh), "access triangles",len(lamps),"LED")
    return triangles, links_mesh, lamps, hard


def pack(m, t, a, l, c, spots):
    material = m.ravel()
    layers = [(material[::2] | material[1::2]<<4).tobytes()]
    for fmt, rows in [("<Bx6h", t), ("<Bx6h", a), ("<hhBx", l), ("<hhBB", c), ("<hhhhBBBx", spots)]:
        layers.append(b"".join(struct.pack(fmt, *r) for r in rows))
    body = b"".join(layers)
    header = struct.pack("<4s15I", b"SPG1", 64+len(body), 32611, *ORIGIN.astype(int), 448, 100,
                         len(t), len(a), len(l), len(c), len(spots), 20240205, 20231015, 2020, 1)
    print(len(body)+64, "bytes", digest(header+body))
    return header+body


RELEASE = 'b4143b19fa7360219ac4dd3abda450028731b550626fef75f249fe9d706fd899'


def read_inputs(folder, hashes):
    result = {}
    for name, expected in hashes.items():
        file = folder/name
        if name.endswith(".laz"):
            continue
        if name.endswith(".json"):
            obj = json.loads(file.read_bytes())
            if name == "ways.json":
                rows = obj["elements"]
            else:
                require(not obj.get("exceededTransferLimit") and obj["spatialReference"]["wkid"] == 32611,
                        f"truncated or unprojected {name}")
                rows = obj["features"]
            require(digest(rows) == expected, f"vector input changed {name}")
            result[name] = rows
        else:
            with Image.open(file) as image:
                size = 2000 if name == "cover.tif" else 500
                require(image.size == (size, size) and image.mode == "L" and
                        tuple(image.tag_v2.get(33922))[3:5] == (364557, 3781321) and
                        tuple(image.tag_v2.get(33550))[:2] == (500/size, 500/size),
                        f"bad sample grid {name}")
                pixels = np.array(image)
            require(digest(pixels.tobytes()) == expected, f"classification changed {name}")
            result[name] = pixels
    return result


def build(folder, atlas, hashes, keys):
    data = read_inputs(folder, hashes)
    layers, lines, stream = load_geo(data)
    buildings, streets = structures(atlas), roadways(atlas)
    t, a, lamps, hard = grouped(data, layers, lines, stream, buildings, streets)
    samples = cloud(folder, keys)
    print(len(samples), "local lidar returns")
    bare, tops = model(samples)
    materials_grid = materials(data["cover.tif"], data["canopy.tif"], bare)
    canopy = crowns(data["canopy.tif"], tops, hard, stream)
    spots = local_car_rows(data['ways.json'], tops, hard)
    print(len(canopy), "crown clusters", len(spots), "parked candidates")
    body = pack(materials_grid, t, a, lamps, canopy, spots)
    verify(body, buildings, streets, stream)
    return body


def verify(data, buildings=None, streets=None, stream=None):
    expected = (b"SPG1", 124248, 32611, 364807, 3781071, 448, 100,
                1071, 504, 26, 153, 59, 20240205, 20231015, 2020, 1)
    require(len(data) == 124248 and struct.unpack_from("<4s15I", data) == expected, "invalid SPG1 header")
    start = 64+448*224
    def rows(fmt, size):
        nonlocal start
        end = start+size*struct.calcsize(fmt)
        chunk = list(struct.iter_unpack(fmt, data[start:end]))
        start = end
        return chunk
    triangles = rows("<Bx6h", 1071)
    links = rows("<Bx6h", 504)
    for i, (kind, *values) in enumerate(triangles+links):
        require((2 if i < len(triangles) else 0) <= kind <= 6, "uncatalogued ground material")
        require(max(map(abs, values)) <= 22400, "outside confirmed patch")
    poles = rows("<hhBx", 26)
    trees = rows("<hhBB", 153)
    cars = rows("<hhhhBBBx", 59)
    require(start == len(data), "unexpected trailing data")
    frame = np.array([[.277079, -.267761], [-.186376, -.195327]])*12
    for name, samples in [("poles", poles), ("trees", trees), ("cars", cars)]:
        xy = np.array(samples)[:, :2]/100
        screen = np.abs(xy @ frame.T)
        count = ((screen[:, 0] < 640) & (screen[:, 1] < 416)).sum()
        print(name, count, "in the 12x frame")
        require(np.max(np.abs(xy)) <= 207, "offsite placement")
    require(len(cKDTree(np.array(cars)[:, :2]).query_pairs(240)) == 0, "overlapping parked candidates")
    if buildings is not None:
        hazard = buildings.union(streets)
        for x, y, *_ in trees:
            p = sh.Point(x/100, y/100)
            require(p.distance(hazard) >= 1. and p.distance(stream) >= 41., "duplicate or misplaced foliage")
        for x, y, de, dn, length, width, h in cars:
            direction = np.array([de, dn])*.0001
            centre = np.array([x, y])*.01
            across = np.array([dn, -de])*.0001
            outline = sh.Polygon([centre+u*length*.05*direction+v*width*.05*across
                                  for u, v in [(-1,-1), (1,-1), (1,1), (-1,1)]])
            require(not hazard.intersects(outline) and outline.distance(stream) > 10.,
                    "parked footprint conflicts with a building, road or water")
        faces = [sh.Polygon(np.array(row[1:]).reshape(3, 2)*.01) for row in links]
        require(max(p.intersection(buildings).area for p in faces) < .01,
                "access pavement intersects a building")
    require(digest(data) == RELEASE and roofs.wire.crc32c(data) == 0x52123456,
            f"SPG1 mismatch: {digest(data)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sources", action="store_true")
    mode.add_argument("--build", nargs=3, type=Path, metavar=("SURVEY", "ATLAS", "OUTPUT"))
    mode.add_argument("--verify", type=Path)
    opt = ap.parse_args()
    hashes = {name: h for h, name in (line.split() for line in
              (HERE/"la_sepulveda_ground.txt").read_text().splitlines())}
    keys = {name[:-4]: h for name, h in hashes.items() if name.endswith(".laz")}
    if opt.sources:
        for name, url in sources(keys):
            print(name, url)
    elif opt.build:
        folder, atlas, output = opt.build
        value = build(folder, atlas, hashes, keys)
        with output.open("xb") as f:
            f.write(value)
    else:
        verify(opt.verify.read_bytes())
        print(RELEASE)


if __name__ == "__main__":
    main()
