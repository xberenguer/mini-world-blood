#!/usr/bin/env python3
"""Offline renderer check for xberenguer/mini-world-blood (issue 1).
From the repo root run python3 tools/vegas_check.py with Blood 0.0.22.
Optional --rgb FILE takes the exact 1479x832 RGB8 pixels of the registered Strip.
See DEVELOPMENT.md for preparing that input from your own artwork.
No downloads, window, settings, or writes to the checkout. Test scaffolding only.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

# The source mixes pure declarations with the Linux
# host in these files. Select whole declarations in a throwaway package.
# Anchors deliberately fail on layout changes rather than changing the repo.
OMIT = {"back", "main", "viewproof", "tripproof", "pacing", "review", "onepic", "texring", "sweep", "mac", "macimage", "macwindow", "macmenu",
        "macfeed", "macfeedtests", "macreports", "macstartup", "macanchor"}
REMOVE = {
    # Keep the shared road edition and registration check for I-11.
    "valleyload": [("fn ridge_load(", None)],
    "tourcheck": [("fn tour_check(", "priv fn ridge_route(")],
    "statusbar": [("fn mount_city(", "test ")],
    "maccheck": [("const MAC_CHECK_LEVEL:", None)],
    "camera": [("extern service Film", "fn edge_side("),
               ("fn panorama(", "fn panel("), ("fn footage(", "test ")],
    "controls": [("extern service Edge", "fn message("),
                 ("@target(", "struct Pan "), ("fn handle_border(", 'test "Lateral nudges and cardinal steps')],
    "history": [("extern service Diary", "@derive(")],
    "living": [("fn run_city(", "fn draw_view("), ("fn city_check(", None)],
    "margins": [("fn prepare_margins(", "fn shade_margins(")],
    "plate": [("extern service Plate", "fn proof_time("), ("fn la_photo_linux(", None)],
    "shift": [("@target(", "@derive("), ("fn dial_inode(", "fn motion_time(")],
    "stream": [("extern service Gst", "fn source_width("), ("fn stream_open(", None)],
    "tiles": [("fn mount_tiles(", "test ")],
    "time": [("fn vegas_now(", "@derive(")],
    "updates": [("extern service Routes", "struct Observations "), ("fn close_observations(", None)],
    "weather": [("extern service Weather", "@derive("),
                ("fn stop_weather(", "fn report_text("),
                ("fn weather_tick(", 'test "Weather expires')],
}


def assemble(repo, work):
    src = work / "src"
    src.mkdir()
    (work / "package.blood").write_text('Package {\n    name: "projector"\n    entry: "projector.main"\n}\n')
    files = sorted((repo / "src").glob("*.blood"))
    missing = (OMIT | REMOVE.keys()) - {path.stem for path in files}
    if missing:
        raise SystemExit(f"Review the host module list. Missing {sorted(missing)}.")
    for path in files:
        if path.stem in OMIT:
            continue
        text = path.read_text(encoding="utf-8")
        for start, stop in REMOVE.get(path.stem, []):
            try:
                a = text.index("\n" + start) + 1
                b = text.index("\n" + stop, a) + 1 if stop else len(text)
            except ValueError:
                raise SystemExit(f"Review {path.name} for a source change near {start!r} or {stop!r}.")
            text = text[:a] + text[b:]
        if "extern service " in text or "@c_fn(" in text:
            raise SystemExit(f"Review remaining native hooks in {path.name}.")
        (src / path.name).write_text(text, encoding="utf-8")
    shutil.copyfile(repo / "tools" / "offline.blood.in", src / "main.blood")


def test_pattern():
    # A repeatable, opaque RGB ramp with independent rows and sharp edges.
    period = bytes(range(256)) + bytes(range(170, 5, -3))
    return (period * (3691584 // len(period) + 1))[:3691584]

# Reference frames from 5e7042c, reproduced on macOS and Linux.
# The registered input stays local. Only the output checksums are public.
SYNTHETIC = {
    "--show-proof": "5a0e348eb9c3404a920a8316b8dd4a4d894c4f640ee353781c7d94fb664f2f00",
    "--nye-proof": "8c6bf4843c931388455773d5f25b8b95519a86c5ab48fca3577938f00fe7eb16",
}
CITY = {
    "--show-proof": "1e103624e360f98c20aa0438526d551671946d22ae4d7952de0bc2cd60ef4fab",
    "--nye-proof": "470e14d3fdd8afac83edae19f28747b41f54e1697988985779e3f241a060d68c",
}
RGB = "887085f2748ee4a02fa30f6504d4e1772d7885676c51962d15c229c54995ca33"


def check_frames(work, label, plate, reference):
    (work / "strip.rgb").write_bytes(plate)
    subprocess.run([str(work / "render"), "--motion"], cwd=work, check=True, timeout=60)
    for flag, expected in reference.items():
        image = work / "proof.ppm"
        if image.exists():
            image.unlink()
        subprocess.run([str(work / "render"), flag], cwd=work, check=True, timeout=60)
        actual = hashlib.sha256(image.read_bytes()).hexdigest()
        print(f"{label} {flag}  {actual}", flush=True)
        if actual != expected:
            raise SystemExit(f"Frame differs from the Linux reference {expected}. Check the commit and input.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rgb", type=Path, help="Also compare your own prepared City 1 RGB8 input.")
    args = parser.parse_args()
    repo = Path.cwd()
    if not (repo / "src" / "living.blood").is_file():
        raise SystemExit("Run from the root of mini-world-blood.")
    if args.rgb:
        if not args.rgb.is_file() or args.rgb.stat().st_size != 3691584:
            raise SystemExit("Expected 1479 × 832 raw RGB8 pixels.")
        city = args.rgb.read_bytes()
        if hashlib.sha256(city).hexdigest() != RGB:
            raise SystemExit("The input pixels differ from the City 1 reference. Check the crop and resampling.")
    compiler = shutil.which("blood")
    if not compiler:
        raise SystemExit("Blood 0.0.22 is required on PATH.")
    compiler = str(Path(compiler).absolute())
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="vegas-check-") as folder:
        root = Path(folder).resolve()
        work = root / "app"
        work.mkdir()
        assemble(repo, work)
        cmd = [compiler, "--db", str(root / "store"), "--all-errors"]
        subprocess.run([compiler, "--version"], cwd=work, check=True)
        subprocess.run(cmd + ["test", "--release"], cwd=work, check=True)
        subprocess.run(cmd + ["build", "--release", "-o", "render"], cwd=work, check=True)
        check_frames(work, "Pattern", test_pattern(), SYNTHETIC)
        if args.rgb:
            check_frames(work, "City 1", city, CITY)
        print("Offline checks passed. Window, input, live feeds and frame rate require separate tests.")

if __name__ == "__main__":
    main()
