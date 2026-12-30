"""Regenerate Barcelona gate stationing from the dated OSM service lanes."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path

from bcn_port_survey import STAMP, axis, world

WAYS = [*range(1021642206, 1021642215), 1021642216, 1021502417, 1021502418, 1021502419]
QUERY = f'[out:json][date:"{STAMP}"];way(id:{",".join(map(str, WAYS))});out geom;'
PIN = "6b16f2f597273169a84f2690e7819790592515a717ad9c2f1384f6bfb75881cf"


def survey(path):
    rows = {o["id"]: o for o in json.loads(path.read_bytes())["elements"]
            if o["type"] == "way" and o["id"] in WAYS}
    geom = {str(key): o["geometry"] for key, o in rows.items()}
    if sha256(json.dumps(geom, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != PIN:
        raise ValueError("gate survey changed")
    for key in WAYS[:9] + [1021502419]:
        t = rows[key]["tags"]
        if t.get("oneway") != "yes" or t.get("highway") != "service":
            raise ValueError("change in one-way service access")
    if (rows[1021642216]["tags"].get("building") != "roof" or
            rows[1021502418]["tags"].get("junction") != "roundabout"):
        raise ValueError("canopy or roundabout no longer matches")
    _, local = axis((-258.7685258, -4426.447216), (255.0799577, -3387.3605))
    return [[local(world(p)) for p in geom[str(key)]] for key in WAYS]


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def steer(points):
    """Round the long centreline bends within the mapped carriageway."""
    result = points[:1]
    for a, b, c in zip(points, points[1:], points[2:]):
        before, after = dist(a, b), dist(b, c)
        if before < 1 or after < 1:
            raise ValueError("duplicate lane vertex")
        cosine = sum((x-y)*(z-y) for x, y, z in zip(a, b, c))/(before*after)
        if cosine < -.98:
            result.append(b)
            continue
        trim = min(10., .44*before, .44*after)
        start = mix(b, a, trim/before)
        end = mix(b, c, trim/after)
        for f in (0., .25, .5, .75, 1.):
            result.append(mix(mix(start, b, f), mix(b, end, f), f))
    return result + points[-1:]


def cross(a, b):
    return a[0]*b[1]-a[1]*b[0]


def diff(a, b):
    return a[0]-b[0], a[1]-b[1]


def pack(route, roof):
    at = 0.
    hits = []
    words = []
    route = [(round((x+200)*20), round(y*20)) for x, y in route]
    for i, (x, y) in enumerate(route):
        if not (0 <= x < 65536 and 0 <= y < 65536):
            raise ValueError("route outside local metres")
        if i:
            prev = route[i-1]
            a = prev[0]/20 - 200, prev[1]/20
            b = x/20 - 200, y/20
            size = dist(a, b)
            if size < .05:
                raise ValueError("adjacent controls round to same point")
            for c, d in zip(roof, roof[1:]):
                det = cross(diff(b, a), diff(d, c))
                if abs(det) < 1e-10:
                    continue
                t = cross(diff(c, a), diff(d, c)) / det
                u = cross(diff(c, a), diff(b, a)) / det
                if 0 <= t < 1 and 0 <= u < 1:
                    hits.append(at + t*size)
            at += size
        words.extend([round(at * 1000), x*65536+y])
    hits.sort()
    if roof and not (len(hits) == 2 and 6.14 < hits[1]-hits[0] < 6.19):
        raise ValueError("lane misses the surveyed canopy")
    return words, round(sum(hits) * 500)


def render(source):
    roads = survey(source)
    lines, offsets, stops = [], [0], []
    for i, path in enumerate(roads[:8]):
        if i:
            branch = roads[0] if i < 4 else roads[7]
            if path[-1] not in branch:
                raise ValueError("entrance does not reach the next lane")
            path = path + branch[branch.index(path[-1])+1:]
            if i >= 4:
                path += roads[0][roads[0].index(path[-1])+1:]
        if path[-1] != roads[8][0]:
            raise ValueError("entrance does not reach shared exit")
        words, middle = pack(steer(path), roads[9])
        lines.extend(words)
        stops.append(middle)
        offsets.append(len(lines))

    lead, _, east, circle, fork = roads[8:]
    # Respect counterclockwise circulation and the signed departure.
    ring = circle[circle.index(lead[-1]):] + circle[1:circle.index(fork[0])+1]
    if ring[0] != lead[-1] or ring[-1] != fork[0] or fork[1] != east[-1]:
        raise ValueError("disconnected eastern exit")
    tail, _ = pack(steer(lead + ring[1:] + [fork[1], east[-2], east[-3]]), [])
    lines.extend(tail)
    offsets.append(len(lines))
    code = ["namespace projector", "",
            "// OpenStreetMap contributors, ODbL 1.0. See docs/BARCELONA-PORT.md.",
            "// tools/bcn_port_gate.py. Alternating millimetres and 5 cm x/y.",
            "// Offsets 0 to 7 point to approaches, 8 to the common exit."]
    for name, width, table in [("offsets", "u64", offsets), ("roof", "u32", stops),
                               ("ways", "u32", lines)]:
        code += [f"priv fn bcn_gate_{name}()->[{width};{len(table)}] {{", "    ["]
        for i in range(0, len(table), 10):
            code += ["        " + ",".join(str(n) + (width if i+j == 0 else "")
                                          for j, n in enumerate(table[i:i+10])) + ","]
        code += ["    ]", "}", ""]
    return "\n".join(code)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("osm", type=Path, nargs="?")
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    if opts.osm is None:
        print(QUERY)
    else:
        data = render(opts.osm)
        if opts.check:
            path = Path(__file__).resolve().parents[1] / "src/bcnportlanes.blood"
            if path.read_text() != data:
                raise SystemExit("Barcelona gate stationing changed")
            print("eight measured approaches, canopy intersections and shared exit agree")
        else:
            print(data, end="")
