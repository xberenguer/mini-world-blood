"""Check the El Monte lanes and crossing against public inputs. See docs/world/ELMONTE.md."""
import argparse
import json
from pathlib import Path
import re

import numpy as np
from shapely.geometry import LineString, Point

import rio_hondo as river


WEST = (1062822383, 123008632, 123008639, 123008637, 123008635)
EAST = (24707226, 44555668, 44555669, 1062815220, 1062815221, 44555656)
RAMP = (401281030, 24707198, 44555648)
SOURCE = river.ROOT / "src" / "elmontelanes.blood"


def axis(ways, ids):
    points = []
    for key in ids:
        w = ways[key]
        assert w["tags"]["oneway"] == "yes"
        part = [river.TO_UTM.transform(p["lon"], p["lat"]) for p in w["geometry"]]
        if points:
            assert points[-1] == part[0]
            part = part[1:]
        points.extend(part)
    return LineString(points)


def survey(ways, ids, name, source):
    path = axis(ways, ids)
    origin = path.project(Point(river.SITE))
    rows = [(round(100*(path.project(Point(x, y))-origin)),
             round(100*(x-403000)), round(100*(y-3770000))) for x, y in path.coords]
    start = source.index("=[", source.index("const MONTE_"+name+":"))
    values = source[start:source.index("]", start)].replace("i32", "")
    actual = [tuple(map(int, row.split(","))) for row in re.findall(r"\(([-\d,]+)\)", values)]
    if rows != actual:
        raise ValueError(f"{name} route differs from registered OSM positions")
    print(name, len(rows), "points at 1 cm precision")


def deck(x, y):
    e, n = x-river.SITE[0], y-river.SITE[1]
    w = 0.5*e + 0.86602540378444*n
    return -0.86602540378444*e + 0.5*n + 0.7812856265067174*w, w


def check_structure(cache, source):
    tiles = []
    for row in Path(river.__file__).with_name("rio_hondo_inputs.txt").read_text().splitlines():
        if ".laz " in row:
            key, size, count, digest = row.split()
            tiles.append(river.lidar(cache, False, key, int(size), int(count), digest))
    assert len(tiles) == 26
    x, y, z, c = np.vstack(tiles).T
    q, w = deck(x, y)
    focus = (c == 17) & (np.abs(w+19) < 36) & (q > -120) & (q < 64)
    start = source.index("=[", source.index("const MONTE_SECTIONS:"))
    data = source[start:source.index("]", start)].replace("f64", "")
    rows = [list(map(float, row.split(","))) for row in re.findall(r"\(([-\d., ]+)\)", data)]
    at, left, right = np.array(rows).T
    assert at[-1]-at[0] == 143 and abs(right[1]-left[1]-57.2) < 1e-5
    hits = q[focus]
    assert hits.size == 3515 and hits.min() >= at[0] and hits.max() <= at[-1]
    assert np.all(w[focus] >= np.interp(hits, at, left))
    assert np.all(w[focus] <= np.interp(hits, at, right))
    # Crossfall approximation in metres from the class-17 deck near its crown.
    dz = z - (84.47-0.014*np.abs(w+17))
    ridge = ((c == 1) & (q > -95) & (q < 42) & (w > -16.5) & (w < -14.4)
             & (dz > 0.55) & (dz < 1.35))
    assert ridge.sum() == 103
    assert abs(np.median(w[ridge])+15.37) < 0.01 and abs(np.median(dz[ridge])-0.98) < 0.01
    print(hits.size, "deck returns enclosed,", ridge.sum(), "raised median candidates")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="existing Rio Hondo public input directory")
    parser.add_argument("roads", type=Path, help="historical Overpass JSON outside the checkout")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization to keep all checks active")
    ways = {w["id"]: w for w in json.loads(args.roads.read_bytes())["elements"] if w["type"] == "way"}
    source = SOURCE.read_text()
    survey(ways, WEST, "WEST", source)
    survey(ways, EAST, "EAST", source)
    bridges = (44555647, 123008632, 1062815221, 24707199, 24707198)
    assert [ways[i]["tags"]["lanes"] for i in bridges] == ["4", "2", "1", "5", "1"]
    assert all(ways[i]["tags"]["bridge"] == "yes" for i in bridges)
    ramp = np.array(axis(ways, RAMP).coords)[2:]
    q, w = deck(*ramp.T)
    ramp_start = source.index("let sections=[", source.index("fn monte_access("))
    encoded = source[ramp_start:source.index("]", ramp_start)].replace("f64", "")
    apron = np.array([list(map(float, row.split(","))) for row in re.findall(r"\(([-\d., ]+)\)", encoded)])
    assert np.max(np.abs(q-apron[:, 0])) < 0.06
    assert np.max(np.abs(w-apron[:, 1])) < 0.06
    check_structure(args.cache, source)


if __name__ == "__main__":
    main()
