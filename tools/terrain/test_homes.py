"""Offline homes installer checks. Tiny fixed streams, no regional files."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import export
import stage
import test_supplements as fixtures

# Five synthetic bytes ("hello"), distinct from the original fixture's "abc".
WIRE = bytes.fromhex("1f8b0800000000000003cb48cdc9c9070086a6103605000000")
RAW = ("lots.bin", 5, sha256(b"hello").hexdigest())
PIN = len(WIRE), sha256(WIRE).hexdigest()


class Homes(unittest.TestCase):
    setUpBase = fixtures.Supplements.setUp
    run_stage = fixtures.Supplements.run_stage

    def setUp(self):
        self.setUpBase()
        self.extra = self.source / (stage.HOMES_KEY + ".gz")
        self.extra.parent.mkdir()
        self.extra.write_bytes(WIRE)
        for key, value in (("HOMES", RAW), ("HOMES_ARCHIVE", PIN), ("check_homes_host", lambda: None)):
            change = patch.object(stage, key, value)
            change.start()
            self.addCleanup(change.stop)

    def install(self):
        self.run_stage("site", self.site, self.source, supplements=True, homes=True)

    def unchanged(self):
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)

    def test_legacy_c_ignores_the_extra_archive(self):
        self.run_stage("site", self.site, self.source, supplements=True)
        self.assertNotIn("data-lots=", self.index.read_text())
        self.assertFalse((self.site / stage.HOMES_DIR).exists())
        self.run_stage("native", self.maps, self.site, supplements=True)
        self.assertEqual((self.maps / "lots.bin").read_bytes(), b"abc")

    def test_both_clients_keep_the_same_basename(self):
        self.install()
        page = self.index.read_text()
        self.assertIn('data-region="20261228c"', page)
        self.assertEqual(page.count(stage.HOMES_MARKER), 1)
        self.assertEqual((self.site / "lots.bin.gz").read_bytes(), fixtures.WIRE)
        self.assertEqual((self.site / (stage.HOMES_KEY + ".gz")).read_bytes(), WIRE)
        export.validate(self.site / stage.HOMES_DIR, (RAW,))
        self.run_stage("native", self.maps, self.site, supplements=True, homes=True)
        self.assertEqual((self.maps / "lots.bin").read_bytes(), b"hello")
        self.assertEqual(len(list(self.maps.iterdir())), 8)
        old = self.maps.parent / "legacy"
        old.mkdir()
        self.run_stage("native", old, self.site, supplements=True)
        self.assertEqual((old / "lots.bin").read_bytes(), b"abc")

    def test_preflight_stops_and_release_names(self):
        self.assertEqual(export.HOMES[1], 43044 + 8 * 1139714)
        self.assertEqual(stage.HOMES_KEY, "lots-" + export.HOMES[2] + "/lots.bin")
        with patch.object(stage, "download") as fetch:
            with self.assertRaises(ValueError):
                self.run_stage("site", self.site, homes=True)
            with patch.object(stage, "HOMES_ARCHIVE", None), self.assertRaises(ValueError):
                self.run_stage("site", self.site, supplements=True, homes=True)
            with patch.object(stage, "check_homes_host", side_effect=ValueError), self.assertRaises(ValueError):
                self.run_stage("site", self.site, supplements=True, homes=True)
            fetch.assert_not_called()
        with patch.object(stage.subprocess, "run") as run:
            for name, base in ((stage.HOMES_KEY, stage.HOMES_BASE), ("lots.bin", stage.LOTS_BASE)):
                stage.download(name, "mock", len(WIRE))
                self.assertEqual(run.call_args.args[0][-1], base + "/lots.bin.gz")
        self.assertNotEqual(stage.HOMES_BASE, stage.LOTS_BASE)
        self.unchanged()

    def test_reject_damaged_and_misidentified_bytes(self):
        for bad in (fixtures.WIRE, WIRE[:-1], WIRE + b"!", None):
            if bad is None:
                self.extra.unlink()
            else:
                self.extra.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.install()
            self.unchanged()
        self.extra.write_bytes(WIRE)
        with patch.object(stage, "HOMES", ("lots.bin", 5, "0"*64)), self.assertRaises(ValueError):
            self.install()
        self.unchanged()

    def test_index_rollback_and_stale_marker(self):
        with patch.object(stage.os, "replace", side_effect=OSError), self.assertRaises(OSError):
            self.install()
        self.unchanged()
        self.install()
        self.index.write_text(self.index.read_text().replace(stage.HOMES_MARKER, 'data-lots="old"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, supplements=True, homes=True)
        self.assertFalse(list(self.maps.iterdir()))

    def test_refuse_linked_archive_directory_or_occupied_destination(self):
        target = self.extra.parent.rename(self.source / "other")
        self.extra.parent.symlink_to(target)
        with self.assertRaises(ValueError):
            self.install()
        self.unchanged()
        self.extra.parent.unlink()
        target.rename(self.extra.parent)
        blocked = self.site / stage.HOMES_DIR
        blocked.mkdir()
        with self.assertRaises(ValueError):
            self.install()
        self.assertTrue(blocked.is_dir())
        self.assertFalse(list(blocked.iterdir()))


if __name__ == "__main__":
    unittest.main()
