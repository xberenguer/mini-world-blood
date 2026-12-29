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
