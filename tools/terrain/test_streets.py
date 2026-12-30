"""Check alternate VST1 staging with synthetic data, without network or artwork."""
import gzip
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import patch

import export
import stage
import test_supplements as fixtures


class Pins(unittest.TestCase):
    def test_candidate_and_fallback_have_separate_release_names(self):
        name, size, digest = export.STREETS
        self.assertEqual((name, size), ("mountain-streets.bin", 2567228))
        self.assertEqual(stage.STREETS_KEY, f"mountain-streets-{digest}/{name}")
        self.assertEqual(export.asset(name, digest), name)
        for survey in (export.SURVEY, export.FOOTPRINT_SURVEY):
            pin = survey[2][2]
            self.assertEqual(export.asset(name, pin), f"mountain-streets-{pin}.bin")
        self.assertEqual(export.FOOTPRINT_SURVEY[2][:2], (name, 1665044))
        self.assertEqual(export.SURVEY[2][:2], (name, 2534420))
        self.assertNotEqual(export.SURVEY[2][2], digest)
        size, _ = stage.streets_pins()[stage.STREETS_KEY]
        self.assertEqual(size, 1252516)
        stage.check_streets_host()
        with patch.object(stage.subprocess, "run") as run:
            stage.download(stage.STREETS_KEY, Path("ignored"), size)
            args = run.call_args.args[0]
            self.assertEqual(args[-1], stage.STREETS_BASE + "/" + name + ".gz")
            self.assertEqual(args[args.index("--max-filesize") + 1], str(size))

    def test_pin_mismatch_fails_before_web_publication(self):
        with patch.object(stage, "STREETS_ARCHIVE", None), self.assertRaises(ValueError):
            stage.streets_pins()
        with patch.object(stage, "STREETS_DIR", "unexpected"), self.assertRaises(ValueError):
            stage.streets_pins()
        name, size, _ = export.STREETS
        with patch.object(stage, "STREETS", (name, size, "f"*64)), self.assertRaises(ValueError):
            stage.check_streets_host()


class Streets(unittest.TestCase):
    run_stage = fixtures.Supplements.run_stage

    def setUp(self):
        fixtures.Supplements.setUp(self)
        # Independent decoded bytes for the two same-name editions.
        self.raw = b"x" * (1665044 + 12)
        wire = gzip.compress(self.raw, mtime=0)
        self.name, digest = export.STREETS[0], sha256(self.raw).hexdigest()
        directory = "mountain-streets-" + digest
        pins = patch.multiple(stage, STREETS=(self.name, len(self.raw), digest), STREETS_DIR=directory,
                              STREETS_KEY=directory + "/" + self.name, STREETS_MARKER=f'data-streets="{directory}"',
                              STREETS_ARCHIVE=(len(wire), sha256(wire).hexdigest()), check_streets_host=lambda: None)
        pins.start()
        self.addCleanup(pins.stop)
        self.offline = self.source / (stage.STREETS_KEY + ".gz")
        self.offline.parent.mkdir()
        self.offline.write_bytes(wire)
        self.target = self.site / (stage.STREETS_KEY + ".gz")

    def install(self):
        self.run_stage("site", self.site, self.source, supplements=True, streets=True)

    def test_published_streets_pass_release_verification(self):
        self.install()
        with patch.object(export, "STREETS", stage.STREETS):
            export.validate(self.target.parent, (stage.STREETS,))
            self.target.write_bytes(gzip.compress(b"x" * (len(self.raw)+1)))
            with self.assertRaises(ValueError):
                export.validate(self.target.parent, (stage.STREETS,))

    def test_legacy_default_remains_unchanged(self):
        self.run_stage("site", self.site, self.source, supplements=True)
        self.assertNotIn("data-streets=", self.index.read_text())
        self.assertFalse(self.target.parent.exists())
        self.run_stage("native", self.maps, self.site)
        self.assertEqual((self.maps / self.name).read_bytes(), b"abc")

    def test_site_offers_both_native_selects_one(self):
        self.install()
        page = self.index.read_text()
        self.assertEqual(page.count(stage.STREETS_MARKER), 1)
        self.assertIn("view.js?v=20261229a", page)
        self.assertEqual((self.site / (self.name + ".gz")).read_bytes(), fixtures.WIRE)
        self.assertEqual(self.target.read_bytes(), self.offline.read_bytes())
        self.run_stage("native", self.maps, self.site, streets=True)
        self.assertEqual((self.maps / self.name).read_bytes(), self.raw)

    def test_marker_required_when_reading_a_site(self):
        self.install()
        self.index.write_text(self.index.read_text().replace(stage.STREETS_MARKER, 'data-streets="stale"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, streets=True)
        self.assertFalse(list(self.maps.iterdir()))

    def test_no_downgrade_on_explicit_staging_error(self):
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, streets=True)
        self.offline.write_bytes(fixtures.WIRE)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)

    def test_reject_linked_archive_or_destination(self):
        directory = self.offline.parent
        actual = directory.rename(self.source / "actual")
        directory.symlink_to(actual, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.install()
        directory.unlink()
        actual.rename(directory)
        self.target.parent.symlink_to(directory, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.index.read_text(), self.old)

    def test_late_failure_removes_only_our_links(self):
        with patch.object(stage.os, "replace", side_effect=OSError("changed")):
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)
        self.assertTrue(self.offline.exists())


if __name__ == "__main__":
    unittest.main()
