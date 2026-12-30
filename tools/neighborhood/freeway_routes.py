"""Build the optional two-direction US 95 VFR1 index. Python stdlib only.

No new paths or vehicle times. Follow the original directed VFO1 and VFC1
Q64 clips. Preserve the original eastern station and the independent College
owner. Book the western estimate from the two common eastern ticket lanes.
Geometry (c) OpenStreetMap contributors, Nevada 2026-12-26, ODbL 1.0.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import Struct, pack, unpack_from

H = 3_600_000
STAMP = 1798320081
VFO = (10646156, "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004")
VFC = (77444, "5fcb67d9983e29d24202d950702aa824480684de45917369d0528303a815af3a")
ROW = Struct("<IIiiIIIIiIII")
ROUTE = Struct("<IIIIIHHHBBI")
PIECE = Struct("<4i4IiIHHBBH")
POINT = Struct("<iiIHH")
WEEK = Struct("<168H")
TABLE = 64+10*ROW.size
SIZE = TABLE+2*WEEK.size
CHAINS = ((28120, 8, 14567, 9, 31724), (28688, 10, 14568, 11, 32172))
SWEEPS = {8: (), 9: (169869, 179379, 189215), 10: (259957, 299405), 11: (39050, 127121)}


def check(value, reason):
    if not value:
        raise ValueError(reason)


def packet(path, ident):
    length, digest = ident
    with Path(path).open("rb") as stream:
        data = stream.read(length+1)
    check(len(data) == length and sha256(data).hexdigest() == digest, "wrong edition: "+str(path))
    return data


def crc32c(data):
    v = 0xffffffff
    for b in data:
        v ^= b
        for _ in range(8):
            v = (v >> 1) ^ (0x82f63b78 if v & 1 else 0)
    return v ^ 0xffffffff


def cut_range(n, edge):
    # rim_pass_offset, groups of four. At -1 ms, even the earliest
    # possible stamp with +365 ms cannot pass the preceding group.
    check(n > 0 and 0 < edge < H, "empty or unsupported hour")
    first = edge*n//H//4*4
    size = min(4, n-first)
    a, b = first*H//n, (first+size)*H//n
    slack = b-a-1230*size
    check(slack >= 0, "unsupported hourly density")
    start = [a+615+1230*i for i in range(size)]
    return (first+sum(t+slack+365 < edge for t in start),
            first+sum(t-365 < edge for t in start))


def capacity(east, lanes, delta, i):
    # Minimum available in either of slots 0,1 across all rotations,
    # including skipped and repeated Pacific hours on Sundays.
    edge = (H if delta > 0 else 0)-delta
    pairs = [((i-1) % 168, i)] if delta > 0 else [(i, (i+1) % 168)]
    if i == 1:
        pairs.append((1, 1))
    if (delta > 0 and i == 3) or (delta < 0 and i == 1):
        pairs.append((1, 3))
    bound = H
    for left, right in pairs:
        for rot in range(lanes):
            n = (east[left]+rot)//lanes
            m = (east[right]+(rot+1) % lanes)//lanes
            bound = min(bound, n-cut_range(n, edge)[1]+cut_range(m, edge)[0])
    return 2*bound


def distribute(east, lanes, delta, target):
    # Change only the western estimate. Conserve every Pacific day's
    # total, use the nearest hour with guaranteed room, split ties.
    cap = [capacity(east, lanes, delta, i) for i in range(168)]
    out = [min(c, n) for c, n in zip(cap, target)]
    for i, (c, n) in enumerate(zip(cap, target)):
        if n <= c:
            continue
        day = range(24*(i//24), 24*(i//24+1))
        for _ in range(n-c):
            free = [k for k in day if out[k] < cap[k]]
            check(free, "insufficient through tickets")
            k = min(free, key=lambda j: (abs(j-i), out[j]-target[j], j))
            out[k] += 1
    for i in range(0, 168, 24):
        check(sum(out[i:i+24]) == sum(target[i:i+24]), "daily estimate changed")
    return out


def registrations(vfo, vfc):
    routes, points, held, pieces, origins, spans = {}, {}, {}, {}, {}, {}
    for chain in CHAINS:
        for i in chain[::2]:
            r = routes[i] = ROUTE.unpack_from(vfo, 978556+32*i)
            a = 2311772+16*r[0]
            p = points[i] = list(POINT.iter_unpack(vfo[a:a+16*r[5]]))
            check(r[6] == 0 and r[8] >= 2 and r[10] == (4 if i in (28120, 32172) else 8),
                  "unreviewed route")
            holds = [(u[2], v[2]) for u, v in zip(p, p[1:]) if u[4] & 1]
            if holds:
                check(all(x[1] == y[0] for x, y in zip(holds, holds[1:])), "multiple holds")
                held[i] = holds[0][0], holds[-1][1]
            spans[i] = [0, p[-1][2]]
        for j in (1, 3):
            i = chain[j]
            r = pieces[i] = PIECE.unpack_from(vfc, 96+48*i)
            a, b = chain[j-1], chain[j+1]
            check((r[6], r[11], r[7]) == (a, b, routes[a][4]), "port identity")
            p = points[i] = list(POINT.iter_unpack(vfc[r[4]:r[4]+16*r[10]]))
            check(p[0][2] == 0 and p[-1][2] == r[9], "invalid path")
            spans[i] = [0, r[9]]
            # Let per-sample ownership, not a nominal cut, choose the
            # renderer for the entire straddling body and its lights.
            spans[a][1] = r[8]+1800
            spans[b][0] = r[5]-1800
            check(spans[a][1] <= points[a][-1][2] and spans[b][0] >= 0, "short contact")
    check(held == {28120: (464914, 599914), 32172: (354304, 489159)}, "College hold")
    spans[28120][0] = held[28120][1]
    spans[32172][1] = held[32172][0]
    for i, p in points.items():
        data, table = (vfc, 27472) if i in pieces else (vfo, 10494948)
        slots = []
        for u, v in zip(p, p[1:]):
            pos = table+16*u[3]
            left, right = unpack_from("<2h", data, pos)
            check(v[2] > u[2] and right-left >= 36, "through slots")
            if i in pieces:
                check(not data[pos+12] & 16 and data[pos+14] != 1, "held lane")
            slots.append((left, right))
        if i in pieces:
            sweeps = tuple(p[j][2] for j, (a, b) in enumerate(zip(slots, slots[1:]), 1)
                           if min(a[1]-b[0], b[1]-a[0]) < 20)
            check(sweeps == SWEEPS[i], "unreviewed lane sweep")
    for direction, chain in enumerate(CHAINS):
        src = chain[0] if direction == 0 else chain[-1]
        origins[src] = 0
        for i in ((8, 9) if direction == 0 else (11, 10)):
            r = pieces[i]
            if direction == 0:
                origins[i] = origins[r[6]]+r[8]
                origins[r[11]] = origins[i]+r[9]-r[5]
            else:
                origins[i] = origins[r[11]]+r[5]-r[9]
                origins[r[6]] = origins[i]-r[8]
    return routes, origins, spans, held


def build(vfo, vfc):
    check(len(vfo) == VFO[0] and sha256(vfo).hexdigest() == VFO[1], "VFO1")
    check(len(vfc) == VFC[0] and sha256(vfc).hexdigest() == VFC[1], "VFC1")
    routes, origins, spans, held = registrations(vfo, vfc)
    rows, weeks = bytearray(), bytearray()
    for d, chain in enumerate(CHAINS):
        source, west = (chain[0], chain[-1]) if d == 0 else (chain[-1], chain[0])
        east = routes[source]
        delay = origins[west]+routes[west][3]-east[3]
        check(delay == (2318462, -2321530)[d], "signed screen")
        profile = WEEK.unpack_from(vfo, 10497716+336*east[7])
        target = WEEK.unpack_from(vfo, 10497716+336*routes[west][7])
        adjusted = distribute(profile, east[8], delay, target)
        check(min(adjusted) >= 2, "empty quota")
        for i in chain:
            a, b = spans[i]
            sweep = SWEEPS.get(i, ())
            rows.extend(ROW.pack(i, source, origins[i], delay, a, b, east[4],
                                 TABLE+len(weeks), east[3]-origins[i],
                                 *(sweep+(0,)*(3-len(sweep)))))
        weeks.extend(WEEK.pack(*adjusted))
    body = bytes(rows+weeks)
    check(len(body)+64 == SIZE, "VFR1 size")
    return pack("<4s15I", b"VFR1", STAMP, 10, SIZE, crc32c(body), 56831826, 3506378654,
                TABLE, held[28120][0], held[32172][1], 0, 0, 0, 0, 0, 0)+body


def main():
    p = ArgumentParser(description=__doc__)
    for name in ("vfo", "vfc", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    data = build(packet(args.vfo, VFO), packet(args.vfc, VFC))
    check(crc32c(data[64:]) == 935250561, "unregistered edition")
    with args.output.open("xb") as f:
        f.write(data)
    print(len(data), sha256(data).hexdigest(), "CRC32C", crc32c(data[64:]))


if __name__ == "__main__":
    main()
