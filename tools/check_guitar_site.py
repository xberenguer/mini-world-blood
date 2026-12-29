"""Check the guitar and the old tower on the original Strip grid, offline.

Run against the pinned Nevada extract. © OpenStreetMap contributors, ODbL.
No aerial photography, building tables or image files are written.
"""

from argparse import ArgumentParser
from hashlib import sha256
from math import dist
from pathlib import Path

import osmium

from valley_roads import SHA

GUITAR, WINGS = 1468774558, 27727143
CORNERS = {(603, 373), (630, 355), (636, 360), (609, 378)}


def strip(lat, lon):
    east = (lon + 115.1728) * 90000
    north = (lat - 36.1142) * 111000
    return (830.8245 + 0.277079 * east - 0.267761 * north,
            513.8031 - 0.186376 * east - 0.195327 * north)


def check(path):
    digest = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != SHA:
        raise ValueError("Expected the 2026-12-26 Nevada extract")
    ways = {}
    reader = osmium.FileProcessor(path, osmium.osm.WAY)
    for w in reader.with_filter(osmium.filter.IdFilter([GUITAR, WINGS])):
        ways[w.id] = ([n.ref for n in w.nodes], dict(w.tags))
    if set(ways) != {GUITAR, WINGS}:
        raise ValueError("Missing hotel geometry")
    ids = {n for nodes, _ in ways.values() for n in nodes}
    reader = osmium.FileProcessor(path, osmium.osm.NODE)
    points = {n.id: strip(n.location.lat, n.location.lon)
              for n in reader.with_filter(osmium.filter.IdFilter(list(ids)))}
    if set(points) != ids:
        raise ValueError("Missing node")
    nodes, tags = ways[GUITAR]
    if (len(nodes) != 5 or nodes[0] != nodes[-1] or tags.get("construction") != "hotel"
            or tags.get("building") != "construction" or tags.get("roof:height") != "201"):
        raise ValueError("Unexpected guitar footprint or height")
    faces = [points[n] for n in nodes[:-1]]
    snapped = [tuple(round(a) for a in p) for p in faces]
    if set(snapped) != CORNERS:
        raise ValueError(f"Wrong corners {snapped}")
    worst = max(dist(a, b) for a, b in zip(faces, snapped))
    nodes, tags = ways[WINGS]
    outline = [points[n] for n in nodes]
    limits = [round(fn(axis)) for fn in (min, max) for axis in zip(*outline)]
    if (tags.get("height") != "102 m" or tags.get("building:levels") != "30"
            or limits != [528, 372, 603, 423]):
        raise ValueError(f"Unexpected former Mirage tower {limits}")
    print(f"4 guitar corners, max residual {worst:.3f} samples. Former Mirage bounds {limits}.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("extract", type=Path)
    check(parser.parse_args().extract)
