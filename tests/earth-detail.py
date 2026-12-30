"""Synthetic EMD1 tests and independent comparison against every MJV1 site."""
from argparse import ArgumentParser
from hashlib import sha256, file_digest
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pack_earth_detail as detail


class TestDetail(unittest.TestCase):
    def test_levels(self):
        samples = np.zeros((2, 3, 24), np.uint8)
        levels = np.array([[512, 510, 511], [112, 5512, 112]], np.uint16)
        samples[..., 0] = levels & 255
        samples[..., 1] = levels >> 8
        samples[..., 2] = 0x47
        samples[..., 4] = 226
        samples[..., 5] = 0x5f
        lo, hi, lamps, tag = detail.planes(samples)
        np.testing.assert_array_equal(lo + hi.astype(np.int32) * 256,
                                      [[1024, 3, 2], [224, 10800, 10799]])
        np.testing.assert_array_equal(lamps, 226)
        np.testing.assert_array_equal(tag, 0x57)
        for index, bad in [(0, 111), (1, 22), (2, 11)]:
            changed = samples.copy()
            changed[1, 0, index] = bad
            with self.assertRaises(ValueError):
                detail.planes(changed)

    def test_refuse_missing_and_existing(self):
        with tempfile.TemporaryDirectory() as folder:
            src, dst = Path(folder) / "mojave.bin", Path(folder) / "out.bin"
            for bad in [None, b"MJV1"]:
                if bad:
                    src.write_bytes(bad)
                with self.assertRaises(ValueError):
                    detail.build(src, dst)
                self.assertFalse(dst.exists())
            dst.write_bytes(b"retain")
            with self.assertRaises(FileExistsError):
                detail.build(src, dst)
            self.assertEqual(dst.read_bytes(), b"retain")


def compare(source, target):
    with source.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != detail.MJV1[1]:
            raise ValueError("Wrong MJV1")
    body = target.read_bytes()
    if sha256(body).hexdigest() != "39c8dd6d2d246b55f56c6714d7cf7bc1399efc3a3efc33c362477a99d0c07968":
        raise ValueError("Wrong EMD1")
    if struct.unpack_from("<4s15I", body) != (
            b"EMD1", 1, 64, 32611, 320000, 4032000, 1920, 1600, 200, 4,
            0xa52ceee4, 0x8087b49a, 2021, 2025, 0, 0):
        raise ValueError("Unexpected EMD1 header")
    if struct.unpack_from("<I", body, len(body)-4) != (0xe1b1060d,):
        raise ValueError("Unexpected EMD1 checksum")
    if detail.pack(source) != body:
        raise ValueError("Repeated build changed")
    # Reconstruct complete rows first. Iterate the original 64x64 tiles
    # directly, independent of the packer's transposition and tile order.
    lo, hi, lights, kinds = np.frombuffer(body, dtype="u1", offset=64,
                                         count=4*1920*1600).reshape(4, 1600, 1920)
    code = lo + hi.astype(np.int32) * 256
    level = np.cumsum(np.where(code % 2 == 0, code // 2, -((code+1) // 2)), axis=1)
    with source.open("rb") as stream:
        stream.seek(64)
        for y in range(0, 1600, 64):
            for x in range(0, 1920, 64):
                chunk = np.frombuffer(stream.read(64*64*24), dtype="u1").reshape(64, 64, 24)
                box = np.s_[y:y+64, x:x+64]
                np.testing.assert_array_equal(level[box], chunk[..., 0] + 256*chunk[..., 1].astype(np.int32))
                np.testing.assert_array_equal(lights[box], chunk[..., 4])
                np.testing.assert_array_equal(kinds[box] % 16, chunk[..., 2] % 16)
                np.testing.assert_array_equal(kinds[box] // 16, chunk[..., 5] // 16)
    print(f"{level.size} matching sites, heights {level.min()-512} to {level.max()-512} m, "
          f"{np.count_nonzero(kinds % 16 == 7)} water, {np.count_nonzero(kinds % 16 == 4)} built")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("MJV1", "EMD1"))
    args = parser.parse_args()
    if args.compare:
        compare(*args.compare)
    unittest.main(argv=[sys.argv[0]])
