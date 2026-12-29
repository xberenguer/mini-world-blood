"""Independent ULN1 round trip and registration tests. No survey required."""
import struct
import unittest

import numpy as np

import city_night as night


def replay(block, original):
    dictionary = np.frombuffer(block, "<u4", night.PALETTE)
    p = dictionary.nbytes
    out = original.copy()
    i = 0
    while p < len(block):
        key = block[p]
        p += 1
        if key == 254:
            i += struct.unpack_from("<I", block, p)[0]
            p += 4
            continue
        if 224 <= key < 254:
            i += key-223
            continue
        if key == 255:
            offset = int.from_bytes(block[p:p+3], "little")
            p += 3
        else:
            if key >= 160:
                key = (key-160)*256 + block[p]
                p += 1
            offset = int(dictionary[key])
        out[i] = (int(original[i])+offset) & 0xffffff
        i += 1
    if p != len(block) or i != len(original):
        raise ValueError("stream length")
    return out


class CityNight(unittest.TestCase):
    def test_lossless(self):
        old = np.arange(90000, dtype="<u4") ^ 0xffffff
        new = old.copy()
        # Unaligned literals, palette boundaries, saturation and both skip sizes.
        new[5:20005] = 0
        new[20035] = 1
        new[20067] = 1
        for final in (False, True):
            if final:
                new[-1] = 0xffffff
            block, count, h = night.encode(old, new)
            self.assertEqual(count, int(np.count_nonzero(new != old)))
            self.assertEqual(h, night.fingerprint(old[new != old]))
            np.testing.assert_array_equal(replay(block, old), new)

    def test_empty_and_full(self):
        original = np.full(1000, 0xffffff, dtype="<u4")
        for new in (original, original ^ 1):
            block, _, _ = night.encode(original, new)
            np.testing.assert_array_equal(replay(block, original), new)

    def test_protected_registration(self):
        mask = np.zeros((night.HEIGHT, night.WIDTH), bool)
        night.reserve(mask, struct.pack("<I", 20000))
        self.assertTrue(mask[1198-night.TOP, 1777-night.LEFT])
        self.assertTrue(mask[-103-night.TOP, 384-night.LEFT])
        self.assertTrue(mask[831-night.TOP, 1379-night.LEFT])
        self.assertFalse(mask[832-night.TOP, 1379-night.LEFT])
        self.assertTrue(night.sheet_mask(mask, "north")[20000])
        self.assertEqual(sum(night.sheet_mask(mask, k).sum() for k in night.BANDS), mask.sum())


if __name__ == "__main__":
    unittest.main()
