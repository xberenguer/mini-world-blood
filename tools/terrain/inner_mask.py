"""Rebuild a private one-byte foreground mask for the seven original sheets."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from . import east_blocks, east_mask, lots

SHEETS = (
    ("Summerlin", -6243, -1664, 2688, 4864),
    ("West", -3555, -1664, 2688, 4864),
    ("North", -867, -1664, 4224, 1664),
    ("NW", -867, 0, 768, 1536),
    ("South", -99, 0, 3456, 1536),
    ("Lower", -867, 1536, 5760, 1664),
    ("East", 3357, -1664, 1536, 3200),
)
LEFT, TOP, WIDTH, HEIGHT = -6243, -1664, 11136, 4864
MASK = (WIDTH * HEIGHT, "bb227020e508a1fccbd27a31f42f5c0dc44b689918eff77fb39171f223e3f09c")
SHADE = (WIDTH * HEIGHT, "adcee136bbffa904639a1348e83662fe185d763e667b32746c669b12404f2d47")
DISTRICT = (225904, "5c5964f30ebbac5e54629cec2a4426628f57ea621262c372738d34bcc7289859")
CITY = (
    ("summerlin.bin", 84983844, "ddfe58b15faf50245709c74b61d682bdafbf5581c74bd25979912b56e64c0dd2"),
    ("west.bin", 84983844, "0b57c9ec2fb04d42336bc70f743277a96ddefe65d3aaa2dc0ce4405ae96411bc"),
    ("north.bin", 65667108, "b18a7acfe57b28807954fe38f70a2de6f34a3729fff81b392aefd9f1adb01d6d"),
    ("south.bin", 42467360, "9b732abd8b2ec3b7478ab7d02cde45d8cf5e1b12ca8a2a3c87f9bebc9e9a44a2"),
    *east_blocks.CITY,
)


def ground(city):
    """SUN1 and both MWLW plates expose four clear bits per two-byte tile."""
    clear = np.empty((HEIGHT, WIDTH), dtype=bool)
    for i, (name, origin, width) in enumerate((("summerlin", LEFT, 2688),
                                               ("west", -3555, 2688), ("sun", -867, 5760))):
        start = 33 + (6 * 2688 * HEIGHT if i < 2 else 0)
        raw = np.memmap(city / (name + ".bin"), mode="r", dtype="u1")
        bits = raw[start:start + width * HEIGHT // 2:2].reshape(HEIGHT // 2, width // 2)
        x = origin - LEFT
        for j in range(4):
            clear[j // 2::2, x + j % 2:x + width:2] = bits & (1 << j)
    return clear


def join(tmp, shade=False):
    """Place each interior once. Both western sheets use four vertical cuts."""
    out = np.full((HEIGHT, WIDTH), 255, "u1")
    for name, left, top, width, height in SHEETS:
        stem = name.lower()
        if name == "East":
            parts = [tmp / east_mask.MASK[0]]
            if not shade:
                lots.checked(parts[0], *east_mask.MASK[1:])
        elif name in ("Summerlin", "West"):
            parts = [tmp / f"{stem}{i}.mask" for i in range(4)]
        else:
            parts = [tmp / f"{stem}.mask"]
        x = left - LEFT
        h = height // len(parts)
        for i, path in enumerate(parts):
            if path.is_symlink() or not path.is_file() or path.stat().st_size != width * h:
                raise ValueError(f"Incomplete foreground cut {name} {i}")
            y = top - TOP + h * i
            out[y:y + h, x:x + width] = np.fromfile(path, "u1").reshape(h, width)
    return out


def build(pbf, district, output, blood="blood", seam=None, shade=False):
    if shade and seam:
        raise ValueError("Seam checks require the full foreground")
    expected = SHADE if shade else MASK
    east_mask.private_output(output)
    lots.checked(pbf, *east_mask.PBF[1:])
    lots.checked(district, *DISTRICT)
    with tempfile.TemporaryDirectory(dir=output.resolve().parent) as directory:
        tmp = Path(directory)
        runner = east_mask.compile_entry(tmp, blood, pbf, "innerproof.main",
                                         ("inner_main", "inner_mask", "inner_shadow", "east_mask"))
        extra = tmp / "nevada-roofs.bin"
        shutil.copyfile(district, extra)
        lots.checked(extra, *DISTRICT)
        for name in ("summerlin", "west", "lower", "north", "south", "east"):
            command = [runner, name, "--shade"] if shade else [runner, name]
            subprocess.run(command, cwd=tmp, check=True)
        combined = tmp / "combined.mask"
        join(tmp, shade).tofile(combined)
        lots.checked(combined, *expected)
        if seam:
            sun, first = seam
            for source, name, pin in ((sun, "sun.bin", CITY[-1][1:]),
                                      (first, "blocks.bin", east_blocks.EDITION)):
                lots.checked(source, *pin)
                shutil.copyfile(source, tmp / name)
                lots.checked(tmp / name, *pin)
            subprocess.run([runner, "--seam"], cwd=tmp, check=True)
        os.link(combined, output)
    print(*expected)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("pbf", "district", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--blood", default="blood")
    parser.add_argument("--seam", type=Path, nargs=2, metavar=("SUN", "EAST_V1"))
    parser.add_argument("--shade", action="store_true",
                        help="Measure only single-pass shade over bare ground")
    build(**vars(parser.parse_args()))
