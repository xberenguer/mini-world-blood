"""Stage the six reviewed numeric layers for a new site or native map directory.

Run outside the installation. The site only offers the new stops once every
compressed file and its decoded bytes have been checked in private staging.
"""
import argparse
import gzip
import os
from pathlib import Path
import subprocess
import tempfile

from export import SURVEY, copy_checked

VERSION = "20261228b"
TAG = "vegas-region-20261228"
BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/" + TAG
LOTS_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-outer-lots-20261228"
ARCHIVES = {
    "season.bin": (1281794, "d2cef0c05b73918ed13588d6485277bb59d6038e3fd0f5cdec67b8e623bf9999"),
    "mountain-roads.bin": (1081445, "98a3009eec55c4081423a8923b952abd48d21177c1f1f8a145de6b3df826f5ec"),
    "mountain-streets.bin": (812488, "6c3e0717eebc99585f624566025e6e04e14a7e48c6eac88716b20c9f34025840"),
    "ridge.bin": (238701002, "f07eac807442ee576f790f1b0379eef453cbc47abee6ec6b614ef4c17891518e"),
    "basin.bin": (188548392, "73cc8136c43cc315de73d525bd0f9bf4cb305623e4f5b18c0b78dcdc1fa2c925"),
    "lots.bin": (5516645, "fce3f008766b215be3c4b293247ae90109d186392496938e5401835e1c9a8988"),
}
CREDITS = """Regional elevation from USGS 3DEP.
          Land cover © ESA WorldCover project 2021, CC BY 4.0.
          Contains modified Copernicus Sentinel data (2024, 2026).
          Vegetation from NASA MOD13Q1.
          Additional footprints from <a href="https://github.com/microsoft/USBuildingFootprints" target="_blank" rel="noopener noreferrer">Microsoft</a> under <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noopener noreferrer">ODbL</a>.
          <a href="https://github.com/xberenguer/mini-world-blood/blob/main/docs/TERRAIN-BUILD.md" target="_blank" rel="noopener noreferrer">Map sources and changes</a>.<br>"""


def download(name, target, size):
    base = LOTS_BASE if name == "lots.bin" else BASE
    subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "5",
        "--retry", "3", "--connect-timeout", "30", "--max-time", "900",
        "--max-filesize", str(size), "--output", str(target), f"{base}/{name}.gz"
    ], check=True)


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path.name}")
    return path


def site_inputs(folder):
    inputs = []
    for name in ("north", "south", "west", "sun", "valley", "summerlin", "strip"):
        info = regular(folder / (name + ".bin.gz")).stat()
        inputs.append((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns))
    doc = regular(folder / "index.html").read_text()
    start = '<html lang="en" data-edition="city1"'
    credit = "<!-- region-credit -->"
    if doc.count(start + ">") != 1 or doc.count(credit) != 1 or "data-region=" in doc:
        raise ValueError("Stage a fresh illustrated city with regional support first")
    return inputs, doc.replace(start, start + f' data-region="{VERSION}"').replace(credit, CREDITS)


def stage(mode, folder, source=None):
    if mode not in ("site", "native") or not folder.is_dir() or folder.is_symlink():
        raise ValueError("Choose an existing non-linked directory")
    checkout = Path(__file__).resolve().parents[2]
    if folder.resolve().is_relative_to(checkout):
        raise ValueError("Keep public layers outside the checkout")
    if source is not None and (not source.is_dir() or source.is_symlink()):
        raise ValueError("Expected a directory of verified archives")
    site = mode == "site"
    snapshot = site_inputs(folder) if site else None
    names = [name + (".gz" if site else "") for name, _, _ in SURVEY]
    for name in names:
        if os.path.lexists(folder / name):
            raise ValueError(f"Will not overwrite {name}")
    with tempfile.TemporaryDirectory(dir=folder, prefix=".regional-") as tmp:
        scratch = Path(tmp)
        for name, raw_size, digest in SURVEY:
            size, pin = ARCHIVES[name]
            packed = scratch / (name + ".gz")
            if source is not None:
                src = regular(source / packed.name)
                with src.open("rb") as stream, packed.open("xb") as out:
                    copy_checked(stream, size, pin, out)
            else:
                download(name, packed, size)
                with regular(packed).open("rb") as stream:
                    copy_checked(stream, size, pin)
            with gzip.open(packed, "rb") as decoded:
                if site:
                    copy_checked(decoded, raw_size, digest)
                else:
                    with (scratch / name).open("xb") as out:
                        copy_checked(decoded, raw_size, digest, out)
                    packed.unlink()
            print(f"Verified {name} ({raw_size:,} bytes)", flush=True)
        if site:
            (scratch / "index.html").write_text(snapshot[1])
        # Exclusive links keep the previous city usable on errors and races.
        # Replace the entry point last, after the complete set is present.
        created = []
        try:
            for name in names:
                os.link(scratch / name, folder / name)
                created.append(name)
            if site:
                if site_inputs(folder) != snapshot:
                    raise ValueError("The city changed while staging the regional map")
                os.replace(scratch / "index.html", folder / "index.html")
        except (OSError, ValueError):
            for name in created:
                dest = folder / name
                try:
                    if not dest.is_symlink() and dest.samefile(scratch / name):
                        dest.unlink()
                except FileNotFoundError:
                    pass
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("site", "native"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--source", type=Path, help="offline directory with the six release archives")
    args = parser.parse_args()
    try:
        stage(args.mode, args.directory, args.source)
    except (OSError, EOFError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
