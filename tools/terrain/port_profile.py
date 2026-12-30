"""Report aggregate San Pedro Bay center crossings from a local daily PAI1.

Do not log individual positions, times, names, keys, or input paths. This is
a coverage diagnostic for the filtered archive, not a traffic census.
"""
import argparse
from collections import defaultdict
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median
import struct

if __package__:
    from .port_observations import HEADER, RECORD, crc32c
else:
    from port_observations import HEADER, RECORD, crc32c


# UTM 11N survey metres. Nearest opposing tips of the two breakwaters
# from harbor.osmql, rounded to metres. Both lines run west to east.
GATES = {"Angels": ((-1236, -38265), (-636, -38038)),
         "Queens": ((4776, -36715), (5307, -36717))}
TYPES = ("", "cargo", "tanker", "passenger", "tow", "pilot")


def unpack(value):
    return ((value & 65535) * .5 - 7000, (value >> 16) * .5 - 50000)


def crossing(gate, start, end):
    """+1 inbound or -1 outbound. Assign the transect to the north side."""
    (x, y), (u, v) = gate
    dx, dy = u-x, v-y
    s = (start[1]-y)*dx - (start[0]-x)*dy
    e = (end[1]-y)*dx - (end[0]-x)*dy
    if (s >= 0) == (e >= 0):
        return 0
    f = s / (s-e)
    hit = (start[0]-x + (end[0]-start[0])*f)*dx + (start[1]-y + (end[1]-start[1])*f)*dy
    if not 0 <= hit <= dx*dx + dy*dy:
        return 0
    return 1 if e > s else -1


def profile(data):
    if len(data) < 5788 or len(data) > 26600000:
        raise ValueError("Expected a dated UTC PAI1 pack")
    tag, size, day, n, mode = HEADER.unpack_from(data)
    if (tag != b"PAI1" or size != len(data) or day % 86400 or n != 1440 or mode != 1 or
            crc32c(data[:-4]) != struct.unpack_from("<I", data, size-4)[0]):
        raise ValueError("Invalid daily PAI1 header or checksum")
    offsets = struct.unpack_from("<1441I", data, HEADER.size)
    if offsets[0] != HEADER.size + 4*1441 or offsets[-1] != size-4:
        raise ValueError("Invalid UTC index")
    delta = [0]*86401
    counts = defaultdict(list)
    spans = 0
    for i, (a, b) in enumerate(pairwise(offsets)):
        if not 0 <= b-a <= 768 * RECORD.size or (b-a) % RECORD.size or b > size-4:
            raise ValueError("Invalid minute")
        for part in RECORD.iter_unpack(data[a:b]):
            first, last, start, end, _, _, length, width, kind, _, speed, *_ = part
            if not 0 <= first < last <= 60 or not 1 <= kind <= 5:
                raise ValueError("Invalid movement")
            spans += 1
            delta[i*60+first] += 1
            delta[i*60+last] -= 1
            if start == end:
                continue
            p, q = unpack(start), unpack(end)
            for name, gate in GATES.items():
                direction = crossing(gate, p, q)
                if direction:
                    counts[name, kind].append((direction, length, width, speed))
    busy = list(accumulate(delta))[:-1]
    return spans, sum(x > 0 for x in busy), max(busy), counts


def report(path):
    if path.stat().st_size > 26600000:
        raise ValueError("Pack too large")
    spans, seconds, peak, counts = profile(path.read_bytes())
    print(f"{spans:,} segments, {seconds:,}/86,400 seconds covered, peak {peak}")
    print("gate class in out median_length_m median_beam_m median_entry_m/s")
    for (name, k), samples in sorted(counts.items()):
        direction, length, beam, speed = zip(*samples)
        # Keep singletons out of scale and speed summaries.
        medians = [f"{median(v) / 10:.2f}" for v in (length, beam, speed)] if len(samples) >= 3 else ["-"]*3
        print(name, TYPES[k], direction.count(1), direction.count(-1), *medians)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    report(ap.parse_args().archive)
