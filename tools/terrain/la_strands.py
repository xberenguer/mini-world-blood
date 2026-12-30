#!/usr/bin/env python3
"""Check outer Cabrillo and sample the mapped Point Fermin cliff from 3DEP.

See LA-COAST.md. The saved OSM survey and LiDAR cache stay outside Git.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import laspy
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point

from la_coast import CABRILLO, DIGEST, coords

EPT = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/"
INVENTORY = "77279bef869607547eb2f3607a7435312efc951fef2f71a35b1e6c87b6d0e559"
OUTPUT = Path(__file__).resolve().parents[2] / "src" / "lastrandsdata.blood"


def ground(folder, cliff, fetch):
    def get(name):
        path = folder / Path(name).name
        if not path.exists() and fetch:
            with urlopen(EPT + name, timeout=30) as r:
                raw = r.read(4000000)
            if len(raw) >= 4000000:
                raise ValueError("Unexpected point cloud response")
            path.write_bytes(raw)
        return path.read_bytes()

    folder.mkdir(exist_ok=True, parents=True)
    lo = json.loads(get("ept.json"))["bounds"]
    project = Transformer.from_crs(32611, 3857, always_xy=True)
    back = Transformer.from_crs(3857, 32611, always_xy=True)
    a = (*project.transform(385288-7660, 3768814-38710), -12)
    b = (*project.transform(385288-3540, 3768814-37220), 72)

    def nodes(key="0-0-0-0"):
        for name, count in json.loads(get("ept-hierarchy/" + key + ".json")).items():
            depth, x, y, z = map(int, name.split("-"))
            step = (lo[3]-lo[0])/2**depth
            if depth > 10 or any(lo[j]+(v+1)*step < a[j] or lo[j]+v*step > b[j]
                                 for j,v in enumerate((x,y,z))):
                continue
            if count == -1:
                yield from nodes(name)
                continue
            # Retain the cells adjacent to the cliffs and the broad beach.
            u, v = back.transform(lo[0]+(x+.5)*step, lo[1]+(y+.5)*step)
            if depth < 7 or cliff.distance(Point(u-385288,v-3768814)) < step*.785+125:
                yield name, count

    inventory, data = {}, []
    for node, count in nodes():
        if len(inventory) >= 101:
            raise ValueError("Review 3DEP inventory")
        raw = get(f"ept-data/{node}.laz")
        inventory[node] = [count,hashlib.sha256(raw).hexdigest()]
        cloud = laspy.read(io.BytesIO(raw))
        x,y,z = map(np.asarray,(cloud.x,cloud.y,cloud.z))
        sel = ((x >= a[0]) & (x <= b[0]) & (y >= a[1]) & (y <= b[1])
               & (z >= a[2]) & (z <= b[2]) & (np.asarray(cloud.classification)==2))
        u,v = back.transform(x[sel],y[sel])
        data.append(np.array([u-385288,v-3768814,z[sel]],dtype=np.float32))
    if hashlib.sha256(json.dumps(inventory,sort_keys=True).encode()).hexdigest() != INVENTORY:
        raise ValueError("Review 3DEP acquisition")
    return np.hstack(data)


def contour(x, y, z):
    # Fit the dry face in each transect. Exclude the armored jetty and
    # the eastern causeway where returns on both shores would mix.
    values = []
    for e in range(-4335,-3974,15):
        sel = (abs(x-e) <= 10) & (y < -38130) & (z > .78) & (z < 2.15)
        n, h = y[sel], z[sel]
        trend = np.polyfit(h,n,1)
        residual = n - np.polyval(trend,h)
        good = abs(residual-np.median(residual)) < max(1.0,2*np.std(residual))
        assert good.sum() >= 25 and np.std(residual[good]) < 3
        grade = np.polyfit(h[good],n[good],1)
        assert 7 < grade[0] < 18
        values.append(round((round(np.polyval(grade,1.386),2)+38200)*10))
    if tuple(values) != CABRILLO:
        raise ValueError("Reconcile changed mean high water with la_coast.py")


def transects(cliff, x, y, z):
    tree = cKDTree(np.column_stack((x,y)))
    u = np.arange(-8.,82,2)
    for distance in np.arange(5,cliff.length-12,10):
        p = cliff.interpolate(float(distance))
        end = cliff.interpolate(float(distance+6))
        start = cliff.interpolate(float(distance-5))
        top = np.array([p.x,p.y])
        out = np.array([end.y-start.y,start.x-end.x])
        out /= np.linalg.norm(out)
        pts = top[None,:]+u[:,None]*out
        dist, ix = tree.query(pts,k=5)
        heights = np.median(z[ix],axis=1)
        ok = dist[:,1]<5.0
        if ok.sum()<7 or not np.all(ok[:5]):
            continue
        height = np.median(heights[:5])
        mid = np.nonzero(ok & (height-heights>height*.60))[0]
        if not len(mid) or mid[0]<6:
            continue
        # The first gentle apron below the steep scarp. Exclude ocean
        # returns and never extend a profile past the ground sample.
        toe = mid[0]
        for j in range(toe,min(toe+8,len(u))):
            if not ok[j]:
                break
            toe = j
            if heights[j]<max(2.9,height*.20):
                break
        yield (*top,height,*pts[toe],heights[toe],distance)


def generate(coast, cache, fetch):
    rows = sorted(json.loads(coast.read_text())["elements"], key=lambda r: (r["type"],r["id"]))
    if hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=DIGEST:
        raise ValueError("Use the LA coast edition")
    cliff = LineString(next(coords(r) for r in rows if r["id"]==1167335079))
    x,y,z = ground(cache,cliff,fetch)
    contour(x,y,z)
    faces = list(transects(cliff,x,y,z))
    print("Bare-earth returns",len(x),"profiles",len(faces),"of",len(np.arange(5,cliff.length-12,10)))
    print("Relief quartiles",np.percentile([p[2]-p[5] for p in faces],[25,50,75]))
    out = ["namespace projector", "", "// Point Fermin. © OpenStreetMap contributors ODbL 1.0 and USGS 3DEP.",
           "// Generated by tools/terrain/la_strands.py. Crest and toe offsets",
           "// from (-8000,-39000) and elevations in dm, then station metres.",
           f"const STRAND_SCARP:[(u16,u16,u16,u16,u16,u16,u16);{len(faces)}]=["]
    words = []
    for e,n,h,a,b,t,s in faces:
        values = [round(v*10) for v in (e+8000,n+39000,h,a+8000,b+39000,t)]
        assert min(values)>=0 and max(values)<65536
        words.append("("+",".join(map(str,[*values,int(s)]))+"),")
    out.extend("    "+"".join(words[i:i+3]) for i in range(0,len(words),3))
    return "\n".join([*out,"]",""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coast",type=Path)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    result = generate(args.coast,args.cache,args.fetch)
    if args.out:
        args.out.write_text(result)
    elif result != OUTPUT.read_text():
        raise SystemExit("Changed Point Fermin geometry")
