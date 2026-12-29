"""Original-map loads, paired regional roof staging and rollback."""
import gzip
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import patch

import export
import inner_lights as edge
import stage
import test_infill as infill


class ShadowStrip(unittest.TestCase):
    def test_only_exterior_samples_within_the_longest_possible_shadow(self):
        for distance in (0, 1, 47, 48, 49):
            near = 0 < distance <= 48
            self.assertEqual(edge.reaches(edge.X0 - distance, 0, 1), near)
            self.assertEqual(edge.reaches(edge.X0 - distance - 7, 0, 8), near)
            self.assertEqual(edge.reaches(edge.X1 - 1 + distance, 0, 1), near)
            self.assertEqual(edge.reaches(0, edge.Y0 - distance, 1), near)
            self.assertEqual(edge.reaches(0, edge.Y1 - 1 + distance, 1), near)

    def test_stale_or_unverified_fields_do_not_produce_a_bundle(self):
        with self.assertRaises(ValueError):
            edge.night_samples(bytes(24 * 513 * 337))
        with self.assertRaises(ValueError):
            edge.shadow_rows(b"", b"")
        with self.assertRaises(ValueError):
            edge.bundle(b"VIB1" + bytes(43040), b"", b"", b"")


class Pins(unittest.TestCase):
    def test_pins_match_both_hosts_and_immutable_transport(self):
        stage.check_neighborhood_host()
        wires = stage.neighborhood_pins()
        for entry, key in ((export.CITY, stage.CITY_KEY), (export.ROOFS, stage.ROOFS_KEY)):
            self.assertEqual(key, entry[0][:-4] + "-" + entry[2] + "/" + entry[0])
            with patch.object(stage.subprocess, "run") as run:
                stage.download(key, Path("test"), wires[key][0])
                args = run.call_args.args[0]
                base = stage.CITY_BASE if key == stage.CITY_KEY else stage.INFILL_BASE
                self.assertEqual(args[-1], base + "/" + entry[0] + ".gz")
                self.assertEqual(int(args[args.index("--max-filesize") + 1]), wires[key][0])

    def test_mismatched_host_pin_or_path_fails(self):
        for name in ("ROOFS", "CITY"):
            data = getattr(stage, name)
            with patch.object(stage, name, (data[0], data[1] + 8, data[2])), self.assertRaises(ValueError):
                stage.check_neighborhood_host()
            for suffix, value in (("_DIR", "unverified"), ("_KEY", "wrong"), ("_ARCHIVE", (-1, ""))):
                with patch.object(stage, name + suffix, value), self.assertRaises(ValueError):
                    stage.neighborhood_pins()


class Neighborhoods(unittest.TestCase):
    run_stage = infill.Infill.run_stage
    options = dict(infill.Infill.options, neighborhoods=True)

    def setUp(self):
        infill.Infill.setUp(self)
        pins = {"check_neighborhood_host": lambda: None}
        for label, marker, name, data in (("CITY", "city-homes", "city-homes", b"c" * 99648),
                                          ("ROOFS", "roofs", "mountain-roofs", b"r" * 182)):
            packed = gzip.compress(data, mtime=0)
            digest = sha256(data).hexdigest()
            dest = name + "-" + digest
            file = name + ".bin"
            key = dest + "/" + file
            pins[label] = (file, len(data), digest)
            pins[label + "_DIR"] = dest
            pins[label + "_KEY"] = key
            pins[label + "_MARKER"] = f'data-{marker}="{dest}"'
            pins[label + "_ARCHIVE"] = (len(packed), sha256(packed).hexdigest())
            target = self.source / (key + ".gz")
            target.parent.mkdir()
            target.write_bytes(packed)
        mock = patch.multiple(stage, **pins)
        mock.start()
        self.addCleanup(mock.stop)

    def test_native_city_needs_no_other_archives(self):
        source = self.source / stage.CITY_DIR
        for file in self.source.iterdir():
            if file != source:
                file.rename(self.source.parent / ("removed-" + file.name))
        self.run_stage("city", self.maps, self.source)
        self.assertEqual([p.name for p in self.maps.iterdir()], ["city-homes.bin"])
        self.assertEqual((self.maps / "city-homes.bin").read_bytes(), b"c" * 99648)
        with self.assertRaises(ValueError):
            self.run_stage("city", self.maps, self.source)

    def test_paired_native_roundtrip_and_browser_markers(self):
        self.run_stage("site", self.site, self.source, **self.options)
        page = self.index.read_text()
        for tag in (stage.CITY_MARKER, stage.ROOFS_MARKER, stage.INFILL_MARKER):
            self.assertEqual(page.count(tag), 1)
        self.assertIn("view.js?v=20261229i", page)
        self.run_stage("native", self.maps, self.site, **self.options)
        for entry in [stage.CITY, stage.ROOFS]:
            self.assertFalse((self.site / (entry[0] + ".gz")).exists())
            self.assertEqual(sha256((self.maps / entry[0]).read_bytes()).hexdigest(), entry[2])

    def test_stale_roof_marker_is_rejected_before_publication(self):
        self.run_stage("site", self.site, self.source, **self.options)
        self.index.write_text(self.index.read_text().replace(stage.ROOFS_MARKER, 'data-roofs="stale"'))
        with self.assertRaises(ValueError):
            self.run_stage("native", self.maps, self.site, **self.options)
        self.assertFalse(list(self.maps.iterdir()))

    def test_linked_or_damaged_archives_cannot_commit_a_partial_site(self):
        old = self.index.read_bytes()
        for key in (stage.ROOFS_KEY, stage.CITY_KEY):
            archive = self.source / (key + ".gz")
            safe = archive.with_suffix(".backup")
            archive.rename(safe)
            archive.symlink_to(safe)
            for damage in (False, True):
                if damage:
                    archive.unlink()
                    archive.write_bytes(safe.read_bytes()[:-1])
                with self.assertRaises(ValueError):
                    self.run_stage("site", self.site, self.source, **self.options)
                self.assertEqual(self.index.read_bytes(), old)
                self.assertFalse((self.site / stage.ROOFS_DIR).exists())
                self.assertFalse((self.site / stage.CITY_DIR).exists())
            archive.unlink()
            safe.rename(archive)

    def test_missing_dependencies_fail_before_download(self):
        for mode, options in (("city", self.options), ("native", dict(self.options, infill=False))):
            with self.assertRaises(ValueError), patch.object(stage, "download") as download:
                self.run_stage(mode, self.maps, None, **options)
            download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
