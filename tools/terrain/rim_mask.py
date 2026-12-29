"""Recreate private hard-foreground masks for all four outer districts."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np

from .east_mask import PBF, checked, compile_entry, private_output


# The 4 x 4 survey cuts touched by any proposal before the detail test.
SECTORS = (
    205, 206, 207, 208, 209, 210, 212, 216, 217, 222, 236, 237, 238, 239, 240,
    242, 243, 246, 249, 250, 254, 255, 265, 266, 267, 268, 269, 270, 271, 272,
    273, 274, 275, 277, 278, 280, 281, 282, 286, 287, 296, 297, 298, 299, 300,
    311, 312, 313, 314, 315, 316, 317, 330, 331, 332, 344, 346, 347, 363, 364,
    375, 376, 377, 407, 408, 431, 432, 433, 434, 436, 437, 438, 439, 440, 441,
    442, 463, 465, 466, 467, 468, 469, 470, 472, 473, 474,
)
MASK = (90177536, "23ca36b29861c71a0438c9a9e219d4d0c1d3efae5622c55426697da7b7d0c207")


def sample(data, x, y):
    """Index the registered sector order, refusing any unsurveyed tap."""
    if np.any((x < 0) | (x >= 32768) | (y < 0) | (y >= 21504)):
        raise ValueError("Sample outside outer study")
    lookup = np.full(672, -1, dtype="i4")
    lookup[list(SECTORS)] = np.arange(len(SECTORS))
    ids = lookup[y // 1024 * 32 + x // 1024]
    if np.any(ids < 0):
        raise ValueError("Missing foreground survey")
    return data[ids, y % 1024, x % 1024]


def build(pbf, output, blood="blood"):
    private_output(output)
    checked(pbf, *PBF[1:])
    with tempfile.TemporaryDirectory(dir=output.resolve().parent) as directory:
        tmp = Path(directory)
        runner = compile_entry(tmp, blood, pbf, "outerproof.main", ("rim_mask", "rim_main"))
        subprocess.run([runner, *map(str, SECTORS)], cwd=tmp, check=True)
        target = tmp / "rim-mask.bin"
        with target.open("xb") as dst:
            for n in SECTORS:
                part = tmp / f"outer-{n}.mask"
                if part.is_symlink() or not part.is_file() or part.stat().st_size != 1 << 20:
                    raise ValueError("Expected one complete private sector")
                dst.write(part.read_bytes())
        checked(target, *MASK)
        os.link(target, output)
    print(*MASK)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--blood", default="blood")
    build(**vars(parser.parse_args()))
