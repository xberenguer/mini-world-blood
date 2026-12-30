"""Check the Earth packer's input allow-list without any real maps."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web" / "earth"))
import assemble as earth


class TestEarthAssembly(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.wasm = self.folder / "test.wasm"
        self.wasm.write_bytes(b"\0asm\1\0\0\0")
        self.target = self.folder / "test.html"
        self.file = self.folder / "test.bin"
        self.file.write_bytes(b"DEMO")
        self.pin = (self.file.name, 4, earth.digest(b"DEMO"))

    def test_exact_pin(self):
        self.assertEqual(earth.survey(self.folder, self.pin), b"DEMO")
        for bad in (b"DEM", b"DEMO!", b"dEmO"):
            self.file.write_bytes(bad)
            with self.assertRaises(ValueError):
                earth.survey(self.folder, self.pin)
        self.file.unlink()
        self.file.symlink_to(self.wasm)
        with self.assertRaises(ValueError):
            earth.survey(self.folder, (self.file.name, 8, earth.digest(self.wasm.read_bytes())))

    def test_bad_inputs_and_existing_outputs(self):
        with self.assertRaises(ValueError):
            earth.planes(b"EAR1")
        with self.assertRaises(ValueError):
            earth.assemble(self.file, self.folder, self.target)
        with self.assertRaises(ValueError):
            earth.assemble(self.wasm, self.folder, earth.BASE / "generated.html")
        self.target.write_text("Keep")
        with self.assertRaises(FileExistsError):
            earth.assemble(self.wasm, self.folder, self.target)
        self.assertEqual(self.target.read_text(), "Keep")

    def test_partial_weather_leaves_no_site_files(self):
        with patch.object(earth, "EARTH", self.pin), patch.object(earth, "planes", bytes):
            with self.assertRaises(ValueError):
                earth.assemble(self.wasm, self.folder, self.target, online=True, weather=True)
        self.assertFalse(self.target.exists())
        self.assertEqual(list(self.folder.glob("*.gz")), [])

    def test_history_sources_are_pinned_and_never_follow_links(self):
        import history
        history.load(self.file, self.pin)
        self.file.write_bytes(b"dEmO")
        with self.assertRaises(ValueError):
            history.load(self.file, self.pin)
        self.file.unlink()
        self.file.symlink_to(self.wasm)
        with self.assertRaises(ValueError):
            history.load(self.file, (self.file.name, 8, earth.digest(self.wasm.read_bytes())))
        outside = self.folder / "link"
        outside.symlink_to(self.folder, target_is_directory=True)
        with self.assertRaises(ValueError):
            list(history.groups(outside, self.file))

    def test_interrupted_history_never_publishes_partial_hours(self):
        import history

        def interrupted(*_):
            yield 1707166800, [[1707169500, 0, 0, 0, 0, 0]], b"first hour"
            raise ValueError("incomplete observation")

        with patch.object(earth, "EARTH", self.pin), patch.object(earth, "planes", bytes), \
                patch.object(history, "groups", interrupted):
            for online in (True, False):
                with self.assertRaisesRegex(ValueError, "incomplete observation"):
                    earth.assemble(self.wasm, self.folder, self.target, online=online,
                                   weather=True, history=self.folder)
                self.assertFalse(self.target.exists())
            with self.assertRaisesRegex(ValueError, "incomplete observation"):
                history.native(self.folder, self.file, self.folder / "hours")
            self.assertEqual(set(self.folder.iterdir()), {self.file, self.wasm})

    def test_history_rejects_wrong_shapes_and_keeps_optical_channels(self):
        import history
        field = bytes(range(8)) * 122880
        header = bytearray(128)
        header[40] = 4
        scan = bytes(header) + field + b"seal"
        self.assertEqual(history.columns(scan),
                         bytes(header) + b"seal" + b"".join(bytes([i]) * 122880 for i in range(8)))
        for bad in (scan[:-1], scan + b"x", bytes(len(scan))):
            with self.assertRaises(ValueError):
                history.columns(bad)

    def test_detail_requires_pinned_regional_and_separate_lazy_manifest(self):
        regional = self.folder / earth.MOJAVE[0]
        detail = self.folder / earth.DETAIL[0]
        regional.write_bytes(b"EMJ1")
        detail.write_bytes(b"EMD1")
        with (patch.object(earth, "EARTH", self.pin), patch.object(earth, "planes", bytes),
              patch.object(earth, "MOJAVE", (regional.name, 4, earth.digest(b"EMJ1"))),
              patch.object(earth, "DETAIL", (detail.name, 4, earth.digest(b"EMD1")))):
            for parent, path in ((None, detail), (regional, self.file), (regional, detail)):
                if parent and path == detail:
                    path.write_bytes(b"EMD2")
                with self.assertRaises(ValueError):
                    earth.assemble(self.wasm, self.folder, self.target, online=True, mojave=parent, detail=path)
                self.assertFalse(self.target.exists())
                self.assertEqual(list(self.folder.glob("*.gz")), [])
            detail.write_bytes(b"EMD1")
            earth.assemble(self.wasm, self.folder, self.target, online=True, mojave=regional, detail=detail)
        html = self.target.read_text()
        self.assertEqual(html.count('type="application/octet-stream" data-size='), 3)
        self.assertIn('data-detail data-bytes="4" data-digest="' + earth.digest(b"EMD1") + '" data-archive=', html)
        self.assertEqual(len(list(self.folder.glob("*.gz"))), 3)
        self.assertIn("connect-src 'self'", html)

    def test_optional_terrain_has_its_own_pin(self):
        regional = self.folder / "earth-mojave.bin"
        regional.write_bytes(b"EMJ1")
        pin = (regional.name, 4, earth.digest(b"EMJ1"))
        with patch.object(earth, "EARTH", self.pin), patch.object(earth, "planes", bytes), \
                patch.object(earth, "MOJAVE", pin):
            for path in (self.file, regional):
                if path == regional:
                    path.write_bytes(b"EMJ2")
                with self.assertRaises(ValueError):
                    earth.assemble(self.wasm, self.folder, self.target, online=True, mojave=path)
                self.assertFalse(self.target.exists())
                self.assertEqual(list(self.folder.glob("*.gz")), [])
            regional.write_bytes(b"EMJ1")
            earth.assemble(self.wasm, self.folder, self.target, mojave=regional)
        html = self.target.read_text()
        self.assertEqual(html.count('type="application/octet-stream"'), 3)
        self.assertIn(earth.digest(b"EMJ1"), html)
        self.assertNotIn('data-archive=', html)
        self.assertIn("connect-src 'none'", html)


if __name__ == "__main__":
    unittest.main()
