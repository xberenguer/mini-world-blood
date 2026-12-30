"""Nominal ground metres and polygon tests for the valley road ledger."""
from collections import defaultdict
from math import ceil, floor

from .. import outer_curves
from .. import valley_roads as roads

# Inverse of valley_roads.xy, with the common nominal ground transform.
Q = roads.Q
BOX = (roads.LEFT, roads.TOP, roads.LEFT + roads.COLS*roads.SIDE,
       roads.TOP + roads.ROWS*roads.SIDE)
STEP, OFFSET = 16, 8
CELL, BAND = 128, 32


def project(p):
    x, y = outer_curves.project(p)
    return 830.8245+x, 513.8031+y


def ground(x, y):
    return outer_curves.ground((x-830.8245, y-513.8031))


def census_bbox():
    pts = [ground(x, y) for x in BOX[::2] for y in BOX[1::2]]
    return (min(p.real for p in pts)/90000 - 115.1728,
            min(p.imag for p in pts)/111000 + 36.1142,
            max(p.real for p in pts)/90000 - 115.1728,
            max(p.imag for p in pts)/111000 + 36.1142)


def clip(a, b, box=BOX):
    """Clip a Q64 chord and return ground endpoints, or None."""
    if a == b:
        return None
    lo, hi = 0., 1.
    for i in (0, 1):
        v, d = a[i], b[i] - a[i]
        left, right = box[i]*Q, box[i+2]*Q
        if d:
            l, h = (left-v)/d, (right-v)/d
            lo, hi = max(lo, min(l, h)), min(hi, max(l, h))
        elif not left <= v <= right:
            return None
    if hi <= lo:
        return None
    p = ground(a[0]/Q, a[1]/Q)
    delta = ground(b[0]/Q, b[1]/Q) - p
    return p+lo*delta, p+hi*delta


def clipped_area(ring, box):
    # Signed area in scene coordinates. Opposite-winding holes cancel.
    for i, edge in enumerate(box):
        if not ring:
            return 0.
        inside = []
        prev = ring[-1]
        p = prev[i % 2] - edge
        for pt in ring:
            q = pt[i % 2] - edge
            if (p < 0) != (q < 0):
                t = p / (p-q)
                inside.append((prev[0]+(pt[0]-prev[0])*t, prev[1]+(pt[1]-prev[1])*t))
            if (q >= 0 if i < 2 else q <= 0):
                inside.append(pt)
            p, prev = q, pt
        ring = inside
    return sum(ring[k-1][0]*y - ring[k-1][1]*x for k, (x, y) in enumerate(ring))/2


def extent(rings, box=BOX):
    """Never impute a whole crossing block to its in-map portion."""
    if all(box[0] <= x <= box[2] and box[1] <= y <= box[3]
           for ring in rings for x, y in map(project, ring)):
        return 'inside'
    area = sum(clipped_area(list(map(project, r)), box) for r in rings)
    return 'partial' if abs(area) > 1e-6 else 'outside'


class Polygon:
    """Even-odd fill across all rings with half-open y intervals."""
    __slots__ = ('bbox', 'bands', 'key')

    def __init__(self, rings, key):
        self.key = key
        self.bands = defaultdict(list)
        xs = [p.real for ring in rings for p in ring]
        ys = [p.imag for ring in rings for p in ring]
        self.bbox = min(xs), min(ys), max(xs), max(ys)
        for ring in rings:
            for i, point in enumerate(ring):
                a, b = ring[i-1], point
                if a.imag == b.imag:
                    continue
                if a.imag > b.imag:
                    a, b = b, a
                e = (a.imag, b.imag, a.real, (b.real-a.real)/(b.imag-a.imag))
                for band in range(floor(a.imag/BAND), ceil(b.imag/BAND)):
                    self.bands[band].append(e)

    def contains(self, x, y):
        l, b, r, t = self.bbox
        if not (l <= x < r and b <= y < t):
            return False
        inside = False
        for low, high, x0, dx in self.bands.get(floor(y/BAND), ()):
            if low <= y < high and x < x0 + dx*(y-low):
                inside = not inside
        return inside


class Grid:
    def __init__(self):
        self.cells = defaultdict(list)

    def add(self, rings, key):
        poly = Polygon(rings, key)
        x0, y0, x1, y1 = poly.bbox
        for i in range(floor(x0/CELL), ceil(x1/CELL)):
            for j in range(floor(y0/CELL), ceil(y1/CELL)):
                self.cells[i, j].append(poly)

    def hit(self, p):
        x, y = p.real, p.imag
        found = None
        for poly in self.cells.get((floor(x/CELL), floor(y/CELL)), ()):
            if poly.contains(x, y):
                if found is not None:
                    return None  # ambiguous overlap
                found = poly.key
        return found


def samples(start, end, mm):
    """Both physical sides get exactly mm of frontage. No nearest fallback."""
    delta = end - start
    n = ceil(abs(delta)/STEP)
    normal = 1j*OFFSET*delta/abs(delta)
    stride = delta/n
    last = 0
    for j in range(n):
        stop = ((j+1)*mm + n//2)//n
        p = start + (j+.5)*stride
        yield p + normal, stop-last
        yield p - normal, stop-last
        last = stop
