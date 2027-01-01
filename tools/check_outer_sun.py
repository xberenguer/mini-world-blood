"""Emit --zoom-views arguments or compare two private final ASCII render directories."""

import argparse
from pathlib import Path
import subprocess


AFTERNOON = 1797890400000
MIDNIGHT = 1798790400000
SUNSET = (10226, -1974)
RANCH = (9960, 1390)
# The union of these fields contains all 46 BSN1 sections with a peak >= 10.
OVERVIEWS = (
    (-3584, -7232), (12288, -2624), (9728, 1984), (23488, -4160),
    (-15360, -3648), (-1024, -9792), (-2048, 6592), (9728, 6592),
    (-1536, -4160), (16384, -3136), (12800, -8256), (11776, -64),
    (2560, -6720), (-29696, 7616), (23488, -8256),
)


def views(broad):
    if broad:
        for point in OVERVIEWS:
            yield AFTERNOON, *point, 288, True
        return
    for n in (128, 129, 160, 192, 224, 255, 256, 320, 384, 448, 512, 656):
        yield AFTERNOON, *SUNSET, n, 128 < n < 512
    for n in (128, 224, 256, 320):
        yield AFTERNOON, *RANCH, n, n != 128
    for hour in (9, 11, 15, 17, 19, 21):
        yield AFTERNOON + (hour - 14) * 3600000, *SUNSET, 256, hour < 17
    for n in (128, 160, 224, 256, 320, 384):
        yield AFTERNOON, 0, 0, n, False
    yield MIDNIGHT, *RANCH, 256, False
    yield MIDNIGHT, *SUNSET, 224, False


def read_frame(folder, index):
    frame = folder / f"view-proof-{index}.ppm"
    if frame.exists():
        data = frame.read_bytes()
    else:
        data = subprocess.check_output(["zstd", "-dcq", "--", str(frame) + ".zst"])
    header = b"P6\n2560 1664\n255\n"
    if not data.startswith(header) or len(data) != len(header) + 2560 * 1664 * 3:
        raise ValueError(f"Invalid projector frame {frame}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--broad", action="store_true")
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BASE", "UPDATED"))
    args = parser.parse_args()
    errors = []
    count = 0
    for i, (ms, x, y, field, expect_change) in enumerate(views(args.broad)):
        if not args.compare:
            print(ms, x, y, field)
            continue
        base, updated = (read_frame(folder, i) for folder in args.compare)
        if (base != updated) != expect_change:
            errors.append(f"frame {i} at {ms}, pan ({x}, {y}), field {field}")
        count += 1
    if errors:
        raise SystemExit("Unexpected differences or missing changes in " + ", ".join(errors))
    if args.compare:
        print(f"Checked {count} final ASCII frame pairs")


if __name__ == "__main__":
    main()
