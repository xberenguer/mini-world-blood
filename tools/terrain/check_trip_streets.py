"""Prove that TRS1 drops only edges now covered by the shared I15B renderer.

Usage: python3 tools/terrain/check_trip_streets.py i15-route.bin INPUT i15-streets.bin
INPUT contains the three pinned Census ZIPs. No old pack or station JSON required.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

import numpy as np

if __package__:
    from . import i15_route, trip_grid as grid, trip_streets as streets
else:
    import i15_route
    import trip_grid as grid
    import trip_streets as streets


# The original complete TRS1 with route and side streets together.
ALL_ROADS = "49d72204484c3f1463ae71ebb25806771f8544d999a2fd5af378287fa1230c8d"


def verify(route, folder, output):
    ids, xy = grid.extent(route)
    grid.check(output, streets.EDITION[1], streets.EDITION[0])
    data = output.read_bytes()
    offsets = np.frombuffer(data, "<u4", len(xy)+1, grid.BASE)
    records = grid.BASE + offsets.nbytes
    rows = defaultdict(dict)
    for i, (start, end) in enumerate(pairwise(offsets.tolist()), 1):
        tile = data[records+8*start:records+8*end]
        for a, b, c, d in streets.RECORD.iter_unpack(tile):
            rows[i][a & 8191, b, c, d] = a >> 13

    # Reinsert the route from its exact source ranges, including the old
    # straight alignment through the inspection station. Keep the endpoint
    # streets that still have to connect through the driver's turns.
    survey = i15_route.read_lines(folder)
    restored = Counter()
    station = 0
    for _, key, first, last, stage in i15_route.LEGS:
        lo, hi = sorted((first, last))
        points = survey[key][lo:hi+1]
        e, n = streets.TRANSFORM.transform(*zip(*points))
        dm = [(round((x-grid.WEST)*10), round((y-grid.SOUTH)*10)) for x,y in zip(e,n)]
        kind = (1 if key == 110686709735 else 3, 2, 4, 2, 4, 4, 2, 1)[stage]
        for j, (a, b) in enumerate(pairwise(dm), lo):
            for i, part in streets.parts(*a, *b, ids):
                if stage == 7:
                    if rows[i].get(part) != kind:
                        raise ValueError(f"Missing local continuation at {key}/{j}")
                    continue
                if part in rows[i]:
                    raise ValueError(f"Duplicate driven axis at {key}/{j}")
                rows[i][part] = kind
                restored[stage] += 1
                if key == 11020508601175 and 10 <= j <= 12:
                    station += 1
    if [restored[i] for i in range(7)] != [28, 24, 3390, 35, 1001, 134, 22] or station != 12:
        raise ValueError("Unexpected split count on the driven route")
    # Exact equality covers all other records, including the opposite
    # carriageway, feeder ramps and roads crossing above or below.
    if sha256(streets.encode(rows, ids, len(xy))).hexdigest() != ALL_ROADS:
        raise ValueError("Reinstating the driven edges did not recover the complete survey")
    print(f"Verified {sum(restored.values())} owned spans including {station} at Mt. Pass")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("route", "folder", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.route, args.folder, args.output)
