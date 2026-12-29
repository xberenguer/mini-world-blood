"""Recreate the old east map's exclusion mask, privately and offline.

The extra Blood entry invokes the actual preparation functions. Neither
the application entry point nor any of the interactive paths is edited.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from .lots import checked


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PBF = ("nevada-latest.osm.pbf", 124670407,
       "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25")
MASK = ("east-mask.bin", 1536 * 3200,
        "87f11172501a2d25fc1870b6c32f88d890f69276368d8adae8e15f3d4983105a")


def private_output(path):
    if path.is_symlink() or path.exists() or path.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a new output file outside the checkout")


def compile_entry(tmp, blood, pbf, entry, sources):
    compiler = shutil.which(blood)
    if compiler is None:
        raise ValueError("Set --blood to the Blood compiler")
    src = tmp / "src"
    src.mkdir()
    # Same headless linking policy as tools/gallery.sh. Both entry
    # points coexist in different namespaces. Select only the requested entry.
    lines = (ROOT / "package.blood").read_text().splitlines(keepends=True)
    (tmp / "package.blood").write_text("".join(s for s in lines if "linux: Link" not in s))
    for path in (ROOT / "src").glob("*.blood"):
        shutil.copyfile(path, src / path.name)
    for name in sources:
        shutil.copyfile(HERE / (name + ".blood.in"), src / (name + ".blood"))
    runner = tmp / "extract"
    subprocess.run([Path(compiler).resolve(), "--db", tmp / "db", "build",
                    entry, "--release", "-o", runner], cwd=tmp, check=True)
    copy = tmp / PBF[0]
    shutil.copyfile(pbf, copy)
    checked(copy, *PBF[1:])
    return runner


def build(pbf, output, blood="blood", check=None):
    private_output(output)
    checked(pbf, *PBF[1:])
    with tempfile.TemporaryDirectory(dir=output.resolve().parent) as directory:
        tmp = Path(directory)
        runner = compile_entry(tmp, blood, pbf, "eastproof.main", ("east_mask", "east_main", "east_shadow"))
        subprocess.run([runner], cwd=tmp, check=True)
        target = tmp / MASK[0]
        checked(target, *MASK[1:])
        if check:
            from .east_blocks import CITY, EDITION
            source, candidate = check
            for path, name, pin in ((source, "sun.bin", CITY[1][1:]), (candidate, "blocks.bin", EDITION)):
                checked(path, *pin)
                shutil.copyfile(path, tmp / name)
                checked(tmp / name, *pin)
            subprocess.run([runner, "--shade"], cwd=tmp, check=True)
        os.link(target, output)
    print(MASK[1], MASK[2])


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--blood", default="blood")
    parser.add_argument("--check", nargs=2, type=Path, metavar=("SUN", "VLB1"))
    options = parser.parse_args()
    build(options.pbf, options.output, options.blood, options.check)
