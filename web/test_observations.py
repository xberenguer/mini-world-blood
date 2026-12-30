"""Exercise the small offline archive boundary without network or artwork."""
from hashlib import sha256
from gzip import compress
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import observations as obs
import vegas_observations as vegas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/weather"))
sys.path.insert(0, str(ROOT / "web/earth"))
import pack_archive
import stage


def pin(name, raw):
    return name, len(raw), sha256(raw).hexdigest()


class Archive(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.source, self.out = self.base / "in", self.base / "out"
        self.source.mkdir()
        self.out.mkdir()
        self.zip = self.base / "weather.zip"
        self.pairs = [("one.bin", b"one"), ("two.csv", b"2,3\n")]
        self.layers = tuple(pin(*p) for p in self.pairs)
        for module in (obs, pack_archive):
            self.enter_patch(patch.object(module, "REGIONAL_PINS", self.layers))
        for name, data in self.pairs:
            (self.source / name).write_bytes(data)

    def enter_patch(self, obj):
        obj.start()
        self.addCleanup(obj.stop)

    def trust_zip(self):
        data = self.zip.read_bytes()
        self.enter_patch(patch.multiple(obs, ARCHIVE_SIZE=len(data), ARCHIVE_SHA=sha256(data).hexdigest()))

    def assemble(self):
        pack_archive.pack(self.source, self.zip)
        self.trust_zip()

    def unpack(self, layers=None):
        obs.unpack_weather(self.zip, self.out, self.layers if layers is None else layers)

    def test_extract_known_subset_and_no_siblings(self):
        (self.source / "other.tmp").write_bytes(b"extra")
        self.assemble()
        with ZipFile(self.zip) as z:
            self.assertEqual(z.namelist(), ["one.bin", "two.csv", "SOURCES.md"])
            self.assertEqual(z.read("SOURCES.md"), pack_archive.NOTICE.read_bytes())
        self.unpack(self.layers[1:])
        self.assertEqual([f.name for f in self.out.iterdir()], ["two.csv"])
        self.assertEqual((self.out / "two.csv").read_bytes(), b"2,3\n")
        with self.assertRaises(FileExistsError):
            self.unpack(self.layers[1:])
        with self.assertRaises(ValueError):
            pack_archive.pack(self.source, self.zip)

    def test_no_untrusted_selections_or_destinations(self):
        self.assemble()
        for choice in ((), (pin("../one.bin", b"one"),), self.layers * 2):
            with self.assertRaises(ValueError):
                self.unpack(choice)
        alias = self.base / "redirect"
        alias.symlink_to(self.out, target_is_directory=True)
        for target in (alias, ROOT):
            with self.assertRaises(ValueError):
                obs.unpack_weather(self.zip, target, self.layers)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_reject_changed_zip_symlinks_and_nonfresh_output(self):
        self.assemble()
        copy = self.base / "copy.zip"
        self.zip.rename(copy)
        self.zip.symlink_to(copy)
        with self.assertRaises(ValueError):
            self.unpack()
        self.zip.unlink()
        raw = copy.read_bytes()
        for contents in (raw[:-1], raw + b"!", b"xx" + raw[2:]):
            self.zip.write_bytes(contents)
            with self.assertRaises(ValueError):
                self.unpack()
        self.zip.write_bytes(raw)
        guard = self.base / "guard"
        guard.write_text("untouched")
        (self.out / "one.bin").symlink_to(guard)
        with self.assertRaises(FileExistsError):
            self.unpack()
        self.assertEqual(guard.read_text(), "untouched")

    def test_reject_bad_entries_even_under_updated_container_pin(self):
        for update in ("link", "wrong data", "truncated", "extra", "reorder"):
            with self.subTest(update=update):
                pairs = self.pairs.copy()
                if update == "reorder":
                    pairs.reverse()
                if update == "extra":
                    pairs.append(("unexpected", b""))
                with ZipFile(self.zip, "w") as z:
                    for name, raw in pairs + [("SOURCES.md", b"")]:
                        item = ZipInfo(name)
                        item.external_attr = 0o100644 << 16
                        if name == "one.bin":
                            if update == "link":
                                item.external_attr = 0o120777 << 16
                            if update == "wrong data":
                                raw = b"bad"
                            if update == "truncated":
                                raw = raw[:-1]
                        z.writestr(item, raw)
                self.trust_zip()
                with self.assertRaises(ValueError):
                    self.unpack()
                self.assertEqual(list(self.out.iterdir()), [])

    def test_pack_does_not_publish_wrong_bytes_or_follow_links(self):
        first = self.source / "one.bin"
        target = self.base / "target"
        target.write_bytes(first.read_bytes())
        for data in (b"bad", b"shorter", None):
            first.unlink()
            if data is None:
                first.symlink_to(target)
            else:
                first.write_bytes(data)
            with self.assertRaises(ValueError):
                pack_archive.pack(self.source, self.zip)
            self.assertFalse(self.zip.exists())
        with self.assertRaises(ValueError):
            pack_archive.pack(ROOT, self.zip)

    def test_earth_extracts_only_the_paired_scenes_in_strict_order(self):
        def record(stamp):
            return b"MWX1" + bytes(32) + struct.pack("<I", stamp)
        self.assertEqual(len(stage.TIMES), 8)
        a, *middle, b = map(record, stage.TIMES)
        pair = a + b"".join(middle) + b
        extra = record(stage.TIMES[0]+1)
        before = record(stage.TIMES[0]-5)
        with patch.multiple(stage, RECORD=len(a), EARTH_WEATHER=(pin("test", pair),)):
            self.assertEqual(stage.comparison(before+a+extra+pair[len(a):]), pair)
            for raw in (b"", a, b+a, a+pair, pair+b"!", pair+b*18, b"bad!"+pair[4:],
                        pair[:-len(b)], pair[:-len(b)]+b"MWX1"+b"\1"+b[5:]):
                with self.assertRaises(ValueError):
                    stage.comparison(raw)


class SharedReports(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name)
        self.la = self.site / "la"
        self.la.mkdir()
        self.target = self.site / "index.html"
        self.page = '<html lang="en"><select id="weather-views"></select>'
        self.target.write_text(self.page)
        self.data = (b"tiny,archive", b"radar")
        rules = patch.multiple(obs, REPORTS=pin("stations.csv", self.data[0]),
                               FIELD=pin("field.bin", self.data[1]))
        rules.start()
        self.addCleanup(rules.stop)
        self.layers = [self.record(raw, raw) for raw in self.data]
        (self.la / "index.html").write_text("".join(self.layers))

    def record(self, raw, packed):
        data = compress(packed, mtime=0)
        key = sha256(data).hexdigest()
        (self.la / (key + ".gz")).write_bytes(data)
        return (f'<i data-size="{len(raw)}" data-archive="{key}" '
                f'data-codec="raw" data-digest="{sha256(raw).hexdigest()}"></i>')

    def test_shares_verified_layers_in_station_then_field_order(self):
        vegas.stage(self.site)
        keys = [sha256(compress(data, mtime=0)).hexdigest() for data in self.data]
        self.assertIn('data-observations="' + ':'.join(keys) + '"', self.target.read_text())
        self.assertEqual(len(list(self.site.rglob("*.gz"))), 2)
        self.assertNotIn('data-noaa=', self.target.read_text())
        self.assertFalse(list(self.site.glob('weather-*.js')))
        with self.assertRaises(ValueError):
            vegas.stage(self.site)

    def test_link_after_embedded_wasm_larger_than_four_mib(self):
        # The hosted page reached 4,932,314 bytes in the 2026-12-30 release.
        page = self.la / "index.html"
        text = page.read_text()
        page.write_text(" " * (4_932_314 - len(text)) + text)
        vegas.stage(self.site)
        keys = [sha256(compress(data, mtime=0)).hexdigest() for data in self.data]
        self.assertIn('data-observations="' + ':'.join(keys) + '"', self.target.read_text())

    def test_both_html_inputs_are_bounded_and_cannot_redirect(self):
        source = self.la / "index.html"
        text = source.read_bytes()
        with source.open("ab") as out:
            out.truncate(16 * 1024 * 1024 + 1)
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        self.assertEqual(self.target.read_text(), self.page)
        source.unlink()
        outside = self.site / "other.html"
        outside.write_bytes(text)
        source.symlink_to(outside)
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        self.assertEqual(self.target.read_text(), self.page)
        source.unlink()
        source.write_bytes(text)
        with self.target.open("ab") as out:
            out.truncate(4 * 1024 * 1024 + 1)
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        self.assertEqual(self.target.stat().st_size, 4 * 1024 * 1024 + 1)

    def test_grid_is_one_optional_hashed_reader_with_no_startup_script(self):
        marker = '<div id="grid-option" hidden></div>'
        module = vegas.grid_module()
        key = sha256(module).hexdigest()
        out = self.site / f'weather-{key}.js'
        self.assertIn(b'export {weatherGrid}', module)
        self.assertIn(b'WeatherArchive.read(', module)
        self.assertNotIn(b'mesonet.agron', module)
        for suffix in (marker * 2, marker + ' data-noaa="unexpected"'):
            self.target.write_text(self.page + suffix)
            with self.assertRaises(ValueError):
                vegas.stage(self.site)
            self.assertFalse(out.exists())
        self.target.write_text(self.page + marker)
        out.symlink_to(self.site / 'missing')
        with self.assertRaises(FileExistsError):
            vegas.stage(self.site)
        out.unlink()
        self.assertEqual(self.target.read_text(), self.page + marker)
        vegas.stage(self.site)
        self.assertEqual(out.read_bytes(), module)
        self.assertIn(f'data-noaa="{key}"', self.target.read_text())
        self.assertNotIn('<script', self.target.read_text())

    def test_refuses_missing_duplicate_or_mismatched_fields_without_patching_site(self):
        a, b = self.layers
        for text in (a, a+b+b, a+b.replace('"raw"', '"delta"'), a+self.record(b"radar", b"xxxxx"),
                     a+self.record(b"radar", b"radar!"), b+self.record(b"tiny,archive", b"tiny")):
            with self.subTest(text=text):
                (self.la / "index.html").write_text(text)
                with self.assertRaises(ValueError):
                    vegas.stage(self.site)
                self.assertEqual(self.target.read_text(), self.page)

    def test_rejects_bad_wire_hash_and_link(self):
        src = next(self.la.glob("*.gz"))
        external = self.site / "backup"
        src.rename(external)
        src.write_bytes(b"incorrect")
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        src.unlink()
        src.symlink_to(external)
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        self.assertEqual(self.target.read_text(), self.page)

    def test_gauge_requires_an_exact_regular_file_and_never_replaces_data(self):
        raw = b"WSH1sample"
        src = self.la / "flamingo-wash.bin"
        dst = self.site / ("wash-" + sha256(raw).hexdigest() + ".bin")
        with patch.object(vegas, "WASH", pin(src.name, raw)):
            for case in (b"", raw[:-1], raw+b"!", b"x"+raw[1:]):
                src.write_bytes(case)
                with self.assertRaises(ValueError):
                    vegas.stage(self.site, src)
                self.assertFalse(dst.exists())
                self.assertEqual(self.target.read_text(), self.page)
            src.unlink()
            dst.write_bytes(raw)
            src.symlink_to(dst)
            with self.assertRaises(ValueError):
                vegas.stage(self.site, src)
            src.unlink()
            src.write_bytes(raw)
            with self.assertRaises(FileExistsError):
                vegas.stage(self.site, src)
            dst.unlink()
            vegas.stage(self.site, src)
            self.assertEqual(dst.read_bytes(), raw)
            self.assertIn(f'data-wash="{sha256(raw).hexdigest()}"', self.target.read_text())

    def test_page_cannot_be_a_link(self):
        outside = self.site / "original"
        self.target.rename(outside)
        self.target.symlink_to(outside)
        with self.assertRaises(ValueError):
            vegas.stage(self.site)
        self.assertEqual(outside.read_text(), self.page)


if __name__ == "__main__":
    unittest.main()
