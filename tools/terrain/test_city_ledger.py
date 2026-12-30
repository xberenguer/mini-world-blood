"""Offline recovery checks. These small fixtures need neither pyosmium nor a PBF."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import city_ledger as ledger


class Recovery(unittest.TestCase):
    def row(self, coords, tags=None, rank=5, broken=(), outer=False):
        nodes = [SimpleNamespace(ref=k, xy=p, location=SimpleNamespace(valid=lambda k=k: k not in broken))
                 for k, p in enumerate(coords, 1)]
        way = SimpleNamespace(id=2, nodes=nodes, tags=tags or {'highway': 'primary', 'name': 'Road'})
        selector = SimpleNamespace(selected=lambda w: rank, useful=dict, overlaps=lambda *p: outer)
        check = hashlib.sha256()
        with patch.object(ledger.road, 'xy', lambda n: n.xy):
            row = ledger.way_record(way, check, selector)
        return row, check.digest()

    def test_city_half_open(self):
        left, top, right, bottom = ledger.CITY
        self.assertTrue(ledger.inside(left, top, ledger.CITY))
        self.assertFalse(ledger.inside(right, bottom-1, ledger.CITY))
        self.assertFalse(ledger.inside(right-1, bottom, ledger.CITY))
        self.assertFalse(ledger.touches(right, 0, right+1, 0))
        self.assertTrue(ledger.touches(left-1, 0, left, 0))
        self.assertEqual(self.row([(left, 0), (right-1, 0)])[0][1], 1)
        self.assertIsNone(self.row([(left-1, 0), (left-2, 0)])[0])

    def test_crossing_retains_every_node_and_outer_order(self):
        left, _, right, _ = ledger.CITY
        row, check = self.row([(left-3, 0), (right+4, 0)], outer=True)
        self.assertEqual(row[1:3], [3, 5])
        self.assertEqual(row[-1], [[1, left-3, 0], [2, right+4, 0]])
        self.assertEqual(check, hashlib.sha256(ledger.encode([row[0], *row[2:]])).digest())

    def test_gap_not_joined(self):
        row, check = self.row([(0, 0), (1, 0), (2, 0)], broken=(2,), outer=True)
        self.assertIsNone(row)
        self.assertEqual(check, hashlib.sha256().digest())
        self.assertIsNone(self.row([(0, 0)])[0])

    def test_unnamed_non_arterial_bridge(self):
        tags = {'highway': 'motorway', 'bridge': 'yes', 'layer': '2'}
        self.assertEqual(self.row([(0, 0), (1, 0)], tags, rank=7)[0][2], 7)
        tags.pop('layer')
        self.assertIsNone(self.row([(0, 0), (1, 0)], tags, rank=7)[0])

    def test_eligibility_and_unnamed_arterial(self):
        points = [(0, 0), (1, 0)]
        self.assertIsNone(self.row(points, rank=0)[0])
        row, check = self.row(points, {'highway': 'secondary'}, rank=4, outer=True)
        self.assertIsNone(row)
        self.assertNotEqual(check, hashlib.sha256().digest())

    def test_edition_and_overwrite_guards(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            pbf = base/'fake.pbf'
            pbf.write_bytes(b'invalid edition')
            with self.assertRaises(ValueError):
                ledger.recover(pbf, base/'out')
            self.assertFalse((base/'out').exists())
            with self.assertRaises(FileExistsError):
                ledger.recover(pbf, pbf)
            self.assertEqual(pbf.read_bytes(), b'invalid edition')
            with patch.object(ledger, 'source', return_value=([], None)):
                with self.assertRaisesRegex(ValueError, 'regional survey mismatch'):
                    ledger.recover(pbf, base/'unreviewed')
            self.assertEqual(list(base.iterdir()), [pbf])

    def test_missing_and_corrupt_ledger(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                ledger.verify(base)
            (base/'ways.jsonl').write_bytes(b'[]\n')
            with self.assertRaisesRegex(ValueError, 'ways.jsonl'):
                ledger.verify(base)


if __name__ == '__main__':
    unittest.main()
