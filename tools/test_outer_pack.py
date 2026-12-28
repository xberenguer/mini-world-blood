"""Synthetic VFO1 regression cases. No survey files or external modules."""
from hashlib import sha256
from io import StringIO
import struct
import unittest

import check_outer_pack as v


def envelope(parts, grid):
    starts, sizes = [], []
    cursor = v.HEAD.size
    for block in parts:
        starts.append(cursor)
        sizes.append(len(block))
        cursor += len(block)
    payload = b''.join(parts)
    return v.HEAD.pack(*v.REGISTRATION, *grid, cursor, v.crc32c(payload),
                       *starts, *sizes, 0) + payload


def fixture(n=1, cols=2, marked=False, held=False):
    # A straight 300-sample chord, split into three one-second pieces.
    # Piece 2 touches the next tile's 16-sample halo exactly.
    grid = (cols, 1, 256)
    starts = [0] + [n] + [2*n]*(cols-1)
    index = b''.join(v.U32.pack(x) for x in starts)
    windows = b''.join(v.WINDOW.pack(i, max(tile,int(held))*1000, 3000)
                       for tile in range(min(cols,2)) for i in range(n))
    points, routes, controls = bytearray(), bytearray(), bytearray()
    count = 3 if held else 2
    x, y = (-18944+40)*64, (-10752+40)*64
    dm = round(300 * 6.735696431046359**.5 * 10)
    for i in range(n):
        routes += v.ROUTE.pack(i*count, i if marked else 0, dm, 1000, i+1,
                               count, int(marked), 0, 2, 5, 8)
        points += v.KNOT.pack(x, y, 0, 0, int(held))
        if held:
            points += v.KNOT.pack(x+100*64, y, 1000, 0, 2)
        points += v.KNOT.pack(x+300*64, y, 3000, 0, 0)
        if marked:
            controls += v.MARK.pack(2200, 23, 130, 1, 0)
    return grid, [index,windows,routes,points,controls,
                  v.LANE.pack(-18,18,0,0,0,0,0,0), v.WEEK.pack(*([101]*168))]


