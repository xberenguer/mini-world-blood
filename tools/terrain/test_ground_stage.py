"""Check ground-only upgrades, the three city downloads and full-map staging."""
import gzip
from hashlib import sha256
import unittest
from unittest.mock import patch

import stage
import test_pavement_stage as pavement


class GroundPins(unittest.TestCase):
    def test_ground_release_and_viewer(self):
        stage.check_neighborhood_host()
        pins = stage.ground_pins()
        self.assertEqual(pins[stage.GROUND_KEY], stage.GROUND_ARCHIVE)
        with patch.object(stage.subprocess, "run") as run:
            stage.download(stage.GROUND_KEY, stage.Path("out"), stage.GROUND_ARCHIVE[0])
            args = run.call_args.args[0]
            self.assertEqual(args[-1], stage.GROUND_BASE + "/city-ground.bin.gz")
            self.assertEqual(int(args[args.index("--max-filesize") + 1]), stage.GROUND_ARCHIVE[0])

    def test_wrong_sizes_and_directory_are_rejected(self):
        name, size, digest = stage.GROUND
        with patch.object(stage, "GROUND", (name, size - 4, digest)), self.assertRaises(ValueError):
            stage.check_neighborhood_host()
        for key, value in (("GROUND_DIR", "../ground"), ("GROUND_KEY", "other/ground"),
                           ("GROUND_ARCHIVE", (0, "")), ("GROUND", (name, size - 1, digest)),
                           ("GROUND", (name, 19524, digest)), ("GROUND", (name, 4*1048576, digest))):
            with patch.object(stage, key, value), self.assertRaises(ValueError):
                stage.ground_pins()


class GroundInstall(unittest.TestCase):
    run_stage = pavement.PavementInstall.run_stage
    options = dict(pavement.PavementInstall.options, ground=True)

    def setUp(self):
        pavement.PavementInstall.setUp(self)
        self.tones = b"g" * 19528
        wire = gzip.compress(self.tones, mtime=0)
        digest = sha256(self.tones).hexdigest()
        folder = "city-ground-" + digest
        name = "city-ground.bin"
        key = folder + "/" + name
        mock = patch.multiple(stage, GROUND=(name, len(self.tones), digest), GROUND_DIR=folder,
                              GROUND_KEY=key, GROUND_MARKER=f'data-city-ground="{folder}"',
                              GROUND_ARCHIVE=(len(wire), sha256(wire).hexdigest()))
        mock.start()
        self.addCleanup(mock.stop)
        self.file = self.source / (key + ".gz")
        self.file.parent.mkdir()
        self.file.write_bytes(wire)

    def test_standalone_preserves_homes_and_roads(self):
        self.run_stage("city", self.maps, self.source, pavement=True)
        self.run_stage("ground", self.maps, self.source)
        self.assertEqual((self.maps / "city-ground.bin").read_bytes(), self.tones)
        self.assertEqual((self.maps / "city-pavement.bin").read_bytes(), self.raw)
        self.assertEqual((self.maps / "city-homes.bin").read_bytes(), b"c" * 99648)
        with self.assertRaises(ValueError):
            self.run_stage("ground", self.maps, self.source)

    def test_city_three_files_no_mountains(self):
        self.run_stage("city", self.maps, self.source, pavement=True, ground=True)
        self.assertEqual(sorted(p.name for p in self.maps.iterdir()),
                         ["city-ground.bin", "city-homes.bin", "city-pavement.bin"])

    def test_site_roundtrip(self):
        revision = stage.site_revision(self.site)
        self.run_stage("site", self.site, self.source, **self.options)
        doc = self.index.read_text()
        for marker in [stage.GROUND_MARKER, stage.CITY_MARKER, stage.PAVEMENT_MARKER, f'data-build="{revision}"']:
            self.assertEqual(doc.count(marker), 1)
        self.assertFalse((self.site / "city-ground.bin.gz").exists())
        self.run_stage("native", self.maps, self.site, **self.options)
        self.assertEqual((self.maps / "city-ground.bin").read_bytes(), self.tones)
        self.assertEqual((self.maps / "city-pavement.bin").read_bytes(), self.raw)

    def test_site_with_ground_without_pavement(self):
        options = dict(self.options, pavement=False)
        self.archive.unlink()
        self.run_stage("site", self.site, self.source, **options)
        self.assertIn(stage.GROUND_MARKER, self.index.read_text())
        self.assertNotIn(stage.PAVEMENT_MARKER, self.index.read_text())
        self.run_stage("native", self.maps, self.site, **options)
        self.assertEqual((self.maps / "city-ground.bin").read_bytes(), self.tones)
        self.assertFalse((self.maps / "city-pavement.bin").exists())

    def test_short_archive_rolls_back(self):
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, ground=True)
        self.file.write_bytes(b"short")
        with self.assertRaises(ValueError):
            self.run_stage("site", self.site, self.source, **self.options)
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)

    def test_stale_manifest_is_detected(self):
        self.run_stage("site", self.site, self.source, **self.options)
        self.index.write_text(self.index.read_text().replace(stage.GROUND_MARKER, 'data-city-ground="old"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, **self.options)
        self.assertEqual(list(self.maps.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
