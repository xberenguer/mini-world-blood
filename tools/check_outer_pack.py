"""Offline VFO1 checker. No input names, binary content or pilot pins are embedded."""
import struct
from argparse import ArgumentParser
from array import array
from ast import literal_eval
from bisect import bisect_right
from contextlib import ExitStack, contextmanager
from hashlib import sha256
from math import ceil, floor, hypot
import os
from pathlib import Path
import re
import stat
from struct import Struct

HEAD = Struct('<24I')
U32, WINDOW, ROUTE, KNOT, MARK, LANE, WEEK = RECORDS = tuple(
    Struct('<'+s) for s in ('I', 'III', '5I3H2BI', 'iiIHH', 'IIHBB', '8h', '168H'))
REGISTRATION = (int.from_bytes(b'VFO1', 'little'), 1798320081, 0x58053670, 0x42383bdd)
GRID = (128, 84, 256)
LIMIT = 20 << 20  # memory guard, unrelated to any edition
COLS = 'id rank n points marks meters ms counter profile flags first last x y x1 y1'.split()
HOUR = 3600000


class Invalid(ValueError):
    """Fixed labels are safe to display even for untrusted source files."""


def need(test, why):
    if not test:
        raise Invalid(why)


def crc32c(buf):
    table = []
    for i in range(256):
        for _ in range(8):
            i = (i >> 1) ^ (0x82f63b78 if i & 1 else 0)
        table.append(i)
    v = 0xffffffff
    for b in buf:
        v = table[(v ^ b) & 255] ^ (v >> 8)
    return v ^ 0xffffffff


def sections(size, start, grid, areas, *, opaque=False):
    """Explicit spans only. An adapter may pass one additional opaque region.
    This checks bounds and strides without choosing an eighth-area wire format.
    """
    x, y, side = grid
    need(0 < start <= size <= LIMIT and min(x, y, side) > 0, 'dimensions')
    need(len(areas) == 7 or (opaque and len(areas) == 8), 'area count')
    counts = []
    for i, (offset, length) in enumerate(areas):
        need(offset == start and 0 <= length <= size-offset, 'gap, overlap or overrun')
        if i < len(RECORDS):
            n, partial = divmod(length, RECORDS[i].size)
            need(not partial, 'partial record')
            counts.append(n)
        else:
            need(length > 0, 'empty extension')
        start += length
    need(start == size, 'unregistered trailing bytes')
    need(counts[0] == x*y+1, 'directory count')
    return counts


def tile_spans(target, grid, p, q):
    """Reconstruct free-flow intervals. A revisited tile owns one envelope."""
    x, y, start, _, mode = p
    if mode & 1:
        return
    cols, rows, side = grid
    dx, dy, elapsed = (q[0]-x)/64, (q[1]-y)/64, q[2]-start
    x, y = x/64+18944, y/64+10752
    # Half-tile splits and a 16-sample halo match the registered producer.
    pieces = max(1, ceil(max(abs(dx),abs(dy))/(side/2)))
    need(pieces <= 1024, 'unsupported chord length')
    for k in range(pieces):
        f, g = k/pieces, (k+1)/pieces
        a, b = sorted((x+dx*f, x+dx*g))
        c, d = sorted((y+dy*f, y+dy*g))
        begin, end = start+floor(elapsed*f), start+ceil(elapsed*g)
        for j in range(max(0,floor((c-16)/side)), min(rows,floor((d+16)/side)+1)):
            for i in range(max(0,floor((a-16)/side)), min(cols,floor((b+16)/side)+1)):
                u, v = i*side-18944, j*side-10752
                if -6243 <= u and u+side <= 4893 and -1664 <= v and v+side <= 3200:
                    continue
                tile = j*cols+i
                target[tile] = (target[tile][0] if tile in target else begin, end)


def pitch_gap(times, metres, width=1900):
    """Minimum traveled distance in width ms while both centers lie on the route.
    For piecewise linear progress it suffices to check both sets of breakpoints.
    """
    if times[-1] < width:
        return None
    def at(t):
        i = min(len(times)-2, bisect_right(times,t)-1)
        return metres[i]+(metres[i+1]-metres[i])*(t-times[i])/(times[i+1]-times[i])
    return min((at(t+width)-at(t),t) for x in times for t in (x,x-width)
               if 0 <= t <= times[-1]-width)


