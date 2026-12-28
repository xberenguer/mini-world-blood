"""Check the lighting audit's geometry, coverage flags and neighborhood comparisons."""
import contextlib
import csv
import io
import math
from pathlib import Path
from statistics import median
import struct
import sys
import types
import tempfile
import unittest
from unittest.mock import patch

if __package__:
    from . import audit_light as audit
else:
    import audit_light as audit


def row(col, **changes):
    x, y = audit.camera(col, 0)
    q = dict(col=col, row=0, pan_x=x, pan_y=y, inner=0, water=0, built=1000,
             height=4, density=40, lots=0, windows=-1, poles=-1,
             roads=0, local=0, light=3.0)
    q.update(changes)
    return q


def sample(values):
    # Skip alternate columns so each constant 5x5 patch has independent edges.
    rows = [row(2*i) for i in range(len(values))]
    nodes = [[v for v in values for _ in range(8)] for _ in range(5)]
    return rows, nodes


class Baseline(unittest.TestCase):
    def test_camera(self):
        self.assertEqual(audit.camera(0, 0), (-37888, -21504))
        self.assertEqual(audit.camera(127, 83), (25088, 19840))
        self.assertEqual(audit.camera(74, 42), (-1024, -576))

    def test_seam(self):
        self.assertEqual(audit.old_area(-6400, -1664), 99*256)
        self.assertEqual(audit.old_area(-6243, -1664), 256*256)
        self.assertEqual(audit.old_area(4893, -1664), 0)
        self.assertEqual(audit.old_area(4892, 3199), 1)

    def test_optional_unknown(self):
        for v in (audit.counts(None, 10752, 96), audit.fixtures(None)):
            self.assertEqual(len(v), 10752)
            self.assertEqual(set(v), {-1})

    def test_review(self):
        rows = [row(0, roads=1, windows=0), row(5, roads=1),
                row(10, roads=1, windows=0, inner=1)]
        with contextlib.redirect_stdout(io.StringIO()) as log:
            audit.review(rows)
        self.assertIn('Road tiles without regional stream windows 1', log.getvalue())
        self.assertIn('Review potential travel gaps [(-37888, -21504, 3.0)]', log.getvalue())


class Relative(unittest.TestCase):
    def test_lot_ground_split(self):
        pack = b''.join(struct.pack('8B', x, 1, w, 0, 4, 0, 0, 1)
                        for x, w in ((250, 10), (255, 1), (6, 7)))
        totals = audit.lot_sections([0, 2, 3], pack)
        self.assertEqual(totals, [7, 11])
        self.assertEqual(sum(totals), 18)
        with self.assertRaises(ValueError):
            audit.lot_sections([0]*128+[1], pack[:8])
        with self.assertRaises(ValueError):
            audit.lot_sections([0, 2], pack)

    def test_lamp_edges(self):
        data = bytearray(31704)
        struct.pack_into('<I', data, 0, 0x31504c56)
        struct.pack_into('<4I', data, 20, 39, 28, 44, 20)
        struct.pack_into('<881H', data, 64, 0, *([1]*879), 7468)
        path = types.SimpleNamespace(read_bytes=lambda: data)
        result = audit.fixtures(path)
        self.assertEqual(result[28*128+38:28*128+41], [-1, 1, 0])
        self.assertEqual(result[47*128+82:47*128+84], [7467, -1])
        self.assertEqual(sum(n >= 0 for n in result), 880)
        struct.pack_into('<H', data, 68, 0)
        with self.assertRaises(ValueError):
            audit.fixtures(path)

    def test_shared_edge_and_invalid(self):
        grid = [[0.0]*9 for _ in range(5)]
        grid[0][4], grid[2][2] = 64.0, 64.0
        self.assertEqual(audit.viirs_mean(grid, 0, 0), 5)
        self.assertEqual(audit.viirs_mean(grid, 1, 0), 1)
        for bad in (float('nan'), float('inf'), -1, 20000):
            grid[0][4] = bad
            for col in (0, 1):
                self.assertIsNone(audit.viirs_mean(grid, col, 0))

    def test_signed_and_ties(self):
        rows, grid = sample([0, 15, 15]+[3]*8)
        rank = audit.relative(rows[::-1], grid)
        self.assertEqual([r['col'] for r in rank[:3]], [0, 2, 4])
        self.assertEqual([r['delta_log2'] for r in rank], [-2, 2, 2]+[0]*8)
        self.assertEqual(rows[0]['peers'], 10)

    def test_leave_one_out(self):
        for n in (9, 10):
            values = [i*i/100000 for i in range(n)]
            rows, grid = sample(values)
            self.assertEqual(len(audit.relative(rows, grid)), n)
            for i, q in enumerate(rows):
                expected = median(values[:i]+values[i+1:])
                self.assertAlmostEqual(q['peer_median'], expected)
                self.assertAlmostEqual(q['delta_log2'], math.log2((1+values[i])/(1+expected)))

    def test_masks_and_cohorts(self):
        rows, grid = sample([3]*15+[float('nan')])
        rows[0].update(height=0, lots=1)
        rows[8]['height'] = 0
        rows[9]['density'] = 64
        rows[10]['built'] = 16384
        rows[11]['inner'] = 1
        rows[12]['water'] = 32768
        rows[13]['density'] = -1
        rows[14]['lots'] = -1
        self.assertEqual(audit.relative(rows, grid), [])
        self.assertEqual([q['peers'] for q in rows], [7]*8+[0]*8)
        self.assertEqual([q['status'] for q in rows[11:]],
                         ['masked']*2+['missing_support']*2+['missing_light'])
        rows[8]['lots'] = 4
        self.assertEqual(len(audit.relative(rows, grid)), 9)

    def test_cli_and_csv(self):
        rows, grid = sample([0]+[3]*8)
        deps = dict(pins=types.SimpleNamespace(NIGHT='pin'),
                    registration=types.SimpleNamespace(CLIMATE=(337, 513)))
        def read(path, shape, dtype, pin):
            self.assertEqual((path, shape, dtype, pin), (Path('night.npy'), (337, 513), '<f4', 'pin'))
            return grid
        deps['registration'].read_array = read
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            dest = Path(tmp)/'test.csv'
            args = ['audit_light.py', '.', '--relative', 'night.npy', '--csv', str(dest)]
            with patch.dict(sys.modules, deps), patch.object(sys, 'argv', args), \
                    patch.object(audit, 'records', return_value=rows), \
                    contextlib.redirect_stdout(io.StringIO()) as log:
                audit.main()
                with self.assertRaises(FileExistsError):
                    audit.main()
            with dest.open() as f:
                first = next(csv.DictReader(f))
            self.assertEqual(float(first['delta_log2']), -2)
            self.assertIn('Darker than peers', log.getvalue())


if __name__ == '__main__':
    unittest.main()
