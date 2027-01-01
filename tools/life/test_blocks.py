"""Exercise the offline block comparison without a map, a display or a network."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import blocks
else:
    import blocks


NAME = "view-proof-0.ppm"
LOG = f"{NAME} · 2560 × 1664 · UTC ms 1798488000000 · camera 6900,4400\n"
LENS = "Lens 192/128 · 30000 us · 5 terrain misses\n"


class GeometryTests(unittest.TestCase):
    def test_registered_points_stay_inside_whole_cells(self):
        # Source sample centres on the illustrated plate and two projected
        # 1x world positions on the southern survey. Include an odd pan.
        for pan, sites in [
            ((0, 0), {"paris": (1713, 1059), "rio": (790, 1200),
                      "riogate": (706, 1159), "rioaisle": (742, 1194),
                      "riofoot": (746, 1228), "riocorner": (866, 1127),
                      "miracle": (1905, 1188), "sidewalk": (1873, 1161),
                      "stop957": (1688, 982), "stop958": (1559, 1045),
                      "stop996": (750, 1539), "stop950": (833, 1477)}),
            ((6901, 4401), {"stall": (8136, 5163), "bay2": (7683, 5482),
                            "park": (8148, 5135), "crossing": (8182, 5141),
                            "forecourt": (8080, 5151), "parkpath": (8164, 5200),
                            "antimony": (8263, 5446), "quiet": (8190, 5382)}),
        ]:
            for field in (128, 192, 256):
                view = blocks.View(1798488000000, *pan, field)
                for name, (wx, wy) in sites.items():
                    with self.subTest(name=name, field=field):
                        i, j, k, m = view.cells(blocks.SITES[name])
                        x = 1280 + (wx - pan[0] - 1280) * 128 / field
                        y = 832 + (wy - pan[1] - 832) * 128 / field
                        self.assertTrue(5 * i <= x < 5 * k)
                        self.assertTrue(7 * j - 1 <= y < 7 * m - 1)

    def test_half_open_grid_and_clipped_display_rows(self):
        view = blocks.View(1798488000000, 0, 0, 128)
        self.assertEqual(view.cells((0, 6, 2560, 1658)), (0, 1, 512, 237))
        self.assertEqual(view.cells((5, 13, 10, 20)), (1, 2, 2, 3))
        self.assertIsNone(view.cells((5, 5, 15, 15)))
        self.assertIsNone(view.cells((0, 1651, 10, 1659)))
        self.assertIsNone(view.cells(blocks.SITES["park"]))

    def test_zoom_edges_and_full_survey_gutters(self):
        # src/regionviewtests.blood fixes the full-fit gutters independently
        # of the camera. The closest field can reach each outer corner.
        for size, limits, gutter in ((1280, blocks.X_RANGE, 20608), (832, blocks.Y_RANGE, 288)):
            lo, last = limits
            for field in blocks.FIELDS[:-1]:
                self.assertEqual(blocks.origin(lo, limits, size, field), lo * 64)
                self.assertEqual(blocks.origin(last, limits, size, field),
                                 (last + 2 * size) * 64 - size * field)
            for pan in (lo, 0, last):
                self.assertEqual(blocks.origin(pan, limits, size, 3309), lo * 64 - gutter)
            with self.assertRaises(ValueError):
                blocks.origin(last + 1, limits, size, 32)
        # Halfway into the west edge band a 4x view travels 1120 pixels.
        lo = blocks.X_RANGE[0]
        self.assertEqual(blocks.origin(lo + 640, blocks.X_RANGE, 1280, 32), (lo + 1120) * 64)

    def test_closest_and_full_field_masks(self):
        box = blocks.SITES["miracle"]
        close = blocks.View(1798835199364, 626, 354, 32)
        self.assertEqual(close.cells(box), (230, 102, 282, 136))
        self.assertFalse(close.mixed(box))
        self.assertIsNone(close.cells(blocks.SITES["antimony"]))
        for x, y in ((626, 354), (6900, 4400), (-37888, 19840)):
            wide = blocks.View(1798835199364, x, y, 3309)
            self.assertTrue(wide.mixed(box))
            self.assertEqual(wide.cells(box), (310, 125, 311, 126))
            self.assertEqual(wide.cells(blocks.SITES["antimony"]), (359, 149, 360, 150))
            self.assertEqual(wide.cells(blocks.SITES["bay2"]), wide.cells(blocks.SITES["southpoint"]))
        for field in blocks.FIELDS:
            for name, rect in blocks.SITES.items():
                a, b, c, d = rect
                view = blocks.View(1798835199364, (a + c) // 2 - 1280, (b + d) // 2 - 832, field)
                i, j, k, m = view.cells(rect)
                self.assertTrue(0 <= i < k <= 512 and 1 <= j < m <= 237, (field, name))

    def test_each_lens_applies_to_one_frame(self):
        extra = "Tone review · view-proof-0.ppm · UTC ms 1798488000000 · …\n"
        second = LOG.replace(NAME, "view-proof-1.ppm")
        log = LENS + extra + LOG + second
        self.assertEqual(blocks.logged_view(log, NAME).field, 192)
        self.assertEqual(blocks.logged_view(log, "view-proof-1.ppm").field, 128)
        for invalid in ("", LOG + LOG, LENS + LENS + LOG, LOG + LENS,
                        LOG.replace("2560", "600"), LENS.replace("192", "201") + LOG):
            with self.assertRaises(ValueError):
                blocks.logged_view(invalid, NAME)


class MeasurementTests(unittest.TestCase):
    @staticmethod
    def first_cell(rgb, ink=None):
        pixels = bytearray(blocks.WIDTH * 3 * 13)
        for y in range(6, 13):
            offset = y * blocks.WIDTH * 3
            pixels[offset:offset + 15] = bytes(rgb) * 5
        # The period in font.blood has a single lit sample at bit 26.
        if ink is not None:
            index = (11 * blocks.WIDTH + 1) * 3
            pixels[index:index + 3] = bytes(ink)
        return bytes(pixels)

    def test_faint_difference_and_threshold(self):
        blank = self.first_cell((0, 0, 0))
        for change, threshold in [(0, 0), (11, 0), (12, 1)]:
            after = self.first_cell((change, change, change))
            result = blocks.compare(blank, after, (0, 1, 1, 2))
            self.assertEqual(result["raw"], int(change > 0))
            self.assertEqual(result["mean12"], threshold)
            self.assertEqual(result["after"]["mean_luma"], change)
            self.assertEqual(result["after"]["rms_contrast"], 0)
            if change:
                self.assertEqual(result["peak_sample"], dict(cell=(0, 1), before=(0, 0, 0), after=(change,) * 3))
            else:
                self.assertIsNone(result["peak_sample"])

    def test_single_red_dot_is_a_raw_change_only(self):
        blank = self.first_cell((0, 0, 0))
        dot = self.first_cell((0, 0, 0), (255, 0, 0))
        result = blocks.compare(blank, dot, (0, 1, 1, 2))
        self.assertEqual((result["raw"], result["mean12"]), (1, 0))
        self.assertEqual(result["peak_channel_delta"], 7)
        self.assertEqual(result["after"]["peak_luma"], 53)
        self.assertEqual(result["after"]["vivid_pixels"], 1)
        self.assertEqual((result["patterns"], result["glyph12"]), (1, 0))
        self.assertGreater(result["after"]["rms_contrast"], 0)

    def test_stroke_motion_without_mean_brightness_change(self):
        def diagonal(bits, brightness):
            data = bytearray(self.first_cell((0, 0, 0)))
            for i in range(35):
                if bits & (1 << i):
                    j = (6 + i // 5) * blocks.WIDTH * 3 + (i % 5) * 3
                    data[j:j + 3] = bytes([brightness]) * 3
            return bytes(data)

        # Slashes of opposite slope have identical weights in font.blood.
        for brightness, qualifies in ((3, 0), (120, 1)):
            a, b = diagonal(35721352, brightness), diagonal(272762945, brightness)
            mean, ink = set(), set()
            shot = blocks.compare(a, b, (0, 1, 1, 2), mean, ink)
            self.assertEqual((shot["mean12"], shot["patterns"], shot["glyph12"]), (0, 1, qualifies))
            self.assertEqual(shot["peak_stroke_cell"], (0, 1))
            self.assertFalse(mean)
            self.assertEqual(ink, {(0, 1)} if qualifies else set())
        old, new = self.first_cell((0, 0, 0)), self.first_cell((255, 255, 255))
        shot = blocks.compare(old, new, (0, 1, 1, 2))
        self.assertEqual((shot["mean12"], shot["patterns"], shot["peak_stroke_rms"]), (1, 0, 0.0))
        # Even an extreme single white dot cannot qualify as a changed stroke.
        dot = self.first_cell((0, 0, 0), (255, 255, 255))
        self.assertEqual(blocks.compare(old, dot, (0, 1, 1, 2))["glyph12"], 0)

    def test_local_tone_review_clips_rim_and_separates_inherited_flags(self):
        dark = bytes((25, 27, 31)) * (blocks.WIDTH * blocks.HEIGHT)
        rim = bytearray(dark)
        for y in range(1651, 1664):
            end = (y + 1) * blocks.WIDTH * 3
            rim[end-60:end] = bytes((238, 85, 34)) * 20
        coords = {(127, 118)}
        shot = blocks.tone_review(dark, rim, coords)
        self.assertEqual((shot["changed"], shot["reviewed"]), (1, 4))
        self.assertEqual(shot["new_flags"], [(2540, 1651)])
        self.assertEqual(shot["after"]["vivid_pixels"], 260)
        self.assertEqual(blocks.tone_review(rim, rim, coords)["new_flags"], [])
        self.assertEqual(blocks.tone_review(rim, dark, coords)["cleared_flags"], shot["new_flags"])
        self.assertEqual(blocks.tone_review(dark, rim, set())["reviewed"], 0)

    def test_misaligned_or_three_colour_cell_rejected(self):
        for raw in (b"\xff" * 3 + bytes(102), b"\xff" * 3 + b"\x88" * 3 + bytes(99)):
            with self.assertRaises(ValueError):
                blocks.measure(raw)

    def test_invalid_ppm_geometry(self):
        with TemporaryDirectory() as root:
            path = Path(root) / NAME
            for content in (blocks.HEADER, blocks.HEADER.replace(b"2560", b"1280")):
                path.write_bytes(content)
                with self.assertRaises(ValueError):
                    blocks.pixels(path)

    def test_alignment_gates_and_quiet_controls(self):
        with TemporaryDirectory() as root:
            a = Path(root) / NAME
            b = Path(root) / "view-proof-1.ppm"
            first, second = Path(root) / "a.log", Path(root) / "b.log"
            first.write_text(LOG)
            stamp = LOG.replace(NAME, b.name)
            for bad in (stamp.replace("4400", "4401"), stamp.replace("8000000", "8000001"), LENS + stamp):
                second.write_text(bad)
                with self.assertRaisesRegex(ValueError, "must match"):
                    blocks.audit(a, b, first, second)
            second.write_text(stamp)
            view = blocks.logged_view(LOG, NAME)
            i, j, _, _ = view.cells(blocks.SITES["bay2"])
            for path in (a, b):
                with path.open("wb") as f:
                    f.write(blocks.HEADER)
                    f.truncate(len(blocks.HEADER) + blocks.WIDTH * blocks.HEIGHT * 3)
                    if path == b:
                        for y in range(j * 7 - 1, j * 7 + 6):
                            f.seek(len(blocks.HEADER) + 3 * (y * blocks.WIDTH + i * 5))
                            f.write(b"\xcc" * 15)
            result = blocks.audit(a, b, first, second, quiet=["quiet"], active=["bay2"])
            self.assertEqual(result["failures"], [])
            self.assertEqual(result["sites"]["bay2"]["mean12"], 1)
            swapped = blocks.audit(a, b, first, second, quiet=["bay2"], active=["quiet"])
            self.assertEqual(len(swapped["failures"]), 2)
            with self.assertRaisesRegex(ValueError, "outside"):
                blocks.audit(a, b, first, second, quiet=["paris"])
            with self.assertRaisesRegex(ValueError, "both"):
                blocks.audit(a, b, first, second, quiet=["bay2"], active=["bay2"])


if __name__ == "__main__":
    unittest.main()
