"""Recover LARIAC 1654917 and fit roof levels to measured 3DEP returns.

See LAX.md. Inputs remain outside Git. Output is a compact numeric table
for the shared LA building renderer, with no runtime file dependency.
"""
import argparse
import io
import json
import math
from pathlib import Path

import laspy
import numpy as np
import pyproj
from scipy.spatial import cKDTree
import shapely as sh
from shapely.affinity import affine_transform, translate

if __package__:
    from . import la_basin_county as county
else:
    import la_basin_county as county

LASER = (
    ("9-340-222-252.laz", 180332, "8a283e30bdee99066edc24ccaa647cdc6fd425654febb031f9a2208352996664"),
    ("9-341-222-252.laz", 188348, "5da7ded1d29a67c611a38eaea43a621c4f5f39c9f6d5940717d06ede00ef948c"),
    ("9-342-222-252.laz", 194485, "cdeea896e388a5a421362888f74ddb06fa2ee729aebeff347b0cca9e98e7ce76"),
    ("9-340-223-252.laz", 215771, "ebdd524dfffa90e8a3cfab166b33e3f68140813839b6039d1a4809ddcb8692e9"),
    ("9-341-223-252.laz", 304476, "7c136d31bc8a410d7db4427b840dfaae1b144ac75548f9aa009fa6fd9c018dd3"),
    ("9-342-223-252.laz", 294116, "011e7f97863f8ded6602eff938ae3c2d1bea83ab411526cd1644ee33e5a87009"),
    ("9-340-224-252.laz", 187860, "7dc792e90c1659d12278fb60a04a66a630e9a0ec4f78d81258c17733bf7d8876"),
    ("9-341-224-252.laz", 209278, "4f06b040101886325746b8e6b86e5589c7189b368dafd65cca3fe37458c91b0c"),
    ("9-342-224-252.laz", 247959, "5bcffcde0c0a7ad723d4c23b56c86b0919e5fb092bc7587b220a9a702d8548e3"),
)
PAGE = 1652001
ID = 1654917
EAST, NORTH = 385288, 3768814


def survey(folder, download):
    start, count, size, digest = next(rec for rec in county.survey() if rec[0] == PAGE)
    raw = county.source(folder / "county" / f"{start}.json.gz", size, digest, (start, count), download)
    one, = (r for r in json.loads(raw) if r["attributes"]["OBJECTID"] == ID)
    area = sh.build_area(sh.MultiLineString(one["geometry"]["rings"]))
    if area.geom_type != "Polygon" or len(area.interiors) != 7 or round(area.area) != 145319:
        raise ValueError("Unexpected terminal or courtyards")
    footprint = translate(area, -EAST, -NORTH)
    arrays = []
    tx = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)
    for name, size, digest in LASER:
        raw = county.source(folder / "b23" / name, size, digest, download=download)
        cloud = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
        e, n = tx.transform(np.asarray(cloud.x), np.asarray(cloud.y))
        arrays.append(np.column_stack([e-EAST, n-NORTH, cloud.z, cloud.classification]))
    return footprint, np.vstack(arrays)


def decks(foot, points):
    x, y, z, code = points.T
    inside = sh.contains_xy(foot, x, y)
    terrain = points[(code == 2) & ~inside]
    data = points[inside & ((code == 1) | (code == 6))]
    if len(terrain) != 107119 or len(data) != 25185:
        raise ValueError("Unexpected laser sample counts")
    d, idx = cKDTree(terrain[:, :2]).query(data[:, :2], k=9)
    if np.max(d) > 92:
        raise ValueError("Ground reference too far away")
    height = data[:, 2] - np.median(terrain[idx, 2], axis=1)
    # Keep 14 m cells aligned with the runway. The origin is local to
    # this terminal, with the entire calculation in projected metres.
    x, y = data[:, 0]+15300, data[:, 1]+12000
    angle = math.atan2(426.35, 3914.95)
    c, s = math.cos(angle), math.sin(angle)
    step = 14
    observations = {}
    for i, j, h in zip(np.floor((c*x+s*y)/step), np.floor((c*y-s*x)/step), height):
        if 2.5 <= h <= 45:
            observations.setdefault((int(i), int(j)), []).append(h)
    cells = {k: np.median(v) for k, v in observations.items() if len(v) >= 4}
    base = sh.set_precision(foot.simplify(0.5), 0.25)
    if len(base.interiors) != 7 or base.symmetric_difference(foot).area > 200:
        raise ValueError("The base changes the surveyed outline")
    previous = base
    limits = [0, 12.5, 17.5, 23.5, 30.5, 100]
    for lo, hi in zip(limits, limits[1:]):
        target = round(10*np.median([h for h in cells.values() if lo <= h < hi]))
        if lo:
            squares = [sh.box(i*step, j*step, (i+1)*step, (j+1)*step)
                       for (i, j), h in cells.items() if h >= lo]
            raised = affine_transform(sh.union_all(squares), [c, -s, s, c, -15300, -12000])
            inside = sh.set_precision(raised.intersection(previous), 0.25)
            areas = [p for p in sh.get_parts(inside) if p.area >= 156]
            smooth = sh.set_precision(sh.union_all(areas).simplify(2.0), 0.25)
            clip = smooth.intersection(previous)
            previous = sh.normalize(sh.union_all([p for p in sh.get_parts(clip)
                                                  if p.geom_type == "Polygon" and p.area >= 150]))
        if not previous.is_valid or previous.is_empty or previous.difference(base).area > 1:
            raise ValueError("Invalid roof band")
        yield target, previous


def words(rings):
    for path in rings:
        yield len(path.coords)-1
        for x, y in list(path.coords)[:-1]:
            u, v = round((x+15800)*4), round((y+12600)*4)
            if not 0 <= u < 4096 or not 0 <= v < 4096:
                raise ValueError("Out of range terminal coordinate")
            yield u + (v << 12)


def render(bands):
    body = []
    for dm, shape in bands:
        rings = [r for poly in sh.get_parts(shape) for r in [poly.exterior, *poly.interiors]]
        if sum(len(r.coords)-1 for r in rings) > 640:
            raise ValueError("Too many edges in a roof band")
        body.extend([(dm << 16)+len(rings), *words(rings)])
        print(dm, "dm", len(rings), "rings", round(shape.area), "square metres")
    lines = ["namespace projector", "", "// County of Los Angeles LARIAC 2020, object 1654917. USGS 3DEP 2023-24.",
             "// Generated by tools/terrain/lax_terminal.py. See tools/terrain/LAX.md.",
             f"priv fn lax_hall_data()->[u32;{len(body)}] {{", "    ["]
    for i in range(0, len(body), 10):
        line = ",".join(f"0x{w:06x}" for w in body[i:i+10])
        lines.append("        "+line+("," if i+10 < len(body) else ""))
    return "\n".join([*lines, "    ]", "}", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--output", type=Path, help="Write this new file instead of comparing with source")
    args = parser.parse_args()
    text = render(decks(*survey(args.folder, args.download)))
    if args.output:
        with args.output.open("x") as out:
            out.write(text)
    elif text != (Path(__file__).resolve().parents[2] / "src/laxhall.blood").read_text():
        raise SystemExit("The LAX numeric survey has changed")
