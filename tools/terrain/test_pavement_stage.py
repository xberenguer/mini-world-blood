"""Verify the optional VPM1 transport and code-only browser upgrades offline."""
import gzip
from hashlib import sha256
import unittest
from unittest.mock import patch

import stage
import test_neighborhoods as neighborhoods


class PavementPins(unittest.TestCase):
    def test_release_and_both_loaders_agree(self):
        stage.check_neighborhood_host()
        pins = stage.pavement_pins()
        self.assertEqual(pins[stage.PAVEMENT_KEY], stage.PAVEMENT_ARCHIVE)
        with patch.object(stage.subprocess, "run") as run:
            stage.download(stage.PAVEMENT_KEY, stage.Path("out"), stage.PAVEMENT_ARCHIVE[0])
            args = run.call_args.args[0]
            self.assertEqual(args[-1], stage.PAVEMENT_BASE + "/city-pavement.bin.gz")
            self.assertEqual(int(args[args.index("--max-filesize") + 1]), stage.PAVEMENT_ARCHIVE[0])

    def test_wrong_host_size_key_or_path_is_refused(self):
        name, size, digest = stage.PAVEMENT
        with patch.object(stage, "PAVEMENT", (name, size + 8, digest)), self.assertRaises(ValueError):
            stage.check_neighborhood_host()
        for key, value in (("PAVEMENT_KEY", "/dev/null"), ("PAVEMENT_DIR", "../other"),
                           ("PAVEMENT_ARCHIVE", (0, "")), ("PAVEMENT", (name, 52961, digest))):
            with patch.object(stage, key, value), self.assertRaises(ValueError):
                stage.pavement_pins()


class PavementInstall(unittest.TestCase):
    run_stage = neighborhoods.Neighborhoods.run_stage
    options = dict(neighborhoods.Neighborhoods.options, pavement=True)

    def setUp(self):
        neighborhoods.Neighborhoods.setUp(self)
        self.wasm = self.site / "vegas.wasm"
        self.wasm.write_bytes(b"\x00asmfirst")
        self.before.add(self.wasm)
        self.raw = b"x" * 52968
        wire = gzip.compress(self.raw, mtime=0)
        digest = sha256(self.raw).hexdigest()
        folder = "city-pavement-" + digest
        name = "city-pavement.bin"
        key = folder + "/" + name
        mock = patch.multiple(stage, PAVEMENT=(name, len(self.raw), digest), PAVEMENT_DIR=folder,
                              PAVEMENT_KEY=key, PAVEMENT_MARKER=f'data-city-pavement="{folder}"',
                              PAVEMENT_ARCHIVE=(len(wire), sha256(wire).hexdigest()))
        mock.start()
        self.addCleanup(mock.stop)
        self.archive = self.source / (key + ".gz")
        self.archive.parent.mkdir()
        self.archive.write_bytes(wire)

    def test_standalone_upgrade_never_replaces_homes(self):
        self.run_stage("city", self.maps, self.source)
        self.run_stage("pavement", self.maps, self.source)
        self.assertEqual((self.maps / "city-pavement.bin").read_bytes(), self.raw)
        self.assertEqual((self.maps / "city-homes.bin").read_bytes(), b"c" * 99648)
        with self.assertRaises(ValueError):
            self.run_stage("pavement", self.maps, self.source)

    def test_city_with_pavement_needs_no_regional_download(self):
        self.run_stage("city", self.maps, self.source, pavement=True)
        self.assertEqual(sorted(p.name for p in self.maps.iterdir()), ["city-homes.bin", "city-pavement.bin"])

    def test_code_only_changes_also_refresh_browser_entry_points(self):
        old = stage.site_revision(self.site)
        self.wasm.write_bytes(b"\x00asmsecond")
        new = stage.site_revision(self.site)
        self.assertNotEqual(new, old)
        self.run_stage("site", self.site, self.source, **self.options)
        page = self.index.read_text()
        self.assertIn(stage.PAVEMENT_MARKER, page)
        self.assertIn(f'data-build="{new}"', page)
        self.assertIn(f'view.js?v=20261229t&amp;build={new}', page)
        self.run_stage("native", self.maps, self.site, **self.options)
        self.assertEqual((self.maps / "city-pavement.bin").read_bytes(), self.raw)

    def test_rollback_when_code_changes_during_install(self):
        with patch.object(stage, "site_revision", side_effect=["a"*24, "b"*24]), self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, **self.options)
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)

    def test_bad_input_leaves_a_clean_site(self):
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, pavement=True)
        self.wasm.write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, **self.options)
        self.wasm.write_bytes(b"\x00asmfirst")
        self.archive.write_bytes(b"short")
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, **self.options)
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)


if __name__ == "__main__":
    unittest.main()
