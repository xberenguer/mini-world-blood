"""Offline registration checks with small, in-memory test payloads."""

import gzip
import hashlib
import io
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from PIL import Image

from . import westsurvey as survey


class Sample(io.BytesIO):
    """A synthetic file for both the path pin reader and PNG/gzip decoders."""

    name = "sample"

    def stat(self):
        return SimpleNamespace(st_size=len(self.getvalue()))

    def is_file(self):
        return True

    def is_symlink(self):
        return False

    def open(self, mode):
        return io.BytesIO(self.getvalue())


class WestSurveyTest(unittest.TestCase):
    def test_grid_bounds_and_archive_collar(self):
        panels = survey.panels()
        self.assertEqual(len(panels), 20)
        for spec in panels.values():
            i, j = spec["ij"]
            x, y = 656820 + 2420 * i, 3996770 + 1920 * j
            self.assertEqual(spec["region"], [x, y, 2600, 2100, 1])
            self.assertEqual(
                survey.vector_window(spec).bounds,
                (x - 70, y - 70, x + 2670, y + 2170),
            )

    def test_reject_bad_position_spacing_name_source_and_pin(self):
        sources = survey.panels()["SpringEast"]["sources"]
        for key, value in (
            ("ij", [1, 0]),
            ("region", [656821, 3996770, 2600, 2100, 1]),
            ("region", [656820, 3996770, 2600, 2100, 2]),
            ("sources", {"126220": "other_edition"}),
            ("sources", dict(reversed(sources.items()))),
            ("rgb", "f" * 63),
            ("osm", "g" * 64),
        ):
            bad = survey.panels()
            bad["SpringEast"][key] = value
            with (
                self.subTest(key=key),
                patch.object(Path, "read_text", return_value=json.dumps(bad)),
                self.assertRaises(ValueError),
            ):
                survey.panels()
        for replacement in (None, "../elsewhere"):
            bad = survey.panels()
            row = bad.pop("SpringEast")
            if replacement:
                bad[replacement] = row
            with (
                patch.object(Path, "read_text", return_value=json.dumps(bad)),
                self.assertRaises(ValueError),
            ):
                survey.panels()

    def test_both_bands_lock_every_contributor_in_registered_order(self):
        panels = survey.panels()
        self.assertEqual(
            list(panels["Flamingo"]["sources"]),
            ["126251", "126220", "126254", "126223"],
        )
        for row in panels.values():
            x, y, width, height, step = row["region"]
            ids = list(map(int, row["sources"]))
            for band in ("rgb", "nir"):
                color = band == "rgb"
                url = survey.raster_url(row, band)
                original = survey.sources.naip_url(
                    [ids[0], x, y, width, height], color, step=step
                )
                base, result = urlsplit(original), urlsplit(url)
                self.assertEqual(
                    (base.scheme, base.netloc, base.path),
                    (result.scheme, result.netloc, result.path),
                )
                args = parse_qs(result.query, strict_parsing=True)
                (rule,) = args.pop("mosaicRule")
                self.assertEqual(
                    json.loads(rule),
                    {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": ids},
                )
                expect = parse_qs(base.query)
                del expect["mosaicRule"]
                self.assertEqual(args, expect)
                self.assertEqual(
                    args["bbox"], [f"{x}.00,{y}.00,{x + 2600}.00,{y + 2100}.00"]
                )
                self.assertEqual(args["size"], ["2600,2100"])
                self.assertEqual(args["bboxSR"], ["32611"])
                self.assertEqual(args["imageSR"], ["32611"])
                self.assertEqual(args["bandIds"], ["0,1,2" if color else "3"])
                self.assertEqual(args["interpolation"], ["RSP_BilinearInterpolation"])

    def test_vector_pins_cover_payload_independent_of_gzip_header(self):
        payload = b"[123,1,{},[]]\n"
        for kind in ("osm", "overture"):
            spec = {kind: hashlib.sha256(payload).hexdigest()}
            for when in (1, 19):
                survey.check(Sample(gzip.compress(payload, mtime=when)), kind, spec)
            with self.assertRaisesRegex(ValueError, "edition mismatch"):
                survey.check(Sample(gzip.compress(payload + b"\n")), kind, spec)
            with self.assertRaisesRegex(ValueError, "Damaged vector"):
                survey.check(Sample(gzip.compress(payload)[:-2]), kind, spec)

    def test_png_pins_modes_and_sizes(self):
        for band, mode in survey.MODES.items():
            buffer = io.BytesIO()
            Image.new(mode, (7, 3)).save(buffer, "PNG")
            png = buffer.getvalue()
            digest = hashlib.sha256(png).hexdigest()
            spec = {"region": [0, 0, 7, 3, 1], "rgb": digest, "nir": digest}
            survey.check(Sample(png), band, spec)
            with self.assertRaisesRegex(ValueError, "edition mismatch"):
                survey.check(Sample(png + b"changed"), band, spec)
            with self.assertRaisesRegex(ValueError, "registration"):
                survey.check(Sample(png), "nir" if band == "rgb" else "rgb", spec)
            spec["region"][2] = 8
            with self.assertRaisesRegex(ValueError, "registration"):
                survey.check(Sample(png), band, spec)

    def test_missing_archives_never_start_raster_requests(self):
        with (
            patch.object(Path, "exists", return_value=False),
            patch.object(survey.sources, "obtain") as obtain,
            patch.object(Path, "mkdir") as mkdir,
        ):
            for fetch in (False, True):
                with self.assertRaisesRegex(ValueError, "overture"):
                    survey.prepare(Path("/private/example"), fetch=fetch)
            obtain.assert_not_called()
            mkdir.assert_not_called()
        with self.assertRaisesRegex(ValueError, "outside"):
            survey.prepare(survey.sources.ROOT, fetch=True)

    def test_existing_archives_only_clip_missing_panels(self):
        root = Path("/private/example")
        pbf = root / "nevada-latest.osm.pbf"
        ranges = root / "ranges"
        paths = {
            "SpringEast": root / "SpringEast-overture.jsonl.gz",
            "Cliffs": root / "Cliffs-osm.jsonl.gz",
        }
        with (
            patch.object(Path, "exists", lambda path: path not in paths.values()),
            patch.object(Path, "mkdir"),
            patch.object(survey, "check"),
            patch.object(survey, "clip") as clip,
            patch.object(survey.sources, "obtain") as obtain,
        ):
            survey.prepare(root, nevada=pbf, ranges=ranges)
            self.assertEqual(clip.call_count, 2)
            for name, kind, archive in (
                ("SpringEast", "overture", ranges),
                ("Cliffs", "osm", pbf),
            ):
                missing = {name: (survey.panels()[name], paths[name])}
                clip.assert_any_call(root, kind, missing, archive)
            obtain.assert_not_called()

    def test_reject_symlinks_and_invalid_sizes_before_opening(self):
        for linked, size in [(True, 3), (False, 0), (False, survey.PNG_LIMIT + 1)]:
            sample = Sample()
            with (
                patch.object(sample, "is_symlink", return_value=linked),
                patch.object(
                    sample, "stat", return_value=SimpleNamespace(st_size=size)
                ),
                self.assertRaisesRegex(ValueError, "invalid survey file"),
            ):
                survey.check(sample, "rgb", {})

    def test_only_explicit_fetch_can_fill_a_missing_raster(self):
        root = Path("/private/example")
        target = root / "Buffalo-nir.png"
        with (
            patch.object(Path, "exists", lambda path: path != target),
            patch.object(Path, "mkdir"),
            patch.object(survey, "reserve"),
            patch.object(survey, "check") as check,
            patch.object(survey, "clip") as clip,
            patch.object(survey.sources, "obtain") as obtain,
        ):
            with self.assertRaisesRegex(ValueError, "nir"):
                survey.prepare(root)
            obtain.assert_not_called()
            self.assertEqual(survey.prepare(root, fetch=True), 20)
            row = survey.panels()["Buffalo"]
            obtain.assert_called_once_with(
                target,
                survey.raster_url(row, "nir"),
                True,
                survey.PNG_LIMIT,
                pins={target.name: row["nir"]},
            )
            check.assert_called_with(target, "nir", row)
            clip.assert_not_called()


if __name__ == "__main__":
    unittest.main()