class OuterPack(unittest.TestCase):
    def test_deck_registration(self):
        grid, parts = fixture()
        def pack(code, dm=30):
            struct.pack_into('<H', parts[3], 14, code)
            raw = envelope(parts, grid)
            tail = struct.pack('<4I4iI', 2, 0, 0, 1, 0, 0, 10, 20, dm)
            words = list(v.HEAD.unpack_from(raw))
            payload = raw[v.HEAD.size:] + tail
            words[7] += len(tail)
            words[8] = v.crc32c(payload)
            words[23] = len(tail)
            return v.HEAD.pack(*words) + payload
        stats = v.check(pack(4), grid=grid)
        self.assertEqual(stats['deck groups'], 2)
        self.assertEqual(stats['deck bytes'], 36)
        for code, width in [(4,0), (4,481), (5,30), (8,30)]:
            with self.assertRaises(ValueError):
                v.check(pack(code,width), grid=grid)

    def test_repin_and_resize(self):
        for n, cols in [(1,1),(2,2),(4,5)]:
            grid, parts = fixture(n, cols, marked=True)
            raw = envelope(parts, grid)
            self.assertLess(len(raw), 1024)
            stats = v.check(raw, grid=grid, digest=sha256(raw).hexdigest())
            self.assertEqual((stats['paths'],stats['ranges']), (n,n*min(cols,2)))
            self.assertEqual(stats['max_lane_vph'], 51)
            self.assertEqual(stats['lookback_ms'], 153000)
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                v.check(raw, grid=grid, digest='0'*64)
            with self.assertRaisesRegex(ValueError, 'registration'):
                v.check(raw)  # CLI real grid stays registered.

    def test_hold_then_bridge(self):
        grid, parts = fixture(held=True)
        stats = v.check(envelope(parts,grid),grid=grid)
        self.assertEqual((stats['held_chords'],stats['bridge_chords']), (1,1))
        self.assertEqual(stats['lookahead_ms'],600)
        parts[1] = v.WINDOW.pack(0,0,3000) + parts[1][12:]
        with self.assertRaisesRegex(ValueError,'range mismatch'):
            v.check(envelope(parts,grid),grid=grid)

    def test_corruption_and_short_reads(self):
        grid, parts = fixture()
        raw = envelope(parts,grid)
        self.assertEqual(v.crc32c(b'123456789'),0xe3069283)
        for n in range(len(raw)):
            with self.assertRaises(ValueError):
                v.check(raw[:n],grid=grid)
        for at in [*range(0,96,4),*v.HEAD.unpack_from(raw)[9:16],len(raw)-1]:
            data = bytearray(raw)
            data[at] ^= 1
            with self.subTest(at=at), self.assertRaises(ValueError):
                v.check(data,grid=grid)
        with self.assertRaises(ValueError):
            v.check(raw+b'X',grid=grid)

    def test_resealed_bad_indices(self):
        grid, parts = fixture(2,marked=True)
        for section, at, fmt, bad in [
            (0,0,'I',1), (0,4,'I',5), (0,8,'I',3), (1,0,'I',2), (1,12,'I',0),
            (1,4,'I',1), (1,8,'I',3001), (2,0,'I',1), (2,4,'I',2), (2,8,'I',1),
            (2,12,'I',3001), (2,20,'H',1), (2,22,'H',3), (2,24,'H',1),
            (2,26,'B',9), (2,28,'I',2), (3,12,'H',1), (3,24,'I',0),
            (4,0,'I',3001), (4,11,'B',2), (5,0,'h',20), (5,0,'h',-500), (6,0,'H',18000)]:
            clone = list(parts)
            clone[section] = bytearray(clone[section])
            struct.pack_into('<'+fmt,clone[section],at,bad)
            with self.subTest(section=section,at=at), self.assertRaises(ValueError):
                v.check(envelope(clone,grid),grid=grid)
        parts[0] = b''.join(v.U32.pack(x) for x in (0,3,2,4))
        with self.assertRaisesRegex(ValueError,'reversed directory'):
            v.check(envelope(parts,(3,1,256)),grid=(3,1,256))

    def test_exact_lane_profiles(self):
        grid, parts = fixture()
        struct.pack_into('<I',parts[2],28,2)
        parts[6] += v.WEEK.pack(*([83]*168))
        stats = v.check(envelope(parts,grid),grid=grid)
        self.assertEqual((stats['ordered'],stats['max_lane_vph']), (0,101))
        self.assertEqual(stats['lookback_ms'],2600)

    def test_opaque_eighth_bounds_only(self):
        grid, parts = fixture()
        raw = envelope(parts,grid)
        h = v.HEAD.unpack_from(raw)
        spans = list(zip(h[9:16],h[16:23]))
        tail = (len(raw),4)
        more = raw+b'????'
        stats = v.audit(more,grid,spans+[tail],96,opaque=True)
        self.assertEqual(stats['opaque_bytes'],4)
        with self.assertRaises(ValueError):
            v.audit(more,grid,spans+[tail],96)
        for suffix in [[],[(len(raw)-1,5)],[(len(raw)+1,3)],[(len(raw),5)],
                       [(len(raw),3)], [tail,tail]]:
            with self.assertRaises(ValueError):
                v.audit(more,grid,spans+suffix,96,opaque=True)
        # Even a resealed VFO1 cannot silently activate an extension.
        more = bytearray(more)
        struct.pack_into('<II',more,28,len(more),v.crc32c(more[96:]))
        with self.assertRaises(ValueError):
            v.check(more,grid=grid)

    def test_inventory_and_log(self):
        grid, parts = fixture()
        raw = envelope(parts,grid)
        item = '0 5 2 2 0 779 3000 - 0 8 1 2 -18904 -10712 -18604 -10712'
        lines = '\t'.join(v.COLS)+'\n'+item.replace(' - ', '  ').replace(' ','\t')+'\n'
        stats = v.check(raw,grid=grid,inventory=StringIO(lines))
        def log():
            return (f'Graph {dict(paths=1,loops=0)}\nTable {stats}\n'
                    f'Header {v.HEAD.unpack_from(raw)}\nSHA256 {sha256(raw).hexdigest()}\n')
        v.check(raw,grid=grid,inventory=StringIO(lines),log=log())
        stats['ranges'] += 1
        with self.assertRaisesRegex(ValueError,'log ranges'):
            v.check(raw,grid=grid,inventory=StringIO(lines),log=log())
        for bad in [lines.replace('3000','3001'), lines+'x', lines.split('\n')[0]]:
            with self.assertRaises(ValueError):
                v.check(raw,grid=grid,inventory=StringIO(bad))

    def test_runtime_identity_is_separate_from_layout(self):
        grid, parts = fixture()
        h = v.HEAD.unpack_from(envelope(parts,grid))
        names = 'SIZE DIRECTORY WINDOWS ROUTES KNOTS MARKS LANES WEEKS'.split()
        src = '\n'.join(f'const RIM_{name}:u64={offset}' for name, offset
                        in zip(names,(h[7],*h[9:16])))
        src += '\nfn rim_checked(raw:[u8])->bool {let words=[' + ','.join(map(str,h)) + ']}'
        v.runtime_matches(src,h)
        for bad in (src.replace('RIM_KNOTS','OTHER'), src.replace('96,','97,')):
            with self.assertRaises(ValueError):
                v.runtime_matches(bad,h)

    def test_following_bound(self):
        self.assertEqual(v.pitch_gap([0,1900],[0,6.4]), (6.4,0))
        self.assertEqual(v.pitch_gap([0,100,2000,2300],[0,9,15,24]), (6,100))
        self.assertIsNone(v.pitch_gap([0,1800],[0,12]))


if __name__ == '__main__':
    unittest.main()
