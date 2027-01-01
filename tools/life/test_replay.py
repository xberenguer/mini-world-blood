"""Local tests for the camera plan, spatial evidence and scratch handling."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from . import replay
else:
    import replay


SOUTH = dict(name="park", pan=[6900, 4400], ms=1798488000000,
             offsets=[-500, 0, 500], sites=["stall"], quiet=["quiet"])
BLACK = replay.blocks.Tone().report(1)


def trace(*cols, step=500):
    return replay.motion([(i * step, {(x, 30) for x in cells})
                          for i, cells in enumerate(cols)])


class Plans(unittest.TestCase):
    def test_all_regular_stops_fit_the_dated_presets(self):
        for group in replay.samples.GROUPS:
            plan = replay.samples.plan(group, replay.blocks.STOPS)
            for item, views, grids in replay.cases(plan, retained=True):
                if group != "south":
                    self.assertEqual(item["pan"], [0, 0])
                self.assertTrue(item["quiet"])
                for target in item["sites"]:
                    a, b, c, d = grids[target]
                    for control in item["quiet"]:
                        i, j, k, m = grids[control]
                        self.assertTrue(c <= i or k <= a or d <= j or m <= b,
                                        f"{item['name']} shares cells between {target} and {control}")
                if group == "walks":
                    self.assertEqual(views[-1].ms - views[0].ms, 48000)
                if group == "route202" and views[0].field == 3309:
                    self.assertEqual(item["quiet"], ["i15"])
                    self.assertIn("stop957", grids)

    def test_signed_offsets_and_default_fields(self):
        runs = list(replay.cases([SOUTH]))
        self.assertEqual([views[0].field for _, views, _ in runs], [128, 192, 256])
        for _, views, grids in runs:
            self.assertEqual([v.ms - SOUTH["ms"] for v in views], [-500, 0, 500])
            self.assertEqual(set(grids), {"stall", "quiet"})

    def test_nearest_through_full_fit(self):
        plan = dict(SOUTH, fields=list(replay.blocks.FIELDS), sites=["park", "stall"])
        runs = list(replay.cases([plan]))
        self.assertEqual([v[0].field for _, v, _ in runs], list(replay.blocks.FIELDS))
        item, views, grids = runs[-1]
        blank = dict(raw=0, mean12=0, glyph12=0, before=BLACK, after=BLACK)
        with patch.object(replay.blocks, "compare", return_value=blank):
            result = replay.scenario(item, views, grids, iter([(None, None)] * len(views)))
        self.assertTrue(result["summary"]["stall"]["mixed"])
        self.assertEqual(result["summary"]["stall"]["shares_cells_with"], ["park"])

    def test_bad_plans(self):
        for update in (dict(ms=1), dict(pan=[6900]), dict(pan=[0, 0]), dict(fields=[129]),
                       dict(offsets=[False]), dict(active=["quiet"]), dict(sites=["unknown"]),
                       dict(offsets=[]), dict(moving="stall"), dict(typo=[])):
            with self.subTest(update=update), self.assertRaises(ValueError):
                list(replay.cases([dict(SOUTH, **update)]))
        with self.assertRaises(ValueError):
            list(replay.cases([SOUTH, SOUTH]))

    def test_displacement_and_static_controls(self):
        self.assertEqual(trace([1], [2], [3])["moving_triples"], 1)
        self.assertEqual(trace([3], [2], [1], step=-100)["moving_triples"], 1)
        self.assertEqual(trace([1], [1], [1])["same_footprint_pairs"], 2)
        for sequence in (([1], [], [3]), ([1], [2], [1]), ([1], [1], [1]),
                         ([1], [1, 2], [1, 2, 3]), ([1], [2])):
            self.assertEqual(trace(*sequence)["moving_triples"], 0)
        for step in (0, 1501):
            self.assertEqual(trace([1], [2], [3], step=step)["moving_triples"], 0)

    def test_keep_reports_out_of_survey_and_git(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            data = base / "survey"
            repo = base / "checkout"
            repo.mkdir()
            (repo / ".git").touch()
            for invalid in (data, data / "cuts.json", repo / "test.json"):
                with self.assertRaises(ValueError):
                    replay.outside(invalid, data)


class Batch(unittest.TestCase):
    def test_stage_visible_materials_but_not_private_survey_inputs(self):
        materials = {"strip-ground.bin", "home-roofs.bin", "strip-roofs.bin", "north-lots.bin", "roof-sun.bin"}
        excluded = {"strip-roofs.csv", "naip.png", "regional-weather.csv", "checkpoint.json"}
        with TemporaryDirectory() as tmp:
            source, work = Path(tmp) / "survey", Path(tmp) / "capture"
            source.mkdir()
            work.mkdir()
            for name in materials | excluded:
                (source / name).write_bytes(name.encode())
            with patch.object(replay.shutil, "disk_usage") as usage:
                usage.return_value.free = 9 << 30
                manifest = replay.stage(source, work)
            self.assertCountEqual(manifest["layers"], materials)
            self.assertEqual({p.name for p in work.iterdir()}, materials)
            for name in materials:
                self.assertEqual((work / name).read_bytes(), name.encode())
                self.assertFalse((work / name).stat().st_mode & 0o222)
                self.assertFalse((work / name).samefile(source / name))

    def test_retained_sequence_is_uniform_and_never_restarts(self):
        for offsets in ([0], [1, 0], [0, 0], [0, 4, 6], [1, 1502], list(range(241))):
            with self.assertRaisesRegex(ValueError, "retained"):
                list(replay.cases([dict(SOUTH, offsets=offsets)], retained=True))
        _, views, _ = next(replay.cases([SOUTH], retained=True))
        log = "\n".join(f"view-proof-{i}.ppm · 2560 × 1664 · UTC ms {v.ms} · camera 6900,4400"
                        for i, v in enumerate(views))
        result = replay.subprocess.CompletedProcess([], 0, log)
        with patch.object(replay.subprocess, "run", return_value=result) as run:
            replay.render(Path("projector"), Path("."), views, replay.FULL)
        self.assertEqual(run.call_args.args[0][1:], ["--zoom-sequence", str(views[0].ms), "6900", "4400",
                                                   "3", "500", "0", "0", "2560", "1664", "128"])

    def test_long_capture_preserves_world_alignment_and_tone_neighbors(self):
        with self.assertRaisesRegex(ValueError, "fewer retained"):
            replay.viewport([None] * 240, {"full": (0, 1, 512, 237)})
        plan = dict(SOUTH, offsets=[j * 1500 for j in range(33)])
        _, views, grids = next(replay.cases([plan], retained=True))
        window = replay.viewport(views, grids)
        x, y, w, h = window
        self.assertNotEqual(window, replay.FULL)
        self.assertEqual((x % 5, (y + 1) % 7, w % 5, h % 7), (0, 0, 0, 0))
        # Outside the retained crop a black margin must never enter the
        # measured patch or the second ring of reference neighbours.
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "view-proof-0.ppm"
            rgb = b"\x60\x61\x62"
            path.write_bytes(f"P6\n{w} {h}\n255\n".encode() + rgb * (w * h))
            decoded = replay.read_frame(path, window)
            with self.assertRaises(ValueError):
                replay.read_frame(path, (x, y, w - 5, h))
        full = rgb * (replay.blocks.WIDTH * replay.blocks.HEIGHT)
        patches = set()
        for grid in grids.values():
            self.assertEqual(replay.blocks.compare(full, decoded, grid)["raw"], 0)
            a, b, c, d = grid
            patches.update((i // 4, j // 2) for i in (a, c - 1) for j in (b, d - 1))
        frames = replay.blocks.tone_review(full, decoded, patches)
        self.assertEqual(frames["before"], frames["after"])

    def test_quiet_active_and_moving_are_independent(self):
        # A low-level change is enough to fail a quiet check but cannot
        # satisfy active or moving. One steady bright cell passes active.
        item = dict(SOUTH, active=["stall"], moving=["stall"])
        _, views, grids = next(replay.cases([item]))

        def sample(before, after, grid, footprint, ink, patches):
            if grid == grids["quiet"]:
                return dict(raw=1, mean12=0, glyph12=0, before=BLACK, after=BLACK)
            if after:
                footprint.add(grid[:2])
            return dict(raw=1, mean12=int(after), glyph12=0, before=BLACK, after=BLACK)

        with patch.object(replay.blocks, "compare", sample):
            for bright in (False, True):
                frames = iter([(None, bright)] * len(views))
                result = replay.scenario(item, views, grids, frames)
                self.assertEqual(len(result["failures"]), 2 if bright else 3)
                self.assertIn("quiet changed during a quiet control", result["failures"])
                self.assertIn("stall lacks a moving footprint", result["failures"])
                self.assertEqual("stall stayed below threshold" in result["failures"], not bright)

    def test_paired_and_temporal_tone_changes(self):
        samples = [dict(before=dict(BLACK, peak_luma=a), after=dict(BLACK, peak_luma=b))
                   for a, b in ((40, 39), (41, 35), (32, 44))]
        summary = replay.tone_deltas(samples)
        self.assertEqual(summary["peak_luma"], dict(paired=12, step_before=9, step_after=9))
        self.assertEqual(summary["vivid_pixels"], dict(paired=0, step_before=0, step_after=0))

    def test_render_must_match_the_plan(self):
        _, views, _ = next(replay.cases([SOUTH]))
        log = "view-proof-0.ppm · 2560 × 1664 · UTC ms 1798488000000 · camera 6900,4400"
        with patch.object(replay.subprocess, "run", return_value=replay.subprocess.CompletedProcess([], 0, log)):
            with self.assertRaisesRegex(ValueError, "wrong UTC"):
                replay.render(Path("projector"), Path("."), views)

    def test_paired_report_and_scratch_cleanup(self):
        # Simulate two projector passes with one moving cell and one quiet
        # control. Include a pair split across a batch boundary.
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            survey = root / "survey"
            survey.mkdir()
            (survey / "sun.bin").write_bytes(b"original")
            (survey / "checkpoint.json").write_bytes(b"local")
            old, new = root / "old", root / "new"
            old.write_bytes(b"old")
            new.write_bytes(b"new")
            plan = root / "plan.json"
            output = root / "report.json"
            plan.write_text(json.dumps([dict(SOUTH, fields=[128], moving=["stall"])]))
            calls = []

            def fake_render(binary, work, views, retained=False):
                self.assertFalse(retained)
                self.assertNotEqual(work, survey)
                self.assertFalse((work / "checkpoint.json").exists())
                calls.append(len(views))
                files = []
                for i, view in enumerate(views):
                    path = work / f"view-proof-{i}.ppm"
                    files.append(path)
                    with path.open("wb") as f:
                        f.write(replay.blocks.HEADER)
                        f.truncate(len(replay.blocks.HEADER) + 2560 * 1664 * 3)
                        if binary == new:
                            col, row, _, _ = view.cells(replay.blocks.SITES["stall"])
                            col += (view.ms - SOUTH["ms"]) // 500 + 1
                            for y in range(row * 7 - 1, row * 7 + 6):
                                f.seek(len(replay.blocks.HEADER) + 3 * (y * 2560 + col * 5))
                                f.write(b"\xff" * 15)
                return files

            with patch.object(replay, "render", fake_render), patch.object(replay, "BATCH", 2), \
                    patch.object(replay.shutil, "disk_usage") as usage:
                usage.return_value.free = 9 << 30
                result = replay.main(["--plan", str(plan), "--data", str(survey),
                                      "--before", str(old), "--after", str(new),
                                      "--output", str(output), "--scratch", str(root)])
            self.assertEqual(result, 0)
            self.assertEqual(calls, [2, 2, 1, 1])
            evidence = json.loads(output.read_text())
            self.assertEqual(evidence["plan"], json.loads(plan.read_text()))
            self.assertEqual(evidence["world_bounds_1x"],
                             {k: list(replay.blocks.SITES[k]) for k in ("stall", "quiet")})
            self.assertEqual(evidence["survey"]["layers"], ["sun.bin"])
            self.assertEqual(evidence["results"][0]["summary"]["stall"]["moving_triples"], 1)
            self.assertEqual(evidence["results"][0]["summary"]["stall"]["glyph_moving_triples"], 0)
            self.assertEqual(evidence["results"][0]["tone"]["reviewed"], 27)
            self.assertEqual(evidence["results"][0]["tone"]["new_flags"], 0)
            self.assertEqual(list(root.glob("vegas-cuts-*")), [])
            self.assertEqual((survey / "sun.bin").read_bytes(), b"original")
            self.assertTrue((survey / "sun.bin").stat().st_mode & 0o200)


if __name__ == "__main__":
    unittest.main()
