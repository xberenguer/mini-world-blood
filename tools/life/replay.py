"""Compare local projector builds on an explicit list of UTC camera cuts.

    python3 -B tools/life/replay.py --before OLD --after NEW --data SURVEY \
        --plan CASES.json --output REPORT.json [--scratch DIR] [--retained]

Use --preset route202 --fields 128 192 256 --retained instead of --plan
for the dated bus commute at the actual Home pan (0, 0). See --help for
other presets. They record activity and enforce the quiet controls. The
local report includes the full plan for adding specific regression checks.

Use local paths outside Git for reports and scratch space. The plan is a
JSON array. Use tools/life/blocks.py --list to see all eligible site names.

    [{"name":"south", "ms":1798488000000, "pan":[6900,4400],
      "offsets":[0,500,1000], "sites":["antimony","stall","bay2"],
      "quiet":["quiet"], "active":[], "moving":[], "fields":[128,192,256]}]

Offsets are signed milliseconds relative to a scheduled or estimated anchor.
By default each instant is a fresh camera cut. Use --retained for 2–240
evenly spaced frames per field, advancing by 1–1500 ms. Both builds then
start with an empty camera history and keep it throughout that sequence.
This matters at intermediate fields where terrain settles over time.
Long sequences use the projector's native crop around all requested sites
and their tone neighbours, without scaling. Keep paired frames under 200 MiB.
Repeat a scenario with the desired clock for a quiet comparison. The optional
checks run independently in every requested field. A quiet control requires
zero raw differences across the cuts. Active needs at least one mean-channel
change of 12 or more. Moving adds a conservative spatial test over time.
The standard stops start at 128, including 160, 192 and 224 through 3309.
Fields 32 and 64 are diagnostic enlargements only. Centre those cameras on
the relevant block. A mixed cell includes surrounding activity
and cannot establish that a particular vehicle is visible in an overview.
These are differences between builds in matched ASCII cells. Review motion
and the simulation separately for identity, cause, coverage and legibility.
The independent glyph12 trace catches moving strokes with little change to
the average cell colour. It never substitutes for the mean12 motion check.
Tone flags use the changed patches and their neighbours only. Review newly
flagged positions in the specified cut alongside its unchanged controls.
Each local report records the plan, world rectangles, data and build digests.
Reuse its plan array for a later run, including any checks that failed.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir

if __package__:
    from . import blocks, samples
else:
    import blocks
    import samples


DEFAULT_FIELDS = (128, 192, 256)
BATCH = 8  # at most 16 full PPMs (195 MiB) on disk
FULL = (0, 0, blocks.WIDTH, blocks.HEIGHT)
# Allow only offline Vegas inputs. Omit live observations, home directories,
# credentials, private videos and saved state, even if present at the source.
INPUTS = """strip.png margins.png deuce.json bepis.txt
south.bin north.bin northcast.bin valley.bin west.bin summerlin.bin sun.bin
strip-ground.bin strip-roofs.bin north-lots.bin home-roofs.bin
region-day.bin region-night.bin ridge.bin season.bin basin.bin lots.bin
mountain-traffic.bin mountain-roads.bin mountain-streets.bin mountain-details.bin
mountain-infill.bin mountain-lamps.bin mountain-roofs.bin urban-night.bin
urban-join.bin city-ground.bin city-pavement.bin city-homes.bin city-traffic.bin
county-home.bin county-errands.bin district-traffic.bin district-visits.bin
neighborhood-places.bin neighborhood-trips.bin resident-homes.bin resident-passage.bin
roof-sun.bin canopy.bin i15sun.bin freeway-routes.bin freeway-interior.bin
opposite.bin mead.bin mead-colour.bin flamingo-wash.bin""".split()


def viewport(views, grids):
    """Cover every requested cell and the complete tone-review halo."""
    if len(views) <= BATCH:
        return FULL
    # Each changed 4×2 patch affects its immediate neighbours, which
    # in turn reference a second ring. Clip only at the screen edges.
    a, b, c, d = zip(*grids.values())
    left = max(0, (min(a) // 4 - 2) * 20)
    top = max(0, (min(b) // 2 - 2) * 14 - 1)
    width = min(blocks.WIDTH, ((max(c) - 1) // 4 + 3) * 20) - left
    height = min(blocks.HEIGHT, ((max(d) - 1) // 2 + 3) * 14 - 1) - top
    if 2 * len(views) * (width * height * 3 + 32) > (200 << 20):
        raise ValueError("use fewer retained cuts or split widely separated masks into separate scenarios")
    return left, top, width, height


def cases(plan, retained=False):
    """Validate all shots before starting either executable."""
    if not isinstance(plan, list) or not plan:
        raise ValueError("expected a nonempty JSON array")
    names = set()
    required = {"name", "ms", "pan", "offsets", "sites"}
    for item in plan:
        if (not isinstance(item, dict) or not required <= item.keys() or
                set(item) - required - {"quiet", "active", "moving", "fields"}):
            raise ValueError("check scenario keys against the example in replay.py")
        name = item["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("scenario names must be nonempty and unique")
        names.add(name)
        for key in ("pan", "offsets", "fields"):
            values = item.get(key, list(DEFAULT_FIELDS))
            if not isinstance(values, list) or not values or any(type(k) is not int for k in values):
                raise ValueError(f"{name} requires integer {key}")
        if len(item["pan"]) != 2 or type(item["ms"]) is not int:
            raise ValueError(f"{name} needs an integer ms and pan [x,y]")
        offsets = item["offsets"]
        if retained:
            steps = {b - a for a, b in zip(offsets, offsets[1:])}
            if not 2 <= len(offsets) <= 240 or len(steps) != 1 or not 1 <= min(steps) <= 1500:
                raise ValueError(f"{name} needs 2–240 retained frames at a fixed step of 1–1500 ms")
        if any(not 1577836800000 <= item["ms"] + v <= 4102444800000 for v in offsets):
            raise ValueError(f"{name} has a clock outside the projector range")
        fields = item.get("fields", DEFAULT_FIELDS)
        if not set(fields) <= set(blocks.FIELDS) or len(set(fields)) != len(fields):
            raise ValueError(f"{name} needs distinct fields chosen from {blocks.FIELDS}")
        masks = []
        for key in ("sites", "quiet", "active", "moving"):
            selected = item.get(key, [])
            if (not isinstance(selected, list) or
                    any(not isinstance(site, str) or site not in blocks.SITES for site in selected)):
                raise ValueError(f"{name} has invalid {key}")
            masks.extend(selected)
        if not masks or set(item.get("quiet", [])) & (set(item.get("active", [])) | set(item.get("moving", []))):
            raise ValueError(f"{name} needs compatible site controls")
        for field in fields:
            views = [blocks.View(item["ms"] + off, *item["pan"], field) for off in offsets]
            grids = {site: views[0].cells(blocks.SITES[site]) for site in masks}
            for site, grid in grids.items():
                if grid is None:
                    raise ValueError(f"{name} clips {site} at field {field}")
            if retained:
                viewport(views, grids)
            yield item, views, grids


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def stage(source, work):
    """Copy on write where possible. No shared writable inodes or output in source."""
    paths = [source / name for name in INPUTS if (source / name).is_file()]
    if not paths or any(path.is_symlink() for path in paths):
        raise ValueError("expected regular prepared Vegas files")
    # Leave the working reserve intact even on a volume without reflinks.
    reserve = (8 << 30) + (200 << 20) + sum(p.stat().st_size for p in paths)
    if shutil.disk_usage(work).free < reserve:
        raise ValueError("choose scratch space with 8 GiB available after staging")
    flag = "-c" if sys.platform == "darwin" else "--reflink=auto"
    subprocess.run(["cp", flag, *paths, work], check=True)
    h = hashlib.sha256()
    for path in paths:
        copy = work / path.name
        copy.chmod(0o400)
        h.update(f"{path.name} {digest(copy)}\n".encode())
    return {"sha256": h.hexdigest(), "layers": [p.name for p in paths]}


def render(binary, work, views, window=None):
    if window:
        first = views[0]
        args = (first.ms, first.x, first.y, len(views), views[1].ms - first.ms,
                *window, first.field)
        command = [binary, "--zoom-sequence", *map(str, args)]
    else:
        command = [binary, "--zoom-views"]
        for view in views:
            command.extend(map(str, (view.ms, view.x, view.y, view.field)))
    process = subprocess.run(command, cwd=work, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, encoding="utf-8")
    if process.returncode:
        raise ValueError(f"projector exited {process.returncode}\n{process.stdout[-600:]}")
    files = []
    for i, expected in enumerate(views):
        file = work / f"view-proof-{i}.ppm"
        if blocks.logged_view(process.stdout, file.name, (window or FULL)[2:]) != expected:
            raise ValueError(f"wrong UTC time, camera or field for {file.name}")
        files.append(file)
    return files


def read_frame(path, window):
    """Restore absolute row offsets only. All measured pixels come from the PPM."""
    if not window or window == FULL:
        return blocks.pixels(path)
    x, y, w, h = window
    patch = blocks.pixels(path, (w, h))
    data = bytearray(3 * blocks.WIDTH * blocks.HEIGHT)
    for j in range(h):
        index = ((y + j) * blocks.WIDTH + x) * 3
        data[index:index + w * 3] = patch[j * w * 3:(j + 1) * w * 3]
    return data


def pairs(before, after, work, views, window=None):
    batch = len(views) if window else BATCH
    for start in range(0, len(views), batch):
        chunk = views[start:start + batch]
        saved = [file.rename(work / ("before-" + file.name)) for file in render(before, work, chunk, window)]
        current = render(after, work, chunk, window)
        for first, second in zip(saved, current):
            pair = read_frame(first, window), read_frame(second, window)
            first.unlink()
            second.unlink()
            yield pair


def motion(samples):
    """Track thresholded footprints only across consecutive, same-direction cuts.

    Require three distinct successive centroids, progressive displacement by
    at least one cell, and both an entering and a leaving cell. A stationary
    pulse, one blink or a jump of more than 1.5 seconds cannot qualify.
    """
    track = []
    moving = steady = direction = 0
    last = None
    for ms, cells in samples:
        step = ms - last if last is not None else 0
        last = ms
        if not cells or not 0 < abs(step) <= 1500 or step * direction < 0:
            track.clear()
        direction = step
        if not cells:
            continue
        if track and cells == track[-1][0]:
            steady += 1
            continue
        x, y = (sum(axis) / len(cells) for axis in zip(*cells))
        track.append((cells, x, y))
        if len(track) == 3:
            (a, ax, ay), (_, bx, by), (c, cx, cy) = track
            if (a - c and c - a and (cx - ax) ** 2 + (cy - ay) ** 2 >= 1 and
                    (bx - ax) * (cx - bx) + (by - ay) * (cy - by) > 0):
                moving += 1
            track.pop(0)
    return dict(moving_triples=moving, same_footprint_pairs=steady)


def tone_deltas(rows):
    """Maximum absolute shifts at this site, including quiet and held cuts."""
    result = {}
    for name in ("mean_luma", "peak_luma", "rms_contrast", "vivid_pixels"):
        old, new = ([row[side][name] for row in rows] for side in ("before", "after"))
        result[name] = dict(paired=round(max(abs(a - b) for a, b in zip(old, new)), 3))
        # Input order is deliberate. Adjacent cuts can also exercise seeks.
        for key, seq in (("step_before", old), ("step_after", new)):
            result[name][key] = round(max((abs(a - b) for a, b in zip(seq, seq[1:])), default=0), 3)
    return result


def scenario(item, views, grids, frames):
    shots = []
    paths = {site: [] for site in grids}
    strokes = {site: [] for site in grids}
    for view in views:
        before, after = next(frames)
        values = {}
        patches = set()
        for site, grid in grids.items():
            footprint, ink = set(), set()
            values[site] = blocks.compare(before, after, grid, footprint, ink, patches)
            paths[site].append((view.ms, footprint))
            strokes[site].append((view.ms, ink))
        shots.append(dict(ms=view.ms, sites=values, tone=blocks.tone_review(before, after, patches)))
    summary, failures = {}, []
    for site, trace in paths.items():
        rows = [shot["sites"][site] for shot in shots]
        s = motion(trace)
        s["mixed"] = views[0].mixed(blocks.SITES[site])
        if s["mixed"]:
            a, b, c, d = grids[site]
            s["shares_cells_with"] = [other for other, (i, j, k, m) in grids.items()
                                       if other != site and i < c and a < k and j < d and b < m]
        s["raw_frames"] = sum(row["raw"] > 0 for row in rows)
        s["mean12_frames"] = sum(row["mean12"] > 0 for row in rows)
        s["glyph12_frames"] = sum(row["glyph12"] > 0 for row in rows)
        s["glyph_moving_triples"] = motion(strokes[site])["moving_triples"]
        s["max_tone_delta"] = tone_deltas(rows)
        summary[site] = s
        if site in item.get("quiet", []) and s["raw_frames"]:
            failures.append(f"{site} changed during a quiet control")
        if site in item.get("active", []) and not s["mean12_frames"]:
            failures.append(f"{site} stayed below threshold")
        if site in item.get("moving", []) and not s["moving_triples"]:
            failures.append(f"{site} lacks a moving footprint")
    tone = dict(reviewed=sum(s["tone"]["reviewed"] for s in shots),
                new_flags=sum(len(s["tone"]["new_flags"]) for s in shots),
                cleared_flags=sum(len(s["tone"]["cleared_flags"]) for s in shots))
    return dict(name=item["name"], pan=item["pan"], field=views[0].field,
                diagnostic_zoom=views[0].field not in blocks.STOPS, anchor_ms=item["ms"], tone=tone,
                summary=summary, failures=failures, frames=shots)


def outside(path, data):
    path = path.resolve()
    if path == data or data in path.parents or any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("keep scratch space and the local report outside Git and the source survey")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Replay fixed ASCII comparisons without touching the desktop.")
    for name in ("before", "after", "data"):
        parser.add_argument("--" + name, type=Path, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--plan", type=Path, help="local JSON list of explicit camera scenarios")
    source.add_argument("--preset", choices=samples.GROUPS, help="use dated samples at the regular cameras")
    parser.add_argument("--fields", type=int, nargs="+", choices=blocks.STOPS,
                        help="regular camera stops for a preset (default 128)")
    parser.add_argument("--scratch", type=Path)
    parser.add_argument("--retained", action="store_true", help="advance the same camera over 2–240 regular samples")
    parser.add_argument("--output", type=Path, help="new local JSON file, otherwise use stdout")
    args = parser.parse_args(argv)
    try:
        if args.plan:
            if args.fields:
                raise ValueError("set fields in the plan or use --fields with a preset")
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
        else:
            plan = samples.plan(args.preset, args.fields or [128])
        runs = list(cases(plan, args.retained))
        before, after = args.before.resolve(), args.after.resolve()
        data = args.data.resolve()
        if args.output and outside(args.output, data).exists():
            raise ValueError("choose a new report file")
        scratch = outside(args.scratch or Path(gettempdir()), data)
        with TemporaryDirectory(dir=scratch, prefix="vegas-cuts-") as tmp:
            work = Path(tmp)
            masks = {site: blocks.SITES[site] for _, _, grids in runs for site in grids}
            report = dict(before=digest(before), after=digest(after), survey=stage(data, work),
                          plan=plan, world_bounds_1x=masks,
                          retained=args.retained, method="Matched ASCII cells and spatial evidence only", results=[])
            # Independent cuts share cold starts. Never carry retained
            # terrain or damage across a scenario or field boundary.
            cuts = [view for _, views, _ in runs for view in views]
            frames = pairs(before, after, work, cuts)
            for item, views, grids in runs:
                window = None
                if args.retained:
                    window = viewport(views, grids)
                    frames = pairs(before, after, work, views, window)
                result = scenario(item, views, grids, frames)
                result["capture_xywh"] = window or FULL
                report["results"].append(result)
        payload = json.dumps(report, separators=(",", ":"))
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                print(payload, file=out)
        else:
            print(payload)
        failed = False
        for run in report["results"]:
            if run["tone"]["new_flags"]:
                print(run["name"], run["field"], "new tone flags for review",
                      run["tone"]["new_flags"], file=sys.stderr)
            for reason in run["failures"]:
                print(run["name"], run["field"], reason, file=sys.stderr)
                failed = True
        return int(failed)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
