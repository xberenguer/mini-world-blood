"""Small synthetic MJV1 grids, with no local survey or network dependencies."""
from datetime import date
import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import pack_mojave as packer


def digest(grid):
    return hashlib.sha256(grid.tobytes()).hexdigest()


class MojaveScience(unittest.TestCase):
    def test_release_manifest(self):
        pins, records = packer.manifest()
        self.assertEqual(len(records), 127)
        self.assertEqual(pins["MJV1"], "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a")
        self.assertNotIn(date(2025, 8, 13), records)
        self.assertTrue(packer.season_window(date(2020, 12, 18), 1))
        # Jan 1 + eight days is 25 days after Dec 15, just outside.
        self.assertFalse(packer.season_window(date(2021, 1, 1), 12))
        self.assertFalse(packer.season_window(date(2024, 6, 25), 1))

    def test_signed_median_and_cyclic_fill(self):
        v = np.array([[-3000, -2000, 10000], [-3001, 1, 9999], [-3001, -3000, 9998]], dtype=np.int16)
        m, n = packer.median_and_count(v)
        self.assertEqual(m.tolist(), [-3000, -999, 9999])
        self.assertEqual(n.tolist(), [0, 2, 3])
        v = np.full((12, 1, 3), -3000, dtype=np.int16)
        v[11, 0, 0], v[1, 0, 0], v[6, 0, 1] = -2000, 10000, 8000
        green, count = packer.fill_circle(v)
        self.assertEqual(count.tolist(), [[2, 1, 0]])
        self.assertEqual(green[0, 0].tolist(), [4000, 8000, 0])
        self.assertEqual(green[11, 0, 0], -2000)

    def test_snow_repeat_height_gate_and_unknowns(self):
        samples = np.full((17, 1, 4), packer.NODATA, dtype=np.int16)
        samples[0] = packer.SNOW
        samples[1, 0, :3] = packer.SNOW
        # Two flags out of 17 composites. The other 15 have no accepted NDVI.
        groups = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11], [12, 13, 14], [15, 16]]
        _, snow, n = packer.phenology(samples, [groups] * 12, np.array([[1200, 1450, 1700, 2500]]))
        self.assertEqual(snow[0, 0].tolist(), [0, 1, 2, 0])
        self.assertFalse(n.any())

    def test_annual_weights_and_red_support(self):
        samples = np.array([[0, 0, 0, 800, 10000, -3000], [0, 0, 0, 800, -3000, -3000]],
                           dtype=np.int16).T[:, None, :]
        groups = [[0, 1, 2], [3], [4], [5]]
        green, _, n = packer.phenology(samples, [groups] * 12, np.zeros((1, 2)))
        self.assertEqual(green[0, 0].tolist(), [56, 40])
        self.assertEqual(n.tolist(), [[12, 0]])
        red = {i: (lambda shape, i=i: samples[i]) for i in (0, 3, 4, 5)}
        self.assertEqual(packer.reflectance(red, samples).tolist(), [[2, 0]])


