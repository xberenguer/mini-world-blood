"""Offline synthetic VCH1 coverage, geometry, balance and corruption checks."""
from collections import Counter
from unittest import TestCase

from tools.neighborhood import county_frontage as src, county_home as ch
from tools.neighborhood.home_places import cell


def control(hh, zero=0, workers=0):
    return dict(occupied=hh, hh_zero=zero, workers=workers, in_housing=2*hh)


class CountyTests(TestCase):
    def test_unused_is_complement(self):
        self.assertEqual([ch.rank(k) for k in (189999, 190000, 190063, 190064, 499005,
                                               499006, 844226, 893377, 893378)],
                         [None, 0, 63, None, None, 64, 345284, 394435, None])
        seen = bytearray(ch.REST)
        ends = [3, 400, ch.REST]
        count = 0
        for k in range(ch.TOTAL):
            i = ch.rank(k)
            if i is None:
                continue
            self.assertEqual(i, count)
            group, offset = ch.lookup(ends, i)
            p = (ends[group-2] if group > 1 else 0)+offset
            self.assertLess(p, ends[group-1])
            seen[p] += 1
            count += 1
        self.assertEqual(seen, b'\1'*ch.REST)
        for i in (-1, ch.REST):
            self.assertRaises(ValueError, ch.lookup, ends, i)

    def test_rounding_and_saturation(self):
        self.assertEqual(ch.apportion(1, {'b': 1, 'a': 1}), {'a': 1})
        self.assertEqual(ch.deficits(12, {1: 1, 2: 1, 3: 2}, {1: 20*ch.MICRO}), {2: 4, 3: 8})
        self.assertEqual(ch.deficits(3, {1: 1, 2: 1}, {1: ch.MICRO}), {1: 1, 2: 2})
        self.assertRaises(ValueError, ch.apportion, 1, {1: 0})
        self.assertRaises(ValueError, ch.deficits, 1, {1: 1}, {2: 10})

    def test_side_provenance(self):
        b = src.Support(2, 0, 3, 'frontage')
        parts = {0: 1, 1: 2, 2: 4}
        chords = {k: (0, None, 0, k != 2) for k in parts}
        self.assertEqual(list(src.split_frontage(b, parts, chords)), [(0, 666667), (1, 1333333)])
        with self.assertRaises(ValueError):
            list(src.split_frontage(b, {0: 1}, chords))

    def test_same_cell_debit_and_county(self):
        a, b, c = ('a'*12, 'b'*12, 'c'*12)
        bg = {a: control(80), b: control(10), c: control(10)}
        local, other = cell(0j, 2), cell(768j, 2)
        blocks = {a+'0': src.Support(1, local, 10, 'frontage'),
                  a+'1': src.Support(1, local, 0, 'streetless'),
                  a+'2': src.Support(78, other, 0, 'streetless'),
                  b+'0': src.Support(10, 0, 0, 'county'),
                  c+'0': src.Support(10, local, 10, 'frontage')}
        audit = Counter()
        rows = ch.allocate(bg, control(100), blocks, [{a+'0': 2, c+'0': 1}],
                           [(10, ch.ENROLLED)], audit)
        # The first cell and third BG are saturated. Only the second
        # cell in BG one and the county-only BG have residual support.
        self.assertEqual({k[:3] for k in rows}, {(1, other, 3), (2, 0, 2)})
        self.assertEqual(sum(rows.values()), ch.REST)
        self.assertEqual(audit['sample_micro'], ch.ENROLLED*ch.MICRO)
        self.assertEqual(audit['scope']['county']['new'], rows[2, 0, 2, 1000, 0])

    def test_worker_universe(self):
        county = control(10, 1, 12)
        self.assertEqual(ch.rates(control(8, 3, 11), county), (0, 625, 1375))
        self.assertEqual(ch.rates(control(0), county), (4, 900, 1200))
        self.assertEqual(ch.rates(control(4, 0, 504), county), (4, 900, 1200))

    def test_domain(self):
        self.assertEqual(src.area_token(-1-1j), cell(-1-1j, 2))
        self.assertEqual(src.area_token(src.geo.ground(13823.9, 0)), 0)
        self.assertEqual(src.area_token(200000j), 0)

    def test_layout(self):
        groups = {(2, cell(0j, 2), 3, 856, 1060): 100,
                  (1, 0, 2, 750, 1200): ch.REST-100}
        buf = ch.encode(groups)
        self.assertEqual(len(buf), 64)
        self.assertEqual(ch.decode(buf), groups)
        self.assertEqual(buf, ch.encode(dict(reversed(list(groups.items())))))
        for bad in (buf[:-1], buf+b'x', buf[1:], b'', buf[:8]+bytes(4)+buf[12:],
                    buf[:24]+bytes(4)+buf[28:], buf[:-1]+bytes([buf[-1] ^ 1])):
            self.assertRaises(ValueError, ch.decode, bad)

    def test_crc_alone_is_insufficient(self):
        for k in ((0, 0, 2, 1000, 0), (1, 0, 1, 1, 1), (1, cell(0j, 2), 0, 1, 1),
                  (1, cell(0j, 1), 1, 5, 5), (1, 0, 8, 5, 5), (1, 0, 2, 1001, 0)):
            self.assertRaises(ValueError, ch.decode, ch.encode({k: ch.REST}))
