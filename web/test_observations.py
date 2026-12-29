"""Exercise the small offline archive boundary without network or artwork."""
from hashlib import sha256
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import observations as obs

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

    def test_earth_uses_the_exact_comparison_pair(self):
        def record(stamp):
            return b"MWX1" + bytes(32) + struct.pack("<I", stamp)
        a, b = map(record, stage.TIMES)
        before = record(stage.TIMES[0]-5)
        with patch.multiple(stage, RECORD=len(a), EARTH_WEATHER=(pin("test", a+b),)):
            self.assertEqual(stage.comparison(before+a+b), a+b)
            for raw in (b"", a, b+a, a+a+b, a+b+b"!", a+b*18, b"bad!"+a[4:]+b,
                        a+b"MWX1"+b"\1"+b[5:]):
                with self.assertRaises(ValueError):
                    stage.comparison(raw)


if __name__ == "__main__":
    unittest.main()
