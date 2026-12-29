"""Offline MGD1 tests. For full checks set MEAD_GROUND, MEAD_RIDGE and MEAD_SHORE."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import meadground as mg


class GroundFormat(unittest.TestCase):
    def test_signed_grids_and_feather(self):
        for key, u, v in [("H", 7552, 2816), ("C", 7488, 1152)]:
            x, y = mg.grid(key)
            self.assertEqual(x[0, 0], 4 * u - 18944)
            self.assertEqual(y[0, 0], 2 * v - 10752)
            edge = mg.feather(key)
            self.assertEqual(edge.shape, (y.size, x.size))
            self.assertFalse(edge[:, 0].any() or edge[[0, -1]].any())
            self.assertEqual(edge[28, -1], 1. if key == "H" else 0.)
            self.assertEqual(edge[28, 10], .5)
            self.assertEqual(edge[28, 20], 1.)
            for step in (1, 2):
                magic, a, b, w, h, dx, dy, rc, sc = mg.HEADER.unpack(mg.header(key, step))
                self.assertEqual((a, b, a + dx * (w - 1), b + dy * (h - 1)), mg.BOUNDS[key])
                self.assertEqual((dx, dy), (2 * step, step))
                self.assertEqual((magic, rc, sc), (b"MGD1", 0xc44aa639, 0x6cc13521))

    def test_grade_sign_precision_and_missing(self):
        codes = np.arange(1, 256, dtype="u1")
        self.assertTrue(np.array_equal(mg.grades(mg.decode_grade(codes)), codes))
        self.assertTrue(np.isnan(mg.decode_grade(0)))
        self.assertEqual(mg.grades(np.array([-9., -1.5, -.25, 0., .25, 1.5, 9.])).tolist(),
                         [1, 32, 112, 128, 144, 224, 255])

    def test_hydroflat_follows_survey_and_dilates(self):
        z = np.full((7, 9), 329.55)
        origin = np.full(z.shape, 4, dtype="u1")
        origin[3, 2] = 3
        z[3, 6] = 317.71
        origin[6, 8] = 0
        good = mg.supported(z, origin)
        self.assertFalse(good[2:5, 1:4].any() or good[2:5, 5:8].any() or good[5:, 7:].any())
        self.assertTrue(good[:, 4].all() and good[0].all())

    def test_hue_pooling_preserves_tone_and_rejects_singletons(self):
        rg = np.repeat([12., 22., 25.], [80, 80, 1])
        gb = np.full_like(rg, 16.)
        labels, palette = mg.materials(rg, gb, np.ones(rg.size, bool))
        self.assertEqual(len(np.unique(labels)), 2)
        self.assertEqual(labels[-1], labels[-2])
        self.assertFalse(palette[0].any() or palette[:, 3].any())
        bands = palette[labels, :3] @ np.array([.2126, .7152, .0722])
        self.assertLessEqual(np.max(np.abs(bands - 128)), .5)
        with self.assertRaises(ValueError):
            mg.materials(rg, gb, np.zeros(rg.size, bool))

    def test_bad_grid_and_short_read(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "truncated.bin"
            path.write_bytes(mg.header("C", 2))
            with self.assertRaises(ValueError):
                mg.read(path, "C", 2)
            with self.assertRaises(ValueError):
                mg.header("H", 4)


@unittest.skipUnless(all(os.getenv(s) for s in ("MEAD_GROUND", "MEAD_RIDGE", "MEAD_SHORE")),
                     "private measured inputs unavailable")
class GroundSurvey(unittest.TestCase):
    def test_both_grids_guards_and_pins(self):
        for key, expected in [
            ("H", ("bd99bf6ffd0b14f67bd5977f714315b2346fe218c0058b307807a6163401fe03",
                   "ea4cc8ea29d6eb822965f19fdad04ba01369b486a36a8fd4d8710db337a6fb19")),
            ("C", ("4d4c84ac5636f3180074cfc5a5159f81d4a52ac594d460dac0175c46b1e2979e",
                   "470784f57261b9a29a24323c8ac4d66104911ed0e129d53a224b8bb83a91d2b4")),
        ]:
            dry = mg.ground(key, Path(os.environ["MEAD_RIDGE"]), Path(os.environ["MEAD_SHORE"]))
            pal, data = mg.describe(key, Path(os.environ["MEAD_GROUND"]), dry)
            self.assertFalse(data[~dry].any())
            self.assertGreater((data[:, :, 2] > 0).sum(), .99 * dry.sum())
            if key == "H":
                self.assertEqual(data[870, 468].tolist(), [161, 127, 255, 3, 125, 127])
                self.assertEqual(data[720, 991].tolist(), [206, 128, 255, 23, 0, 0])
                self.assertFalse(data[700, 991].any())
                self.assertTrue(data[710, 991, 2])
            else:
                self.assertEqual(data[578, 396].tolist(), [174, 125, 255, 35, 0, 0])
                self.assertFalse(data[688, 416].any() or data[612, 445].any())
            with TemporaryDirectory() as root:
                for step in (1, 2):
                    path = Path(root) / f"{key}-{step}.bin"
                    mg.write(path, key, pal, data, step)
                    with path.open("rb") as f:
                        self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), expected[step - 1])
                    with self.assertRaises(ValueError):
                        mg.write(path, key, pal, data, step)
                    with path.open("r+b") as f:
                        f.seek(mg.START)
                        f.write(bytes([0, 0, 0, 0, 1, 0]))
                    with self.assertRaises(ValueError):
                        mg.read(path, key, step)


if __name__ == "__main__":
    unittest.main()
