"""Offline finite deck clips for regional traffic. Inputs use global Q64.
The only dependency outside the standard library is the shared road projection.
© OpenStreetMap contributors, ODbL 1.0.
"""
from collections import Counter, defaultdict
from math import floor
from typing import NamedTuple

from outer_curves import ground

Q = 64
CELL = 128 * Q
MIN_SINE = 0.20  # quarantine shallow and braided approaches for review


def grade(t):
    """Require positive evidence for overhead structures. Never promote a ford."""
    bridge = t.get("bridge", "no")
    layer = t.get("layer", "0")
    if bridge in ("yes", "viaduct") and layer in ("1", "2", "3", "4", "5", "6"):
        return int(layer)
    if bridge in ("no", "false", "0") and layer == "0":
        return 0
    return None


def vec(a, b):
    return ground(((b[0]-a[0])/Q, (b[1]-a[1])/Q))


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def crossing(a, b, c, d):
    """Strictly interior intersections only. Integer orientations before division."""
    u = b[0]-a[0], b[1]-a[1]
    v = d[0]-c[0], d[1]-c[1]
    r = c[0]-a[0], c[1]-a[1]
    den = cross(u, v)
    if not den:
        return None
    t, s = cross(r, v)/den, cross(r, u)/den
    if not (0 < t < 1 and 0 < s < 1):
        return None
    x, y = vec(a, b), vec(c, d)
    sine = abs((x.conjugate()*y).imag)/(abs(x)*abs(y))
    return (a[0]+t*u[0], a[1]+t*u[1]), sine


def cells(a, b):
    for i in range(min(a[0], b[0])//CELL, max(a[0], b[0])//CELL+1):
        for j in range(min(a[1], b[1])//CELL, max(a[1], b[1])//CELL+1):
            yield i, j


def strokes(track, dm):
    """Match valley_roads.append including its Q64 subchord rounding."""
    for (_, x, y), (_, u, v) in zip(track, track[1:]):
        dx, dy = u-x, v-y
        n = (max(abs(dx), abs(dy))+64*Q-1)//(64*Q)
        a, b = x, y
        for i in range(1, n+1):
            c, d = x+(dx*i+n//2)//n, y+(dy*i+n//2)//n
            yield (a, b, c, d, dm)
            a, b = c, d


def distance(p, a, b):
    """Metres to the finite pavement segment, including rounded ends."""
    u, v = vec(a, p), vec(a, b)
    t = max(0., min(1., (u/v).real)) if v else 0.
    return abs(u - t*v)


def exposure(group, x, y):
    """0..256 visible weight at a single world tap in undoubled samples."""
    p = x*Q, y*Q
    level = 256
    for a, b, c, d, dm in group:
        gap = distance(p, (a, b), (c, d)) - dm/20
        if gap <= 0:
            return 0
        # Block the physical width. Ease outward to the pavement's 1.5 m fringe.
        level = min(level, int(gap*(256/1.5)+.5))
    return level


class Hit(NamedTuple):
    upper: int
    centre: tuple
    sine: float
    pieces: tuple
    across: complex


def index(stream, width):
    """First pass. Pass valley_roads.width(tags, rank) for the pinned road pair."""
    bins = defaultdict(list)
    for w, rank, t, track in stream:
        layer = grade(t)
        if not layer:
            continue
        dm, basis = width(t, rank)
        if rank == 1 and basis == "class width" and t["highway"] in ("service", "living_street"):
            dm = min(dm, 50)
        if not 25 <= dm <= 480:
            raise ValueError("unsupported road width")
        top = tuple(strokes(track, dm))
        pins = frozenset(n for n, _, _ in track)
        for i, (a, b) in enumerate(zip(track, track[1:])):
            c, d = tuple(a[1:]), tuple(b[1:])
            for k in cells(c, d):
                bins[k].append((w, i, layer, c, d, pins, top))
    return bins


def find(bins, stream, stats=None):
    """Second pass. Keep only confirmed upper/lower pairs and actual intersections."""
    hits = defaultdict(list)
    if stats is None:
        stats = Counter()
    for w, rank, t, track in stream:
        layer = grade(t)
        if layer is None:
            continue
        for a, b in zip(track, track[1:]):
            u, v = a[1:], b[1:]
            seen = set()
            for cell in cells(u, v):
                for z, j, height, c, d, pins, top in bins.get(cell, ()):
                    if z == w or height <= layer or (z,j) in seen:
                        continue
                    seen.add((z,j))
                    event = crossing(u, v, c, d)
                    if event is None:
                        continue
                    p, sine = event
                    if sine < MIN_SINE or any(n in pins for n, _, _ in track):
                        stats["ambiguous"] += 1
                        continue
                    stats[layer, height] += 1
                    hits[w].append(Hit(z, p, sine, top, vec(c, d)/abs(vec(c, d))))
    return dict(hits)


def group(hits, way, a, b, offset_m):
    """Bind an unsplit fitted lower chord to local finite upper pavement.
    offset_m bounds the largest absolute, eased lane offset in this route.
    This only narrows search. Each actual tap still requires exposure().
    """
    if way not in hits:
        return ()
    if not 0 <= offset_m <= 3276.8:
        raise ValueError("expected unsigned bound in metres")
    out = set()
    along = vec(a,b)
    for hit in hits[way]:
        # Protect a return arm of the same way running alongside this deck.
        if along and abs((along.conjugate()*hit.across).imag) < .10*abs(along):
            continue
        half = hit.pieces[0][4]/20
        # Halo and solar reach, coordinate rounding and fitter displacement.
        reach = (half + offset_m + 24.)/hit.sine
        if distance(hit.centre, a, b) > reach:
            continue
        for row in hit.pieces:
            if distance(hit.centre, row[:2], row[2:4]) <= reach:
                out.add(row)
    return tuple(sorted(out))


class Groups:
    """Optional numeric references. Keep bits 0 (owner) and 1 (bridge) intact."""
    def __init__(self, hits):
        self.hits = hits
        self.ids = {(): 0}

    def flags(self, code, way, a, b, offset_m):
        if not 0 <= code <= 3:
            raise ValueError("incompatible point flag layout")
        if code & 1 or way not in self.hits:
            return code
        pieces = group(self.hits, way, a, b, offset_m)
        if len(pieces) > 64:
            raise ValueError("deck group exceeds the runtime capacity")
        number = self.ids.setdefault(pieces, len(self.ids))
        if number >= 1 << 14:
            raise ValueError("too many deck groups")
        return code | (number << 2)

    def payload(self):
        """Unframed LE numeric data only. The caller must bind and validate it."""
        from struct import pack
        if not 2 <= len(self.ids) <= 16384:
            raise ValueError("invalid deck table size")
        directory = bytearray(pack("<II", len(self.ids), 0))
        data = bytearray()
        for pieces in self.ids:
            for piece in pieces:
                a, b, c, d, dm = piece
                if (not 25 <= dm <= 480 or max(map(abs,piece[:4])) > 4194304 or
                        not 0 < max(abs(c-a),abs(d-b)) <= 4096):
                    raise ValueError("unrepresentable pavement stroke")
                data.extend(pack("<iiiiI", *piece))
            directory.extend(pack("<I", len(data)//20))
        if len(directory) + len(data) > 1048576:
            raise ValueError("deck payload too large")
        return bytes(directory + data)
