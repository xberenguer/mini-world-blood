"""Exercise the 10 m gallery plan without a checkout of terrain data."""
import unittest

from gallery_ten import sections, targets, visible


class TestTenMetreGallery(unittest.TestCase):
    def test_cameras_and_shared_sections(self):
        self.assertEqual(visible(520000, 4024000, 8), {"mojave-24-00-4x2.mjz"})
        self.assertEqual(visible(512000, 4020000, 8),
                         {"mojave-20-00-4x2.mjz", "mojave-24-00-4x2.mjz"})
        self.assertEqual(len(visible(420000, 4008000, 19)), 6)
        self.assertEqual(visible(325120, 3715328, 8), {"mojave-00-38-4x2.mjz"})
        with self.assertRaises(ValueError):
            visible(520000, 4024000, 20)
        with self.assertRaises(ValueError):
            visible(320000, 4032000, 8)

    def test_matching_pairs_and_registration(self):
        a = 'mojave-x-ten0 1798480800000 520000 4024000 192 82 128 74 1 100 10 0 8\n'
        b = a.replace("ten0", "ten1")
        line = "mojave-24-00-4x2.mjz 12 " + "3" * 64 + "\n"
        self.assertEqual(len(sections(a + b, line)), 1)
        for shots in [a, b, a + a + b, a + b.replace('192', '193'),
                      a + b.replace('1798', '1799')]:
            with self.assertRaises(ValueError):
                sections(shots, line)
        for pins in ["", line + line, line.replace("24-00", "20-00")]:
            with self.assertRaises(ValueError):
                sections(a + b, pins)

    def test_registered_plans_have_public_hashes(self):
        needs = targets()
        self.assertEqual(len(needs), len({row[0] for row in needs}))
        for name, count, digest in needs:
            self.assertRegex(name, r"^mojave-[0-9]{2}-[0-9]{2}-4x2\.mjz$")
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
            self.assertGreater(count, 64)


if __name__ == "__main__":
    unittest.main()
