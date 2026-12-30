"""VHP1 writer and verifier. Inputs are enrolled synthetic slots and reviewed survey groups."""
from collections import defaultdict
from math import floor
from struct import Struct

from tools.check_outer_pack import crc32c

HEADER = Struct("<4s7I")
ROW = Struct("<III")
PARENT = 0xB0AE8D96
PAIRS = 49942
SLOTS = 496147
VERSION = 1  # VNH1 enrollment, including reserved ranges and car-free samples
AREA = 1 << 25
MAX_WORDS = 64
LIMIT = 12.0


def station(line, p):
    """Closest nominal-metre chainage. Hold unresolved separate branches of the same road."""
    candidates = []
    start = 0.
    for a, b in zip(line, line[1:]):
        dz = b-a
        length = abs(dz)
        if length:
            t = max(0., min(1., ((p-a)/dz).real))
            candidates.append((abs(p-(a+t*dz)), start+t*length))
            start += length
    if not candidates:
        return None
    d, at = min(candidates)
    if d > LIMIT or any(r <= d+1.0 and abs(q-at) > 4.0 for r, q in candidates):
        return None
    return at


def continuity(line, foot, out, back):
    """Screen both VNH1 legs, including bends. A pass conveys no access right."""
    if max(abs(foot-out), abs(foot-back)) > LIMIT:
        return "gap"
    a, b, c = (station(line, p) for p in (foot, out, back))
    if None in (a, b, c):
        return "ambiguous"
    if max(abs(a-b), abs(a-c)) > LIMIT:
        return "along"
    return "near"


def cell(p, level):
    """Opaque neighborhood token. No position more precise than a 128 m cell."""
    if not 0 <= level <= 3:
        raise ValueError("unsupported resolution")
    n = 128 << level
    x = floor((p.real + 131072)/n)
    y = floor((p.imag + 131072)/n)
    if not (0 <= x < 2048 >> level and 0 <= y < 2048 >> level):
        raise ValueError("unregistered position")
    return AREA | (level << 22) | (y << 11) | x


def groups(centers):
    """At least three distinct supported footprints, never three households at one site."""
    centers = set(centers)
    seen = set()
    result = {}
    for level in range(4):
        bins = defaultdict(list)
        for p in centers:
            bins[cell(p, level)].append(p)
        for k, points in bins.items():
            if len(points) >= 3:
                for p in points:
                    if p not in seen:
                        result[p] = k
                seen.update(points)
    return result


def valid_area(token):
    if not AREA <= token < AREA + (4 << 22):
        return False
    level = (token >> 22) & 3
    return max(token & 2047, (token >> 11) & 2047) < (2048 >> level)


def encode(rows):
    """At most one group per enrolled route slot. Order cannot change the result."""
    masks = defaultdict(int)
    taken = defaultdict(int)
    n = mass = 0
    for route, j, token, weight in rows:
        if not (0 <= route < PAIRS and 0 <= j < MAX_WORDS*32 and
                valid_area(token) and 0 < weight <= 1000):
            raise ValueError("invalid place")
        key = route*MAX_WORDS + j//32
        bit = 1 << (j % 32)
        if taken[key] & bit:
            raise ValueError("repeated slot")
        taken[key] |= bit
        masks[key, token] |= bit
        n += 1
        mass += weight
    if not 0 < n <= SLOTS:
        raise ValueError("empty or oversized attachment")
    head = HEADER.pack(b"VHP1", PARENT, PAIRS, SLOTS, len(masks), n, mass, VERSION)
    return head + b"".join(ROW.pack(k, masks[k, t], t) for k, t in sorted(masks))


def decode(data, checksum, weight_of):
    """weight_of(r, j) returns zero for an absent, zero-weight or out-of-range slot."""
    if len(data) < HEADER.size or crc32c(data) != checksum:
        raise ValueError("bad attachment")
    magic, parent, pairs, slots, size, n, mass, policy = HEADER.unpack_from(data)
    if (magic, parent, pairs, slots, policy) != (b"VHP1", PARENT, PAIRS, SLOTS, VERSION):
        raise ValueError("wrong parent or enrollment")
    if not 0 < size <= n <= SLOTS or HEADER.size+ROW.size*size != len(data):
        raise ValueError("wrong table length")
    prev = (-1, 0)
    taken = total = 0
    out = {}
    for key, mask, token in ROW.iter_unpack(memoryview(data)[HEADER.size:]):
        r, word = divmod(key, MAX_WORDS)
        if key != prev[0]:
            taken = 0
        if (r >= PAIRS or (key, token) <= prev or not mask or mask & taken
                or not valid_area(token)):
            raise ValueError("invalid or overlapping masks")
        taken |= mask
        prev = key, token
        while mask:
            j = word*32 + (mask & -mask).bit_length()-1
            weight = weight_of(r, j)
            if not 0 < weight <= 1000:
                raise ValueError("invalid enrollment")
            out[r, j] = token
            total += weight
            mask &= mask-1
    if (len(out), total) != (n, mass):
        raise ValueError("wrong grouped mass")
    return out
