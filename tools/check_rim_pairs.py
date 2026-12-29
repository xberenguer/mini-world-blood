"""Check the one-stream signal pairs against the registered VFO1 survey."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from check_outer_pack import HEAD, KNOT, MARK, ROUTE, WEEK, need
from outer_curves import ground, project
from outer_pack import clock_key


# Listed north, south, west and east. Each row gives route ID, key, OSM
# signal node, marker ordinal, hold time, far knot, weekly tickets and lamp.
PAIRS = {
    "Russell at Grand Canyon": [
        (24651, 2062339827, 5898050978, 773, 184060, 186708, 9800, (-1643.68, 3384.69)),
        (27485, 519105047, 5898050950, 1040, 87685, 90277, 9800, (-1642.92, 3394.37)),
        (28141, 2059369423, 5898050947, 1119, 61403, 63321, 38850, (-1650.06, 3389.38)),
        (39243, 1874787371, 5898050977, 3132, 64185, 66291, 38850, (-1636.53, 3389.58)),
    ],
    "Warm Springs at Cimarron": [
        (22992, 400748233, 14466135490, 660, 82069, 84894, 9800, (145.29, 3413.89)),
        (32196, 570094216, 14466135492, 1905, 82230, 84775, 9800, (146.11, 3423.29)),
        (31083, 295390722, 14466135489, 1661, 96615, 98717, 23800, (139.16, 3418.58)),
        (29066, 926576897, 14466135491, 1203, 189915, 191750, 23800, (151.75, 3418.94)),
    ],
}


def verify(path):
    with path.open("rb") as source:
        raw = source.read((11 << 20) + 1)
    need(sha256(raw).hexdigest() == "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004",
         "unregistered VFO1 pack")
    routes, points, marks, _, weeks = HEAD.unpack_from(raw)[11:16]
    counts = Counter(ROUTE.unpack_from(raw, j)[4] for j in range(routes, points, ROUTE.size))
    used = set()
    for place, arms in PAIRS.items():
        paths = []
        sundays = 0
        for direction, (idx, route, node, ordinal, stop, clear, budget, lamp) in enumerate(arms):
            p, m, _, _, key, size, n, row, count, _, flags = ROUTE.unpack_from(raw, routes + ROUTE.size*idx)
            need(route == key and counts[key] == 1 and key not in used, "shared or missing route")
            used.add(key)
            need(count == 1 and flags == 8 and m <= ordinal < m+n, "unexpected through stream")
            t, signal, _, kind, axis = MARK.unpack_from(raw, marks + MARK.size*ordinal)
            need((t, signal, kind, axis) == (stop, clock_key(node, 0, 0), 1, direction//2), "wrong signal")
            knots = [KNOT.unpack_from(raw, points + KNOT.size*j) for j in range(p, p+size)]
            before = max(j for j, z in enumerate(knots) if z[2] <= stop)
            x, y = knots[before][:2]
            u, v = knots[before+1][:2]
            bearing = ground((u-x, v-y))
            turn = bearing / abs(bearing)
            need((turn * (1j, -1j, -1, 1)[direction].conjugate()).real > 0.94, "wrong direction")
            crossing = [z for z in knots if stop < z[2] <= clear]
            need(crossing and crossing[-1][2] == clear and not any(z[4] & 1 for z in crossing),
                 "hidden or missing exit")
            paths.append({z[:2] for z in crossing})
            dx, dy = project(turn * (7.5-6j))
            x, y = crossing[-1][:2]
            need((round(x/64+dx, 2), round(y/64+dy, 2)) == lamp, "lamp moved")
            week = WEEK.unpack_from(raw, weeks + WEEK.size*row)
            need(sum(week) == budget and max(week) <= 600, "ticket or capacity change")
            sundays += week[13]
        need(all(len(a & b) == 1 for a in paths[:2] for b in paths[2:]), "lost through crossing")
        print(f"{place} has four checked signals and {sundays} Sunday 1 pm reservations")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("traffic", type=Path)
    verify(parser.parse_args().traffic)
