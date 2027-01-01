"""Offline RDK1 readback and regression checks on the registered Vegas edition."""
import argparse
from hashlib import sha256
from math import ceil
from pathlib import Path
from struct import iter_unpack, unpack_from

import google_crc32c

if __package__:
    from .generate import PAGE, PARENTS, Paths, checked, distance, vector
else:
    from generate import PAGE, PARENTS, Paths, checked, distance, vector

DIGEST = "ba3fbb5449111a653a87c7cb57d3e00e3f305c28b08eec9068334d374a0a010a"


def decode(b):
    base, pages, keys, pairs = unpack_from("<4I", b)
    end = len(b)-unpack_from("<I", b, 92)[0]
    assert base % PAGE == 0 and 0 < pages <= 8192 and 0 < keys <= 65535
    assert pairs == 96+4*((pages+2)//2) and end == pairs+4*keys
    count = unpack_from("<I", b, end)[0]
    offsets = unpack_from(f"<{count+1}I", b, end+4)
    rows = list(iter_unpack("<4iI", b[end+8+4*count:]))
    assert offsets[:2] == (0, 0) and offsets[-1] == len(rows)
    assert all(1 <= j-i <= 64 for i, j in zip(offsets[1:], offsets[2:]))
    for x, y, u, v, width in rows:
        assert 25 <= width <= 480 and 0 < max(abs(x-u), abs(y-v)) <= 4096
        assert max(map(abs, (x, y, u, v))) <= 4194304
    groups = [set(rows[i:j]) for i, j in zip(offsets, offsets[1:])]
    directory = unpack_from(f"<{pages+1}H", b, 96)
    assert directory[0] == 0 and directory[-1] == keys
    result = {}
    for page, (lo, hi) in enumerate(zip(directory, directory[1:])):
        last = -1
        assert lo <= hi
        for i in range(lo, hi):
            key, group = unpack_from("<2H", b, pairs+4*i)
            assert last < key < PAGE and 0 < group < count
            last = key
            result[base+page*PAGE+key] = groups[group]
    assert len(result) == keys
    return result


# Tuples are run or route, chord number, and a receiving world sample.
PROBES = {
    "valley-flow": [(39202, 1, -884, -2103), (208215, 3, -874, -2100),
                    (208244, 1, -871, -2097), (169898, 0, -6461, -1439),
                    (55017, 5, 2070, 1678), (55019, 5, 2071, 1679),
                    (39455, 5, 2143, 1738)],
    "mountain-traffic": [(14512, 359, -885, -2106), (14512, 358, -889, -2107),
                         (22609, 41, -869, -2090), (14512, 117, 646, -8343),
                         (22609, 234, 653, -8346), (38279, 119, -6128, -1412),
                         (31723, 0, -6127, -1433), (31682, 39, -751, 3409),
                         (34868, 4, -409, 3344), (37529, 29, 6842, -106),
                         (28775, 150, 5135, 3965)],
    "district-traffic": [(698, 140, -680, -1010), (866, 16, 1063, 972)],
    "city-traffic": [(49, 117, 3332, 1202)],
    "freeway-interior": [(10, 17, -4778, -981), (0, 57, 3930, 1411)],
}


def gap(x, y, group):
    return min((distance((64*x, 64*y), row)-row[4]/20 for row in group), default=1e6)


def fifth(paths, table):
    # Measure the last opening between the two physical footprints, in
    # metres of travel. A filled envelope or a missed end cap fails here.
    for run, metres in [(39149, 4.99), (39202, 8.2), (39236, 7.99), (39258, 7.78),
                        (208113, 8.05), (208164, 9.), (208215, 9.44), (208244, 9.49)]:
        at = int(paths.starts[run+1])-2
        rows = table[paths.key(run, at)]
        s = paths.chord(at)
        length = abs(vector(s))

        def covered(t):
            x = s[0]+(s[2]-s[0])*t/length
            y = s[1]+(s[3]-s[1])*t/length
            return gap(x/64, y/64, rows) <= 0

        cuts = []
        for i in range(ceil(length)):
            a, b = float(i), min(i+1, length)
            if covered(a) == covered(b):
                continue
            for _ in range(16):
                mid = (a+b)/2
                if covered(a) == covered(mid):
                    a = mid
                else:
                    b = mid
            cuts.append((a+b)/2)
        # The long northbound chords also cross a different pair of
        # decks. Count only the transitions in North Fifth's window.
        cuts = [t for t in cuts if -2130 <= (s[1]+(s[3]-s[1])*t/length)/64 <= -2080]
        assert len(cuts) == (6 if run == 208215 else 4), (run, cuts)
        assert abs((cuts[-2]-cuts[-3])-metres) < .01, (run, cuts)
    for run in (205077, 205111, 205135, 205150, 207734, 207766, 207797):
        for m in range(int(paths.starts[run]), int(paths.starts[run+1])-1):
            assert gap(-886.5, -2097, table.get(paths.key(run, m), ())) > 1.5


def verify(root, file):
    assert __debug__, "Run without Python optimization"
    with file.open("rb") as stream:
        b = stream.read(262109)
    assert len(b) == 262108 and sha256(b).hexdigest() == DIGEST
    head = unpack_from("<4s15I", b)
    assert head[:4] == (b"RDK1", 1798320081, len(b), google_crc32c.value(b[64:]))
    assert head[4:11] == PARENTS and head[11:] == (64, 226720, 236832, len(b), PAGE)
    tables = [decode(b[a:z]) for a, z in zip(head[11:14], head[12:15])]
    for i, (name, probes) in enumerate(PROBES.items()):
        paths = Paths(checked(root, name))
        table = tables[min(i, 2)]
        for run, chord, x, y in probes:
            m = int(paths.starts[run])+chord
            original = paths.groups[paths.flags(m)//4]
            group = table[paths.key(run, m)]
            assert original.issubset(group) and gap(x, y, original) > 0
            assert gap(x, y, group) <= 0, (name, run, chord, x, y)
        if i == 0:
            fifth(paths, table)
        if i == 1:
            for run, start in ((40953, 226), (41194, 54)):
                for chord in range(start, start+3):
                    at = int(paths.starts[run])+chord
                    assert gap(-886.5, -2097, table.get(paths.key(run, at), ())) > 1.5
    print("RDK1 OK,", sum(map(len, tables)), "chords, 8 open medians, 9 upper paths")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Readback requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", type=Path)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    verify(args.maps, args.packet)
