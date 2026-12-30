"""Offline tests of fitted exposure, station registration and route clearance."""
import re
import tempfile
import unittest
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Polygon

if __package__:
    from . import la_coast_rocks as rock
else:
    import la_coast_rocks as rock


def fitted():
    contents = rock.OUTPUT.read_text()
    rows = np.array([list(map(int, row.split(",")))
                     for row in re.findall(r"\(([\d,-]+)\)", contents)])
    return rows


class Breakwater(unittest.TestCase):
    def test_sections_match_frame_and_station_count(self):
        rows = fitted()
        self.assertEqual(rows.shape, (177, 7))
        self.assertEqual(rock.source(rows), rock.OUTPUT.read_text())
        self.assertTrue(np.all(np.diff(rows[1:-1, :6], axis=1) > 0))
        self.assertTrue(np.all(rows[[0, -1], 6] == 0))
        self.assertGreater(np.median(rows[10:120, 6]), 55)
        self.assertLess(np.median(rows[140:165, 6]), 50)
        u = rock.STATIONS
        w = rows[:, 0]/10
        e, n = rock.position(u, w)
        a, b = np.stack([e, n])-rock.ORIGIN[:, None]
        np.testing.assert_allclose(.277079*a-.267761*b, .385*u, atol=1e-8)
        np.testing.assert_allclose(.186376*a+.195327*b, .27*w, atol=1e-8)

    def test_uscg_light_coordinates_land_on_surveyed_crest(self):
        project = Transformer.from_crs(4326, 32611, always_xy=True)
        rows = fitted()
        for latitude, longitude, east, north in [
                (30.075, 37.802, -20233.384, -10314.761),
                (48.704, 51.822, -20585.053, -9735.799)]:
            pos = project.transform(-118-27/60-longitude/3600, 33+57/60+latitude/3600)
            np.testing.assert_allclose(np.array(pos)-[385288, 3768814],
                                       [east, north], atol=.001, rtol=0)
            u, w = rock.AXES @ (np.array(pos)-rock.ORIGIN)
            a, b = (np.interp(u, rock.STATIONS, rows[:, col])*.1 for col in [2, 3])
            self.assertLess(a, w)
            self.assertLess(w, b)

    def test_existing_full_tracks_keep_clear_of_extended_envelope(self):
        rows = fitted()*.1
        outer = np.stack(rock.position(rock.STATIONS, rows[:, 0]-4.8), axis=1)
        inner = np.stack(rock.position(rock.STATIONS, rows[:, 5]+4.8), axis=1)
        land = Polygon(np.vstack([outer, inner[::-1]]))
        self.assertTrue(land.is_valid)
        tracks = (rock.ROOT / "src" / "lamarinadata.blood").read_text()
        for name, count, margin in (("MOTOR", 362, 74), ("SAIL", 307, 23),
                                    ("HOLIDAY", 141, 798)):
            text = tracks.split(f"const MARINA_{name}:")[1].split("=[")[1].split("]")[0]
            xy = np.array([int(k, 16) for k in re.findall(r"\((0x\w+),", text)])
            self.assertEqual(len(xy), count)
            path = LineString(np.c_[(xy >> 16)*.1+363288, (xy & 65535)*.1+3757114])
            self.assertTrue(path.is_closed)
            self.assertGreater(land.distance(path), margin)

    def test_contour_interpolation_and_missing_support(self):
        w = np.arange(-30., 30.01, .25)
        # Ten-metre flat crest with linear sides falling 0.5 m/m.
        h = 6.-.5*np.maximum(abs(w)-5., 0.)
        row = rock.section(w, h)
        np.testing.assert_allclose(row, [-14., -10.52, -7.04, 7.04, 10.52, 14., 6.])
        with self.assertRaisesRegex(ValueError, "Truncated"):
            rock.section(w, np.ones_like(h))
        with self.assertRaisesRegex(ValueError, "support"):
            rock.measure(np.full(rock.SHAPE, -999., dtype="<f4"))

    def test_reject_unexpected_window_before_fitting(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, "Missing"):
                rock.grid(root, False)
            path = root / "rock-47.f32"
            path.write_bytes(b"not terrain")
            with self.assertRaisesRegex(ValueError, "window"):
                rock.grid(root, False)
            path.write_bytes(np.zeros(rock.SHAPE, dtype="<f4").tobytes())
            with self.assertRaisesRegex(ValueError, "edition"):
                rock.grid(root, False)


if __name__ == "__main__":
    unittest.main()
