"""Extract nearby TIGER/Line streets without retaining names or address data."""
import argparse
from collections import Counter, defaultdict
from itertools import pairwise
from math import floor
from pathlib import Path
import struct

import numpy as np
from pyproj import Transformer
import shapefile

if __package__:
    from . import trip_grid as grid
    from .i15_route import LEGS
else:
    import trip_grid as grid
    from i15_route import LEGS

COUNTIES = {
    "32003": "dba759001381d6c502160dc6f8b1987bef4e89544ac475943820cd870f07fbf9",
    "06071": "94146a6655fceda2f0352125f9380f53de3ddbe1022fac56fcc5d36ea4c6c135",
    "06037": "ad60fa2d60de84a5f51625f14980f985764550442089c0d052701c0a89beb9d1",
}
EDITION = (2277700, "ee72d8e503c787f420993abccbf41370f1f60cf90948497c9babffcf8f5758df", 0x02db74ea)
# Service lanes, local streets, ramps, secondary roads, primary highways.
TYPES = {"S1730": 0, "S1740": 0, "S1400": 1, "S1630": 2,
         "S1640": 2, "S1200": 3, "S1100": 4}
TRANSFORM = Transformer.from_crs(4326, 32611, always_xy=True)
RECORD = struct.Struct("<4H")
SIDE = grid.STEP * 10


def parts(x, y, u, v, ids):
    """Split at exact tile edges in decimetres. Shared ends round once."""
    dx, dy = u-x, v-y
    if not (dx or dy):
        return
    at = [0., 1.]
    for a, b in ((x, u), (y, v)):
        for k in range(min(a,b)//SIDE+1, (max(a,b)-1)//SIDE+1):
            at.append((k*SIDE-a)/(b-a))
    for f, g in pairwise(sorted(set(at))):
        i, j = floor((x+dx*(f+g)/2)/SIDE), floor((y+dy*(f+g)/2)/SIDE)
        if not (0 <= j < grid.HEIGHT and 0 <= i < grid.WIDTH):
            continue
        tile = int(ids[j, i])
        if not tile:
            continue
        a, b = round(x+dx*f)-i*SIDE, round(y+dy*f)-j*SIDE
        c, d = round(x+dx*g)-i*SIDE, round(y+dy*g)-j*SIDE
        if (a,b) < (c,d):
            yield tile, (a,b,c,d)
        elif (a,b) > (c,d):
            yield tile, (c,d,a,b)


def extract(folder, ids):
    lines = defaultdict(dict)
    # Exact source edges now painted by trip_trunk. Keep the terminal
    # surface streets, which continue beyond the driver's turns and stop.
    covered = defaultdict(set)
    for county, key, first, last, stage in LEGS:
        if stage != 7:
            covered[county, str(key)].update(range(min(first, last), max(first, last)))
    remove = defaultdict(set)
    # Only a quick rejection test. The actual coverage comes from the
    # same UTM tiles as the relief. One coarse cell includes all its
    # neighbors so long segments straddling a cell remain eligible.
    j, i = np.nonzero(ids)
    lon, lat = Transformer.from_crs(32611,4326,always_xy=True).transform(
        grid.WEST+i*grid.STEP+256, grid.SOUTH+j*grid.STEP+256)
    near = {(floor(x*40)+u,floor(y*40)+v) for x,y in zip(lon,lat)
            for u in (-1,0,1) for v in (-1,0,1)}
    for county, sha in COUNTIES.items():
        path = folder / f"tl_2026_{county}_roads.zip"
        grid.check(path, sha)
        with shapefile.Reader(str(path)) as dataset:
            for item in dataset.iterShapeRecords(bbox=(-118.4,33.8,-114.9,36.3)):
                k = TYPES.get(item.record.MTFCC)
                if k is None:
                    continue
                shape = item.shape
                w,s,e,n = (floor(a*40) for a in shape.bbox)
                if not any((x,y) in near for x in range(w,e+1) for y in range(s,n+1)):
                    continue
                xe, yn = TRANSFORM.transform(*zip(*shape.points))
                points = [(round((x-grid.WEST)*10), round((y-grid.SOUTH)*10))
                          for x,y in zip(xe,yn)]
                edges = covered.get((county, item.record.LINEARID))
                for lo,hi in pairwise([*shape.parts,len(points)]):
                    for index, (a,b) in enumerate(pairwise(points[lo:hi]), lo):
                        for tile, seg in parts(*a, *b, ids):
                            if edges and index in edges:
                                remove[tile].add(seg)
                            lines[tile][seg] = max(k, lines[tile].get(seg,0))
        print(county, sum(map(len,lines.values())), flush=True)
    # Subtract *after* merging names. In particular, the obsolete straight
    # I-15 stretch at Mt. Pass also appears under the Mojave Fwy alias.
    # Never buffer the route: nearby ramps and the opposite axis stay.
    for tile, segments in remove.items():
        for seg in segments:
            del lines[tile][seg]
    return lines


def encode(rows, ids, count):
    offsets = [0]
    stats = Counter()
    records = bytearray()
    for i in range(1,count+1):
        for (a,b,c,d), k in sorted(rows.get(i,{}).items(),key=lambda kv:(kv[1],kv[0])):
            if not (0 <= k <= 4 and 0 <= min(a,b,c,d) <= max(a,b,c,d) <= SIDE):
                raise ValueError("Incorrect street index")
            records.extend(RECORD.pack(a|(k<<13),b,c,d))
            stats[k] += 1
        offsets.append(len(records)//8)
    print("segments", sorted(stats.items()))
    start = grid.BASE + 4*len(offsets)
    header = struct.pack("<4s15I",b"TRS1",start+len(records),32611,grid.WEST,grid.SOUTH,
                         grid.WIDTH,grid.HEIGHT,grid.STEP,count,grid.BASE,start,
                         offsets[-1],8,10,2026,0)
    return header + ids.tobytes() + np.asarray(offsets,"<u4").tobytes() + records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    ids, xy = grid.extent(args.route)
    print("tiles",len(xy),flush=True)
    rows = extract(args.folder, ids)
    grid.finish(args.output, encode(rows, ids, len(xy)), EDITION)


if __name__ == "__main__":
    main()
