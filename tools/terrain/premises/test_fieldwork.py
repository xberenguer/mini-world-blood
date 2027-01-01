"""Standalone tests, plus optional integration against a frozen regional plate.

Run test_fieldwork.py [INPUTS FROZEN] with the project root on PYTHONPATH.
The integration case reads the two source directories without writing plates.
"""

import hashlib
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain.premises.layers import LEFT, TOP, Layer, Survey, city, color

if __package__:
    from . import fieldwork as fw
else:
    import fieldwork as fw

SOURCES = None


class Materials(unittest.TestCase):
    def test_reject_changed_or_truncated_survey(self):
        with (
            patch.object(fw.gzip, "open", return_value=io.BytesIO(b"[]\n")),
            self.assertRaisesRegex(ValueError, "geometry"),
        ):
            fw._ways(Path("."))
        with self.assertRaisesRegex(ValueError, "axis"):
            fw._axis(fw.WEST, sh.LineString([(0, 0), (1, 1)]))
        with self.assertRaisesRegex(ValueError, "edition"):
            fw.add(Layer(), SimpleNamespace(rim=b""), Path("."))

    def test_measured_connectors_split_at_shared_vertex(self):
        west = sh.LineString([(2, 3), (2, 4), (2, 5)])
        for ref, expected in (("H", 62.5), ("C", 75), ("D", 75), ("E", 75), ("F", 75)):
            for step in (1, -1):
                line = sh.LineString([(0, 4), (2, 4), (7, 4)][::step])
                (a, left), (b, right) = fw._taxi(0, {"ref": ref}, line, west)
                self.assertEqual((a.bounds, b.bounds), ((0, 4, 2, 4), (2, 4, 7, 4)))
                self.assertEqual((left, right), (expected * fw.FT, 35 * fw.FT))
        for uid, ref, feet in (
            (501870573, "A", 62.5),
            (501870571, "A", 50),
            (1, "G", 62.5),
        ):
            self.assertEqual(
                list(fw._taxi(uid, {"ref": ref}, west, west)), [(west, feet * fw.FT)]
            )
        self.assertEqual(list(fw._taxi(2, {}, west, west)), [(west, None)])
        self.assertEqual(list(fw._taxi(2, {"ref": "A"}, west, None)), [(west, None)])
        with self.assertRaisesRegex(ValueError, "split"):
            list(fw._taxi(0, {"ref": "H"}, sh.LineString([(0, 4), (7, 4)]), west))

    def test_henderson_ends_and_aiming_blocks(self):
        for uid, count in ((fw.WEST, 8), (fw.EAST, 6)):
            feet, width = fw.CIVIL[uid]
            for far in (False, True):

                def stripes(d, side, uid=uid, feet=feet, far=far):
                    s, u = np.broadcast_arrays(d, side)
                    return fw._marks(uid, feet - s if far else s, -u if far else u)[1]

                # Count separate bars without the two edge lines.
                u = np.arange(-width / 2 + 3, width / 2 - 3, 0.25)
                self.assertEqual(
                    np.sum(np.diff(stripes(80, u).astype(int)) == 1), count
                )
                self.assertFalse(stripes([19, 170], 7).any())
                self.assertEqual(
                    stripes([419, 420, 539, 540, 619, 620], 0).tolist(),
                    [False, True, True, False, False, True],
                )
                self.assertEqual(
                    stripes([999, 1000, 1149, 1150, 1500], width * 0.3).tolist(),
                    [False, True, True, False, False],
                )
                self.assertFalse(stripes([500, 1050], width / 2 + 1).any())
                self.assertFalse(stripes([-1, feet + 1], width / 2 - 1).any())
                # Top middle of R, but not L. Check the reversed approach too.
                self.assertEqual(stripes([369], 0)[0], (uid == fw.WEST) != far)
                self.assertEqual(stripes([268], -23)[0], far)

    def test_survey_does_not_borrow_light_from_another_material(self):
        # Adjacent knots in two materials plus an invalid observation.
        # The end cap and a roof must not enter either pavement average.
        values = np.full((5, 6), np.nan, dtype="f4")
        values[2, :] = [0, 7, np.nan, 6, 5, 4]
        groups = np.array([fw.ASPHALT, fw.PAD, fw.ASPHALT, fw.CAP, fw.ROOF, fw.TAXI])
        x, y = np.arange(6) * 4, np.full(6, 4)
        ranks = fw._ranks(values, x, y, groups)
        np.testing.assert_allclose(ranks, [1.5, 6.25, 1.5, 0, 0, 4], atol=1e-5)
        values[2, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "measurements"):
            fw._ranks(values, x, y, groups)

    def test_existing_illustrations_on_both_sides_of_tile_edge(self):
        layer = Layer()
        x = np.array([5888, 5887, 5889, 5890])
        y = np.array([2801] * 4)
        idx = [0, 1, 3]
        layer.add(
            x[idx],
            y[idx],
            0x908070,
            np.array([0x101010, 0, 0]),
            200,
            np.array([0, 128, 17]),
        )
        self.assertEqual(fw._claimed(layer, x, y).tolist(), [True, True, False, True])

    def test_guide_marks_road_and_unmatched_roof_stay_untouched(self):
        rgb = color(
            [
                fw.TAXI_INK[0],
                0xB7996D,
                0xB7996D,
                fw.RAMP_INK[0],
                fw.STRIP_INK[0],
                0xAAAAAA,
                0xBBBBBB,
                0xCCCCCC,
                0xDDDDDD,
            ]
        )
        kind = np.array([1, 1, 1, 8, 1, 3, 3, 3, 2])
        group = np.array(
            [
                fw.TAXI,
                fw.TAXI,
                fw.LONG,
                fw.ASPHALT,
                fw.LONG,
                fw.ROOF,
                fw.ROOF,
                fw.ROOF,
                fw.ROOF,
            ]
        )
        # One ground cell with a caster. Only the first roof has matching
        # height and sufficient taps. Check both y rows of the odd lift.
        survey = SimpleNamespace(
            rise=lambda x, y: np.where(x == 4, 2, np.where((x != 6) & (y == 2), 3, 0))
        )
        with patch.object(fw, "_finish", return_value=(kind, rgb)):
            keep, _ = fw._visible(
                survey,
                np.arange(9),
                np.zeros(9, int),
                group,
                np.array([4] * 7 + [2, 4]),
                np.where(group == fw.ROOF, 3, 0),
            )
        self.assertEqual(np.nonzero(keep)[0].tolist(), [0, 5])

    def test_bad_second_window_cannot_partially_append(self):
        layer = Layer()
        survey = SimpleNamespace(rim=unittest.mock.MagicMock())
        survey.rim.__len__.return_value = 401313492
        raw = np.array([int.from_bytes(b"BSN1", "little"), fw.STAMP], "<u4").view("u1")
        survey.rim.__getitem__.side_effect = raw.__getitem__

        def draw(target, survey, rows, name):
            if name == "LSV":
                raise ValueError("changed reflectance")
            target.add(np.array([5760]), np.array([2795]), 0x888888, 0, 255, 128)
            return {"total": 1}

        with (
            patch.object(fw, "_ways", return_value={}),
            patch.object(fw, "_draw", draw),
            self.assertRaisesRegex(ValueError, "reflectance"),
        ):
            fw.add(layer, survey, Path("."))
        self.assertEqual(layer.parts, [[], []])

    def test_registered_plates(self):
        if SOURCES is None:
            self.skipTest("supply INPUTS FROZEN to check registered private inputs")
        from tools.terrain.premises.blocks import unpack

        root, base = SOURCES
        # Only regional windows. Avoid allocating city receiver grids.
        survey = Survey.__new__(Survey)
        survey.rim = np.memmap(base / "basin.bin", dtype="u1", mode="r")
        survey.sun = None
        survey.west = (None, None)
        layer = Layer()
        prior = unpack(base / "premises-rim.bin", 1)
        layer.parts[1].append(prior)
        audit = fw.add(layer, survey, root)
        self.assertEqual(audit["total"], 209618)
        self.assertEqual(audit["HND"]["foreground"], 39)
        self.assertEqual(layer.parts[0], [])
        self.assertEqual(len(layer.parts[1]), 3)
        source = fw._ways(root)
        for name, part, count, pin in (
            (
                "HND",
                layer.parts[1][1],
                59046,
                "acb4dcda554f26f7c52fcee4b8051dee6c239de3a7d8ca71fd0deec75e379800",
            ),
            (
                "LSV",
                layer.parts[1][2],
                150572,
                "9d1c5d1d4c7f99a97146cebb3eeef49d3ef810949cef6347997ad84d137ebdc2",
            ),
        ):
            self.assertEqual(len(part), count)
            self.assertEqual(sum(audit[name]["materials"].values()), count)
            self.assertEqual(hashlib.sha256(part).hexdigest(), pin)
            keys = part["key"].astype("i8")
            x = LEFT + (keys // 65536 % 128) * 256 + keys % 256
            y = TOP + (keys // 65536 // 128) * 256 + keys // 256 % 256
            l, t, w, h = fw.FIELDS[name][1]
            self.assertTrue(((x >= l) & (x < l + w) & (y >= t) & (y < t + h)).all())
            self.assertFalse(city(x, y).any())
            self.assertFalse(fw._structures(survey, x, y).any())
            self.assertEqual(len(np.unique(keys)), count)
            self.assertFalse(np.isin(keys, prior["key"], kind="sort").any())
            self.assertTrue(((part["day"] >> 24) > 0).all())
            self.assertTrue(((part["night"] & 0xFFFFFF) == 0).all())
            z = (part["night"] >> 24).astype(int) - 128
            self.assertTrue(((z >= 0) & (z <= 19)).all())
            self.assertTrue((z > 0).any())
            polygon = fw.project(source[fw.FIELDS[name][0]][1])
            sh.prepare(polygon)
            self.assertTrue(sh.contains_xy(polygon, x, y + z / 2).all())
            # Every registered hangar contributes, without lifting its neighbours.
            roofs = [
                fw.project(g)
                for tags, g in fw._field(source, name).values()
                if tags["aeroway"] == "hangar"
            ]
            self.assertEqual(len(roofs), 3 if name == "HND" else 8)
            for roof in roofs:
                self.assertTrue(
                    sh.contains_xy(roof, x[z > 0], (y + z / 2)[z > 0]).any()
                )
            kind, _ = fw._finish(survey, x, y)
            np.testing.assert_array_equal(kind, np.where(z == 0, 1, 3))
            self.assertTrue(
                (
                    (survey.rise(x, y + z // 2) == z)
                    | (survey.rise(x, y + (z + 1) // 2) == z)
                ).all()
            )
        again = fw.add(layer, survey, root)
        self.assertEqual(again["total"], 0)
        self.assertEqual(len(layer.parts[1]), 3)


if __name__ == "__main__":
    if len(sys.argv) == 3 and not any(arg.startswith("-") for arg in sys.argv[1:]):
        SOURCES = tuple(map(Path, sys.argv[1:]))
        del sys.argv[1:]
    unittest.main(verbosity=2)