def audit(raw, grid, areas, start, inventory=None, *, opaque=False, groups=1):
    """Audit decoded spans. This function never grants release approval."""
    nd, nw, nr, nk, ns, nl, np = sections(len(raw), start, grid, areas, opaque=opaque)
    need(nw and nr and nd <= 65537, 'empty graph or oversized grid')
    directory, windows, routes, knots, stops, slots, weeks = [a for a, _ in areas[:7]]
    edges = array('I', (p for p, in U32.iter_unpack(memoryview(raw)[directory:windows])))
    need(edges[0] == 0 and edges[-1] == nw, 'directory sentinel')
    need(all(a <= b for a,b in zip(edges,edges[1:])), 'reversed directory')
    cursors = edges[:-1]
    if inventory is not None:
        need(inventory.readline(512).strip().split('\t') == COLS, 'inventory columns')
    stats = {'paths': nr, 'knots': nk, 'contacts': ns, 'ranges': nw,
             'curves': nl, 'profiles': np, 'streams': 0, 'metres': 0,
             'sections': sum(a < b for a,b in zip(edges,edges[1:])),
             'max trip': 0, 'max stops': 0, 'lookback_ms': 0, 'lookahead_ms': 0,
             'exact': 0, 'paired': 0, 'estimated': 0, 'held_chords': 0,
             'bridge_chords': 0, 'max_lane_vph': 0,
             'ordered': 0, 'pitch_warnings': 0, 'slot_merges': 0}
    if inventory is not None:
        stats['counter'] = 0
    need(np <= 65536 and nl <= 65536, '16-bit row overflow')
    # The camera tests five additional samples. The producer indexes
    # a 16-sample halo. A center shift must fit the remaining margin.
    lateral = max((abs(x) for row in LANE.iter_unpack(memoryview(raw)[slots:weeks])
                   for x in row), default=0) / 10
    stats['max_lateral_m'] = lateral
    need(lateral*max(hypot(.277079,.267761),hypot(.186376,.195327))+5 <= 16, 'tile halo')
    peaks = [max(row) for row in WEEK.iter_unpack(memoryview(raw)[weeks:weeks+336*np])]
    k0 = m0 = 0
    det = -.277079*.195327-.267761*.186376
    for idx in range(nr):
        first, signal, dm, anchor, key, n, m, week, lanes, rank, flags = ROUTE.unpack_from(raw, routes+32*idx)
        need(first == k0 and 2 <= n <= nk-first and signal == m0 and m <= ns-signal, 'route spans')
        need(dm and 0 < key <= 0x7fffffff and 1 <= lanes <= 8 and 1 <= rank <= 7, 'route fields')
        kind = flags & ~1
        need(kind in (2,4,8), 'route flags')
        stats[{2:'exact',4:'paired',8:'estimated'}[kind]] += 1
        need(week + (lanes if kind == 2 else 1) <= np, 'profile span')
        peak = max(peaks[week:week+lanes]) if kind == 2 else (peaks[week]+lanes-1)//lanes
        need(peak <= 8192, 'lane hour exceeds ticket stride')
        stats['max_lane_vph'] = max(stats['max_lane_vph'], peak)
        ordered = bool(m or (lanes > 1 and kind != 2))
        pad = 90000*m + 26000*lanes + 9000 if ordered else 600
        stats['ordered'] += ordered
        times, meters = [], []
        slow = merged = False
        distance = 0.0
        expected = {}
        prev = None
        for j in range(k0,k0+n):
            point = KNOT.unpack_from(raw, knots+16*j)
            x, y, ms, lane, mode = point
            need(lane < nl and mode//4 < groups and (mode < 4 or not mode & 1), 'lane or knot flags')
            if prev is None:
                need(ms == 0, 'initial time')
                origin = (round(x/64),round(y/64))
            else:
                dx, dy = x-prev[0], y-prev[1]
                need(ms > prev[2] and (dx or dy) and
                     min(dx,dy) >= -2147483648 and max(dx,dy) <= 2147483647, 'knot progression')
                delta = abs(complex(-.195327*dx+.267761*dy, .186376*dx+.277079*dy)/(64*det))
                slow |= delta*1900 < 6.4*(ms-prev[2])
                distance += delta
                stats['held_chords'] += prev[4] & 1
                stats['bridge_chords'] += (prev[4] >> 1) & 1
                tile_spans(expected, grid, prev, point)
            if ordered:
                times.append(ms)
                meters.append(distance)
            if lanes > 1:
                row = LANE.unpack_from(raw, slots+16*lane)[:lanes]
                need(all(a <= b for a,b in zip(row,row[1:])), 'reversed lanes')
                merged |= len(set(row)) != lanes
            prev = point
        stats['slot_merges'] += merged
        if ordered and slow:
            witness = pitch_gap(times, meters)
            if witness and witness[0] < 6.4-1e-8:
                stats['pitch_warnings'] += 1
                if witness[0] < stats.get('min_pitch_m',6.4):
                    stats.update(min_pitch_m=witness[0], pitch_route=idx, pitch_ms=witness[1])
        need(round(distance*10) == dm and anchor <= ms, 'distance or anchor')
        last = -1
        for j in range(m0,m0+m):
            at, ticket, speed, control, axis = MARK.unpack_from(raw,stops+12*j)
            need(last <= at <= ms and ticket and speed and control in (1,2,3) and axis <= 1, 'mark')
            need(control != 2 or max(2500, speed*40)+1959 <= 56000, 'stop bound')
            last = at
        need(expected, 'route without visible spans')
        for tile,(lo,hi) in expected.items():
            cursor = cursors[tile]
            need(cursor < edges[tile+1], 'missing window')
            record = WINDOW.unpack_from(raw, windows+12*cursor)
            need(record == (idx,lo,hi) and 0 <= lo < hi <= ms, 'range mismatch')
            cursors[tile] += 1
            stats['lookback_ms'] = max(stats['lookback_ms'], hi-anchor+pad)
            stats['lookahead_ms'] = max(stats['lookahead_ms'], anchor-lo+600)
        if inventory is not None:
            row = inventory.readline(1024)
            fields = row.rstrip('\r\n').split('\t')
            need(len(row) < 1024 and len(fields) == len(COLS), 'inventory row')
            numeric = tuple(int(v) for i,v in enumerate(fields) if i not in (7,10,11))
            need(numeric == (idx,rank,lanes,n,m,round(distance),ms,week,flags,
                             *origin,round(x/64),round(y/64)), 'inventory mismatch')
            need(fields[7] == '' or re.fullmatch('[0-9]{7}',fields[7]), 'counter format')
            need(kind == 8 or fields[7], 'missing counter')
            stats['counter'] += bool(fields[7])
        k0 += n
        m0 += m
        stats['metres'] += round(distance)
        stats['streams'] += lanes
        stats['max trip'] = max(stats['max trip'], ms)
        stats['max stops'] = max(stats['max stops'], m)
    need(k0 == nk and m0 == ns and cursors == edges[1:], 'unreferenced data')
    need(stats['lookback_ms'] <= 2*HOUR and stats['lookahead_ms'] <= HOUR, 'four-hour coverage')
    if inventory is not None:
        need(not inventory.read(1), 'extra inventory row')
    if len(areas) == 8:
        stats['opaque_bytes'] = areas[7][1]
    return stats


def trailer(data):
    need(12 <= len(data) <= 1048576, "trailer size")
    n, = struct.unpack_from("<I", data)
    first = 8+4*n
    need(2 <= n <= 16384 and first <= len(data), "group count")
    starts = struct.unpack_from(f"<{n+1}I", data, 4)
    need(starts[:2] == (0,0) and first+20*starts[-1] == len(data), "directory")
    need(all(0 < b-a <= 64 for a,b in zip(starts[1:],starts[2:])), "group length")
    for a,b,c,d,dm in struct.iter_unpack("<iiiiI", memoryview(data)[first:]):
        need(25 <= dm <= 480 and max(map(abs,(a,b,c,d))) <= 4194304
                and 0 < max(abs(c-a),abs(d-b)) <= 4096, "invalid deck stroke")
    return n


def check(raw, *, grid=GRID, inventory=None, digest=None, log=None):
    """Accept only the seven base sections and an optional validated deck table."""
    need(HEAD.size <= len(raw) <= LIMIT, 'size')
    h = HEAD.unpack_from(raw)
    need(h[:4] == REGISTRATION and h[4:7] == grid and h[7] == len(raw) and h[23] <= 1048576,
         'VFO1 registration')
    actual = sha256(raw).hexdigest()
    if digest is not None:
        need(digest == actual, 'SHA256')
    need(crc32c(memoryview(raw)[HEAD.size:]) == h[8], 'CRC32C')
    areas = list(zip(h[9:16],h[16:23]))
    groups = 1
    if h[23]:
        # The deck count includes group zero, the empty mask.
        need(h[15]+h[22]+h[23] == len(raw), 'deck offset')
        groups = trailer(memoryview(raw)[-h[23]:])
        areas.append((len(raw) - h[23], h[23]))
    stats = audit(raw, grid, areas, HEAD.size, inventory, opaque=bool(h[23]), groups=groups)
    if h[23]:
        stats['deck bytes'] = stats.pop('opaque_bytes')
        stats['deck groups'] = groups
    if log is not None:
        need(len(log) <= 8192, 'oversized log')
        fields = {}
        for line in log.splitlines():
            key, _, text = line.partition(' ')
            if key in ('Graph','Table','Header','SHA256'):
                need(key not in fields, 'duplicate log field')
                fields[key] = text
        need(len(fields) == 4 and fields['SHA256'] == actual, 'log digest')
        need(literal_eval(fields['Header']) == h, 'log header')
        table = literal_eval(fields['Table'])
        graph = literal_eval(fields['Graph'])
        need(type(table) is dict and type(graph) is dict, 'log format')
        for key in ('paths','ranges','sections','metres','streams','knots','curves','profiles',
                    'contacts','max trip','max stops') + (('counter',) if inventory is not None else ()):
            need(table.get(key) == stats[key], 'log '+key)
        if h[23]:
            for key in ('deck bytes','deck groups'):
                need(table.get(key) == stats[key], 'log '+key)
        # Slot duplicates are observable. A source lane reduction can
        # also occur on a held chord, so do not equate these statistics.
        need(graph['paths'] + graph['loops'] == stats['paths'] +
             table.get('no traversable length',0) + table.get('not visible',0), 'graph balance')
    return stats


@contextmanager
def regular(path, limit, binary=False):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK),
                   'rb' if binary else 'r', encoding=None if binary else 'utf8') as stream:
        info = os.fstat(stream.fileno())
        need(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, 'expected bounded regular file')
        yield stream


