"""Offline regression tests. No city survey or network required."""

import struct
import tempfile
import unittest
from pathlib import Path

import google_crc32c
import numpy as np

from . import blocks, linqdeck
from .blocksun import ENTRY, NX, NY, X0, Y0, Footprints
from .layers import STAMP, Layer
from .southwest import box


class DistrictTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plate = self.root / "premises-city.bin"
        self.patch = self.root / "premises-relief.bin"

    @staticmethod
    def sun():
        data = bytearray(32 + NX * NY * 2)
        struct.pack_into("<4sI", data, 0, b"SUN1", STAMP)
        data[33] = 0x5F
        return data

    def test_round_trip_across_both_sheets(self):
        layer = Layer()
        x = np.array([-6244, -6243, -1, 0, 4892, 4893, 5280, 5280])
        layer.add(x, 2, 0x605A5F, 0, 177, 128)
        layer.add(0, 2, 0xA9B2B3, 0x242634, 201, 6)
        self.assertEqual(layer.finish(self.root), {"city": 4, "rim": 3})
        saved = self.plate.read_bytes()
        rim = (self.root / "premises-rim.bin").read_bytes()
        reread = blocks.prior(self.root)
        reread.finish(self.root)
        self.assertEqual(self.plate.read_bytes(), saved)
        self.assertEqual((self.root / "premises-rim.bin").read_bytes(), rim)
        with self.assertRaises(ValueError):
            blocks.unpack(self.plate, 1)

    def test_reject_signed_night_even_with_new_checksum(self):
        layer = Layer()
        layer.add(12, 13, 0x808080, 0x554433, 199, 3)
        layer.finish(self.root)
        data = bytearray(self.plate.read_bytes())
        data[-13] = 128
        struct.pack_into(
            "<I", data, len(data) - 4, google_crc32c.value(bytes(data[:-4]))
        )
        self.plate.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "color"):
            blocks.unpack(self.plate, 0)

    def test_exact_footprint_and_independent_open_bits(self):
        f = Footprints()
        f.solid(box(X0 - 1, Y0 - 1, X0 + 2, Y0 + 2), 6)
        f.solid(box(X0 - 3, Y0 + 1, X0 - 1, Y0 + 5), 9)
        f.solid(box(X0, Y0, X0 + 1, Y0 + 1), 2)
        f.receivers(np.array([X0 - 1, X0, X0 + 1]), np.array([Y0, Y0, Y0 + 1]))
        self.assertEqual(f.table(self.sun()).tolist(), [(0, 0, 0x5F, 6, 0x56)])
        with self.assertRaises(ValueError):
            f.cleared(np.zeros(201, dtype=ENTRY))

    def test_incremental_keeps_relief_only_with_original_sources(self):
        sun = self.sun()
        layer = Layer()
        layer.add(0, 0, 4, 0, 255, 2)
        layer.finish(self.root)
        f = Footprints()
        f.solid(box(X0, Y0, X0 + 1, Y0 + 1), 3)
        f.write(sun, self.root)
        record = self.patch.read_bytes()
        restored = Footprints()
        restored.restore(self.root, sun)
        restored.write(sun, self.root)
        self.assertEqual(record, self.patch.read_bytes())
        sun[32] = 1
        with self.assertRaises(ValueError):
            Footprints().restore(self.root, sun)
        layer.add(33, 22, 55, 0, 250, 4)
        layer.finish(self.root)
        with self.assertRaises(ValueError):
            Footprints().restore(self.root, self.sun())

    def test_linq_preserves_facing_shop_and_night(self):
        layer = Layer()
        result = linqdeck.add(layer, None, None)
        self.assertGreater(result["garage"], 1100)
        self.assertGreater(result["station"], 150)
        a = np.concatenate(layer.parts[0])
        k = a["key"]
        x = blocks.LEFT + ((k >> 16) % 128 * 256 + k % 256).astype("i4")
        y = blocks.TOP + ((k >> 23) * 256 + k // 256 % 256).astype("i4")
        self.assertFalse(np.any((y >= 366) & (x >= 820 - ((y - 366) * 3 + 1) // 2)))
        self.assertFalse(np.any(a["night"] & 0xFFFFFF))
        self.assertEqual(len(layer.parts[1]), 0)

    def test_west_sheet_never_projects_into_sun1(self):
        west = Footprints(west=True)
        self.assertEqual(west.x0 + 2 * west.nx, X0)
        west.solid(box(X0 - 2, Y0, X0 + 2, Y0 + 2), 5)
        self.assertEqual(west.raised, {west.nx - 1: 5})
        west.receivers(np.array([X0 - 1, X0]), np.array([Y0, Y0]))
        self.assertEqual(set(west.cover), {west.nx - 1})
        with self.assertRaises(ValueError):
            west.table(self.sun())

    def test_open_courts_preserve_ground_holes_and_exposed_podium(self):
        import shapely as sh

        from .construction import harmon
        from .southwest import PVC, TILT, campus

        p = campus(8500, 5150, 92, 78)
        ring = sh.box(8450, 5100, 8550, 5200).difference(sh.box(8475, 5125, 8525, 5175))
        p.building(ring, 3.5, PVC, TILT)
        self.assertEqual(len(p.casters), 1)
        self.assertEqual(len(p.casters[0][0].interiors), 1)
        layer = Layer()
        layer.relief = Footprints()
        p.emit(layer)

        def ground(plate, e, n):
            x, y = plate._xy([(e, n)])[0]
            return int((y - Y0) // 2) * NX + int((x - X0) // 2)

        self.assertNotIn(ground(p, 8500, 5150), layer.relief.raised)
        self.assertEqual(layer.relief.raised[ground(p, 8462, 5150)], 4)
        q = harmon()
        q.emit(layer)
        # The pool is above grade, below the seven-storey perimeter.
        self.assertEqual(layer.relief.raised[ground(q, 13458, 7533)], 4)
        self.assertEqual(layer.relief.raised[ground(q, 13437, 7533)], 12)

    def test_aster_preserves_unbuilt_lots_and_no_overlap(self):
        import shapely as sh

        from .construction import terraces
        from .southwest import campus

        p = campus(8795, 4940, 151, 121)
        verified = terraces(p)
        self.assertEqual(len(verified), 14)
        self.assertAlmostEqual(
            sum(q.area for q in verified), sh.union_all(verified).area
        )
        self.assertGreater(min(q.bounds[0] for q in verified), 8819)
        self.assertFalse(
            sh.intersects(sh.union_all(verified), sh.box(8859, 4990, 8892, 4996))
        )

    def test_strip_courts_match_blood_registration(self):
        import shapely as sh

        from . import boulevard, layers

        # The native renderer authenticates packed bytes, including
        # coverage, elevation, and both exposure colours, at load time.
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "premises-city.bin"
            for build, count, signature in [
                (boulevard.omnia, 435, 0x180935CA),
                (boulevard.blvd, 1575, 0xE4E76A80),
            ]:
                layer = Layer()
                layer.relief = Footprints()
                self.assertEqual(build().emit(layer, 236)["total"], count)
                words = np.concatenate(layer.parts[0])
                self.assertTrue(np.all((words["night"] & 0xFFFFFF) != 0))
                self.assertTrue(layer.relief.raised)
                layers.write_section(path, np.sort(words, order="key"))
                payload = path.read_bytes()[32 + 4 * (layers.NC + 1) : -4]
                self.assertEqual(google_crc32c.value(payload), signature)
        # The restaurant, west recess, east bar and service projection
        # belong to one site. Keep the west entrance and walkway open.
        for point, inside in [
            ((14503, 7292), True),
            ((14500, 7260), False),
            ((14537, 7216), True),
            ((14570, 7332), True),
            ((14570, 7310), False),
        ]:
            self.assertEqual(boulevard.BLVD.contains(sh.Point(point)), inside)
        south, north = boulevard.pools()
        self.assertGreater(north.distance(south), 1.5)
        self.assertTrue(south.contains(sh.Point(14388.5, 8431)))
        self.assertTrue(north.contains(sh.Point(14388.5, 8444.5)))

    def test_kelch_surfaces_keep_the_graded_edge_and_stable_texture(self):
        import shapely as sh

        from .kelch import FAN, _east, _west

        self.assertTrue(FAN.is_valid)
        self.assertTrue(FAN.contains(sh.Point(16210, 6890)))
        self.assertFalse(FAN.contains(sh.Point(16420, 6900)))
        for fn, points in [
            (_west, [(15421, 6900), (15570, 6910), (15810, 6970), (15645, 6912)]),
            (_east, [(16218, 6904), (16420, 6900), (16204, 7170), (16367, 7170)]),
        ]:
            e, n = np.array(points).T.astype(float)
            with np.errstate(invalid="raise"):
                rgb = fn(e, n)
                self.assertTrue(np.array_equal(fn(e[::-1], n[::-1]), rgb[::-1]))
            self.assertGreater(rgb[1].mean(), rgb[0].mean())
            self.assertGreater(rgb[2].mean(), rgb[3].mean())
            self.assertTrue(((rgb > 60) & (rgb < 235)).all())


class DiamondTests(unittest.TestCase):
    """Synthetic colour tests for the daylight field classifier."""

    def test_clay_needs_a_connected_region_inside_the_field(self):
        from shapely import box as rectangle

        from .ballfields import _surface

        rgb = np.full((40, 40, 3), [80, 120, 60], dtype="i2")
        ir = np.full((40, 40), 180, dtype="i2")
        rgb[4:16, 4:16] = [185, 100, 65]
        rgb[24:27, 24:27] = [185, 100, 65]
        rgb[:, 38:] = [185, 100, 65]
        spec = {"region": [1000, 2000, 40, 40, 1]}
        field = rectangle(1001, 2001, 1037, 2039)
        label, *_ = _surface(field, spec, [rgb, ir], 27574811)
        self.assertEqual(int(np.count_nonzero(label == 3)), 144)
        self.assertFalse(label[:, 37:].any())
        self.assertEqual(label[25, 25], 1)
        with self.assertRaises(ValueError):
            _surface(rectangle(900, 1900, 1100, 2100), spec, [rgb, ir], 27574811)

    def test_charcoal_turf_is_specific_to_the_correct_site(self):
        from shapely import box as rectangle

        from .ballfields import _surface

        rgb = np.full((24, 24, 3), [50, 68, 53], dtype="i2")
        ir = np.full((24, 24), 120, dtype="i2")
        rgb[4:14, 4:14] = [58, 53, 59]
        args = (rectangle(0, 0, 24, 24), {"region": [0, 0, 24, 24, 1]}, [rgb, ir])
        field = _surface(*args, 718177814)[0]
        self.assertEqual(int(np.count_nonzero(field == 3)), 100)
        for key in (718177812, 27574811):
            self.assertFalse((_surface(*args, key)[0] == 3).any())

    def test_no_survey_coverage_cannot_colour_an_adjacent_site(self):
        from .ballfields import _mix

        x = np.array([-4867, -4868])
        y = np.array([1998, 1999])
        label = np.ones((6, 6), dtype="u1")
        _, alpha = _mix((label, 0, 0, 0.6), x, y, 27574811)
        self.assertFalse(alpha.any())


class ParkingTests(unittest.TestCase):
    def test_aisle_and_end_clearance(self):
        from .parkingrows import _banks

        east = np.array([0.0, 1.0, 4.0, 4.0, 4.0, 4.0, 31.0])
        north = np.array([6.0, 5.0, 0.0, 4.0, 8.6, 10.0, 5.0])
        _, bay, stripe, spine = _banks(
            east, north, [((0.0, 0.0), (1.0, 0.0), 30.0)], 2.8
        )
        self.assertEqual(bay.tolist(), [False, False, False, True, True, False, False])
        self.assertTrue(spine[4])
        self.assertFalse(stripe[2])

    def test_cross_link_interrupts_the_row(self):
        from .parkingrows import _banks

        east = np.array([5.6, 14.0, 22.4])
        north = np.full_like(east, 5.0)
        lines = [((0.0, 0.0), (1.0, 0.0), 30.0), ((14.0, 0.0), (0.0, 1.0), 10.0)]
        near, bay, stripe, _ = _banks(east, north, lines, 2.8)
        self.assertEqual(near.tolist(), [5.0, 0.0, 5.0])
        self.assertEqual(bay.tolist(), [True, False, True])
        self.assertEqual(stripe.tolist(), [True, False, True])


class TerminalTests(unittest.TestCase):
    def test_keep_gate_bridges_and_round_end_edges(self):
        import shapely as sh

        from .terminalgates import ORIGIN, _surface

        east, north = ORIGIN
        surface = _surface(
            sh.box(east, north, east + 8, north + 8), 42, (248, 247, 240)
        )
        _, owner, values, signed = surface(
            np.array([2, 2, 2, 2, 2, 2, 10]),
            np.full(7, 2),
            np.array([42, 42, 42, 42, 42, 43, 42]),
            np.full(7, 9),
            np.array([0, 0, 11, 2, 3, 0, 0]),
            np.array([65, 15, 65, 65, 65, 65, 65]),
        )
        self.assertTrue(signed)
        self.assertEqual(owner.tolist(), [1, 1, 2, 3, 0, 0, 0])
        self.assertTrue((values[0] > values[1]).all())
        self.assertEqual(values[2].tolist(), [133, 134, 133])
        self.assertEqual(values[3].tolist(), [130, 132, 134])

    def test_terminal_three_uses_its_own_high_deck(self):
        import shapely as sh

        from .terminalgates import ORIGIN, _surface

        east, north = ORIGIN
        surface = _surface(
            sh.box(east, north, east + 8, north + 8), 44, (246, 245, 235)
        )
        _, owner, values, _ = surface(
            np.full(4, 2),
            np.full(4, 2),
            np.full(4, 44),
            np.array([11, 12, 12, 12]),
            np.array([0, 0, 11, 14]),
            np.full(4, 64),
        )
        self.assertEqual(owner.tolist(), [1, 1, 2, 0])
        self.assertTrue((values[0] > values[1]).all())
        self.assertEqual(values[2].tolist(), [134, 134, 130])
