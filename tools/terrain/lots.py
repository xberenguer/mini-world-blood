"""Prepare a numeric supplement of measured outer-valley building outlines.

Read public survey files locally. No imagery, addresses or other feature
attributes enter this output. The renderer in Blood handles every surface.
"""
import hashlib
from pathlib import Path

import numpy as np
import shapely


LEFT, TOP = -18944, -10752
WIDTH, HEIGHT = 32768, 21504
# The four edges of the complete older district, in our positive coordinates.
OLD = (-6243 - LEFT, -1664 - TOP, 4893 - LEFT, 3200 - TOP)
MS = (310487266, "0d99e0dd66a799d615689447e3f5014bff2f349cce0bf51fd105a1e69c39492b")


ORIGINAL = ('lots.bin', 8482508, '01b42c809f653e28ea32269e97d6e51588bf50d5967a31ada44cd7d21ed47fae')


def checked(path, size, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Expected a regular {path.name} of size {size}")
    sha = hashlib.sha256()
    with path.open("rb") as src:
        for buf in iter(lambda: src.read(1 << 20), b""):
            sha.update(buf)
    if sha.hexdigest() != digest:
        raise ValueError(f"Unexpected edition of {path.name}")


def project(coords):
    east = (coords[:, 0]+115.1728)*90000.0
    north = (coords[:, 1]-36.1142)*111000.0
    x = 830.8245+0.277079*east-0.267761*north-LEFT
    y = 513.8031-0.186376*east-0.195327*north-TOP
    # Quantize the same way on every host before scan conversion.
    return np.rint(np.stack((x, y), axis=1)*256)/256


def outside(batch):
    a = shapely.from_geojson(batch)
    a = shapely.transform(a, project)
    x, y, u, v = shapely.bounds(a).T
    l, t, r, b = OLD
    ok = (x >= 1) & (u < WIDTH-1) & (y >= 8) & (v < HEIGHT-1)
    ok &= (u <= l-2) | (x >= r+2) | (v <= t-2) | (y >= b+8)
    area = shapely.area(a)
    # Avoid sub-glyph sheds, superstructures wider than a section, and
    # vast compounds that require treatment of their own.
    ok &= (area >= 4.5) & (area < 5200) & (u-x < 200) & (v-y < 160)
    a = a[ok]
    ok = (shapely.get_type_id(a) == 3) & (shapely.get_num_interior_rings(a) == 0)
    return a[ok & shapely.is_valid(a)]


def outlines(path):
    checked(path, *MS)
    batches, lines, count = [], [], 0
    with path.open("rb") as src:
        for line in src:
            if b'"geometry":' not in line:
                continue
            lines.append(line.split(b'"geometry":', 1)[1].split(b',"properties":', 1)[0])
            count += 1
            if len(lines) == 16384:
                batches.append(outside(lines))
                lines = []
    if lines:
        batches.append(outside(lines))
    if count != 1006278:
        raise ValueError(f"Found {count} statewide features")
    return np.concatenate(batches)


def spans(points, ids):
    """Even-odd scan conversion at the road renderer’s integer samples. Edges are half-open."""
    xy = np.rint(points*256).astype(np.int32)
    edge, = np.where((ids[:-1] == ids[1:]) & (xy[1:, 1] != xy[:-1, 1]))
    lo = edge+(xy[edge+1,1] < xy[edge,1])
    hi = 2*edge+1-lo
    y0 = (xy[lo, 1]+255)//256
    n = (xy[hi, 1]+255)//256-y0
    e = np.repeat(np.arange(len(n), dtype=np.int32), n)
    y = y0[e]+np.arange(len(e), dtype=np.int32)-(np.cumsum(n, dtype=np.int32)-n)[e]
    x, v = xy[lo[e]].T
    u, w = xy[hi[e]].T
    # Round crossings up before dividing by 256. With negative slopes
    # the same signed ceiling is needed on both sides of a polygon.
    x -= (((v-y*256).astype('i8')*(u-x))//(w-v)).astype('i4')
    k = ids[edge[e]]
    order = np.lexsort((x,y,k))
    p, q = order[::2], order[1::2]
    if (len(p)!=len(q) or np.any(k[p]!=k[q]) or np.any(y[p]!=y[q])):
        raise ValueError("Unpaired crossing")
    left, end = (x[p]+255)//256, (x[q]+255)//256
    ok = end>left
    return k[p][ok], y[p][ok], left[ok], end[ok]


def unpack(rows, start, end):
    n = end-start
    line = np.repeat(np.arange(len(n), dtype='i4'), n)
    x = start[line]+np.arange(len(line), dtype='i4')-(np.cumsum(n, dtype='i4')-n)[line]
    return line, x, rows[line]


def surfaces(raw, relief, x, y):
    """Recover BSN1 surface tags without allocating a valley-sized raster."""
    tile = (y//256)*128+x//256
    base = np.frombuffer(raw, dtype='<u4', count=10752, offset=8256)[tile].astype('i4')
    packet = base+8+2*((y%256)//8*32+(x%256)//8)
    rank = raw[packet].astype('i4')+256*raw[packet+1].astype('i4')
    slot = base+3152+16384*(raw[base]!=0).astype('i4')+192*(rank-1)
    src = np.where((base==0)|(rank==0),0,slot+3*((y%8)*8+(x%8))+2)
    kind = np.where(src==0,0,raw[src]>>4)
    land = relief[(y//2+1)*8195+x//4+1,2]&15
    return kind, land


def ground(coords):
    # Inverse of the scene's oblique camera. Distances are in metres.
    mat = np.array([[0.277079,-0.186376],[-0.267761,-0.195327]])
    return np.dot(coords, np.linalg.inv(mat))


def road_conflicts(folder, polygons):
    shapes = shapely.transform(polygons, ground)
    index = shapely.STRtree(shapes)
    blocked = np.zeros(len(shapes), bool)
    for filename, skip in (("mountain-roads.bin",0),("mountain-streets.bin",16)):
        data = (folder/filename).read_bytes()
        starts = np.frombuffer(data, '<u4', 10753, skip+32)
        tile = np.repeat(np.arange(10752), np.diff(starts).astype('i4'))
        pieces = np.frombuffer(data, '<i2', len(tile)*6, skip+32+4*10753).reshape(-1,6)
        endpoints = pieces[:,:4].reshape(-1,2,2)/64
        endpoints[:,:,0] += (tile[:,None]%128)*256
        endpoints[:,:,1] += (tile[:,None]//128)*256
        roads = shapely.linestrings(ground(endpoints))
        for first in range(0,len(tile),8192):
            sl = slice(first,first+8192)
            _, hits = index.query(roads[sl],predicate='dwithin',distance=pieces[sl,4]/20+.25)
            blocked[hits] = True
    return blocked



def select(folder, shapes):
    """Drop conflicts with mapped roads, built surfaces and water."""
    blocked = road_conflicts(folder, shapes)
    raw = np.memmap(folder/'basin.bin', dtype='u1', mode='r')
    relief = np.memmap(folder/'ridge.bin', dtype='u1', mode='r').reshape(-1,4)
    keep = np.zeros(len(shapes), bool)
    for start in range(0, len(shapes), 16000):
        batch = shapes[start:start+16000]
        pts, ids = shapely.get_coordinates(batch, return_index=True)
        k, y, x, end = spans(pts, ids)
        idx, px, py = unpack(y, x, end)
        kind, land = surfaces(raw, relief, px, py)
        bins = k[idx]

        def count(ok):
            return np.bincount(bins[ok], minlength=len(batch))

        n = np.bincount(bins, minlength=len(batch))
        # Keep a built-up WorldCover vote, including on small structures.
        # A surface tag can represent a courtyard or an entire residential
        # area, so paved land alone is not evidence of a carriageway.
        good = (n >= 4) & (count(land == 4)*4 >= n)
        good &= count((kind == 3) | (kind == 2) | (land == 7)) == 0
        good &= count(kind >= 5)*2 < n
        keep[start:start+len(batch)] = good
    accepted = np.flatnonzero(keep & ~blocked)
    candidates = shapes[accepted]
    a, b = shapely.STRtree(candidates).query(candidates, predicate="intersects")
    sel = a < b
    a, b = a[sel], b[sel]
    # Touching is allowed for row houses. Prefer the earlier source feature
    # if the polygons share any area. Process hits in stable feature order.
    collide = shapely.area(shapely.intersection(candidates[a], candidates[b])) > 0
    used = np.ones(len(candidates), bool)
    for i, j in sorted(zip(a[collide], b[collide])):
        if used[i]:
            used[j] = False
    print(f"{len(shapes)} candidates, {blocked.sum()} road conflicts, "
          f"{len(accepted)} clear, {used.sum()} distinct")
    return candidates[used]


def encode(shapes, elevations=None):
    """VLT1. All positions stay anchored to the same 256-sample sections."""
    pts, ids = shapely.get_coordinates(shapes, return_index=True)
    k, y, x, end = spans(pts, ids)
    n = len(shapes)
    count = np.bincount(k, weights=end-x, minlength=n).astype('i4')
    y0 = np.full(n, HEIGHT, dtype='i4')
    y1 = np.zeros(n, dtype='i4')
    x0 = np.full(n, WIDTH, dtype='i4')
    np.minimum.at(y0, k, y)
    np.maximum.at(y1, k, y)
    np.minimum.at(x0, k, x)
    # Stable across batches and independent of survey enumeration.
    seed = ((x0*7381+y0*1877+count*131) ^ (x0*113+y0*563)//17) & 255
    # Illustrative heights in metres. Broad flat roofs and small pitched
    # roofs get separate finishes. This is not an occupancy classification.
    style = np.select([count >= 100, count >= 44, count <= 9], [3, 2, 0], 1)
    height = np.select([style == 3, style == 2, style == 0],
                       [8+seed%4, 6+seed%4, 3], 4+3*((seed%5) < 2))
    # The newer survey can supply whole-metre heights. Zero denotes
    # unknown. Never convert a failed estimate into a concrete height.
    if elevations is not None:
        h = np.asarray(elevations)
        if (h.shape != (n,) or h.dtype.kind not in "ui"
                or np.any((h != 0) & ((h < 3) | (h > 40)))):
            raise ValueError("Invalid footprint heights")
        height = np.where(h != 0, h, height)
    if (np.any(count < 4) or np.any(end-x > 200) or np.any(y1-y0 >= 160)
            or np.any(x < 0) or np.any(end > WIDTH) or np.any(y >= HEIGHT)
            or np.any(y < 8)):
        raise ValueError("Span outside registered limits")
    tile = (y//256)*128+x//256
    order = np.lexsort((x, y, tile))
    records = np.stack((x%256, y%256, end-x, seed[k], height[k], style[k],
                        y-y0[k], y1[k]-y0[k]+1), axis=1).astype('u1')[order]
    directory = np.zeros(10753, dtype='<u4')
    directory[1:] = np.cumsum(np.bincount(tile, minlength=10752))
    header = b'VLT1'+np.array([128, 84, n, len(k), count.sum(), 256, 8], dtype='<u4').tobytes()
    print(f"{n} footprints, {len(k)} spans, {count.sum()} ground samples, "
          f"{np.count_nonzero(np.diff(directory))} occupied origin tiles")
    return header+directory.tobytes()+records.tobytes()


def build(source, folder, output):
    if __package__:
        from .export import FOOTPRINT_SURVEY
    else:
        from export import FOOTPRINT_SURVEY
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep the numeric layer outside Git")
    for name, size, sha in FOOTPRINT_SURVEY[:5]:
        checked(folder/name, size, sha)
    result = encode(select(folder, outlines(source)))
    name, size, digest = ORIGINAL
    if name != "lots.bin" or len(result) != size or hashlib.sha256(result).hexdigest() != digest:
        raise ValueError("Derived footprints differ from this regional edition")
    with output.open('xb') as dst:
        dst.write(result)
    print(len(result), hashlib.sha256(result).hexdigest())


if __name__ == "__main__":
    import argparse
    import os
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("statewide", type=Path)
    parser.add_argument("region", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.statewide, args.region, args.output)
