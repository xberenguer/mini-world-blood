"""Tiny, offline tests of the desktop and Pages installer."""
import gzip
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import stage


class Staging(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.site = self.root / "city"
        self.source = self.root / "archives"
        self.site.mkdir()
        self.source.mkdir()
        self.index = self.site / "index.html"
        self.old = '<html lang="en" data-edition="city1"><!-- region-credit --></html>'
        self.index.write_text(self.old)
        for name in ("north", "south", "west", "sun", "valley", "summerlin", "strip"):
            (self.site / (name + ".bin.gz")).write_bytes(b"existing")
        self.before = set(self.site.iterdir())
        archives = {}
        layers = []
        for name, _, _ in stage.SURVEY:
            raw = name.encode() * 4
            compressed = gzip.compress(raw, mtime=0)
            (self.source / (stage.asset(name, sha256(raw).hexdigest()) + ".gz")).write_bytes(compressed)
            archives[name] = (len(compressed), sha256(compressed).hexdigest())
            layers.append((name, len(raw), sha256(raw).hexdigest()))
        for name, value in (("SURVEY", layers), ("ARCHIVES", archives)):
            p = patch.object(stage, name, value)
            p.start()
            self.addCleanup(p.stop)

    def unchanged(self):
        self.assertEqual(set(self.site.iterdir()), self.before)
        self.assertEqual(self.index.read_text(), self.old)

    def test_footprint_input_is_reproducible(self):
        from export import FOOTPRINT_SURVEY, SURVEY
        self.assertEqual([v for v, w in zip(FOOTPRINT_SURVEY, SURVEY) if v != w],
                         [("mountain-streets.bin", 1665044,
                           "009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59")])
        self.assertEqual(len(FOOTPRINT_SURVEY), len(SURVEY))
        self.assertEqual(SURVEY[2][:2], ("mountain-streets.bin", 2534420))

    def test_footprint_release_is_separate_and_required(self):
        self.assertEqual(len(stage.SURVEY), 6)
        with patch.object(stage.subprocess, "run") as execute:
            for name, size, digest in stage.SURVEY:
                public = stage.asset(name, digest)
                stage.download(public, "target", size)
                base = stage.LOTS_BASE if name == "lots.bin" else stage.BASE
                if name == "mountain-streets.bin":
                    self.assertEqual(public, f"mountain-streets-{digest}.bin")
                    base = stage.PRIOR_STREETS_BASE
                self.assertEqual(execute.call_args[0][0][-1], f"{base}/{public}.gz")
        self.assertNotEqual(stage.LOTS_BASE, stage.BASE)
        (self.source / "lots.bin.gz").unlink()
        with self.assertRaises(ValueError):
            stage.stage("site", self.site, self.source)
        self.unchanged()

    def test_site_and_native(self):
        stage.stage("site", self.site, self.source)
        self.assertIn(f'data-region="{stage.VERSION}"', self.index.read_text())
        self.assertIn("WorldCover", self.index.read_text())
        native = self.root / "native"
        native.mkdir()
        stage.stage("native", native, self.source)
        for name, _, digest in stage.SURVEY:
            arc = stage.asset(name, digest) + ".gz"
            self.assertEqual((native / name).read_bytes(), name.encode()*4)
            self.assertEqual((self.site / arc).read_bytes(), (self.source / arc).read_bytes())
        with self.assertRaises(ValueError):
            stage.stage("native", native, self.source)
        with self.assertRaises(ValueError):
            stage.stage("site", self.site, self.source)

    def test_compressed_and_raw_fail_closed(self):
        target = self.source / "basin.bin.gz"
        data = target.read_bytes()
        for altered in (data + b"!", data[:-1], data[:-1] + b"!"):
            target.write_bytes(altered)
            with self.assertRaises(ValueError):
                stage.stage("site", self.site, self.source)
            self.unchanged()
        target.write_bytes(data)
        a, b, _ = stage.SURVEY[-1]
        stage.SURVEY[-1] = (a, b, "0"*64)
        with self.assertRaises(ValueError):
            stage.stage("site", self.site, self.source)
        self.unchanged()

    def test_no_follow_or_overwrite(self):
        target = self.source / "ridge.bin.gz"
        saved = target.rename(self.root / "save")
        target.symlink_to(saved)
        with self.assertRaises(ValueError):
            stage.stage("site", self.site, self.source)
        self.unchanged()
        target.unlink()
        saved.rename(target)
        link = self.site / "ridge.bin.gz"
        link.symlink_to(self.root / "missing")
        with self.assertRaises(ValueError):
            stage.stage("site", self.site, self.source)
        self.assertTrue(link.is_symlink())
        link.unlink()
        self.unchanged()

    def test_rollback_on_failed_install(self):
        with patch.object(stage.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                stage.stage("site", self.site, self.source)
        self.unchanged()

    def test_concurrent_city_change_is_preserved(self):
        original = stage.os.link
        def edit_page(src, dest):
            original(src, dest)
            if dest.name == "basin.bin.gz":
                (self.site / "season.bin.gz").unlink()
                self.index.write_text(self.old + "other changes")
        with patch.object(stage.os, "link", side_effect=edit_page):
            with self.assertRaisesRegex(ValueError, "city changed"):
                stage.stage("site", self.site, self.source)
        self.assertEqual(set(self.site.iterdir()), self.before)
        self.assertEqual(self.index.read_text(), self.old + "other changes")

    def test_cannot_arm_old_site_or_missing_sheet(self):
        with patch.object(stage, "download") as fetch:
            self.index.write_text("<html></html>")
            with self.assertRaises(ValueError):
                stage.stage("site", self.site)
            self.index.write_text(self.old)
            (self.site / "summerlin.bin.gz").unlink()
            with self.assertRaises(ValueError):
                stage.stage("site", self.site)
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
