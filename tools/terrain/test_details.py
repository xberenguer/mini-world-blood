"""Offline VXD1 publication checks with tiny streams and no release access."""
import gzip
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import export
import stage
import test_homes as homes
import test_supplements as fixtures


class Pins(unittest.TestCase):
    def test_release_path_and_transfer_cost(self):
        name, size, digest = export.DETAILS
        wire, _ = stage.details_pins()[stage.DETAILS_KEY]
        self.assertEqual((name, size, wire), ("mountain-details.bin", 23180, 1887))
        self.assertEqual(export.asset(name, digest), name)
        self.assertEqual(stage.DETAILS_KEY, f"mountain-details-{digest}/{name}")
        with patch.object(stage.subprocess, "run") as run:
            stage.download(stage.DETAILS_KEY, "mock", wire)
            args = run.call_args.args[0]
            self.assertTrue(args[-1].endswith("/vegas-outer-details-20261228/mountain-details.bin.gz"))
            self.assertEqual(args[args.index("--max-filesize")+1], str(wire))
        both = sum(n for n, _ in stage.ARCHIVES.values()) + sum(n for n, _ in stage.supplement_pins().values()) + wire
        full = both + stage.HOMES_ARCHIVE[0]
        self.assertEqual((both, full), (440777523, 446933550))
        with_homes = full - stage.ARCHIVES["lots.bin"][0]
        self.assertEqual(with_homes, 441416905)
        doc = f'data-region="{stage.VERSION}" <strong>436 MB</strong> src="./view.js"'
        for total, mb in ((both, 441), (with_homes, 442)):
            self.assertIn(f"<strong>{mb} MB</strong>", stage.supplement_page(doc, total))

    def test_viewer_must_match_the_pins(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            web = root / "web"
            web.mkdir()
            (web / "view.js").write_text("dataset.details")
            (web / "bridge.blood.in").write_text("RIM_DETAIL_CRC")
            _, n, digest = export.DETAILS
            js = ("const detailFile = { bytes: %d, crc32c: %#x, sha256: '%s', }" %
                  (n, stage.DETAILS_CRC, digest))
            worker = web / "worker.js"
            with patch.object(stage, "__file__", str(root / "tools/terrain/stage.py")):
                worker.write_text(js)
                stage.check_details_host()
                for bad in ("", js.replace(str(n), "1"), js.replace(hex(stage.DETAILS_CRC), "0"),
                            js.replace(digest, "f"*64)):
                    worker.write_text(bad)
                    with self.assertRaises(ValueError):
                        stage.check_details_host()


class Details(unittest.TestCase):
    run_stage = fixtures.Supplements.run_stage
    unchanged = homes.Homes.unchanged

    def setUp(self):
        fixtures.Supplements.setUp(self)
        self.data = b"tiny details"
        self.wire = gzip.compress(self.data, mtime=0)
        name = export.DETAILS[0]
        digest = sha256(self.data).hexdigest()
        directory = "mountain-details-" + digest
        for key, value in dict(DETAILS=(name, len(self.data), digest), DETAILS_DIR=directory,
                               DETAILS_KEY=directory + "/" + name, DETAILS_MARKER=f'data-details="{directory}"',
                               DETAILS_ARCHIVE=(len(self.wire), sha256(self.wire).hexdigest()),
                               check_details_host=lambda: None).items():
            change = patch.object(stage, key, value)
            change.start()
            self.addCleanup(change.stop)
        self.flat = self.source / (name + ".gz")
        self.flat.write_bytes(self.wire)
        self.public = self.site / (stage.DETAILS_KEY + ".gz")

    def install(self, **options):
        self.run_stage("site", self.site, self.source, supplements=True, details=True, **options)

    def test_independent_and_default_off(self):
        self.run_stage("site", self.site, self.source, supplements=True)
        self.assertNotIn("data-details=", self.index.read_text())
        self.assertFalse(self.public.parent.exists())
        self.run_stage("native", self.maps, self.source, supplements=True, details=True)
        self.assertEqual((self.maps / "mountain-details.bin").read_bytes(), self.data)
        self.assertEqual(len(list(self.maps.iterdir())), 9)

    def test_site_uses_only_the_versioned_name_and_round_trips(self):
        with patch.object(stage, "supplement_page", wraps=stage.supplement_page) as page:
            self.install()
            self.assertEqual(page.call_args.args[1], 8*len(fixtures.WIRE) + len(self.wire))
        doc = self.index.read_text()
        self.assertIn('data-region="20261228c"', doc)
        self.assertIn("view.js?v=20261228e", doc)
        self.assertEqual(doc.count(stage.DETAILS_MARKER), 1)
        self.assertNotIn("data-lots=", doc)
        self.assertEqual(self.public.read_bytes(), self.wire)
        self.assertFalse((self.site / self.flat.name).exists())
        self.run_stage("native", self.maps, self.site, supplements=True, details=True)
        self.assertEqual((self.maps / "mountain-details.bin").read_bytes(), self.data)
        self.assertEqual((self.maps / "lots.bin").read_bytes(), b"abc")

    def test_both_versioned_directories_roll_back_together(self):
        new = self.source / (stage.HOMES_KEY + ".gz")
        new.parent.mkdir()
        new.write_bytes(homes.WIRE)
        with patch.multiple(stage, HOMES=homes.RAW, HOMES_ARCHIVE=homes.PIN, check_homes_host=lambda: None):
            with patch.object(stage.os, "replace", side_effect=OSError), self.assertRaises(OSError):
                self.install(homes=True)
            self.unchanged()
            with patch.object(stage, "supplement_page", wraps=stage.supplement_page) as page:
                self.install(homes=True)
                self.assertEqual(page.call_args.args[1], 7*len(fixtures.WIRE) + len(homes.WIRE) + len(self.wire))
            doc = self.index.read_text()
            for marker in (stage.HOMES_MARKER, stage.DETAILS_MARKER, "view.js?v=20261228e"):
                self.assertEqual(doc.count(marker), 1)
            self.assertIn(f'data-region="20261228c" {stage.HOMES_MARKER} {stage.DETAILS_MARKER}', doc)
            self.assertEqual(len(list(self.site.rglob("*.bin.gz"))), 7+10)
            self.run_stage("native", self.maps, self.site, supplements=True, details=True, homes=True)
            self.assertEqual((self.maps / "lots.bin").read_bytes(), b"hello")
            self.assertEqual((self.maps / "mountain-details.bin").read_bytes(), self.data)

    def test_bad_pins_or_missing_supplements_fail_before_fetch(self):
        with patch.object(stage, "download") as fetch:
            for mode, folder in (("native", self.maps), ("site", self.site)):
                with self.assertRaises(ValueError):
                    self.run_stage(mode, folder, details=True)
            for attr, value in (("DETAILS_ARCHIVE", None), ("DETAILS", ("mountain-details.bin", 204800, "0"*64))):
                with patch.object(stage, attr, value), self.assertRaises(ValueError):
                    self.run_stage("site", self.site, supplements=True, details=True)
            with patch.object(stage, "check_details_host", side_effect=ValueError), self.assertRaises(ValueError):
                self.run_stage("site", self.site, supplements=True, details=True)
            fetch.assert_not_called()
        self.unchanged()

    def test_wrong_wire_or_wrong_decoded_bytes_fail_closed(self):
        for bad in (self.wire[:-1], self.wire + b"!", bytes(len(self.wire)), None):
            if bad is None:
                self.flat.unlink()
            else:
                self.flat.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.install()
            self.unchanged()
        other = gzip.compress(b"x"*len(self.data), mtime=0)
        self.flat.write_bytes(other)
        with patch.object(stage, "DETAILS_ARCHIVE", (len(other), sha256(other).hexdigest())), self.assertRaises(ValueError):
            self.install()
        self.unchanged()

    def test_reject_links_occupied_destinations_and_stale_site_marker(self):
        original = self.flat.rename(self.source / "saved")
        self.flat.symlink_to(original)
        with self.assertRaises(ValueError):
            self.install()
        self.unchanged()
        self.flat.unlink()
        original.rename(self.flat)
        self.public.parent.symlink_to(self.source)
        with self.assertRaises(ValueError):
            self.install()
        self.public.parent.unlink()
        self.install()
        original = self.public.parent.rename(self.source / "saved")
        self.public.parent.symlink_to(original)
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, supplements=True, details=True)
        self.public.parent.unlink()
        original.rename(self.public.parent)
        self.index.write_text(self.index.read_text().replace(stage.DETAILS_MARKER, 'data-details="old"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, supplements=True, details=True)
        self.assertFalse(list(self.maps.iterdir()))


if __name__ == "__main__":
    unittest.main()
