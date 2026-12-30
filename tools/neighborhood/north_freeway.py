"""Join the existing six Strip through streams to their northern I-15 survey.

Offline, pinned Nevada Q64 census only. No new driver demand or lamp data.
Geometry © OpenStreetMap contributors, ODbL 1.0.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from hashlib import sha256
from math import ceil
from pathlib import Path
from struct import pack

from ..outer_curves import ground, project
from ..valley_roads import crc32c
from . import neon_decks, owner_checks

# Lane 2 through 7. Preserve the original VFI1 timetable exactly. These
# former illustration offsets affect elapsed time only, never pavement.
CLOCK_X = (11.77574, 22.21415, 15.15614, 18.84029, 13.46594, 20.52722)
# First two packed points also define the illustrated approach in Blood.
# Refuse a changed survey until the shared contact and heading are reviewed.
CONTACT_X64 = (535, 1389, 715, 1210, 625, 1300)
CONTACT_DX64 = (14, 14, 15, 14, 15, 15)
SPEED = (23.3, 23.3, 26.8, 26.8, 25., 25.)
STAMP = 1798320081
END = -1664
PITCH = 3.6


def through(tags):
    """Centre of the three general through lanes, metres right of OSM axis."""
    count = int(tags['lanes'])
    hov = tags.get('hov:lanes', '|'.join([''] * count)).split('|')
    turns = tags.get('turn:lanes', '|'.join([''] * count)).split('|')
    # Three of the SB ways say 4 but retain a five-item HOV split. Use
    # the more restrictive reading for the inner lanes and no extra drivers.
    if (count, hov, tags.get('placement')) == (
            4, ['designated', 'designated', 'no', 'no', 'no'], 'right_of:4'):
        count = 5
        if not tags.get('turn:lanes'):
            turns = [''] * count
    # One six-lane split carries an additional right exit annotation.
    # The common prefix proves all three lanes we need.
    if (count == 6 and turns == [*(['none']*5), 'through;slight_right', 'slight_right']):
        turns = turns[:5] + ['slight_right']
    if len(hov) != count or len(turns) != count or tags.get('maxspeed') != '65 mph':
        raise ValueError('Review mainline lane metadata')
    usable = [i for i, (h, t) in enumerate(zip(hov, turns))
              if h in ('', 'no', 'yes') and
              (t in ('', 'none') or 'through' in t.split(';'))]
    if len(usable) < 3 or usable[2] != usable[0] + 2:
        raise ValueError(f'No three adjacent unrestricted through lanes: {tags}')
    ref = tags.get('placement', 'center')
    if ref.startswith('right_of:'):
        origin = int(ref.split(':')[1])
    elif ref.startswith('middle_of:'):
        origin = int(ref.split(':')[1]) - .5
    elif ref in ('center', 'transition'):
        origin = count / 2
    else:
        raise ValueError(f'Unsupported placement: {ref}')
    return (usable[1] + .5 - origin) * PITCH


def directions(lower):
    """Partition by shared node, never by proximity to a ramp."""
    start, ends = {}, set()
    for way, (_, _, _, nodes) in lower.items():
        if nodes[0][0] in start or nodes[-1][0] in ends:
            raise ValueError('Ambiguous freeway split')
        start[nodes[0][0]] = way
        ends.add(nodes[-1][0])
    paths = {}
    seen = set()
    for node in sorted(start.keys() - ends):
        chain = []
        while node in start:
            way = start[node]
            if way in seen:
                raise ValueError('Cycle on freeway')
            seen.add(way)
            _, _, tags, nodes = lower[way]
            offset = through(tags)
            for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
                if a[1:] != b[1:]:
                    chain.append((a[1:], b[1:], offset, (way, i)))
            node = nodes[-1][0]
        side = int(chain[0][0][1] > chain[-1][1][1])
        # Both chains start at the Strip and go north in the runtime table.
        # The passenger's right is the opposite side on the reversed chain.
        if not side:
            chain = [(b, a, -off, key) for a, b, off, key in reversed(chain)]
        if side in paths or chain[0][0][1] <= 0 or chain[-1][1][1] >= END * 64:
            raise ValueError('Incomplete north I-15 carriageway')
        paths[side] = chain
    if len(paths) != 2 or seen != lower.keys():
        raise ValueError('Unconnected motorway geometry')
    return paths


def axis(chain):
    """A metric station interpolator with finite tangents at survey breaks."""
    stations = [0.]
    vertices = []
    offsets = []
    for a, b, off, key in chain:
        if vertices and a != prev:
            raise ValueError('Disconnected vertices')
        point = ground((a[0] / 64, a[1] / 64))
        prev = b
        to = ground((b[0] / 64, b[1] / 64))
        stations.append(stations[-1] + abs(to - point))
        vertices.append(point)
        offsets.append(off)
    vertices.append(to)

    def at(s):
        j = min(max(0, bisect_right(stations, s) - 1), len(chain) - 1)
        t = (s - stations[j]) / (stations[j+1] - stations[j])
        return vertices[j] + t * (vertices[j+1] - vertices[j]), j

    def sample(s, extra):
        # Lane count and line placement can change at the same vertex.
        # Feather the measured offset in metres, never in projected pixels.
        pos, j = at(s)
        tangent = at(s + 12)[0] - at(s - 12)[0]
        shift = sum((12 - abs(i)) * offsets[at(s + 5*i)[1]]
                    for i in range(-11, 12)) / 144
        x, y = project(pos - 1j*tangent/abs(tangent)*(shift + extra))
        return x, y, chain[j][3]

    def crossing(y, extra):
        lo, hi = 0., stations[-1]
        for _ in range(42):
            mid = (lo + hi) / 2
            if sample(mid, extra)[1] > y:
                lo = mid
            else:
                hi = mid
        return hi

    return sample, crossing, stations


def knots(length, changes):
    """Preserve exact surveyed changes of level, even on a four-metre fit."""
    intervals = ceil(length / 4)
    steps = {i * length / intervals for i in range(intervals + 1)}
    for mark in changes:
        if 0 < mark < length:
            # Quantization cannot represent two almost-coincident knots.
            # Prefer the true grade station to the regular sample.
            nominal = round(mark * intervals / length) * length / intervals
            if abs(mark - nominal) < .10 and 0 < nominal < length:
                steps.discard(nominal)
            steps.add(mark)
    return sorted(steps)


def fit(chain, slot, grades):
    sample, crossing, stations = axis(chain)
    # Slots 2/3 are the outside pair, 4/5 inside, 6/7 centre.
    sign = 1 if slot % 2 else -1
    extra = (1, -1, 0)[slot // 2] * PITCH * sign
    start = crossing(0, extra)
    length = crossing(END, extra) - start
    if not 6000 < length < 8000:
        raise ValueError('Unexpected surveyed distance')
    changes = [stations[i] - start for i in range(1, len(chain))
               if grades[chain[i-1][3][0]] != grades[chain[i][3][0]]]
    steps = knots(length, changes)
    correction = CLOCK_X[slot] - sample(start, extra)[0]
    # Preserve the four-metre fit and its clock across layer changes. A
    # second fit on a tiny new chord can introduce a very sharp false turn.
    chainage = knots(length, ())
    curve = []
    elapsed = 0.
    for s in chainage:
        x, y, _ = sample(start+s, extra)
        u = max(0., 1 - s / 150.)
        z = ground((x + correction*u*u*(3-2*u), y))
        if curve:
            elapsed += 1000 * abs(z - last) / SPEED[slot]
        curve.append((x, y, elapsed))
        last = z
    rows = []
    for i, s in enumerate(steps):
        j = min(len(curve)-2, bisect_right(chainage, s)-1)
        t = (s-chainage[j]) / (chainage[j+1]-chainage[j])
        x, y, tick = (a+(b-a)*t for a, b in zip(curve[j], curve[j+1]))
        mid = .5*(s+steps[i+1]) if i+1 < len(steps) else s
        key = sample(start+mid, extra)[2]
        row = round(64*x), round(64*y), round(tick), key
        if rows and (row[2] <= rows[-1][2] or row[:2] == rows[-1][:2]):
            raise ValueError('Degenerate north freeway segment')
        rows.append(row)
    if rows[0][1] != 0 or rows[-1][1] != 64*END:
        raise ValueError('Missed map boundary')
    start_x = CONTACT_X64[slot]
    if rows[0][:2] != (start_x, 0) or rows[1][:2] != (start_x - CONTACT_DX64[slot], -68):
        raise ValueError('Review I-15 contact and heading in i15splice.blood')
    return rows


def compile_routes(db):
    lookup, crossings, lower, _ = neon_decks.prepare(db)
    if len(crossings) != 14 or len(lower) != 112:
        raise ValueError('Review the I-15 crossing survey')
    chains = directions(lower)
    grades = {way: neon_decks.od.grade(tags)
              for way, (_, _, tags, _) in lower.items()}
    groups = neon_decks.od.Groups({})
    directory, points = bytearray(), bytearray()
    for slot in range(6):
        rows = fit(chains[slot % 2], slot, grades)
        begin = 96 + 6*48 + len(points)
        for i, (x, y, tick, key) in enumerate(rows):
            grade = grades[key[0]]
            refs = set(lookup.get(key, ()))
            for near in (i-1, i+1):
                if 0 <= near < len(rows):
                    other = rows[near][3]
                    if grades[other[0]] == grade:
                        refs.update(lookup.get(other, ()))
            code = neon_decks.bind(groups, {key: tuple(sorted(refs))}, *key,
                                   2 if grade else 0)
            points.extend(pack('<iiIhH', x, y, tick, 0, code))
        end = begin + len(rows)*16
        left = min(x for x, _, _, _ in rows) // 64
        right = max(x for x, _, _, _ in rows) // 64
        directory.extend(pack('<4i6I2H2BH', left-9, END-9, right+10, 10,
                              begin, end, end, slot+2, 0, rows[-1][2],
                              len(rows), 0, 1, 7, 0))
    decks = groups.payload()
    payload = directory + points + decks
    header = pack('<4s5I68xI', b'VFI1', STAMP, 6, 96 + len(payload),
                  crc32c(payload), len(points) // 16, len(decks))
    return header + payload


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with owner_checks.database(args.database) as db:
        raw = compile_routes(db)
    with args.output.open('xb') as fp:
        fp.write(raw)
    print(len(raw), sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
