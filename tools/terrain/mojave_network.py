"""Build an undirected Mojave road context layer from pinned public TIGER/Line geometry."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import pairwise
import math
from pathlib import Path
import struct
import sys

import shapefile
from pyproj import Transformer

if __package__:
    from .i15_route import LEGS, SOURCES
else:
    from i15_route import LEGS, SOURCES

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from pack_sphere import crc32c

HEADER = struct.Struct("<4s15I")
NODE = struct.Struct("<iiII")
ARC = struct.Struct("<II")
PREFIX = (b"MJN1", 1, 64, 32611, 320000, 4032000, 384000, 320000, 2026, 16, 8)
KINDS = {"S1100": 1, "S1200": 2, "S1630": 3, "S1640": 3}
TERMINALS = {str(k) for _, k, _, _, stage in LEGS if stage in (0, 7)}
# Local classifications can also carry the actual named desert links.
ADDITIONS = {
    "32003": {"Las Vegas Blvd S", "S Las Vegas Blvd", "W Flamingo Rd", "E Flamingo Rd"},
    "06071": {"Nipton Rd", "Cima Rd", "Kelbaker Rd", "Kelso Cima Rd", "National Trails Hwy", "Hst Rte 66"},
    "06037": {"Pearblossom Hwy", "Angeles Forest Hwy"},
}
# Two turns from i15_route.LEGS in the Civic Center and Baker Blvd at SR 127.
SURFACE = {(385456, 3769115), (385356, 3769189), (584136, 3902868)}
# The Census ramps at these three documented I-15 exits each continue
# through the crossroad. Retain their exact ramp-end turns, never a
# junction on the mainline under or over the same road.
DIAMONDS = {(640842, 3926531), (640632, 3926756),  # Nipton Road
            (620358, 3922869), (620178, 3923267),  # Cima Road
            (584438, 3902480), (584204, 3902781)}  # Baker
# Keep actual source vertices at the Flamingo start, state line, the shared
# Arcadia crossing, and selected road joins even when their curvature is low.
ANCHORS = SURFACE | {(664401, 3998222), (645695, 3941587), (385422, 3769140),
                     (434487, 3771473), (439405, 3817680), (436160, 3776197),
                     (661003, 3927267), (688727, 3926624), (389371, 3768959)}
PROJECT = Transformer.from_crs(4326, 32611, always_xy=True)
US95 = ("11042025562873", "11012814469225")


def continuation(before, after):
    """Two existing edges on one signed highway at an exact classification break."""
    if before[-1] != after[0]:
        raise ValueError("No shared vertex at US 95 split")
    line = [before[-2], before[-1], after[1]]
    a, b, c = [PROJECT.transform(*p) for p in line]
    dot = sum((y-x)*(z-y) for x, y, z in zip(a, b, c))
    if dot <= math.cos(math.radians(2))*math.dist(a, b)*math.dist(b, c):
        raise ValueError("US 95 heading changed")
    return line


def roads(folder):
    split = {}
    for county, digest in SOURCES.items():
        path = folder / f"tl_2026_{county}_roads.zip"
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected {path.name}")
        with path.open("rb") as stream:
            if sha256(stream.read()).hexdigest() != digest:
                raise ValueError(f"Wrong TIGER edition for {county}")
        with shapefile.Reader(str(path)) as src:
            for row in src.iterRecords():
                kind = KINDS.get(row.MTFCC)
                if row.MTFCC == "S1400" and (row.RTTYP in {"I", "S", "U", "C"}
                        or row.LINEARID in TERMINALS or row.FULLNAME in ADDITIONS[county]):
                    kind = 2
                if kind is None or (kind != 3 and not row.FULLNAME):
                    continue
                shape = src.shape(row.oid)
                if row.LINEARID in US95:
                    if (county != "32003" or row.FULLNAME != "US Hwy 95" or len(shape.parts) != 1
                            or kind != 1 + US95.index(row.LINEARID)):
                        raise ValueError("Unexpected US 95 survey")
                    split[row.LINEARID] = shape.points
                stops = [*shape.parts, len(shape.points)]
                for a, b in pairwise(stops):
                    yield kind, shape.points[a:b]
    # Supply a through-line across the S1100 to S1200 change at I-11.
    # Both edges already exist. Alias collapse retains the primary class.
    yield 2, continuation(*(split[key] for key in US95))


def fork(paths, links):
    """Group incident arms using consecutive source edges, including aliases."""
    # Separate through-lines at a geometric crossing. A merge needs a source
    # endpoint. Preserve primary and surface through-lines at the same point.
    groups = [{k} for k in sorted(links)]
    for a, b in paths:
        together = {a, b}
        keep = []
        for g in groups:
            if a in g or b in g:
                together.update(g)
            else:
                keep.append(g)
        groups = keep + [together]
    kinds = set(links.values())
    if sum(len(g) > 1 for g in groups) < 2 and not {1, 2} <= kinds:
        return {}
    # Surface roads terminating at the same overpass can continue across
    # it, while the primary through-line below has its own vertex.
    surface = {k for g in groups if len(g) == 1 for k in g if links[k] == 2}
    return {k: min(surface if k in surface else g) for g in groups for k in g}


def raw_graph(rows):
    """Key on exact survey coordinates before rounding or simplifying."""
    ids, ways = {}, []
    for kind, line in rows:
        chain = []
        for p in line:
            k = ids.setdefault(tuple(p), len(ids))
            if not chain or chain[-1] != k:
                chain.append(k)
        if len(chain) > 1:
            ways.append((kind, chain))
    east, north = PROJECT.transform(*zip(*ids))
    xy = [(round(a), round(b)) for a, b in zip(east, north)]
    adj = [{} for _ in xy]
    for kind, chain in ways:
        for a, b in pairwise(chain):
            adj[a][b] = adj[b][a] = min(kind, adj[a].get(b, kind))
    turns = {i: [] for i, x in enumerate(adj) if len(x) > 2}
    for _, chain in ways:
        for a, p, b in zip(chain, chain[1:], chain[2:]):
            if p in turns and a != b:
                turns[p].append((a, b))
    split, replacement = 0, {}
    for i, paths in turns.items():
        links = adj[i]
        if xy[i] in SURFACE and set(links.values()) == {2}:
            continue
        if xy[i] in DIAMONDS and set(links.values()) == {2, 3}:
            continue
        by_arm = fork(paths, links)
        if len(set(by_arm.values())) < 2:
            continue
        split += 1
        target = {}
        for j, k in by_arm.items():
            if k not in target:
                target[k] = len(xy)
                xy.append(xy[i])
                adj.append({})
            p = target[k]
            replacement[i, j] = p
    # Compute every split first. Two adjacent intersections can both need it.
    for (i, j), a in replacement.items():
        if j in adj[i]:
            b = replacement.get((j, i), j)
            kind = adj[i].pop(j)
            adj[j].pop(i)
            adj[a][b] = adj[b][a] = kind
    print("separated crossings", split)
    return xy, adj


def chains(adj, xy):
    """Visit maximal constant-class paths. Closed isolated rings come last."""
    def knot(v):
        return xy[v] in ANCHORS or len(adj[v]) != 2 or len(set(adj[v].values())) != 1

    seen = set()
    for knots in (True, False):
        for a, links in enumerate(adj):
            if knot(a) != knots:
                continue
            for b, kind in links.items():
                if (a, b) in seen:
                    continue
                path = [a]
                x, y = a, b
                while True:
                    seen.add((x, y))
                    seen.add((y, x))
                    path.append(y)
                    if y == a or knot(y):
                        break
                    u, v = adj[y]
                    x, y = y, u if u != x else v
                yield kind, path


def simplify(xy, path):
    # Ramer-Douglas-Peucker with a finite chord, preserving junctions.
    stack = [(0, len(path)-1)]
    while stack:
        i, j = stack.pop()
        x, y = xy[path[i]]
        u, v = xy[path[j]]
        dx, dy = u-x, v-y
        den = max(1, dx*dx+dy*dy)
        if den > 4096**2 and j > i+1:
            k = (i+j)//2
        else:
            k, best = None, 8**2
            for m in range(i+1, j):
                a, b = xy[path[m]]
                a, b = a-x, b-y
                t = max(0, min(1, (a*dx+b*dy)/den))
                d = (a-t*dx)**2+(b-t*dy)**2
                if d > best:
                    k, best = m, d
        if k is None:
            yield path[i], path[j]
        else:
            stack.extend(((k, j), (i, k)))


def clip(a, b):
    lo, hi = 0., 1.
    for x, y, m, n in zip(a, b, (320000, 3712001), (703999, 4032000)):
        if x == y:
            if not m <= x <= n:
                return
        else:
            p, q = sorted(((m-x)/(y-x), (n-x)/(y-x)))
            lo, hi = max(lo, p), min(hi, q)
    if lo < hi:
        return lo, hi


def network(rows):
    xy, source = raw_graph(rows)
    links = defaultdict(dict)

    def add_point(a, b, t):
        if t == 0:
            return a
        if t == 1:
            return b
        xy.append(tuple(round(x+(y-x)*t) for x, y in zip(xy[a], xy[b])))
        return len(xy)-1

    for kind, chain in chains(source, xy):
        for a, b in simplify(xy, chain):
            bounds = clip(xy[a], xy[b])
            if not bounds:
                continue
            lo, hi = bounds
            count = max(1, math.ceil(math.dist(xy[a], xy[b])*(hi-lo)/4094))
            left = add_point(a, b, lo)
            for i in range(1, count+1):
                right = add_point(a, b, hi if i == count else lo+(hi-lo)*i/count)
                if xy[left] != xy[right]:
                    links[left][right] = links[right][left] = min(kind, links[left].get(right, kind))
                left = right
    order = sorted(links, key=lambda n: (xy[n], n))
    rank = {n: i for i, n in enumerate(order)}
    return [(xy[i], sorted((rank[j], k) for j, k in links[i].items())) for i in order]


def pack(nodes):
    points, arcs = bytearray(), bytearray()
    for (x, y), links in nodes:
        points.extend(NODE.pack(x, y, len(arcs)//8, len(links)))
        for to, kind in links:
            arcs.extend(ARC.pack(to, kind))
    total = 68 + len(points) + len(arcs)
    data = HEADER.pack(*PREFIX, len(nodes), len(arcs)//8, len(arcs)//16, total, 0) + points + arcs
    return data + struct.pack("<I", crc32c(data))


def main():
    if __package__:
        from .mojave_network_check import verify
    else:
        from mojave_network_check import verify
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path, help="Three original 2026 TIGER/Line county roads ZIPs")
    cli.add_argument("output", type=Path, help="Fresh external mojave-network.bin")
    args = cli.parse_args()
    for path in (args.directory, args.output):
        if path.is_symlink() or path.resolve().is_relative_to(ROOT):
            cli.error("Keep the inputs and network outside Git")
    if args.output.exists():
        cli.error("Choose a fresh output path")
    raw = pack(network(roads(args.directory)))
    verify(raw)
    with args.output.open("xb") as stream:
        stream.write(raw)


if __name__ == "__main__":
    main()
