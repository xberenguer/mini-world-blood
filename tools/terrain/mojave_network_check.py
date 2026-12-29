"""Independent MJN1 transport, topology and landmark checks. No map reader or GIS required."""
import argparse
from collections import Counter
from hashlib import sha256
import heapq
from math import dist
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "weather"))
from check_mojave_observation import checksum


SIZE = 1172868
DIGEST = "fbc0069a6f34fd7c20b840eff059f6359daa1db7b9551d2340ca613f9763a577"
START, END = (664401, 3998222), (385048, 3768803)
PRIMM = ((663737, 3997762), (645695, 3941587))
ONTARIO = ((449709, 3770184), (449279, 3769778), (385455, 3769089))
CIMA = ((620178, 3923267), (636431, 3900298), (622803, 3875198), (584204, 3902781))
PALMDALE = ((439405, 3817680),)
NIPTON = ((685016, 3985889), (688734, 3926630), (661003, 3927267), (640632, 3926756))
# Undirected distance checks only. Travel against a signed direction is possible.
CASES = (
    ("minimum", (), 631, 425836.217036),
    ("Ontario", PRIMM + ONTARIO, 648, 426833.108332),
    ("San Bernardino", PRIMM + ((472140, 3773242),), 711, 449824.046909),
    ("Pearblossom", PRIMM + PALMDALE, 723, 467094.123799),
    ("Searchlight", NIPTON, 769, 489855.323215),
    ("Kelso", PRIMM + CIMA, 795, 499916.312534),
    ("combined", NIPTON + CIMA + PALMDALE, 986, 603676.398437),
)


def unpack(data):
    if len(data) < 68 or checksum(data[:-4]) != int.from_bytes(data[-4:], "little"):
        raise ValueError("Invalid MJN1 checksum")
    header = struct.unpack_from("<4s15I", data)
    count, arcs, edges, total, reserved = header[11:]
    if (header[:11] != (b"MJN1", 1, 64, 32611, 320000, 4032000, 384000, 320000, 2026, 16, 8)
            or total != 68 + 16*count + 8*arcs or total != len(data)
            or count < 2 or arcs != 2*edges or reserved):
        raise ValueError("Invalid MJN1 registration or size")
    points, graph = [], []
    start, cursor = 64 + count*16, 0
    for i, (x, y, first, degree) in enumerate(struct.iter_unpack("<iiII", data[64:start])):
        if not (320000 <= x < 704000 and 3712000 < y <= 4032000 and first == cursor
                and 1 <= degree <= 32 and cursor + degree <= arcs):
            raise ValueError("Bad node or adjacency range")
        points.append((x, y))
        outgoing = {}
        previous = -1
        for _ in range(degree):
            to, kind = struct.unpack_from("<II", data, start + 8*cursor)
            if not previous < to < count or to == i or kind not in (1, 2, 3):
                raise ValueError("Invalid or unordered arc")
            outgoing[to] = kind
            previous = to
            cursor += 1
        graph.append(outgoing)
    if cursor != arcs:
        raise ValueError("Unreferenced arcs")
    for i, adjacent in enumerate(graph):
        for j, kind in adjacent.items():
            if graph[j].get(i) != kind or not 0 < dist(points[i], points[j]) <= 4096:
                raise ValueError("Missing reverse arc or bad span")
    return points, graph


def components(graph):
    seen = set()
    for start in range(len(graph)):
        if start in seen:
            continue
        found = {start}
        pending = [start]
        while pending:
            for nxt in graph[pending.pop()]:
                if nxt not in found:
                    found.add(nxt)
                    pending.append(nxt)
        seen.update(found)
        yield found


def path(points, graph, start, end):
    """Dijkstra on chord lengths, with no inference about driving directions."""
    best, parent = {start: 0.0}, {}
    queue = [(0., start)]
    while queue:
        length, i = heapq.heappop(queue)
        if i == end:
            result = [end]
            while result[-1] != start:
                result.append(parent[result[-1]])
            return result[::-1]
        if length > best[i]:
            continue
        for j in graph[i]:
            candidate = length + dist(points[i], points[j])
            if j not in best or candidate < best[j]:
                best[j] = candidate
                parent[j] = i
                heapq.heappush(queue, (candidate, j))
    raise ValueError("Disconnected waypoints")


def chain_length(points, route):
    """Reject doubled-back geometry, including reversals on adjacent carriageways."""
    if len(set(route)) != len(route):
        raise ValueError("Chain repeats a node")
    for i, j, k in zip(route, route[1:], route[2:]):
        a, b, c = points[i], points[j], points[k]
        dot = sum((y-x)*(z-y) for x, y, z in zip(a, b, c))
        if 2*dot < -dist(a, b)*dist(b, c):
            raise ValueError("Chain turns more than 120 degrees")
    return sum(dist(points[a], points[b]) for a, b in zip(route, route[1:]))


def verify(data):
    points, graph = unpack(data)
    if len(data) != SIZE or sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected MJN1 edition")
    groups = sorted(components(graph), key=len, reverse=True)
    if (len(groups), len(groups[0])) != (319, 30858):
        raise ValueError("Regional connectivity changed")
    lengths = Counter()
    for i, neighbors in enumerate(graph):
        for j, kind in neighbors.items():
            if i < j:
                lengths[kind] += dist(points[i], points[j])
    print("nodes", len(graph), "components", len(groups), "largest", len(groups[0]))
    print("metres by class", dict(sorted(lengths.items())))
    crossing = [set(graph[i].values()) for i, p in enumerate(points) if p == (385422, 3769140)]
    if crossing != [{3}, {2}]:
        raise ValueError("Arcadia overpass collapsed")
    # A through crossing without surveyed ramps cannot supply the modern interchange.
    if (points.index((450278, 3872351)) in groups[0]
            or points.index((450339, 3873386)) not in groups[0]):
        raise ValueError("Unexpected SR 58 or US 395 connectivity at Kramer Junction")
    for name, via, expected, length in CASES:
        knots = (START,) + via + (END,)
        if any(points.count(p) != 1 for p in knots):
            raise ValueError(f"Missing or ambiguous waypoint in {name}")
        ids = list(map(points.index, knots))
        route = [ids[0]]
        for a, b in zip(ids, ids[1:]):
            route.extend(path(points, graph, a, b)[1:])
        measured = chain_length(points, route)
        if len(route) != expected or abs(measured-length) > .001:
            raise ValueError(f"Unexpected chain in {name}")
        print(name, ids, len(route), f"{measured:.3f} m")
    print(len(data), DIGEST, hex(int.from_bytes(data[-4:], "little")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    source = cli.parse_args().file
    if source.is_symlink() or source.stat().st_size != SIZE:
        cli.error("Use the complete MJN1 stream")
    verify(source.read_bytes())
