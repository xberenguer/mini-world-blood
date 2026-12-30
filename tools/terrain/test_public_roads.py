"""Offline road-pair tests. Supply the approved two files outside Git."""
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import public_roads as roads


SAMPLE = {}


class Reply(io.BytesIO):
    status = 200


class RoadPair(unittest.TestCase):
    def setUp(self):
        if not SAMPLE:
            self.skipTest("Pass the external public data directory to this test script")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.src = self.root/"src"
        self.dst = self.root/"dst"
        self.src.mkdir()
        self.dst.mkdir()
        for name, data in SAMPLE.items():
            (self.src/name).write_bytes(data)
        self.other = self.src/"unrelated"
        self.other.write_bytes(b"stay local")
        # Any accidental real network request fails the test.
        guard = patch.object(roads, "build_opener", side_effect=AssertionError("unexpected network"))
        self.addCleanup(guard.stop)
        guard.start()

    def test_offline_pair_only_and_idempotent(self):
        user = self.dst/"existing"
        user.write_bytes(b"do not change")
        roads.install(self.dst, self.src)
        self.assertEqual({p.name for p in self.dst.iterdir()}, set(SAMPLE) | {"existing"})
        for name, data in SAMPLE.items():
            self.assertEqual((self.dst/name).read_bytes(), data)
            self.assertFalse((self.dst/name).samefile(self.src/name))
        before = {p: p.stat().st_ino for p in self.dst.iterdir()}
        roads.install(self.dst, verify=True)
        roads.install(self.dst)
        self.assertEqual(before, {p: p.stat().st_ino for p in self.dst.iterdir()})
        self.assertEqual(user.read_bytes(), b"do not change")

    def test_partial_missing_and_existing_variants(self):
        with self.assertRaises(ValueError):
            roads.install(self.dst, verify=True)
        for name, data in SAMPLE.items():
            dst = self.dst/name
            dst.write_bytes(data)
            with self.assertRaises(ValueError):
                roads.install(self.dst)
            self.assertEqual(list(self.dst.iterdir()), [dst])
            self.assertEqual(dst.read_bytes(), data)
            dst.unlink()
            src = self.src/name
            src.unlink()
            with self.assertRaises(ValueError):
                roads.install(self.dst, self.src)
            self.assertFalse(list(self.dst.iterdir()))
            src.write_bytes(data)
        roads.install(self.dst, self.src)
        old = self.dst/"opposite.bin"
        old.write_bytes(b"another edition")
        with self.assertRaises(ValueError):
            roads.install(self.dst)
        self.assertEqual(old.read_bytes(), b"another edition")
        self.assertEqual((self.dst/"city-traffic.bin").read_bytes(), SAMPLE["city-traffic.bin"])

    def test_short_oversize_and_same_size_damage(self):
        for name, data in SAMPLE.items():
            for damaged in (data[:-1], data+b"x", bytes([data[0]^1])+data[1:]):
                (self.src/name).write_bytes(damaged)
                with self.assertRaises(ValueError):
                    roads.install(self.dst, self.src)
                self.assertFalse(list(self.dst.iterdir()))
            (self.src/name).write_bytes(data)

    def test_reject_directory_or_ancestor_links(self):
        for path in (self.src, self.dst, self.root):
            link = self.root/"alias"
            link.symlink_to(path, target_is_directory=True)
            with self.assertRaises(OSError):
                if path == self.src:
                    roads.install(self.dst, link)
                else:
                    roads.install(link/"dst" if path == self.root else link, self.src)
            self.assertFalse(list(self.dst.iterdir()))
            link.unlink()

    def test_reject_links_devices_and_dangling_paths(self):
        file = self.src/"city-traffic.bin"
        file.unlink()
        file.symlink_to(self.other)
        with self.assertRaises(ValueError):
            roads.install(self.dst, self.src)
        file.unlink()
        os.mkfifo(file)
        with self.assertRaises(ValueError):
            roads.install(self.dst, self.src)
        self.assertFalse(list(self.dst.iterdir()))
        file.unlink()
        file.write_bytes(SAMPLE[file.name])
        (self.dst/"opposite.bin").write_bytes(SAMPLE["opposite.bin"])
        for source in (file, self.root/"absent"):
            target = self.dst/file.name
            target.symlink_to(source)
            with self.assertRaises(ValueError):
                roads.install(self.dst)
            self.assertTrue(target.is_symlink())
            target.unlink()
        self.assertEqual(file.read_bytes(), SAMPLE[file.name])

    def test_late_conflict_rolls_back_only_our_links(self):
        original = os.link
        first = self.dst/"opposite.bin"
        second = self.dst/"city-traffic.bin"
        for swap in (False, True):
            def conflict(temp, name, **kwargs):
                if name == second.name:
                    if swap:
                        first.unlink()
                        first.write_bytes(b"someone else's file")
                    second.write_bytes(b"concurrent writer")
                original(temp, name, **kwargs)

            with patch.object(os, "link", side_effect=conflict), self.assertRaises(FileExistsError):
                roads.install(self.dst, self.src)
            self.assertEqual(second.read_bytes(), b"concurrent writer")
            self.assertEqual(first.exists(), swap)
            if swap:
                self.assertEqual(first.read_bytes(), b"someone else's file")
                first.unlink()
            second.unlink()
            self.assertFalse(list(self.dst.iterdir()))

    def test_downloads_are_pinned_before_any_install(self):
        for good in (False, True):
            requests = []
            def fetch(req, timeout):
                self.assertFalse(list(self.dst.iterdir()))
                self.assertFalse(req.has_header("Authorization"))
                self.assertEqual(timeout, 30)
                requests.append(req.full_url)
                key = req.full_url.rsplit("/", 1)[-1]
                blob = SAMPLE[key]
                return Reply(blob if good or key == "opposite.bin" else blob+b"x")

            with patch.object(roads, "build_opener") as opener:
                opener.return_value.open.side_effect = fetch
                if good:
                    roads.install(self.dst)
                    roads.install(self.dst, verify=True)
                else:
                    with self.assertRaises(ValueError):
                        roads.install(self.dst)
                    self.assertFalse(list(self.dst.iterdir()))
                self.assertEqual(requests, [f"{roads.BASE}/{name}" for name in SAMPLE])

    def test_unpublished_download_never_writes(self):
        with patch.object(roads, "build_opener") as opener:
            opener.return_value.open.side_effect = HTTPError(roads.BASE, 404, "absent", None, Reply())
            with self.assertRaisesRegex(ValueError, "HTTP 404"):
                roads.install(self.dst)
            self.assertFalse(list(self.dst.iterdir()))

    def test_reject_untrusted_redirects(self):
        for url in ("http://github.com/file", "https://example.com/file",
                    "https://user@release-assets.githubusercontent.com/file"):
            with self.assertRaises(ValueError):
                roads.ReleaseRedirect().redirect_request(Request(roads.BASE), None, 302, "", {}, url)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: test_public_roads.py VERIFIED_DIRECTORY")
    with roads.directory(sys.argv.pop()) as source:
        SAMPLE = roads.read_pair(source)
    if not SAMPLE:
        raise SystemExit("Expected both verified public files")
    unittest.main(verbosity=2)
