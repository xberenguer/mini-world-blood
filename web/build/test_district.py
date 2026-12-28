"""Data-free checks for the district preparation boundary."""
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import district


class DistrictInputs(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(scratch.name)
        self.source = Path.cwd() / "input"
        self.source.mkdir()
        self.expected = hashlib.sha256(b"roof").hexdigest()

    def test_checks_size_and_content_before_consumption(self):
        for n, payload in enumerate((b"", b"roo", b"roof!", b"road")):
            name = f"input-{n}"
            with self.assertRaises(SystemExit):
                district.copy_checked(io.BytesIO(payload), name, 4, self.expected)
            self.assertLessEqual(Path(name).stat().st_size, 4)
        district.copy_checked(io.BytesIO(b"roof"), "good", 4, self.expected)
        self.assertEqual(Path("good").read_bytes(), b"roof")

    @patch("district.build_opener", side_effect=AssertionError("unexpected network"))
    def test_missing_local_input_never_triggers_download(self, opener):
        item = self.source / "tile"
        values = {"DISTRICT": "1", "DISTRICT_INPUTS": str(self.source)}
        with patch.dict(os.environ, values, clear=True):
            with self.assertRaises(SystemExit):
                district.fetch("tile", "unused", 4, self.expected)
            target = self.source / "source"
            target.write_bytes(b"roof")
            item.symlink_to(target)
            with self.assertRaises(SystemExit):
                district.fetch("tile", "unused", 4, self.expected)
            item.unlink()
            item.write_bytes(b"roof")
            district.fetch("tile", "unused", 4, self.expected)
        self.assertEqual(Path("tile").read_bytes(), b"roof")
        opener.assert_not_called()

    @patch("district.build_opener", side_effect=AssertionError("unexpected network"))
    def test_requires_explicit_complete_mode(self, opener):
        for values in ({}, {"DISTRICT": "0"}, {"DISTRICT": "1", "PBF": "/local"},
                       {"DISTRICT": "1", "DISTRICT_INPUTS": ""}):
            with patch.dict(os.environ, values, clear=True), self.assertRaises(SystemExit):
                district.main()
        opener.assert_not_called()
        with self.assertRaises(SystemExit):
            district.FixedSources().redirect_request(None, None, 302, "", {}, "https://example.org")


if __name__ == "__main__":
    unittest.main()
