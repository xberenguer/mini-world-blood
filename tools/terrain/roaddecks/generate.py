"""Build the optional RDK1 index from the seven pinned Vegas packets.

License for the derived road data: © OpenStreetMap contributors, ODbL 1.0.
Run with the directory containing the original packets and a new output path.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack, pack, unpack_from

import google_crc32c
import numpy as np
import shapely as sh

if __package__:
    from .roads import Q, checked, crossing, ground, survey, vector
else:
    from roads import Q, checked, crossing, ground, survey, vector

# Offset the three independently addressed urban streams. The outer and
# resident engines each have their own directory and use natural offsets.
BIAS = {"VUD1": 0, "VUC1": 1 << 21, "VFC1": 3 << 20}
PARENTS = (0x58053670, 0xd7fc0694, 0x9c5231ab, 56831826, 3967389971, 0x3a9b64d2, 3506378654)
PAGE = 8192


def original(data):
    base = len(data)-unpack_from("<I", data, 92)[0]
    count = unpack_from("<I", data, base)[0]
    ends = unpack_from(f"<{count+1}I", data, base+4)
    rows = list(iter_unpack("<4iI", data[base+8+4*count:]))
    return [set(rows[i:j]) for i, j in zip(ends, ends[1:])]


class Paths:
    def __init__(self, data):
        h = unpack_from("<24I", data)
        self.tag = tag = data[:4].decode("ascii")
        self.offsets = None
        self.groups = [set()] if tag == "VLF1" else original(data)
        point = "<i4,<i4,<u4,<u2,<u2"
        if tag == "VLF1":
            r = np.frombuffer(data, "4<i4,<u4,<u2,u1,u1,2<u4,<i4,<u4", h[14], h[6])
            self.p = np.frombuffer(data, "<i4,<i4,<u4", (h[8]-h[7])//12, h[7])
            self.starts = r["f1"].astype("i8")
            self.ranks = r["f4"]
            self.lanes = r["f5"][:, 1]
            self.base = h[7]
        elif tag == "VFO1":
            r = np.frombuffer(data, "5<u4,3<u2,u1,u1,<u4", h[18]//32, h[11])
            self.p = np.frombuffer(data, point, h[19]//16, h[12])
            self.starts = r["f0"][:, 0].astype("i8")
            self.ranks = r["f3"]
            self.count = r["f2"]
            self.offsets = np.frombuffer(data, "<i2", h[21]//2, h[14]).reshape(-1, 8)
            self.base = h[12]
        else:
            rows = [unpack_from("<4i6I2H2BH", data, 96+48*i) for i in range(h[2])]
            self.p = np.concatenate([np.frombuffer(data, point, r[10], r[4]) for r in rows])
            self.starts = np.cumsum([0]+[r[10] for r in rows[:-1]])
            self.ranks = [r[13] for r in rows]
            self.addresses = [r[4]+BIAS[tag] for r in rows]
            if tag == "VFC1":
                self.count = [r[12] if i < 8 else 3 for i, r in enumerate(rows)]
                self.offsets = np.frombuffer(data, "<i2", h[7]*8, h[6]).reshape(-1, 8)
        self.ok = np.ones(len(self.p), dtype="?")
        self.ok[self.starts-1] = False
        if tag in ("VFO1", "VFC1"):
            self.ok &= self.p["f4"] & 1 == 0
        if tag == "VFC1":
            # The two partial lanes terminate within the parent path.
            a, b, c = map(int, self.starts[4:7])
            self.ok[a:b] &= self.p["f2"][a:b] < 471438
            self.ok[b:c-1] &= self.p["f2"][b+1:c] > 140303

    def key(self, rid, m):
        if self.tag in BIAS:
            return self.addresses[rid]+16*(m-int(self.starts[rid]))
        return self.base + m*self.p.itemsize

    def flags(self, m):
        return 0 if self.tag == "VLF1" else int(self.p["f4"][m])

    def offsets_m(self, rid, m):
        if self.offsets is None:
            yield 0.
            return
        row = self.offsets[self.p["f3"][m]]
        for i in range(int(self.count[rid])):
            if self.tag == "VFC1" and (row[6] & 16 or 0 < (row[7] & 255) <= i):
                continue
            yield float(row[i])*.1

    def xy(self, m):
        return int(self.p["f0"][m]), int(self.p["f1"][m])

    def chord(self, m):
        return self.xy(m)+self.xy(m+1)

    def adjacent(self, rid, m, step):
        # A VLF1 lane can be divided into runs. Carry cover through a split
        # only if the lane ID and exact shared endpoint agree.
        j = m+step
        if 0 <= j < len(self.p) and self.ok[j]:
            return rid, j
        if self.tag != "VLF1":
            return None
        r = rid+step
        if not 0 <= r < len(self.starts) or self.lanes[r] != self.lanes[rid]:
            return None
        k = max(r, rid)
        if self.xy(int(self.starts[k])-1) != self.xy(int(self.starts[k])):
            return None
        return r, j+step


def offset_line(s, t, metres):
    # Right of travel in the same inverse projection as the lane sampler.
    z = t*(metres*Q/abs(t))
    dx = .277079*z.imag + .267761*z.real
    dy = .195327*z.real - .186376*z.imag
    return s[0]+dx, s[1]+dy, s[2]+dx, s[3]+dy


def anchors(paths, hits):
    tree = sh.STRtree(sh.points([hit.point for hit in hits]))
    p = paths.p
    for start in range(0, len(p), 32768):
        m = start + np.flatnonzero(paths.ok[start:start+32768])
        ends = np.column_stack((p["f0"][m], p["f1"][m], p["f0"][m+1], p["f1"][m+1]))
        lines = sh.linestrings(ends.reshape(-1, 2, 2))
        ix, jx = tree.query(lines, predicate="dwithin", distance=12*Q)
        for k, j in zip(ix, jx):
            at = int(m[k])
            rid = int(np.searchsorted(paths.starts, at, "right"))-1
            hit = hits[j]
            lo = hit.lower
            if paths.tag == "VFO1":
                if paths.ranks[rid] != lo[5] or bool(paths.flags(at) & 2) != bool(lo[6] & 16):
                    continue
            if paths.tag == "VLF1" and lo[5] >= 6 and paths.ranks[rid] < lo[5]-1:
                continue
            s = tuple(map(int, ends[k]))
            t = vector(s)
            ratio = t/vector(lo)
            if not t or abs(ratio.imag) > .17*abs(ratio) or (lo[5] in (7, 2) and ratio.real < 0):
                continue
            x, y = hit.point
            # Require a transverse intersection of an actual slot. A bounding
            # box hit alone cannot distinguish a vehicle travelling on top.
            for shift in paths.offsets_m(rid, at):
                lane = offset_line(s, t, shift)
                rel = ground(x-lane[0], y-lane[1])/(t/abs(t))
                if abs(rel.imag) > lo[4]/20+.6 or not -15 <= rel.real <= abs(t)+15:
                    continue
                if any((cut := crossing(lane, row, ends=True)) and cut[1] >= .16 and
                       abs(ground(cut[0][0]-x, cut[0][1]-y)) <= (lo[4]/20+.8)/hit.sine+2
                       for row in hit.top):
                    yield rid, at, hit
                    break


def distance(point, row):
    t = vector(row)
    z = ground(point[0]-row[0], point[1]-row[1])
    return abs(z - t*min(1., max(0., (z/t).real))) if t else abs(z)


def in_range(s, r, reach):
    if crossing(s, r):
        return True
    return min(distance(s[:2], r), distance(s[2:4], r),
               distance(r[:2], s), distance(r[2:4], s)) <= reach+r[4]/20


def additions(paths, hits):
    groups = defaultdict(set)
    old = {}
    for rid, at, hit in anchors(paths, hits):
        for step in (1, -1):
            pair = (rid, at) if step > 0 else paths.adjacent(rid, at, -1)
            while pair:
                r, j = pair
                flags = paths.flags(j)
                if paths.tag == "VFO1" and (flags ^ paths.flags(at)) & 2:
                    break
                s = paths.chord(j)
                t = vector(s)
                if t:
                    ratio = t/vector(paths.chord(at))
                    if ratio.real < .80*abs(ratio):
                        break
                # Conservative ground radius around the source chord. Final
                # clipping always uses the original finite widths, never this
                # search radius. Stop at turns or the first out-of-reach piece.
                pad = 19 + max(map(abs, paths.offsets_m(r, j)), default=0)
                rows = [row for row in hit.top+hit.caps if in_range(s, row, pad)]
                if not rows:
                    break
                key = paths.key(r, j)
                groups[key].update(rows)
                old[key] = paths.groups[flags//4]
                pair = paths.adjacent(r, j, step)
    return {k: tuple(sorted(rows | old[k])) for k, rows in groups.items() if rows-old[k]}


def section(entries):
    # Prefix counts into sorted (in-page byte offset, group) pairs. O(1)
    # reject for empty pages. Reuse the validated finite-deck trailer.
    keys = sorted(entries)
    base = keys[0]//PAGE*PAGE
    pages = (keys[-1]-base)//PAGE+1
    offsets = [0]*(pages+1)
    ids = {(): 0}
    pairs = bytearray()
    for key in keys:
        group = entries[key]
        if not 1 <= len(group) <= 64:
            raise ValueError("Deck list out of bounds")
        offsets[(key-base)//PAGE+1] += 1
        pairs += pack("<HH", key % PAGE, ids.setdefault(group, len(ids)))
    for i in range(pages):
        offsets[i+1] += offsets[i]
    if len(ids) > 16384 or len(keys) > 65535:
        raise ValueError("Deck directory too large")
    ends = [0]
    strokes = bytearray()
    for rows in ids:
        for row in rows:
            strokes += pack("<4iI", *row)
        ends.append(ends[-1]+len(rows))
    trailer = pack(f"<{len(ends)+1}I", len(ids), *ends)+strokes
    prefix = pack(f"<{len(offsets)}H", *offsets)
    prefix += bytes(-len(prefix) % 4)
    print(len(keys), "keys", len(ids)-1, "groups", ends[-1], "rows, max",
          max(map(len, ids)), "per group,", max(np.diff(offsets)), "per page", flush=True)
    return pack("<4I76xI", base, pages, len(keys), 96+len(prefix), len(trailer))+prefix+pairs+trailer


def generate(root):
    hits = survey(root)
    print(len(hits), "transverse crossings", flush=True)
    if len(hits) != 1372:
        raise ValueError("Unexpected road geometry")
    blocks = []
    for names in (("valley-flow",), ("mountain-traffic",),
                  ("district-traffic", "city-traffic", "freeway-interior")):
        entries = {}
        for name in names:
            found = additions(Paths(checked(root, name)), hits)
            if entries.keys() & found.keys():
                raise ValueError("Overlapping key ranges")
            print(name, len(found), flush=True)
            entries.update(found)
        blocks.append(section(entries))
    starts = [64]
    for b in blocks:
        starts.append(starts[-1]+len(b))
    payload = b"".join(blocks)
    crc = google_crc32c.value(payload)
    print("offsets", starts, "CRC32C", hex(crc))
    return pack("<4s15I", b"RDK1", 1798320081, starts[-1], crc, *PARENTS, *starts, PAGE)+payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    packet = generate(args.maps)
    print("SHA256", sha256(packet).hexdigest())
    with args.output.open("xb") as stream:
        stream.write(packet)
