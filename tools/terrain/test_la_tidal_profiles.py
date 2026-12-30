"""Offline registration, support and withheld-strip checks for the B23 beach fits."""
from pathlib import Path
import tempfile
import unittest

import numpy as np

if __package__:
    from . import la_tidal_profiles as profiles
else:
    import la_tidal_profiles as profiles


class TidalProfiles(unittest.TestCase):
    def test_station_frames(self):
        for site in profiles.SITES:
            rosie = site.name == "ROSIE"
            datum = 1.338 if rosie else 1.371
            x = np.array([site.e, site.e + 2, site.e, site.e + 700])
            y = np.array([site.n, site.n - 3, site.n, site.n + 500])
            s, u, dz = profiles.frame((x, y, np.array([datum, datum + .1, datum + .5, datum])), site)
            np.testing.assert_allclose(dz, [0, .1])
            self.assertAlmostEqual(s[1]**2 + u[1]**2, 13)
            if rosie:
                self.assertEqual((s[1], u[1]), (2, -3))
            else:
                self.assertGreater(s[1], 3)
                self.assertGreater(u[1], -1)

    def test_no_fit_through_pier_and_no_station_overlap(self):
        count = 0
        for site in profiles.SITES:
            intervals = [pair[1:] for pair in site.sections()]
            for low, high in intervals:
                self.assertEqual((high-low) % 20, 0)
                self.assertTrue(-site.radius < low < high < site.radius)
                count += (high-low)//20 + 1
            if site.name == "SANTA":
                self.assertEqual(intervals, [(-340, -60), (60, 340)])
        self.assertEqual(count, 118)

    def test_tilt_and_independent_validation(self):
        # Two fitted centres, and points at 10 m between them.
        s, dz = np.meshgrid(np.arange(-7, 28), np.linspace(-.34, .34, 25))
        s, dz = s.ravel(), dz.ravel()
        u = -7 + .1*s + 8.2*dz
        self.assertEqual(profiles.fit(s, u, dz, 0, 20), [(-70, 82), (-50, 82)])
        gap = abs(s-10) < 2
        with self.assertRaisesRegex(ValueError, "independent"):
            profiles.fit(s[~gap], u[~gap], dz[~gap], 0, 20)
        u[gap] += 2
        with self.assertRaisesRegex(ValueError, "interpolation"):
            profiles.fit(s, u, dz, 0, 20)

    def test_refuse_sparse_flat_reversed_or_unrepresentable(self):
        s, dz = np.meshgrid(np.arange(-7, 28), np.linspace(-.34, .34, 25))
        s, dz = s.ravel(), dz.ravel()
        for run in (-8, 0, 4.0, 22):
            with self.assertRaisesRegex(ValueError, "slope"):
                profiles.fit(s, run*dz, dz, 0, 20)
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            profiles.fit(s, 8*dz, dz/2, 0, 20)
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            profiles.fit(s[:20], 8*dz[:20], dz[:20], 0, 20)

    def test_no_download_without_opt_in_and_verify_metadata(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            profiles.points(profiles.ROOT, False)
        with tempfile.TemporaryDirectory() as path:
            folder = Path(path)
            with self.assertRaises(FileNotFoundError):
                profiles.points(folder, False)
            (folder / "ept.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "metadata"):
                profiles.points(folder, False)


if __name__ == "__main__":
    unittest.main()
