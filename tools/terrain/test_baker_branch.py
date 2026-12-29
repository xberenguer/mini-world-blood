"""Offline tests. Set BAKER_ZIP and BAKER_I15B to run the pinned survey cases."""
import csv
from hashlib import sha256
import math
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

if __package__:
    from . import baker_branch as branch
else:
    import baker_branch as branch


class Geometry(unittest.TestCase):
    def test_western_path_and_contact_between_vertices(self):
        path = [(12, 12), (5, 8), (0, 0)]
        branch.separate(path, [(12, 12), (9, 8), (0, 0)])
        for bad in ([(13, 12), (0, 0)], [(12, 12), (5, 8), (0, 0)],
                    [(12, 12), (9, 8), (2, 4), (0, 0)], [(12, 12), (12, 12), (0, 0)]):
            with self.subTest(freeway=bad), self.assertRaises(ValueError):
                branch.separate(path, bad)

    def test_tangents(self):
        self.assertEqual(branch.bend((2, 2), (1, 1), (0, 0)), 0)
        self.assertEqual(branch.bend((1, 0), (0, 0), (0, 1)), 90)
        self.assertEqual(branch.bend((1, 0), (0, 0), (2, 0)), 180)

    def test_four_exact_joins(self):
        points = [(i, i) for i in range(109)]
        main = [(0, -1)]*401
        main[351], main[400] = points[0], points[-1]
        lines = {branch.MAIN: main, branch.EXIT: [(0, -2)]*38 + points[10::-1],
                 branch.BOULEVARD: points[10:97], branch.BUSINESS: points[10:97],
                 branch.ENTRY: points[96:]}
        with patch.object(branch.drive, "UTM") as projection:
            projection.transform.side_effect = lambda x, y: (x, y)
            self.assertEqual(branch.splice(lines), points)
            for key, index in ((branch.EXIT, 48), (branch.EXIT, 38), (branch.ENTRY, 0),
                               (branch.ENTRY, 12), (branch.BUSINESS, 50), (branch.MAIN, 355)):
                changed = {**lines, key: lines[key].copy()}
                x, y = changed[key][index]
                changed[key][index] = (x+1e-9, y) if key != branch.MAIN else points[65]
                with self.subTest(road=key, vertex=index), self.assertRaises(ValueError):
                    branch.splice(changed)

    def test_pins_and_export_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            bad = folder / "wrong.bin"
            for read, size in ((branch.southbound, 44224), (branch.source, 17859223)):
                with bad.open("wb") as out:
                    out.truncate(size)
                with self.assertRaisesRegex(ValueError, "edition"):
                    read(bad)
                bad.write_bytes(b"truncated")
                with self.assertRaises(ValueError):
                    read(bad)
            existing = folder / "saved.csv"
            existing.write_bytes(b"preserve")
            with self.assertRaises(FileExistsError):
                branch.export(existing, [])
            self.assertEqual(existing.read_bytes(), b"preserve")
            link = folder / "alias.csv"
            link.symlink_to(folder / "missing")
            checkout = folder / "checkout"
            checkout.mkdir()
            (checkout / ".git").touch()
            for path in (link, checkout / "vertices.csv", folder / "vertices.txt"):
                with self.subTest(target=path), self.assertRaises(ValueError):
                    branch.export(path, [])
            self.assertFalse((folder / "missing").exists())


@unittest.skipUnless(os.getenv("BAKER_ZIP") or os.getenv("BAKER_I15B"),
                     "Set both BAKER_ZIP and BAKER_I15B for the full offline survey")
class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = branch.source(Path(os.environ["BAKER_ZIP"]))
        cls.route = branch.southbound(Path(os.environ["BAKER_I15B"]))

    def test_complete_branch(self):
        rows, length, angles = branch.inspect(self.lines, self.route)
        self.assertEqual(len(rows), 109)
        self.assertEqual(branch.blood(rows).encode("ascii"),
                         (branch.ROOT / "src/tripbakerpath.blood").read_bytes())
        self.assertEqual([row[3] for row in rows], [0]*10 + [1]*86 + [2]*13)
        self.assertEqual([rows[i][0] for i in (0, 10, 96, 108)], [0, 65057, 473573, 538850])
        self.assertAlmostEqual(length, 5388.49761, places=4)
        self.assertEqual(tuple(round(a, 2) for a in (angles[0], max(angles[1:-1]), angles[-1])),
                         (27.94, 19.23, 17.90))
        for a, b in zip(rows, rows[1:]):
            self.assertLess(abs(math.dist(a[1:3], b[1:3]) - (b[0]-a[0])), 2.5)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "proof.csv"
            branch.export(target, rows)
            self.assertEqual(sha256(target.read_bytes()).hexdigest(),
                             "031adf968fed6993c50bac864962c65500871bf8416d7a36f4b4ee6c8d6aa698")
            with target.open(encoding="ascii", newline="") as f:
                table = list(csv.DictReader(f))
            for i, row in enumerate(table):
                if i in {0, 108}:
                    ref = self.route[935 if i == 0 else 984]
                    self.assertEqual(tuple(int(row[k]) for k in ("i15b_cm", "east_cm", "north_cm")), ref[:3])
                else:
                    self.assertFalse(row["i15b_index"] or row["i15b_cm"])

    def test_changed_registration_and_interior(self):
        for index, column in ((935, 0), (984, 0), (935, 1), (984, 2), (959, 3), (959, 1), (959, 0)):
            route = self.route.copy()
            row = list(route[index])
            row[column] += 2
            route[index] = tuple(row)
            with self.subTest(vertex=index, field=column), self.assertRaises(ValueError):
                branch.inspect(self.lines, route)
        lines = self.lines.copy()
        changed = lines[branch.BOULEVARD].copy()
        x, y = changed[45]
        changed[45] = x+1e-6, y
        lines[branch.BUSINESS] = lines[branch.BOULEVARD] = changed
        with self.assertRaisesRegex(ValueError, "vertex or distance"):
            branch.inspect(lines, self.route)


if __name__ == "__main__":
    unittest.main()
