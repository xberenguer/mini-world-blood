"""Synthetic EMJ1 checks, or compare a prepared MJV1 with its Earth derivative."""
import argparse
import hashlib
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pack_earth_mojave as pack


class Synthetic(unittest.TestCase):
    def test_groups(self):
        # A 4x4 site with an exact forest/scrub tie. Neither urban nor
        # water belongs in the residual dry class mixture.
        block = np.zeros((4, 16, 24), dtype="u1")
        block[:, :, 1] = 2
        block[:, :, 3] = 255
        block[0, :8, 2] = 1
        block[1, :, 2] = 4
        block[2, :, 2] = 7
        block[3, :, 2] = 0x25
        block[3, :, 3] = 153
        block[3, 0, 5] = 0x3c
        block[3, 0, 7] = 120
        block[3, 0, 10] = 90
        block[3, 0, 13] = 130
        block[3, 0, 16] = 100
        block[3, :, 18:] = 0x3d
        block[3, 0, 0] = 8
        block[3, :, 4] = 75
        result = pack.compress(block)
        self.assertEqual(result[2].tolist(), [0x10, 255, 255, 0x25])
        self.assertEqual(result[3].tolist(), [8, 0, 0, 0x39])
        self.assertEqual(result[:, 3].tolist(), [1, 2, 0x25, 0x39, 75, 0x58, 0x69] + [0x3d]*6)
        self.assertEqual(int(result[5:, 2].max()), 0)

    def test_bad_inputs_and_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "source.bin", Path(tmp) / "out.bin"
            source.write_bytes(b"MJV1")
            with self.assertRaises(ValueError):
                pack.build(source, target)
            self.assertFalse(target.exists())
            target.write_bytes(b"Keep")
            with self.assertRaises(FileExistsError):
                pack.build(source, target)
            self.assertEqual(target.read_bytes(), b"Keep")


def compare(source, target):
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != pack.MJV1[1]:
            raise ValueError("Wrong source")
    raw = target.read_bytes()
    expected = "a1d99fe7f18e5186e8d6620d992f1c68cedd174c341aeb2d806fe6ff50761035"
    if len(raw) != 3264068 or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Wrong derivative")
    if struct.unpack("<4s15I", raw[:64]) != (b"EMJ1", 1, 64, 32611, 320000, 4032000,
                                               480, 400, 800, 200, 13, 2, 5, 8, 11, 0):
        raise ValueError("Unexpected EMJ1 grid")
    fields = np.frombuffer(raw[64:2496064], dtype="u1").reshape(13, 400, 480)
    bits = np.unpackbits(np.frombuffer(raw[2496064:-4], dtype="u1"),
                         bitorder="little").reshape(2, 1600, 1920)
    # Address each 200 m site by tile and site coordinates independently
    # of the packer's strip reshape. No imagery or extra grids are needed.
    src = np.memmap(source, dtype="u1", offset=64, mode="r", shape=(750, 4096, 24))
    distances, seasonal = [], []
    for row in range(400):
        x = np.arange(1920)[None, :]
        y = (4*row + np.arange(4))[:, None]
        original = src[(y//64)*30+x//64, (y%64)*64+x%64]
        code = original[..., 2] & 15
        for j, cls in enumerate((7, 4)):
            np.testing.assert_array_equal(bits[j, 4*row:4*row+4], code == cls)
        v = fields[:, row].astype("i4")
        # Recount each material independently of the packer's scatter-add.
        other = original[..., 2] >> 4
        weight = original[..., 3]
        totals = np.zeros((11, 480), dtype=np.int32)
        for k in range(11):
            if k not in (4, 7):
                parts = np.where(code == k, weight, 0) + np.where(other == k, 255-weight, 0)
                totals[k] = parts.reshape(4, 480, 4).sum((0, 2))
        primary = totals.argmax(axis=0)
        a = totals.max(axis=0)
        totals[primary, np.arange(480)] = -1
        secondary = totals.argmax(axis=0)
        b = totals.max(axis=0)
        np.testing.assert_array_equal(v[2], np.where(a > 0, primary+secondary*16, 255))
        np.testing.assert_array_equal(v[3] & 15, np.floor(.5+15*a/np.maximum(1, a+b)))
        high = original[..., 0].astype("i4")+256*original[..., 1].astype("i4")-512
        low = v[0]+v[1]*256-512
        np.testing.assert_array_equal(low, np.floor(high.reshape(4, 480, 4).mean((0, 2))+.5))
        strong = (code != 7) & (original[..., 3] >= 217)
        distances.append(np.abs(high-np.repeat(low, 4))[strong])
        np.testing.assert_array_equal(v[4], np.floor(original[..., 4].reshape(4, 480, 4).mean((0, 2))+.5))

        def average(a, keep):
            shape = (4, 480, 4)
            denom = np.maximum(1, keep.reshape(shape).sum((0, 2)))
            return np.where(keep, a, 0).reshape(shape).sum((0, 2)) / denom

        dry = code != 7
        red = original[..., 5] >> 4
        np.testing.assert_array_equal(v[3] >> 4, np.floor(average(red, dry & (red != 0))+.5))
        supported = dry & ((original[..., 5] & 15) != 0)
        anchors = np.array([v[5] & 15, v[5] >> 4, v[6] & 15, v[6] >> 4])*.05
        for m in range(12):
            snow = (original[..., 18 + m//2] >> (4*(m%2))) & 15
            np.testing.assert_array_equal((v[7+m//2] >> (4*(m%2))) & 15,
                                          np.floor(average(snow, dry)+.5))
            avg = average(original[..., 6 + m].astype(int)-40, supported) / 200
            k, f = divmod((m-1)%12, 3)
            interp = (anchors[k]*(3-f)+anchors[(k+1)%4]*f)/3
            use = supported.reshape(4, 480, 4).any((0, 2))
            np.testing.assert_array_equal(interp > 0, use)
            seasonal.append(np.abs(interp[use]-avg[use]))

    heights = np.percentile(np.concatenate(distances), (50, 95))
    green = np.percentile(np.concatenate(seasonal), (50, 95))
    np.testing.assert_array_equal(bits.sum((1, 2)), [96473, 177161])
    np.testing.assert_array_equal(heights, [7, 70])
    print("All 3,072,000 water and urban decisions match. Height and monthly NDVI absolute differences, p50/p95")
    print(heights, green)
    if green[1] > .045:
        raise ValueError("Seasonal reconstruction error")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare", nargs=2, type=Path, metavar=("MJV1", "EMJ1"))
    args = cli.parse_args()
    if args.compare:
        compare(*args.compare)
    else:
        unittest.main(argv=sys.argv[:1])