def runtime_matches(text, h):
    """Compare the source registration, including separately indexed offsets."""
    names = 'SIZE DIRECTORY WINDOWS ROUTES KNOTS MARKS LANES WEEKS'.split()
    for name, value in zip(names, (h[7],*h[9:16])):
        m = re.search(r'const\s+RIM_'+name+r'\s*:\s*u64\s*=\s*([0-9]+)\b', text)
        need(m and int(m[1]) == value, 'runtime '+name)
    data = re.search(r'fn\s+rim_checked\b[^{}]*\{.*?let\s+words\s*=\s*\[([^]]+)\]',text,re.S)
    need(data, 'unexpected runtime source')
    fields = data[1].strip().rstrip(',').split(',')
    need(tuple(int(s.strip().removesuffix('u32'),0) for s in fields) == h, 'runtime header')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('--log', type=Path)
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('--runtime', type=Path, help='also compare the Blood route registration')
    parser.add_argument('--sha256', help='independently approved lowercase hash for this edition')
    args = parser.parse_args()
    try:
        with ExitStack() as stack:
            f = stack.enter_context(regular(args.binary,LIMIT,True))
            length = os.fstat(f.fileno()).st_size
            raw = f.read(length)
            need(len(raw) == length and not f.read(1), 'changed length')
            inv = stack.enter_context(regular(args.inventory,64<<20)) if args.inventory else None
            log = stack.enter_context(regular(args.log,8192)).read(8193) if args.log else None
            stats = check(raw, inventory=inv, digest=args.sha256, log=log)
            if args.runtime:
                src = stack.enter_context(regular(args.runtime,131072)).read(131073)
                runtime_matches(src, HEAD.unpack_from(raw))
        print('SHA256 argument matched' if args.sha256 else 'Structural check only, no independent pin')
        if args.runtime:
            print('Runtime registration matched')
        print(stats)
    except Invalid as exc:
        parser.exit(1, 'Rejected VFO1 at '+str(exc)+'\n')
    except (OSError, ValueError, SyntaxError, KeyError, TypeError, RecursionError) as exc:
        parser.exit(1, 'Rejected VFO1 ('+type(exc).__name__+')\n')


if __name__ == '__main__':
    main()
