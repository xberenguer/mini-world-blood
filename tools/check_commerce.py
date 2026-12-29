"""Verify Cheyenne/Commerce routes and reproduce the modeled offset offline."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from check_outer_pack import HEAD, KNOT, LANE, MARK, ROUTE, WEEK, need


CYCLE = 95000
# Route key -> (signal key, stop, stream count, crossings in VFO1 units)
NORTH = (-96923, -143082)
SOUTH = (-96696, -142923)
ARMS = {
    1929898790: (644319721, 489582, 3, [(NORTH, 490869)]),
    368772867: (1490366981, 161499, 3, [(SOUTH, 162965)]),
    667465203: (503277863, 150390, 1, [(NORTH, 152455), (SOUTH, 153672)]),
    1059050053: (97054385, 169006, 1, [(SOUTH, 171000), (NORTH, 172144)]),
}


def approaching(before, stop):
    """Pass uniform 100 ms probes through this route's preceding signals."""
    gates = []
    for mark, key, _, kind, axis in before:
        need(kind == 1, "unexpected upstream control")
        offset = (mark + key + 47500 * axis + 1000) % CYCLE
        lag = 0
        for prev, back in gates:
            t = (prev - offset) % CYCLE
            lag = max(lag, t + back - (10 * max(t - 54000, 0) + 2) // 3)
        gates.append((offset, lag))
    for phase in range(0, CYCLE, 100):
        now = phase
        for offset, lag in gates:
            t = (now + offset) % CYCLE
            elapsed = max(0, t + lag - (now - phase))
            now += min(54000, max(0, 54000 + 3 * elapsed // 10 - t))
        yield (now + stop) % CYCLE


def verify(path):
    with path.open("rb") as source:
        raw = source.read((11 << 20) + 1)
    need(sha256(raw).hexdigest() == "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004",
         "unregistered VFO1 pack")
    routes, points, marks, lanes, weeks = HEAD.unpack_from(raw)[11:16]
    found = set()
    delay = dict.fromkeys(range(0, CYCLE, 1000), 0)
    for i in range(routes, points, ROUTE.size):
        p, m, _, _, key, size, n, row, count, _, flags = ROUTE.unpack_from(raw, i)
        if key not in ARMS:
            continue
        signal, stop, streams, crossing = ARMS[key]
        need(key not in found and count == streams and flags in (4, 8), "wrong route")
        found.add(key)
        controls = [MARK.unpack_from(raw, marks + j * MARK.size) for j in range(m, m + n)]
        index, = [j for j, c in enumerate(controls) if c[:2] == (stop, signal) and c[3] == 1]
        knots = [KNOT.unpack_from(raw, points + j * KNOT.size) for j in range(p, p + size)]
        hits = [(k[:2], k[2]) for k in knots if k[:2] in (NORTH, SOUTH)]
        need(hits == crossing, "crossing moved")
        for x, y, _, profile, deck in knots:
            if (x, y) in (NORTH, SOUTH):
                slots = LANE.unpack_from(raw, lanes + profile * LANE.size)[:count]
                need(not deck & 1 and len(set(slots)) == count, "missing through lane")
        week = WEEK.unpack_from(raw, weeks + row * WEEK.size)
        arrivals = list(approaching(controls[:index], stop))
        # Test each whole-second offset without queues. Weight by scheduled
        # traffic for the week. Guard the first 2 s and last 1 s of green.
        first, last = (2000, 44000) if streams == 3 else (61200, 78800)
        for bias in delay:
            wait = sum(max(0, CYCLE - last + first - (t + bias - last) % CYCLE)
                       for t in arrivals)
            delay[bias] += wait * sum(week)
        print(f"route {(i-routes)//ROUTE.size}, {count} streams, {sum(week)} tickets per week")
    need(found == set(ARMS), "missing arm")
    best = min(delay, key=delay.get)
    need(best == 78000, "phase changed")
    print(f"lowest weighted wait at {best} ms")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("traffic", type=Path)
    verify(parser.parse_args().traffic)
