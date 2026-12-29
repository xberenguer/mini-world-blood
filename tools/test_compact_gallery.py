"""Checks for lossless Pages compaction. No art, network or encoder needed."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import subprocess

import compact_gallery as pack


PAM = (b"P7\nWIDTH 5\nHEIGHT 7\nDEPTH 4\nMAXVAL 255\n"
       b"TUPLTYPE RGB_ALPHA\nENDHDR\n" + bytes([220, 220, 221, 255]) * 35)


class Compact(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.file = Path(directory.name) / "large.webp"
        self.src = b"A" * 20
        self.file.write_bytes(self.src)

    def test_small_skips_encoder(self):
        with patch.object(pack.subprocess, "run") as proc:
            self.assertEqual(pack.compact(self.file, "ffmpeg"), 0)
            proc.assert_not_called()

    def test_neighborhood_crop_threshold(self):
        with patch.object(pack.subprocess, "run", side_effect=OSError("encoder reached")) as proc:
            self.file.write_bytes(b"A" * 23_999)
            self.assertEqual(pack.compact(self.file, "ffmpeg"), 0)
            proc.assert_not_called()
            self.file.write_bytes(b"A" * 24_000)
            with self.assertRaisesRegex(OSError, "encoder reached"):
                pack.compact(self.file, "ffmpeg")
            self.assertEqual(self.file.read_bytes(), b"A" * 24_000)

    def test_link_refused(self):
        link = self.file.with_name("link.webp")
        link.symlink_to(self.file)
        with self.assertRaises(ValueError):
            pack.compact(link, "ffmpeg")

    def test_decode_requires_a_single_complete_cell_aligned_still(self):
        original = PAM.replace(b"WIDTH 5\nHEIGHT 7", b"WIDTH 7\nHEIGHT 5")
        with patch.object(pack.subprocess, "run") as run:
            for invalid in (b"", PAM[:-1], PAM + PAM, original):
                run.return_value.stdout = invalid
                with self.assertRaises(ValueError):
                    pack.frame(self.file, "ff")
            run.return_value.stdout = PAM
            self.assertEqual(pack.frame(self.file, "ff"), hashlib.sha256(PAM).digest())

    def attempt(self, data, output=PAM):
        def simulate(cmd, **opts):
            self.assertTrue(opts["check"])
            if "libwebp" in cmd:
                self.assertEqual(cmd[cmd.index("-lossless") + 1], "1")
                Path(cmd[-1]).write_bytes(data)
            else:
                source = Path(cmd[cmd.index("-i") + 1])
                return subprocess.CompletedProcess(cmd, 0, stdout=PAM if source == self.file else output)
        with patch.object(pack, "MINIMUM", 10), patch.object(pack.subprocess, "run", side_effect=simulate):
            return pack.compact(self.file, "ff")

    def test_larger_replacement_never_published(self):
        self.assertEqual(self.attempt(self.src + b"!"), 0)
        self.assertEqual(self.file.read_bytes(), self.src)

    def test_different_alpha_preserves_original(self):
        with self.assertRaises(ValueError):
            self.attempt(b"smaller", PAM[:-1] + bytes([254]))
        self.assertEqual(self.file.read_bytes(), self.src)
        self.assertEqual(list(self.file.parent.iterdir()), [self.file])

    def test_publish_only_exact_match(self):
        self.assertEqual(self.attempt(b"smaller"), 13)
        self.assertEqual(self.file.read_bytes(), b"smaller")


if __name__ == "__main__":
    unittest.main()
