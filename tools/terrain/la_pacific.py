"""Rebuild the West Coaster profile from the pinned public surveys.

Pass the six-way JSON reply, an empty folder outside the repository and
--download on first use. See docs/la/PACIFICPARK.md for the measurements.
"""
import argparse
import hashlib
import io
import json
from math import ceil, dist
from pathlib import Path
from urllib.request import urlopen

import laspy
import numpy as np
from pyproj import Transformer
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from shapely.geometry import LineString

if __package__:
    from .la_coast import coords
else:
    from la_coast import coords

OSM = "5ef7dcf42aa290eb2cb93e83ababe029203a426a2a531aec8275f4f7d4c7c4c8"
POINTS = "40ff45684a52b251837b503ceccec1867f8ce71a02dd4c0a1c9d92ec009de8fa"
EPT = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/"
FILE = Path(__file__).resolve().parents[2] / "src" / "lapacificline.blood"
WAYS = (742001941, 742002180, 749374125, 742002179, 749374126)

# Horizontal metres from the back of the station, height above the
# deck. Follow the two upper helices first, then their lower returns.
# At the station the roof masks the rail and the height is estimated.
LEVELS = (
    (0, 2.3), (18, 2.3), (23, 2.5), (30, 5.8), (42, 11.9), (49, 15.1),
    (53, 16.2), (56, 15.8), (61, 13.5), (66, 12.0), (72, 12.7),
    (79, 14.1), (90, 13.6), (108, 12.6), (126, 11.7), (138, 10.9),
    (150, 9.8), (165, 8.9), (176, 8.7), (186, 9.9), (191, 9.3),
    (198, 6.4), (204, 4.5), (214, 6.1), (224, 3.9), (228, 3.5),
    (240, 5.8), (251, 8.6), (259, 9.1), (270, 8.8), (288, 8.0),
    (300, 7.3), (318, 6.4), (336, 5.4), (348, 4.5), (355, 3.9),
    (363, 2.2), (372, 1.0), (378, 1.0), (389, 2.2), (401, 2.3),
)
# Modeled train speed in m/s. The chain lift, gravity on the two drops,
# trim brakes and the covered station cycle are not a recorded dispatch.
SPEED = (
    (0, 2.6), (5, 2.45), (12, 2.15), (14, 1.95), (17.25, 0), (22, 2.8), (52, 2.8), (59, 6.7),
    (65, 9.1), (78, 6.1), (98, 7.6), (131, 9.2), (170, 10.8), (186, 9.5),
    (204, 13.6), (214, 12.2), (228, 14.4), (252, 9.3), (260, 8.7),
    (293, 9.6), (332, 11.4), (358, 12.3), (372, 14.5), (379, 13.9),
    (388, 10.4), (396, 5.9), (400.49, 2.6),
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def centerline(path):
    rows = sorted(json.loads(path.read_bytes())["elements"], key=lambda r: r["id"])
    if digest(rows) != OSM:
        raise ValueError("Review the new Pacific Park geometry")
    records = {row["id"]: row for row in rows}
    line = []
    for key in WAYS:
        points = coords(records[key])
        if line and line.pop() != points[0]:
            raise ValueError("Disconnected West Coaster")
        line.extend(points)
    if line[0] != line[-1]:
        raise ValueError("Open track")
    return LineString(line)


def returns(folder, fetch):
    def get(name):
        path = folder / Path(name).name
        if not path.exists() and fetch:
            with urlopen(EPT + name, timeout=30) as response:
                data = response.read(4000000)
            if len(data) >= 4000000:
                raise ValueError("Unexpected 3DEP response")
            path.write_bytes(data)
        return path.read_bytes()

    folder.mkdir(parents=True, exist_ok=True)
    lo = json.loads(get("ept.json"))["bounds"]
    to_cloud = Transformer.from_crs(32611, 3857, always_xy=True)
    to_la = Transformer.from_crs(3857, 32611, always_xy=True)
    a = (*to_cloud.transform(361593, 3764014), -12)
    b = (*to_cloud.transform(361808, 3764204), 57)

    def nodes(name="0-0-0-0", depth=0):
        if depth > 6:
            raise ValueError("Unexpected EPT tree")
        for k, count in json.loads(get(f"ept-hierarchy/{name}.json")).items():
            d, *axes = map(int, k.split("-"))
            span = (lo[3]-lo[0])/2**d
            if all(lo[j]+(v+1)*span >= a[j] and lo[j]+v*span <= b[j] for j,v in enumerate(axes)):
                if count == -1:
                    yield from nodes(k, depth+1)
                else:
                    yield k,count

    hashes, data = {}, []
    for key, count in nodes():
        if len(hashes) >= 30:
            raise ValueError("Unexpected EPT inventory")
        raw = get(f"ept-data/{key}.laz")
        hashes[key] = [count, hashlib.sha256(raw).hexdigest()]
        points = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
        xyz = np.array([points.x, points.y, points.z]).T
        take = np.all((xyz >= a) & (xyz <= b), axis=1)
        x,y,z = xyz[take].T
        e,n = to_la.transform(x,y)
        data.append(np.column_stack([e-385288, n-3768814, z]))
    if digest(hashes) != POINTS:
        raise ValueError("Review the new Los Angeles lidar edition")
    return np.concatenate(data)


def audit(track, xyz):
    e,n,z = xyz.T
    foot = z[(z > 7.3) & (z < 7.8) & (abs(e+23650)<5) & (abs(n+4720)<20)]
    deck = np.median(foot)
    above = z - deck
    crown = above[(abs(e+23601.3)<1.6) & (abs(n+4735.12)<13.05)]
    tree = cKDTree(xyz[:,:2])
    hits = 0
    for along,height in LEVELS[2:-1]:
        p = track.interpolate(along)
        ids = tree.query_ball_point([p.x,p.y], 1.65)
        hits += int(np.count_nonzero(abs(above[ids]-height)<0.6) >= 3)
    high = np.percentile(crown,99.9)
    if abs(deck-7.56) > .1 or not 25.7 < high < 26.3 or hits < 32:
        raise ValueError("Review wheel and rail elevations")
    print(f"{len(xyz)} returns, deck {deck:.2f} m, crown {high:.2f} m above deck")
    print(f"{hits} of {len(LEVELS)-3} open-air references supported within 0.60 m")


def profile(track):
    z = PchipInterpolator(*zip(*LEVELS))
    v = PchipInterpolator(*zip(*SPEED))
    # Start at the station exit. Keep each observed bend, subdividing
    # the longest straights for hills, supports and braking.
    knots = [0.]
    for a,b in zip(track.coords, list(track.coords)[1:]):
        knots.extend(np.linspace(knots[-1], knots[-1]+dist(a,b), 1+ceil(dist(a,b)/3.6))[1:])
    first = ceil(dist(track.coords[0],track.coords[1])/3.6)
    path = knots[first:]+knots[1:first+1]
    rows, last, speed, travel, time = [], None, 0., 0., 0.
    for i,s in enumerate(path):
        p = track.interpolate(s)
        point = (p.x+23640, p.y+4760, float(z(s)))
        rate = float(v(s)) if 0 < i < len(path)-1 else 0.
        if last:
            span = dist(last,point)
            travel += span
            time += 2*span/(speed+rate)
        rows.append(tuple(round(u*100) for u in (*point,travel,time*10,rate)))
        last,speed = point,rate
    if max(max(r) for r in rows) > 65535 or rows[0][:3] != rows[-1][:3]:
        raise ValueError("Track encoding")
    print("Plan metres", round(track.length,2), "path cm, ms", rows[-1][3:5], "knots", len(rows))
    text = ["namespace projector", "",
            "// West Coaster. © OpenStreetMap contributors, ODbL 1.0.",
            "// USGS 3DEP and modeled motion. See docs/la/PACIFICPARK.md.",
            "// Centimetres from (-23640, -4760), deck height and length along",
            "// the rail in cm, time from station exit in ms and speed in cm/s.",
            f"const PACIFIC_LINE:[(u16,u16,u16,u16,u16,u16);{len(rows)}]=["]
    for start in range(0,len(rows),2):
        text.append("    " + "".join(str(row).replace(" ","") + "," for row in rows[start:start+2]))
    return "\n".join(text+["]", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ways", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    track = centerline(args.ways)
    audit(track, returns(args.folder, args.download))
    result = profile(track)
    if args.write:
        FILE.write_text(result)
    elif result != FILE.read_text():
        raise SystemExit("Rebuilt track differs")