class MojavePack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Keep the original date list, replace every input and expected digest.
        _, dates = packer.manifest()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = cls.root = Path(folder.name)
        green = cls.green = root / "green"
        green.mkdir()
        cls.manifest = root / "pins.txt"
        cfg = patch.multiple(packer, WIDTH=16, HEIGHT=16, TILE=8, MANIFEST=cls.manifest)
        cfg.start()
        cls.addClassCleanup(cfg.stop)
        cls.height = np.arange(256, dtype="<i2").reshape(16, 16) - 200
        cls.height[0, :3] = (1700, -400, 5000)
        cls.cover = np.zeros((16, 16, 11), dtype="u1")
        cls.cover[..., 5] = 25
        cls.cover[0, 1] = [12, 12, 1] + [0] * 8
        np.savez_compressed(root / "ground.npz", height=cls.height, cover=cls.cover)
        cls.light = np.zeros((16, 16), dtype="<f4")
        cls.light[-1, -1] = 60.867805  # Half-code tie in the original survey.
        np.save(root / "radiance.npy", cls.light)
        pins = [f"height {digest(cls.height)}", f"cover {digest(cls.cover)}", f"radiance {digest(cls.light)}"]
        for day, value in zip(packer.RED, [500, 900, 1100, 1300, 1500, 2000]):
            raw = np.full((16, 16), value, dtype="<i2")
            raw[0, :2] = -3000
            np.save(green / f"red-{day}.npy", raw)
            pins.append(f"red-{day} {digest(raw)}")
        cls.values = np.full((16, 16), 2400, dtype="<i2")
        cls.values[0, :2] = -3000
        cls.flags = np.zeros(32, dtype="u1")
        cls.flags[0] = 128
        cls.first = next(iter(dates.values()))[0]
        for day, (item, _, _) in dates.items():
            np.savez_compressed(green / f"{day}.npz", values=cls.values, snow=cls.flags, id=item)
            pins.append(f"{item} {digest(cls.values)} {digest(cls.flags)}")
        # Reference writer iterates sites in tile order independently of the NumPy transpose.
        data = bytearray(struct.pack("<4s15I", b"MJV1", 1, 64, 24, 16, 16, 8, 200, 32611,
                                        320000, 4032000, 2020, 2025, 0, 0, 0))
        for top, left in ((0, 0), (0, 8), (8, 0), (8, 8)):
            for y in range(top, top + 8):
                for x in range(left, left + 8):
                    tie = (x, y) == (1, 0)
                    missing = y == 0 and x < 2
                    data.extend(struct.pack("<H4B", int(cls.height[y, x]) + 512,
                                            16 if tie else 5, 128 if tie else 255,
                                            116 if x == y == 15 else 0, 0 if missing else 0x3c))
                    data.extend(bytes([40 if missing else 88]) * 12)
                    data.extend(bytes([255 if x == y == 0 else 0]) * 6)
        data.extend(struct.pack("<I", packer.crc32c(data)))
        cls.expected = data
        pins.append("MJV1 " + hashlib.sha256(data).hexdigest())
        cls.manifest.write_text("\n".join(pins) + "\n", encoding="ascii")

    def setUp(self):
        target = self.target = self.root / "output"
        self.addCleanup(target.unlink, missing_ok=True)

    def preserve(self, path):
        self.addCleanup(path.write_bytes, path.read_bytes())
        return path

    def test_exact_bytes_and_nonreplacement(self):
        with patch("builtins.print"):
            packer.build(self.root, self.target)
        self.assertEqual(self.target.read_bytes(), self.expected)
        with self.assertRaises(FileExistsError):
            packer.build(self.root, self.target)
        self.assertEqual(self.target.read_bytes(), self.expected)

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            packer.build(self.root, self.target)
        self.assertFalse(self.target.exists())

    def test_bad_metadata_and_snapshot(self):
        filename = self.preserve(self.manifest)
        original = filename.read_text(encoding="ascii")
        for value, error in ((original.replace("h08v05", "h09v05", 1), "Bad or duplicate"),
                             (original.replace("A2020001", "A2020002", 1), "start date"),
                             (original.replace("A2020017", "A2020001", 1), "Duplicate acquisition"),
                             ("\n".join(s for s in original.splitlines() if ".A2025" not in s), "Incomplete"),
                             (original.rsplit("MJV1 ", 1)[0] + "MJV1 " + "0" * 64, "differs from")):
            with self.subTest(error=error):
                filename.write_text(value, encoding="ascii")
                self.reject(error)

    def test_renamed_granules_reliability_and_content(self):
        path = self.preserve(self.green / "2020-01-01.npz")
        for changed in ("h09v05", "h08v06"):
            np.savez(path, values=self.values, snow=self.flags, id=self.first.replace("h08v05", changed))
            self.reject("Wrong MOD13Q1")
        for value, column, error in ((1, 0, "conflicting"), (-3001, 1, "Invalid NDVI"),
                                     (10001, 2, "Invalid NDVI"), (2401, 2, "SHA-256")):
            with self.subTest(value=value):
                v = self.values.copy()
                v[0, column] = value
                np.savez(path, values=v, snow=self.flags, id=self.first)
                self.reject(error)
        path.unlink()
        self.reject("regular file")

    def test_masks_reflectance_and_terrain_bounds(self):
        path = self.preserve(self.green / f"red-{packer.RED[0]}.npy")
        raw = np.load(path, allow_pickle=False)
        for pos, bad in ((0, 0), (1, 4000), (2, -1), (2, 10001)):
            b = raw.copy()
            b[0, pos] = bad
            np.save(path, b)
            self.reject("red-band")
        np.save(path, raw)
        path = self.preserve(self.root / "ground.npz")
        for bad in (-401, 5001):
            alt = self.height.copy()
            alt[-1, -1] = bad
            np.savez(path, height=alt, cover=self.cover)
            self.reject("elevation")
        areas = self.cover.copy()
        areas[15, 0, 2] = 1
        np.savez(path, height=self.height, cover=areas)
        self.reject("cover")

    def test_float_grid_and_file_layout(self):
        path = self.preserve(self.root / "radiance.npy")
        for bad in (np.inf, np.nan, -1):
            night = self.light.copy()
            night[-1, -1] = bad
            np.save(path, night)
            self.reject("radiance")
        for bad in (self.light[:-1], self.light.T, self.light.astype("<f8"), self.light.astype(">f4")):
            np.save(path, bad)
            self.reject("shape, order or dtype")
        np.save(path, self.light)
        raw = path.read_bytes()
        path.write_bytes(raw[:-1])
        self.reject("Truncated")
        path.write_bytes(raw + b"!")
        self.reject("Extra array bytes")

    def test_unexpected_archive_members_and_packed_snow(self):
        path = self.preserve(self.green / "2020-01-01.npz")
        np.savez(path, values=self.values, snow=self.flags, id=self.first, extra=0)
        self.reject("Unexpected arrays")
        np.savez(path, values=self.values, snow=self.flags[:-1], id=self.first)
        self.reject("shape, order or dtype")
        # A legal measurement layout with a changed flag fails its own hash.
        np.savez(path, values=self.values, snow=np.zeros_like(self.flags), id=self.first)
        self.reject("SHA-256")
        path.write_bytes(bytes(70000))
        self.reject("Oversized archive")

    def test_symlinks_and_publication_race(self):
        path = self.green / "2020-01-01.npz"
        saved = self.root / "saved.npz"
        path.rename(saved)
        try:
            path.symlink_to(saved)
            self.reject("regular file")
        finally:
            path.unlink(missing_ok=True)
            saved.rename(path)
        self.target.symlink_to(self.root / "absent")
        with self.assertRaises(FileExistsError):
            packer.build(self.root, self.target)
        self.target.unlink()

        def concurrent_writer(_):
            self.target.write_bytes(b"keep")
            return self.expected

        with patch.object(packer, "pack", concurrent_writer), self.assertRaises(FileExistsError):
            packer.build(self.root, self.target)
        self.assertEqual(self.target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
