"""Public, synthetic tests for the aggregate neighborhood attachment."""
from unittest import TestCase
from . import home_places as hp


class FootprintTests(TestCase):
    def test_households_cannot_pad_a_group(self):
        self.assertEqual(hp.groups([0j]*500), {})
        self.assertEqual(hp.groups([0j, 1j, 2j, 1j]), dict.fromkeys([0j,1j,2j], hp.cell(0j,0)))

    def test_coarse_fallback_and_negative_grid(self):
        group = hp.groups([0j, 1j, 130j])
        self.assertEqual(set(group.values()), {hp.cell(0j, 1)})
        self.assertNotEqual(hp.cell(-1j, 0), hp.cell(1j, 0))
        self.assertFalse(hp.valid_area(hp.AREA-1))
        self.assertFalse(hp.valid_area(hp.AREA | (3 << 22) | 256))
        with self.assertRaises(ValueError):
            hp.cell(0j, 4)

    def test_long_block_depends_on_both_legs(self):
        line = (0j, 500+0j)
        self.assertEqual(hp.continuity(line, 25, 13, 37), "near")
        self.assertEqual(hp.continuity(line, 25, 13, 37.01), "gap")
        self.assertEqual(hp.continuity(line, 480, 10, 10), "gap")

    def test_hairpin_and_missing_centerline(self):
        line = (0j, 30+0j, 30+8j, 8j)
        self.assertEqual(hp.continuity(line, 0j, 8j, 8j), "along")
        self.assertEqual(hp.continuity(line, 4j, 8j, 8j), "ambiguous")
        self.assertEqual(hp.continuity([], 0j, 0j, 0j), "ambiguous")


class PackingTests(TestCase):
    def setUp(self):
        self.a, self.b = hp.AREA+1, hp.AREA+2
        self.rows = [(1,0,self.a,400),(1,31,self.b,400),(1,32,self.b,400),
                     (1,33,self.b,400),(49941,7,self.a,400)]
        self.raw = hp.encode(self.rows)

    def decode(self, data):
        return hp.decode(data, hp.crc32c(data), lambda r,j: 400 if j < 34 else 0)

    def test_mask_split_and_last_pair(self):
        self.assertEqual(hp.encode(reversed(self.rows)), self.raw)
        self.assertEqual(self.decode(self.raw), {(r,j):a for r,j,a,_ in self.rows})
        self.assertEqual(len(self.raw), 32+4*12)
        self.assertEqual(hp.crc32c(b"123456789"), 0xe3069283)

    def test_no_duplicate_budget(self):
        for row in [(1,0,self.b,400),(1,2048,self.b,400),(49942,0,self.a,1),
                    (1,1,self.a,0),(1,1,self.a,1001),(1,1,1,200)]:
            with self.assertRaises(ValueError):
                hp.encode(self.rows + [row])

    def test_wrong_crc_truncation_and_old_pack(self):
        with self.assertRaises(ValueError):
            hp.decode(self.raw, 0, lambda r,j:400)
        for bad in (b"", self.raw[:-1], self.raw+b"x", self.raw[:4]+bytes(4)+self.raw[8:]):
            with self.assertRaises(ValueError):
                self.decode(bad)

    def test_damaged_rows_with_recalculated_crc(self):
        # Two areas cannot enroll the same bit, including duplicate full rows.
        for at,word in [(20,0),(24,1),(32,49942*64),(36,0),(40,5),(48,1),
                        (52,self.a),(60,4)]:
            bad = bytearray(self.raw)
            bad[at:at+4] = word.to_bytes(4, "little")
            with self.assertRaises(ValueError):
                self.decode(bad)
