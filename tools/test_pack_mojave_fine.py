"""MJF1 synthetic checks. No network or local measurements needed."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

import pack_mojave_fine as f


class FinePage(unittest.TestCase):
    def test_signed_quarter_metres(self):
        heights = np.full((704, 704), -85.0)
        heights[0, 1:4] = [-0.38, 0.26, 8191.75]
        raw = f.encode(heights)
        self.assertEqual(raw[:64], f.HEADER)
        self.assertEqual(len(raw), f.SIZE)
        self.assertEqual(np.frombuffer(raw, "<i2", 4, 64).tolist(), [-340, -2, 1, 32767])

    def test_missing_and_overflow_fail(self):
        z = np.zeros((704, 704))
        for bad in (np.nan, np.inf, -8193., 8192.):
            z[-1, -1] = bad
            with self.assertRaises(ValueError):
                f.encode(z)
        with self.assertRaises(ValueError):
            f.encode(z[:-1])

    def test_header_truncation_and_changed_height(self):
        page = f.encode(np.zeros((704, 704)))
        with patch.object(f, "DIGEST", f.sha256(page).hexdigest()):
            f.verify(page)
            for damaged in (page[1:], b"ABCD" + page[4:], page[:-1] + b"x"):
                with self.assertRaises(ValueError):
                    f.verify(damaged)

    def test_no_fetch_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d, patch.object(f, "urlopen") as fetch:
            folder = Path(d)
            with self.assertRaisesRegex(ValueError, "Missing or changed"):
                f.inputs(folder, False)
            fetch.assert_not_called()
            f.write_new(folder / "data", b"old")
            with self.assertRaises(FileExistsError):
                f.write_new(folder / "data", b"new")
            self.assertEqual((folder / "data").read_bytes(), b"old")
            with self.assertRaises(ValueError):
                f.external(f.ROOT / "local.bin")


if __name__ == "__main__":
    unittest.main()
