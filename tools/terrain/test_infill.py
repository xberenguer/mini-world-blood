"""Exercise optional VLB1 staging with tiny, synthetic, offline survey fixtures."""
import gzip
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import patch

import export
import stage
import test_homes as homes
import test_streets as streets


class Pins(unittest.TestCase):
    def test_staging_uses_the_same_eastern_edition_as_both_hosts(self):
        stage.check_infill_host()
        name, size, digest = export.INFILL
        self.assertEqual((name, size), ("mountain-infill.bin", 43044 + 8 * 47404))
        self.assertEqual(stage.INFILL_KEY, f"mountain-infill-{digest}/{name}")
        packed, _ = stage.infill_pins()[stage.INFILL_KEY]
        self.assertEqual(packed, 256522)
        with patch.object(stage.subprocess, "run") as run:
            stage.download(stage.INFILL_KEY, Path("ignored"), packed)
            args = run.call_args.args[0]
            self.assertEqual(args[-1], stage.INFILL_BASE + "/" + name + ".gz")
            self.assertEqual(args[args.index("--max-filesize") + 1], str(packed))

    def test_wrong_edition_and_wire_pin(self):
        for key, value in (("INFILL_DIR", "wrong"), ("INFILL_ARCHIVE", (0, "a" * 64)),
                           ("INFILL", (export.INFILL[0], 43045, export.INFILL[2]))):
            with patch.object(stage, key, value), self.assertRaises(ValueError):
                stage.infill_pins()
        with patch.object(stage, "INFILL", (export.INFILL[0], 43052, "a" * 64)):
            with self.assertRaises(ValueError):
                stage.check_infill_host()


class Infill(unittest.TestCase):
    run_stage = streets.Streets.run_stage
    options = dict(homes=True, streets=True, supplements=True, infill=True)

    def setUp(self):
        streets.Streets.setUp(self)
        house = self.source / (stage.HOMES_KEY + ".gz")
        house.parent.mkdir()
        house.write_bytes(homes.WIRE)
        self.body = b"x" * 43052
        wire = gzip.compress(self.body, mtime=0)
        name, digest = export.INFILL[0], sha256(self.body).hexdigest()
        directory = "mountain-infill-" + digest
        pins = patch.multiple(stage, HOMES=homes.RAW, HOMES_ARCHIVE=homes.PIN,
                              check_homes_host=lambda: None,
                              INFILL=(name, len(self.body), digest), INFILL_DIR=directory,
                              INFILL_KEY=directory + "/" + name, INFILL_MARKER=f'data-infill="{directory}"',
                              INFILL_ARCHIVE=(len(wire), sha256(wire).hexdigest()), check_infill_host=lambda: None)
        pins.start()
        self.addCleanup(pins.stop)
        self.wire = self.source / (stage.INFILL_KEY + ".gz")
        self.wire.parent.mkdir()
        self.wire.write_bytes(wire)
        self.extra = self.site / (stage.INFILL_KEY + ".gz")

    def install(self):
        self.run_stage("site", self.site, self.source, **self.options)

    def test_independent_file_with_both_compatible_surveys(self):
        self.install()
        page = self.index.read_text()
        for tag in (stage.INFILL_MARKER, stage.HOMES_MARKER, stage.STREETS_MARKER):
            self.assertEqual(page.count(tag), 1)
        self.assertIn("view.js?v=20261229b", page)
        self.assertEqual(self.extra.read_bytes(), self.wire.read_bytes())
        self.assertFalse((self.site / "mountain-infill.bin.gz").exists())
        self.run_stage("native", self.maps, self.site, **self.options)
        self.assertEqual((self.maps / export.INFILL[0]).read_bytes(), self.body)
        self.assertEqual((self.maps / "lots.bin").read_bytes(), b"hello")
        self.assertEqual((self.maps / self.name).read_bytes(), self.raw)

    def test_earlier_installs_keep_working_without_the_new_file(self):
        opts = dict(self.options, infill=False)
        self.wire.unlink()
        self.run_stage("site", self.site, self.source, **opts)
        self.assertNotIn("data-infill=", self.index.read_text())
        self.run_stage("native", self.maps, self.site, **opts)
        self.assertFalse((self.maps / export.INFILL[0]).exists())

    def test_require_matching_roads_homes_and_protocol_before_install(self):
        for required in ("homes", "streets", "supplements"):
            with self.assertRaises(ValueError):
                self.run_stage("native", self.maps, self.source, **dict(self.options, **{required: False}))
            self.assertFalse(list(self.maps.iterdir()))

    def test_corrupt_archive_leaves_existing_site_alone(self):
        self.wire.write_bytes(self.wire.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)

    def test_missing_source_marker_rejects_only_the_explicit_request(self):
        self.install()
        self.index.write_text(self.index.read_text().replace(stage.INFILL_MARKER, 'data-infill="old"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, **self.options)
        self.assertFalse(list(self.maps.iterdir()))

    def test_never_follow_a_link_or_replace_an_existing_install(self):
        self.extra.parent.symlink_to(self.wire.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.install()
        self.extra.parent.unlink()
        self.install()
        existing = self.maps / export.INFILL[0]
        existing.write_bytes(b"prior")
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, **self.options)
        self.assertEqual(list(self.maps.iterdir()), [existing])
        self.assertEqual(existing.read_bytes(), b"prior")


if __name__ == "__main__":
    unittest.main()
