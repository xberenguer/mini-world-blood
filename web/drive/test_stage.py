"""Offline publication checks using synthetic survey files."""
import base64
import gzip
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import assemble
from region_transport import REGION_CONNECT, noaa_worker
import stage
import terrain_transport as terrain


class TerrainTest(unittest.TestCase):
    def test_only_complete_hosted_layers_are_transformed(self):
        for header in (terrain.LAND, terrain.HEIGHT):
            with self.assertRaisesRegex(ValueError, "terrain"):
                terrain.hosted(header)
            # A single-file viewer still sends the original gzip payload.
            part = assemble.payload(header, None)
            self.assertNotIn("data-codec", part)
            encoded = part.split(">", 1)[1].split("<", 1)[0]
            self.assertEqual(gzip.decompress(base64.b64decode(encoded)), header)
            broken = bytearray(int.from_bytes(header[4:8], "little"))
            broken[:64] = header
            broken[40] ^= 1
            with self.assertRaisesRegex(ValueError, "terrain"):
                terrain.hosted(broken)
        self.assertEqual(terrain.hosted(b"MWX1"), (None, b"MWX1"))

    def test_height_wrap_preserves_anchor_corrections(self):
        # The first group runs from -128 to +127. Its endpoints appear
        # adjacent after wrapping. The second crosses the 255/0 boundary.
        a = bytes((7, 2))*512 + bytes((128, 127))*2048
        b = bytes((255, 4))*512 + bytes([1])*4096
        anchors = bytes([128])*512 + bytes([255])*512
        high = bytes([2])*512 + bytes([4])*512
        first_row = bytes((135, 255)) + bytes((1, 255))*31
        self.assertEqual(terrain.height_batch(a+b),
                         anchors + high + first_row + bytes(8192-64))

    def test_land_separates_materials_slopes_and_seasons(self):
        materials = bytes(range(256))*8
        elevations = bytearray()
        for y in range(16):
            for x in range(16):
                elevations.extend(((250+x+y+2*x*y) & 255, (255+2*y) & 255))
        first = materials + elevations + bytes(range(24))*4
        packed = terrain.land_batch(first + bytes(2656))
        low = bytes([250]) + bytes([1])*15 + (bytes([1])+bytes([2])*15)*15
        high = bytes([255])*16 + bytes([2])*240
        seasons = b"".join(bytes([1 if 7 <= k < 18 else k])*4 + bytes(4) for k in range(24))
        self.assertEqual(packed, materials + bytes(2048) + low + bytes(256)
                         + high + bytes(256) + seasons)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.wasm = self.root / "view.wasm"
        self.wasm.write_bytes(b"\0asm\1\0\0\0")
        self.archive = self.root / "maps.zip"
        self.site = self.root / "site"
        self.site.mkdir()
        self.sample = {name: name.encode() for name, _, _ in assemble.PINS}
        pins = [(name, len(v), hashlib.sha256(v).hexdigest()) for name, v in self.sample.items()]
        for module in (stage, assemble):
            self.override(module, "PINS", pins)
        self.write_zip()

    def override(self, module, name, value):
        fixture = patch.object(module, name, value)
        fixture.start()
        self.addCleanup(fixture.stop)

    def write_zip(self, extra=None):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as z:
            for name, b in self.sample.items():
                z.writestr(name, b)
            z.writestr("SOURCES.md", b"Synthetic notices")
            if extra:
                z.writestr(extra, b"unlisted")
        wire = stream.getvalue()
        self.archive.write_bytes(wire)
        self.override(stage, "ZIP_BYTES", len(wire))
        self.override(stage, "ZIP_SHA", hashlib.sha256(wire).hexdigest())

    def build(self):
        stage.stage(self.archive, self.wasm, self.site)

    def test_only_listed_layers_no_extra_files_or_overwrite(self):
        (self.root / "unrelated.jpg").write_bytes(b"Unrelated private bytes")
        self.build()
        page = self.site / "drive/index.html"
        text = page.read_text()
        self.assertNotIn("Unrelated private bytes", text)
        self.assertNotIn("@@", text)
        self.assertEqual(text.count("data-size="), len(assemble.PINS) + 1)
        self.assertIn("connect-src " + REGION_CONNECT, text)
        self.assertEqual(text.count('id="regional-worker"'), 1)
        self.assertEqual(text.count(noaa_worker()), 1)
        self.assertIn("function weatherGrid(", text)
        self.assertIn("globalThis.RegionWire", text)
        self.assertEqual(text.count("data-archive="), len(self.sample))
        self.assertNotIn("http://localhost", text)
        archives = list(page.parent.glob("*.gz"))
        self.assertCountEqual(page.parent.iterdir(), [page, *archives])
        self.assertCountEqual([gzip.decompress(a.read_bytes()) for a in archives],
                              list(self.sample.values()))
        for f in archives:
            data = f.read_bytes()
            self.assertEqual(f.stem, hashlib.sha256(data).hexdigest())
            self.assertIn(f'data-archive="{f.stem}"', text)
            raw = hashlib.sha256(gzip.decompress(data)).hexdigest()
            self.assertIn(f'data-digest="{raw}"', text)
        self.assertEqual(list(self.site.iterdir()), [page.parent])
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(page.read_text(), text)

    def weather_layers(self):
        import observations
        names = ("regional-skies.bin", "regional-replay.csv", "i15-snow.bin")
        layers = [(n, len(n), hashlib.sha256(n.encode()).hexdigest()) for n in names]
        for module in (stage, assemble):
            self.override(module, "DRIVE_WEATHER", layers)
        self.override(observations, "FIELD", layers[0])
        self.override(observations, "REPORTS", layers[1])

        def unpack(archive, output, pins):
            self.assertEqual(archive, self.archive)
            self.assertEqual(pins, layers)
            for name, _, _ in pins:
                (output / name).write_bytes(name.encode())

        self.override(stage, "unpack_weather", unpack)
        folder = self.site / "la"
        folder.mkdir()
        tags = []
        for name, size, digest in layers[:2]:
            data = gzip.compress(name.encode(), mtime=0)
            key = hashlib.sha256(data).hexdigest()
            (folder / (key + ".gz")).write_bytes(data)
            tags.append(f'<script data-size="{size}" data-archive="{key}" '
                        f'data-codec="raw" data-digest="{digest}"></script>')
        (folder / "index.html").write_text("\n".join(tags))
        return folder

    def test_shared_weather_with_embedded_la_engine(self):
        source = self.weather_layers() / "index.html"
        source.write_bytes(b" " * (4 * 1024 * 1024) + source.read_bytes())
        stage.stage(self.archive, self.wasm, self.site, self.archive, share_weather=True)
        self.assertEqual((self.site / "drive/index.html").read_text().count('data-share="la"'), 2)

    def test_only_sky_and_reports_can_be_shared(self):
        folder = self.weather_layers()
        stage.stage(self.archive, self.wasm, self.site, self.archive, share_weather=True)
        page = self.site / "drive/index.html"
        html = page.read_text()
        self.assertEqual(html.count('data-share="la"'), 2)
        for source in folder.glob("*.gz"):
            self.assertIn(f'data-archive="{source.stem}" data-share="la"', html)
        self.assertCountEqual([gzip.decompress(a.read_bytes()) for a in page.parent.glob("*.gz")],
                              [*self.sample.values(), b"i15-snow.bin"])

    def test_sharing_requires_both_verified_sources(self):
        def attempt():
            with self.assertRaises(ValueError):
                stage.stage(self.archive, self.wasm, self.site, self.archive, share_weather=True)
            self.assertFalse((self.site / "drive").exists())

        with self.assertRaisesRegex(ValueError, "requires the pinned archive"):
            stage.stage(self.archive, self.wasm, self.site, share_weather=True)
        attempt()
        folder = self.weather_layers()
        page = folder / "index.html"
        original = page.read_text()
        page.write_text(original + original)
        attempt()
        page.write_text(original)
        source = next(folder.glob("*.gz"))
        raw = source.read_bytes()
        source.write_bytes(bytes(len(raw)))
        attempt()
        source.unlink()
        attempt()
        outside = self.root / "outside.gz"
        outside.write_bytes(raw)
        source.symlink_to(outside)
        attempt()
        self.assertEqual(list(self.site.iterdir()), [folder])

    def test_standalone_weather_does_not_require_la(self):
        folder = self.weather_layers()
        (folder / "index.html").unlink()
        stage.stage(self.archive, self.wasm, self.site, self.archive)
        page = self.site / "drive/index.html"
        self.assertNotIn('data-share="la"', page.read_text())
        self.assertEqual(len(list(page.parent.glob("*.gz"))), len(self.sample) + 3)

    def test_offline_remains_a_single_file(self):
        with tempfile.TemporaryDirectory() as folder:
            maps = Path(folder)
            stage.read_archive(self.archive, maps)
            target = self.site / "file.html"
            assemble.assemble(self.wasm, maps, target)
            text = target.read_text()
            self.assertIn("connect-src 'none'", text)
            self.assertNotIn('id="regional-worker"', text)
            self.assertNotIn('noaa-mrms-pds.s3.amazonaws.com', text)
            self.assertNotIn('noaa-goes18.s3.amazonaws.com', text)
            self.assertNotIn("function weatherGrid(", text)
            self.assertIn("globalThis.RegionWire", text)
            self.assertNotIn("data-archive=", text)
            self.assertEqual(text.count("data-size="), len(self.sample) + 1)
            self.assertEqual(list(self.site.iterdir()), [target])

    def test_invalid_surveys_leave_no_output(self):
        self.archive.write_bytes(bytes(self.archive.stat().st_size))
        with self.assertRaisesRegex(ValueError, "Wrong drive survey"):
            self.build()
        for name in ("la-city-1.jpg", "../wallpaper.jpg", "other.bin"):
            self.write_zip(extra=name)
            with self.assertRaisesRegex(ValueError, "Unexpected drive file list"):
                self.build()
        k = next(iter(self.sample))
        self.sample[k] = b"z"*len(self.sample[k])
        self.write_zip()
        with self.assertRaisesRegex(ValueError, "Wrong hash"):
            self.build()
        self.sample[k] = b"z"
        self.write_zip()
        with self.assertRaisesRegex(ValueError, "Wrong length"):
            self.build()
        self.assertEqual(list(self.site.iterdir()), [])

    def test_no_link_or_bad_module(self):
        linked = self.root / "link.zip"
        linked.symlink_to(self.archive)
        with self.assertRaises(ValueError):
            stage.stage(linked, self.wasm, self.site)
        (self.site / "drive").symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.build()
        (self.site / "drive").unlink()
        self.wasm.write_bytes(b"bad data")
        with self.assertRaisesRegex(ValueError, "Not a Wasm"):
            self.build()
        self.assertEqual(list(self.site.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
