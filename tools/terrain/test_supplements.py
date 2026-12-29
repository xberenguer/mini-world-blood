"""Offline c-edition handoff tests. No real map bytes, renderer or network."""
import contextlib
from hashlib import sha256
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import export
import stage

# Fixed gzip stream for three synthetic bytes.
WIRE = bytes.fromhex("1f8b08000000000000034b4c4a0600c241243503000000")
PIN = (len(WIRE), sha256(WIRE).hexdigest())
RAW = sha256(b"abc").hexdigest()


class Supplements(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.site, self.source, self.maps = (Path(work.name) / x for x in ("city", "wire", "maps"))
        for folder in (self.site, self.source, self.maps):
            folder.mkdir()
        self.index = self.site / "index.html"
        self.old = ('<html lang="en" data-edition="city1"><!-- region-credit -->'
                    '<strong>436 MB</strong><script src="./view.js"></script></html>')
        self.index.write_text(self.old)
        for name in ("north", "south", "west", "sun", "valley", "summerlin", "strip"):
            (self.site / (name + ".bin.gz")).write_bytes(b"city")
        for name in ("view.js", "worker.js"):
            source = Path(__file__).resolve().parents[2] / "web" / name
            (self.site / name).write_bytes(source.read_bytes())
        self.before = set(self.site.iterdir())
        for group, pins in (("SURVEY", "ARCHIVES"), ("SUPPLEMENTS", "SUPPLEMENT_ARCHIVES")):
            rows = [(name, 3, RAW) for name, _, _ in getattr(stage, group)]
            for name, _, pin in rows:
                (self.source / (export.asset(name, pin) + ".gz")).write_bytes(WIRE)
            for key, value in ((group, rows), (pins, {name: PIN for name, _, _ in rows})):
                replacement = patch.object(stage, key, value)
                replacement.start()
                self.addCleanup(replacement.stop)

    def run_stage(self, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            stage.stage(*args, **kwargs)

    def test_frozen_names_and_worker(self):
        root = Path(__file__).resolve().parents[2]
        worker = (root / "web/worker.js").read_text()
        self.assertEqual(len(export.SUPPLEMENTS), 2)
        self.assertIn("data.supplements === '" + stage.SUPPLEMENT_VERSION + "'", worker)
        with patch.object(stage.subprocess, "run") as run:
            for (name, size, digest), part in zip(export.SUPPLEMENTS, (26, 31)):
                public = export.asset(name, digest)
                self.assertEqual(public, name[:-4] + "-" + digest + ".bin")
                self.assertIn(f"['{public[:-4]}', {size}, {part}]", worker)
                stage.download(public, "target", size)
                self.assertEqual(run.call_args.args[0][-1], stage.BASE + "/" + public + ".gz")

    def test_stale_host_fails_before_any_download(self):
        for name in ("view.js", "worker.js"):
            script = self.site / name
            expected = script.read_bytes()
            script.write_bytes(b"// b-only host")
            with patch.object(stage, "download") as fetch:
                with self.assertRaisesRegex(ValueError, "matching " + name):
                    self.run_stage("site", self.site, supplements=True)
                fetch.assert_not_called()
            self.assertEqual(self.index.read_text(), self.old)
            script.write_bytes(expected)

    def test_changed_worker_rolls_back_only_new_archives(self):
        link = stage.os.link
        worker = self.site / "worker.js"

        def swap(src, dest):
            link(src, dest)
            if dest.name.startswith("mountain-lamps-"):
                worker.write_bytes(b"// replaced during staging")

        with patch.object(stage.os, "link", side_effect=swap), self.assertRaisesRegex(ValueError, "matching worker"):
            self.run_stage("site", self.site, self.source, supplements=True)
        self.assertEqual(self.index.read_text(), self.old)
        self.assertEqual(set(self.site.iterdir()), self.before)
        self.assertEqual(worker.read_bytes(), b"// replaced during staging")

    def test_six_is_still_default(self):
        (self.site / "view.js").write_bytes(b"// b-only viewer")
        with patch.object(stage, "SUPPLEMENT_ARCHIVES", {}):
            self.run_stage("site", self.site, self.source)
        self.assertIn('data-region="20261228b"', self.index.read_text())
        self.assertIn(f'src="./view.js?v={stage.VIEW_BUILD}"', self.index.read_text())
        self.assertEqual(len(set(self.site.iterdir()) - self.before), 6)

    def test_site_and_native_round_trip(self):
        self.run_stage("site", self.site, self.source, supplements=True)
        self.assertIn('data-region="20261228c"', self.index.read_text())
        self.assertIn(f'src="./view.js?v={stage.VIEW_BUILD}"', self.index.read_text())
        self.assertIn("1 MB", self.index.read_text())
        self.assertIn("City of Las Vegas TEFO", self.index.read_text())
        self.assertIn("NDOT and FHWA", self.index.read_text())
        self.assertEqual(set(self.site.iterdir()) - self.before,
                         {self.site / p.name for p in self.source.iterdir()})
        self.run_stage("native", self.maps, self.site, supplements=True)
        self.assertEqual(len(list(self.maps.iterdir())), 8)
        for name, _, _ in stage.SUPPLEMENTS:
            self.assertEqual((self.maps / name).read_bytes(), b"abc")

    def test_unpinned_fails_before_download(self):
        name = stage.SUPPLEMENTS[-1][0]
        for pin in (None, (0, RAW), (len(WIRE), "review"), (999999, RAW)):
            with patch.dict(stage.SUPPLEMENT_ARCHIVES, {name: pin}), patch.object(stage, "download") as fetch:
                with self.assertRaises(ValueError):
                    self.run_stage("site", self.site, supplements=True)
                fetch.assert_not_called()

    def test_partial_wrong_wire_wrong_decoded_and_missing_stay_unpublished(self):
        for name, _, pin in stage.SUPPLEMENTS:
            path = self.source / (export.asset(name, pin) + ".gz")
            for bad in (WIRE[:-1], WIRE + b"x", None):
                if bad is None:
                    path.unlink()
                else:
                    path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    self.run_stage("site", self.site, self.source, supplements=True)
                self.assertEqual(set(self.site.iterdir()), self.before)
                self.assertEqual(self.index.read_text(), self.old)
            path.write_bytes(WIRE)
            wrong = sha256(b"xyz").hexdigest()
            alt = self.source / (export.asset(name, wrong) + ".gz")
            alt.write_bytes(WIRE)
            rows = [(n, s, wrong if n == name else d) for n, s, d in stage.SUPPLEMENTS]
            with patch.object(stage, "SUPPLEMENTS", rows), self.assertRaises(ValueError):
                self.run_stage("native", self.maps, self.source, supplements=True)
            self.assertFalse(list(self.maps.iterdir()))
            alt.unlink()


if __name__ == "__main__":
    unittest.main()
