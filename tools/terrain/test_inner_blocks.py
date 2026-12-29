"""Synthetic tests for the VIB1 source, plate joins, colors and portable checks."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import check_inner_blocks as check, east_clearance as clear
from tools.terrain import inner_blocks as blocks, inner_clearance as survey, inner_edges
from tools.terrain import inner_mask, inner_source, inner_spans, lots


def rectangle(x, y, w=4, h=5):
    return sh.box(x - lots.LEFT, y - lots.TOP, x - lots.LEFT + w, y - lots.TOP + h)


def pack_span(x=-5376, y=-513, color=13):
    a, b = x - lots.LEFT, y - lots.TOP
    row = np.array([[a % 256, b % 256, 4, 15, 4, 1 + 16 * color, 0, 1]], "u1")
    return inner_spans.finish(np.array([a]), np.array([b]), row, 1)


class Registration(unittest.TestCase):
    def test_original_sheets_cover_once(self):
        plates = [sh.box(l, t, l + w, t + h) for _, l, t, w, h in inner_mask.SHEETS]
        self.assertEqual(sum(g.area for g in plates), check.MASK[0])
        self.assertTrue(sh.equals(sh.union_all(plates), sh.box(-6243, -1664, 4893, 3200)))
        self.assertEqual(check.MASK, inner_mask.MASK)
        self.assertEqual((*inner_mask.CITY[:2], inner_mask.CITY[-1]), check.SKY)
        spots = np.array([rectangle(l + 20, t + 30) for _, l, t, *_ in inner_mask.SHEETS])
        self.assertEqual(survey.plates(spots).tolist(), list(range(7)))

    def test_scope_and_full_illustration(self):
        shapes = np.array([rectangle(-6241, -1650), rectangle(-6242, -1650),
                           rectangle(4887, 3192), rectangle(4888, 3192),
                           rectangle(3300, -1651), rectangle(3200, 2000, 200, 2)])
        self.assertEqual(survey.scope(shapes).tolist(), [True, False, True, False, False, False])
        joins = np.array([rectangle(-100, 50), rectangle(1379, 50), rectangle(1380, 50),
                          rectangle(800, 844), rectangle(800, 846), rectangle(3356, 10),
                          rectangle(3359, 10), rectangle(3359, 1538), rectangle(3359, 1550)])
        self.assertEqual(survey.outside_artwork(joins).tolist(),
                         [False, False, True, False, True, False, True, False, True])

    def test_four_solar_bits_on_both_joins(self):
        for u in [0, 2687, 2688, 5375, 5376, 11135]:
            for v in (0, 1, 4862, 4863):
                samples = [{}, {}, {}]
                if u < 5376:
                    i, x, w, start = int(u >= 2688), u % 2688, 1344, 78446625
                else:
                    i, x, w, start = 2, u - 5376, 2880, 33
                index = start + 2 * ((v // 2) * w + x // 2)
                bit = 1 << (u % 2 + 2 * (v % 2))
                samples[i][index] = bit
                self.assertTrue(check.clear_ground(samples, u, v))
                samples[i][index] = 15 ^ bit
                self.assertFalse(check.clear_ground(samples, u, v))

    def test_raised_wall_vetoes_whole_building(self):
        left, top, _, _ = lots.OLD
        body = clear.columns(np.array([0]), np.array([left + 2]), np.array([top + 4]),
                             np.array([3]), np.array([7]))
        mask = np.zeros((5, 6), "u1")
        sky = np.ones_like(mask, bool)
        for name, flag in survey.FLAGS:
            mask[2, 4] = flag
            exclusions = dict(survey.obstructions(body, 1, mask, sky))
            self.assertTrue(exclusions[name][0])
        mask[2, 4] = 64
        self.assertFalse(any(v[0] for _, v in survey.obstructions(body, 1, mask, sky)))
        sky[3, 2] = False
        self.assertTrue(dict(survey.obstructions(body, 1, mask, sky))["solar"][0])
        with self.assertRaises(ValueError):
            survey.sample(sky, np.array([left - 1]), np.array([top]))

    def test_path_guard_checks_projected_body(self):
        shapes = np.array([rectangle(-6000, -300)])
        with redirect_stdout(io.StringIO()):
            good, _, body = clear.encode(shapes, np.array([10]))
        point = sh.Point(lots.ground(np.array([-6000 - lots.LEFT, -303 - lots.TOP])))
        self.assertGreater(sh.distance(point, sh.transform(shapes[0], lots.ground)), 1)
        feature = ("test", (np.array([point]), np.array([.5])))
        with patch.object(clear, "mapped", return_value=[feature]), redirect_stdout(io.StringIO()):
            self.assertFalse(survey.paths(None, None, shapes, body, good)[0])

    def test_physical_streets_and_service_exclusions(self):
        self.assertTrue(survey.local_street({"highway": "residential", "access": "private"}))
        self.assertTrue(survey.local_street({"highway": "living_street"}))
        self.assertFalse(survey.local_street({"highway": "service", "service": "driveway"}))
        self.assertFalse(survey.local_street({"highway": "residential", "covered": "yes"}))
        self.assertFalse(survey.local_street({"highway": "residential", "surface": "sand"}))

    def test_earlier_shapes_match_every_row(self):
        shapes = np.array([rectangle(3360, -500), rectangle(3380, -500)])
        heights = np.array([4, 7])
        with redirect_stdout(io.StringIO()):
            raw = lots.encode(shapes[:1], heights[:1])
        x, y, _, _ = clear.spans(raw)
        old = inner_spans.records(raw).copy()
        old[:, 5] |= 12 << 4
        with patch.object(inner_spans, "EAST_COUNT", 1), redirect_stdout(io.StringIO()):
            self.assertEqual(inner_spans.recover(shapes, heights, (x, y, old)).tolist(), [True, False])
            old[-1, 3] ^= 1
            with self.assertRaises(ValueError):
                inner_spans.recover(shapes, heights, (x, y, old))

    def test_omissions_are_disjoint(self):
        shapes = np.array([rectangle(-4000, 0), rectangle(-2000, 0), rectangle(0, -500)])
        log = blocks.Census(shapes)
        log.reject("first", np.array([True, True, False]))
        log.reject("second", np.array([True, False]), np.array([0, 2]))
        with redirect_stdout(io.StringIO()):
            log.report()
        self.assertEqual(log.ledger["second"].sum(), 0)
        self.assertEqual(log.ledger["added"].sum(), 1)


def observation():
    return dict(cores=np.ones((1, 5), bool), codes=np.array([[8, 0, 0, 0, 0]], "u1"),
                strength=np.full((1, 5), 35), imbalance=np.full((1, 5), 65),
                scores=np.array([[[.2, .30, 2, .4, 40]] + [[.1, .1, 1, 1, 30]] * 4]),
                color=np.array([[164, 144, 125]]))


class Evidence(unittest.TestCase):
    def evaluate(self, sample, supported=True, more=None):
        rows = [(np.array([0]), sample)]
        if more is not None:
            rows.append((np.array([0]), more))
        with redirect_stdout(io.StringIO()):
            return inner_edges.evidence(np.array([supported]), rows)

    def test_require_both_local_color_and_edges(self):
        self.assertTrue(self.evaluate(observation())[4][0])
        self.assertFalse(self.evaluate(observation(), False)[4][0])
        for name, i, val in (("codes", 2, 1), ("cores", 0, False), ("strength", 0, 34),
                             ("imbalance", 0, 66), ("codes", 0, 0)):
            test = observation()
            test[name][0, i] = val
            self.assertFalse(self.evaluate(test)[4][0])
        for i, val in ((1, .2999), (2, 1), (4, 39.9999)):
            test = observation()
            test["scores"][0, 0, i] = val
            self.assertFalse(self.evaluate(test)[4][0])
        test = observation()
        test["scores"][0, 1:, 4] = 35
        self.assertFalse(self.evaluate(test)[4][0])

    def test_disagreeing_measurements_disable_color_only_evidence(self):
        next_view = observation()
        next_view["color"][0, 1] += 25
        result = self.evaluate(observation(), more=next_view)
        self.assertFalse(result[4][0])
        self.assertEqual(result[6][0], 0)
        primary = observation()
        primary["scores"][0, 0] = (.40, .5, 4, .45, 65)
        result = self.evaluate(primary, more=next_view)
        self.assertTrue(result[3][0])
        self.assertFalse(result[4][0])
        self.assertEqual(result[6][0], 0)

    def test_frozen_image_registry(self):
        windows = inner_source.windows()
        self.assertEqual(len(windows), 214)
        self.assertEqual(len({k[0] for k in windows}), 22)
        self.assertEqual(sum(w * h for _, _, _, w, h in windows), 292488230)
        self.assertEqual(sum(n for bands in windows.values() for n, _ in bands), 796774614)

    def test_untrusted_observation_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "unregistered"
            path.write_text("# unsigned\n")
            with patch.object(inner_source, "INVENTORY", path), self.assertRaises(ValueError):
                inner_source.windows()


class Portable(unittest.TestCase):
    def test_span_boundaries_and_reserved_bits(self):
        row = [0, 0, 4, 255, 3, 241, 0, 1]
        self.assertEqual(check.bounds(-6241, -1650, row), -1651)
        for x, y in [(-6242, -1650), (4888, 100), (4000, -1651), (4000, 3198),
                     (-100, 20), (1379, 20), (1000, 832)]:
            with self.assertRaises(ValueError):
                check.bounds(x, y, row)
        for offset, value in ((2, 0), (2, 201), (4, 2), (4, 41), (5, 4), (6, 1), (7, 161)):
            broken = row.copy()
            broken[offset] = value
            with self.assertRaises(ValueError):
                check.bounds(4000, 500, broken)

    def test_exact_prior_and_samples(self):
        raw = pack_span()
        _, x, y, row = next(check.spans(raw))
        self.assertEqual(check.inspect(raw, (1, 1, 4), {(x, y, row)}), (8, 1))
        with self.assertRaises(ValueError):
            check.inspect(pack_span(color=12), (1, 1, 4), {(x, y, row)})
        with self.assertRaises(ValueError):
            list(check.spans(raw[:-1]))
        changed = bytearray(raw)
        changed[32] = 1
        with self.assertRaises(ValueError):
            list(check.spans(changed))


if __name__ == "__main__":
    unittest.main()
