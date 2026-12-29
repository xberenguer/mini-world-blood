"""Synthetic numerical tests for VLB1. No survey downloads, image files or Blood installation."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import numpy as np
import shapely as sh

from tools.terrain import east_blocks as blocks
from tools.terrain import east_clearance as check
from tools.terrain import east_edges as edges
from tools.terrain import east_mask, east_naip as naip, lots


X, Y, Z = check.X, check.Y, check.Z
A, B = X + 12, Y + 24


def encoded(polys, h):
    with redirect_stdout(io.StringIO()):
        return check.encode(np.array(polys), np.asarray(h, dtype=int))


class Geometry(unittest.TestCase):
    def test_scope_and_two_sided_setback(self):
        boxes = [sh.box(x, y, x + 4, y + 4) for x, y in (
            (X + 2, Y + 14), (X + 1, B), (Z - 6, B), (Z - 5, B),
            (Z + 1, B), (Z + 2, B), (A, Y + 13), (A, check.BOTTOM - 6),
            (A, check.BOTTOM - 7), (check.END - 4, B), (Z - 1, B))]
        np.testing.assert_array_equal(check.in_scope(boxes), [
            True, False, True, False, False, True, False, False, True, False, False])

    def test_no_holes_degenerate_loops_or_unresolved_sheds(self):
        p = sh.box(A, B, A + 8, B + 8)
        void = sh.difference(p, sh.box(A + 2, B + 2, A + 4, B + 4))
        broken = sh.Polygon([(A, B), (A + 9, B + 9), (A + 9, B), (A, B + 8)])
        tiny = sh.box(A, B, A + 1, B + 1)
        large = sh.box(A, B, A + 200, B + 7)
        self.assertFalse(check.in_scope([void, broken, tiny, large]).any())
        with self.assertRaises(ValueError):
            encoded([tiny], [4])

    def test_reuses_original_span_and_height_model(self):
        x = (A // 256 + 1) * 256
        p = [sh.box(x - 1, B + 8, x + 4, B + 13), sh.box(A, B, A + 4, B + 4)]
        h = [0, 40]
        ok, data, body = encoded(p, h)
        with redirect_stdout(io.StringIO()):
            plain = lots.encode(np.array(p), np.array(h))
        self.assertTrue(ok.all())
        self.assertEqual(data, b"VLB1" + plain[4:])
        self.assertEqual(body.foot.sum(), 41)
        self.assertEqual(body.y[body.owner == 1].min(), B - 13)
        for i, poly in enumerate(p):
            projected = body.foot & (body.owner == i)
            self.assertTrue(sh.covers(poly, sh.points(body.x[projected], body.y[projected])).all())

    def test_touching_is_allowed_but_slivers_are_rejected(self):
        prior = np.array([sh.box(A, B, A + 4, B + 4)])
        proposed = np.array([sh.box(A + 4 - d, B, A + 8, B + 4) for d in (0, 1 / 256)])
        np.testing.assert_array_equal(check.conflict(proposed, prior), [False, True])

    def test_raised_conflicts_and_stable_ties(self):
        p = np.array([sh.box(A, B + j, A + 4, B + j + 4) for j in (0, 5, 18)])
        _, _, body = encoded(p, [3, 9, 3])
        for priority, expected in [([1, 1, 1], [True, False, True]),
                                   ([1, 2, 1], [False, True, True])]:
            actual = check.distinct(p, body, np.ones(3, bool), np.array(priority))
            np.testing.assert_array_equal(actual, expected)

    def test_decoded_old_height_range_is_preserved(self):
        _, data, _ = encoded([sh.box(Z + 4, B, Z + 8, B + 4)], [3])
        keys = check.previous_keys(data)
        self.assertIn((B - 4) * lots.WIDTH + Z + 4, keys)
        self.assertNotIn((B - 5) * lots.WIDTH + Z + 4, keys)


class Obstructions(unittest.TestCase):
    def setUp(self):
        self.mask = np.zeros((100, 1536), dtype="u1")
        self.sun = np.full(100000, 15, dtype="u1")
        self.body = encoded([sh.box(A, B, A + 4, B + 4),
                             sh.box(Z + 3, B, Z + 7, B + 4)], [12, 12])[2]
        self.kind = np.zeros(len(self.body.x), "u1")
        self.land = np.full(len(self.body.x), 4, dtype="u1")

    def ground(self, previous=()):
        with patch.object(lots, "surfaces", return_value=(self.kind, self.land)):
            return check.ground(self.body, 2, self.mask, self.sun, previous, None, None)

    def test_each_mid_wall_mark_vetoes_the_whole_outline(self):
        self.assertTrue(self.ground()[0].all())
        # This sample belongs to neither the ground nor its highest roof.
        for flag in (1, 2, 4, 8, 16, 32, 128):
            self.mask[B - Y - 2, A - X] = flag
            np.testing.assert_array_equal(self.ground()[0], [False, True])

    def test_sun_bits_preserve_each_supersample_group(self):
        for dx, dy in ((0, 0), (0, 1), (1, 0), (1, 1)):
            x, y = A + dx, B - 4 + dy
            u, v = x + lots.LEFT + 867, y + lots.TOP + 1664
            k = 33 + 2 * ((v // 2) * 2880 + u // 2)
            self.sun[k] = 15 ^ (1 << (u % 2 + 2 * (v % 2)))
            np.testing.assert_array_equal(self.ground()[0], [False, True])
            self.sun[k] = 15

    def test_previous_eave_water_tree_glow_and_land(self):
        hit = (self.body.x == Z + 4) & (self.body.y == B - 2)
        self.assertTrue(hit.any())
        prior = self.body.keys()[hit]
        np.testing.assert_array_equal(self.ground(prior)[0], [True, False])
        for kind in (2, 3, 4, 5, 11):
            self.kind[hit] = kind
            np.testing.assert_array_equal(self.ground()[0], [True, False])
        self.kind[hit] = 0
        self.land[hit] = 7
        np.testing.assert_array_equal(self.ground()[0], [True, False])

    def test_2021_vote_uses_only_feet(self):
        self.land[:] = 0
        self.land[self.body.foot & (self.body.x == A)] = 4
        ok, vote = self.ground()
        self.assertTrue(ok.all())
        np.testing.assert_array_equal(vote, [True, False])

    def test_bounds_are_checked_before_sampling(self):
        for x, y in ((X + 1, B), (Z - 1, B), (Z, B), (check.END, B), (A, Y - 1)):
            self.body.x[0], self.body.y[0] = x, y
            with self.assertRaises(ValueError):
                self.ground()

    def test_raised_only_or_continuous_only_road_contact(self):
        p = np.array([sh.box(A, B, A + 4, B + 4), sh.box(Z + 3, B, Z + 7, B + 4)])
        road = lots.ground(np.array([[A, B - 3], [A + 4, B - 3]]))
        self.assertFalse(sh.intersects(sh.transform(p[0], lots.ground), sh.LineString(road)))
        # The second point lies inside the outline between integer samples.
        lamp = lots.ground(np.array([[Z + 4.5, B + 1.5]]))
        survey = [("road", (sh.linestrings([road]), np.array([.1]))),
                  ("lamp", (sh.points(lamp), np.array([.1])))]
        with redirect_stdout(io.StringIO()):
            ok = check.clear_paths(p, self.body, np.ones(2, bool), survey)
        self.assertFalse(ok.any())


class Photometry(unittest.TestCase):
    def setUp(self):
        self.data = np.full((130, 140, 4), 100, dtype="u1")
        self.box = np.array([sh.box(45, 45, 72, 73)])
        self.data[45:73, 45:72] = [190, 173, 169, 156]

    def test_aligned_edges_beat_all_displacements(self):
        clean, scores = edges.verify(self.data, self.box, (0, 0))
        self.assertTrue(clean[0] and blocks.supported(scores)[0])
        self.assertFalse(any(blocks.supported(scores, i)[0] for i in range(1, 5)))

    def test_no_support_from_flat_evenly_repeated_or_parallel_edges(self):
        flat = np.full_like(self.data, 100)
        _, scores = edges.verify(flat, self.box, (0, 0))
        self.assertFalse(blocks.supported(scores)[0])
        flat[:, 45:72] = 197
        _, scores = edges.verify(flat, self.box, (0, 0))
        self.assertFalse(blocks.supported(scores)[0])
        same = np.tile([.8, .9, 4, .1, 90.], (1, 5, 1))
        self.assertFalse(blocks.supported(same)[0])

    def test_differentiate_foliage_pool_deep_shadow_and_no_data(self):
        for value in ([45, 124, 73, 184], [40, 116, 163, 36], [24, 33, 17, 37], [0, 0, 0, 0]):
            self.data[45:73, 45:72] = value
            self.assertFalse(edges.interiors(self.data, self.box, (0, 0))[0])

    def test_shift_is_for_observation_only(self):
        ref = []
        raw = np.full((220, 220, 4), 80, "u1")
        for y in range(30, 180, 40):
            for x in range(30, 180, 40):
                ref.append(sh.box(x, y, x + 17, y + 15))
                raw[y - 2:y + 13, x + 3:x + 20] = 190
        ref = np.asarray(ref)
        original = sh.to_wkb(ref)
        shift = edges.registration(raw, ref)
        self.assertIn(shift, ((2, -3), (3, -2), (2, -2), (3, -3)))
        np.testing.assert_array_equal(sh.to_wkb(ref), original)
        self.assertIsNone(edges.registration(raw, ref[:10]))
        self.assertIsNone(edges.registration(np.zeros_like(raw), ref))

    def test_empty_window(self):
        clean, scores = edges.verify(np.empty((0, 0, 4)), [], (0, 0))
        self.assertEqual(clean.shape, (0,))
        self.assertEqual(scores.shape, (0, 5, 5))

    def test_reject_truncated_windows(self):
        with self.assertRaises(ValueError):
            edges.verify(self.data, np.array([sh.box(2, 29, 13, 48)]), (0, 0))


class Sources(unittest.TestCase):
    def test_locked_samples_and_inventory(self):
        inventory = naip.windows()
        self.assertEqual(sum(a + b for (a, _), (b, _) in inventory.values()), 178576743)
        k = next(iter(inventory))
        for flag, bands in ((True, "0,1,2"), (False, "3")):
            q = parse_qs(urlsplit(naip.url(k, flag)).query)
            self.assertEqual(q["bandIds"], [bands])
            self.assertEqual(q["bboxSR"], ["32611"])
            self.assertIn('"lockRasterIds":[%d]' % k[0], q["mosaicRule"][0])

    def test_refuse_wrong_size_hash_or_link_without_network(self):
        key = next(iter(naip.windows()))
        spec = (4, hashlib.sha256(b"test").hexdigest())
        with tempfile.TemporaryDirectory() as tmp, patch.object(naip, "urlopen") as acquire:
            root = Path(tmp)
            src = root / ("-".join(map(str, key)) + "-nir.png")
            for bad in (b"", b"bad!", b"test!"):
                src.write_bytes(bad)
                with self.assertRaises(ValueError):
                    naip.read(root, key, False, spec)
            src.unlink()
            target = root / "other"
            target.write_bytes(b"test")
            src.symlink_to(target)
            with self.assertRaises(ValueError):
                naip.read(root, key, False, spec, fetch=True)
            acquire.assert_not_called()

    def test_never_replace_mask_or_write_into_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "mask.bin"
            output.write_bytes(b"fixture")
            with self.assertRaises(ValueError):
                east_mask.build(Path(tmp) / "absent", output)
            self.assertEqual(output.read_bytes(), b"fixture")
        with self.assertRaises(ValueError):
            east_mask.private_output(east_mask.ROOT / "unsaved.bin")


if __name__ == "__main__":
    unittest.main()
