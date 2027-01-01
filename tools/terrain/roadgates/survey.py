"""Offline same-level approach evidence for the registered Nevada schedules.

Geometry © OpenStreetMap contributors, ODbL 1.0. Keep the PBF, packs and
node index private. No locations, names or trips in the Blood table.
"""
from bisect import bisect_right
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from struct import Struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from check_outer_pack import HEAD, KNOT, LANE, MARK, ROUTE, WEEK
from outer_curves import ground
from outer_pack import clock_key
from valley_roads import SHA, xy

DIGESTS = {
    'city-traffic.bin': 'ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af',
    'district-traffic.bin': '3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2',
    'mountain-traffic.bin': 'bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004',
    'district-visits.bin': '0f850b0c84811803e1ff60a54513bccb95f35656242642d4e797cb51b61bdc4b',
}
CITY = Struct('<4i6I2H2BH')
# Existing paired controllers, stop queues, closure, visits, continuations.
OWNED = {24651, 27485, 28141, 39243, 22992, 32196, 31083, 29066,
         355, 10964, 30978, 31447, 1527, 5253, 6359, 6360, 6279, 6280, 7453, 7454,
         8743, 24855, 32826, 34970, 29430, 32469, 41024, 41025,
         28187, 28188, 28774, 35919}
KEYS = {1489270602, 294934084, 755172026, 2118634043, 1929898790, 368772867,
        667465203, 1059050053, 146605808, 676994295, 1464884203, 979572008,
        109433474, 573115781, 1903053110, 1168013514, 2139051700}
EXIT = {744, 939, 1845, 2077, 2505, 2932}  # rim_exit_crossing


def checked(root, name):
    with (root/name).open('rb') as src:
        data = src.read(12 << 20)
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError('unregistered '+name)
    return data


def metres(q):
    return ground((q[0]/64, q[1]/64))


@dataclass
class Pathway:
    owner: str
    index: int
    key: int
    marks: list
    at: int
    time: list
    pos: list
    lanes: list
    flags: list
    peak: int
    dedicated: bool

    def locate(self, t):
        return max(0, min(len(self.time)-2, bisect_right(self.time, t)-1))

    def point(self, t):
        i = self.locate(t)
        a, b = self.time[i:i+2]
        return self.pos[i]+(self.pos[i+1]-self.pos[i])*((t-a)/(b-a))


def paths(root):
    visits = checked(root, 'district-visits.bin')
    for owner, name in zip('CDR', DIGESTS):
        b = checked(root, name)
        head = HEAD.unpack_from(b)
        regional = owner == 'R'
        for i in range((head[12]-head[11])//32 if regional else head[2]):
            if regional:
                p, m, _, _, key, n, count, w, streams, rank, flags = ROUTE.unpack_from(b, head[11]+32*i)
                first, at, week = head[12]+16*p, head[13]+12*m, head[15]+336*w
                reserved = i in OWNED or key in KEYS or flags not in (4, 8) or rank >= 6
            else:
                *_, first, at, week, key, _, _, n, count, streams, _, _ = CITY.unpack_from(b, 96+i*48)
                reserved = owner == 'D' and visits[32+i] != 0
            if not count:
                continue
            marks = [(j, *MARK.unpack_from(b, at+12*j)) for j in range(count)
                     if not regional or m+j not in EXIT]
            if not any(mark[4] == 1 for mark in marks):
                continue
            knots = list(KNOT.iter_unpack(b[first:first+n*16]))
            lanes = [LANE.unpack_from(b, head[14]+16*k[3])[:streams] for k in knots] if regional else [(0,)]*n
            peak = max(WEEK.unpack_from(b, week))
            yield Pathway(owner, i, key, marks, at, [k[2] for k in knots], list(map(metres, knots)),
                          lanes, [k[4] for k in knots], peak, reserved)


def index(pbf, routes):
    """Restrict the two serial PBF passes to the vicinity of signal approaches."""
    import osmium
    with pbf.open('rb') as src:
        digest = sha256()
        for chunk in iter(lambda: src.read(1 << 20), b''):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError('expected the registered Nevada PBF')
    buckets = set()
    origin = ground((830.8245, 513.8031))
    for r in routes:
        for _, ms, _, _, kind, _ in r.marks:
            if kind != 1:
                continue
            p = r.point(ms)-origin
            lon, lat = int((-115.1728+p.real/90000)*2000//1), int((36.1142+p.imag/111000)*2000//1)
            buckets.update((lon+i, lat+j) for i in range(-2, 3) for j in range(-2, 3))

    def read(kind):
        return osmium.FileProcessor(pbf, kind, thread_pool=osmium.io.ThreadPool(1))

    locations, signals = {}, {}
    for n in read(osmium.osm.NODE):
        loc = n.location
        if (loc.x//5000, loc.y//5000) not in buckets:
            continue
        locations[n.id] = xy(n)
        if (n.tags.get('highway') == 'traffic_signals' or n.tags.get('crossing') == 'traffic_signals'
                or n.tags.get('crossing:signals') == 'yes'):
            signals[n.id] = clock_key(n.id, 0, 0)

    # A signal key alone does not establish a crossing. Require a shared
    # vertex on two named ground roads. No bridge or grade inference.
    roads = {}
    classes = {'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified'}
    for w in read(osmium.osm.WAY).with_filter(osmium.filter.KeyFilter('highway')):
        name = w.tags.get('name')
        if not name or w.tags['highway'] not in classes:
            continue
        if any(w.tags.get(k) not in (None, 'no', '0') for k in ('bridge', 'tunnel', 'layer', 'covered')):
            continue
        for n in w.nodes:
            if n.ref not in locations:
                continue
            if n.ref not in roads:
                roads[n.ref] = name
            elif roads[n.ref] != name:
                roads[n.ref] = None
    return [(node, *locations[node], signals.get(node, 0), name is None)
            for node, name in roads.items() if name is None or node in signals]
