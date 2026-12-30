"""Check the temporary gallery stream without large files or FFmpeg."""
from io import BytesIO
from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch

from gallery_stream import verify


class GalleryStream(unittest.TestCase):
    frame = (b"P7\nWIDTH 5\nHEIGHT 7\nDEPTH 4\nMAXVAL 255\n"
             b"TUPLTYPE RGB_ALPHA\nENDHDR\n" + bytes(5 * 7 * 4))

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)

    @patch("gallery_stream.subprocess.run")
    def test_exact_length(self, run):
        def see_batch(args, check):
            self.assertTrue(check)
            self.assertEqual(args, ["gallery", "--verify", "5", "7", "2"])
            self.assertEqual(Path("decoded.pam").read_bytes(), 2 * self.frame)
        run.side_effect = see_batch
        verify(BytesIO(2 * self.frame), "gallery", 5, 7, 2)
        run.assert_called_once()
        self.assertFalse(Path("decoded.pam").exists())

    @patch("gallery_stream.subprocess.run")
    def test_extra_bytes_and_short_read(self, run):
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            verify(BytesIO(self.frame + b"x"), "gallery", 5, 7, 1)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            verify(BytesIO(self.frame[:-1]), "gallery", 5, 7, 1)
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
