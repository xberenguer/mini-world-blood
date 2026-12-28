"""Stage six regional layers and optionally require both c-edition supplements.

Run outside the installation. The site only offers the new stops once every
compressed file and its decoded bytes have been checked in private staging.
"""
import argparse
import gzip
import os
import re
from pathlib import Path
import subprocess
import tempfile

from export import SUPPLEMENTS, SURVEY, asset, copy_checked

SUPPLEMENT_VERSION = "20261228c"
# Pin each optional transport independently from the uncompressed survey.
# Missing pins make only an explicit request for edition c fail.
SUPPLEMENT_ARCHIVES = {
    "mountain-traffic.bin": (4803734, "4b500e4ce24d7342ec8724668261c0f60019659f044c06979fe80931c2e6a177"),
    "mountain-lamps.bin": (30136, "6428a3829389358e7f6c875aa019cb069653665f4efbbfa3201b505d4d939ae4"),
}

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


def site_inputs(folder, *, supplements=False):
    if supplements:
        # The b viewer disables travel on an unknown edition. A cache key
        # cannot upgrade stale files. web/build.sh copies these verbatim.
        source = Path(__file__).resolve().parents[2] / "web"
        for name in ("view.js", "worker.js"):
            expected = regular(source / name).read_bytes()
            with regular(folder / name).open("rb") as current:
                if not expected or current.read(len(expected) + 1) != expected:
                    raise ValueError(f"Rebuild this site with the matching {name} before staging supplements")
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


def supplement_pins():
    for name, raw_size, _ in SUPPLEMENTS:
        pin = SUPPLEMENT_ARCHIVES.get(name)
        if not (isinstance(pin, tuple) and len(pin) == 2 and type(pin[0]) is int
                and 0 < pin[0] <= raw_size+65536 and isinstance(pin[1], str)
                and re.fullmatch("[0-9a-f]{64}", pin[1])):
            raise ValueError(f"Missing approved compressed pin for {name}")
    return {name: SUPPLEMENT_ARCHIVES[name] for name, _, _ in SUPPLEMENTS}


def supplement_page(doc, wire_size):
    marker = f'data-region="{VERSION}"'
    size = "<strong>436 MB</strong>"
    script = 'src="./view.js"'
    if any(doc.count(x) != 1 for x in (marker, size, script)):
        raise ValueError("Review the regional edition and consent text")
    mb = (wire_size + 999999) // 1000000
    return (doc.replace(marker, f'data-region="{SUPPLEMENT_VERSION}"')
            .replace(script, f'src="./view.js?v={SUPPLEMENT_VERSION}"')
            .replace(size, f"<strong>{mb} MB</strong>")
            .replace("Regional elevation from USGS 3DEP.",
                     "Modeled traffic uses OpenStreetMap roads and 2025 NDOT and FHWA counts. "
                     "Modeled lighting uses City of Las Vegas TEFO streetlight positions.<br>"
                     "Regional elevation from USGS 3DEP."))


def stage(mode, folder, source=None, *, supplements=False):
    if mode not in ("site", "native") or not folder.is_dir() or folder.is_symlink():
        raise ValueError("Choose an existing non-linked directory")
    checkout = Path(__file__).resolve().parents[2]
    if folder.resolve().is_relative_to(checkout):
        raise ValueError("Keep public layers outside the checkout")
    if source is not None and (not source.is_dir() or source.is_symlink()):
        raise ValueError("Expected a directory of verified archives")
    site = mode == "site"
    snapshot = site_inputs(folder, supplements=supplements) if site else None
    entries = list(SURVEY)
    pins = dict(ARCHIVES)
    page = snapshot[1] if site else None
    if supplements:
        entries.extend(SUPPLEMENTS)
        pins.update(supplement_pins())
        if site:
            page = supplement_page(page, sum(pins[name][0] for name, _, _ in entries))
    names = [asset(name, digest) + ".gz" if site else name for name, _, digest in entries]
    for name in names:
        if os.path.lexists(folder / name):
            raise ValueError(f"Will not overwrite {name}")
    with tempfile.TemporaryDirectory(dir=folder, prefix=".regional-") as tmp:
        scratch = Path(tmp)
        for name, raw_size, digest in entries:
            size, pin = pins[name]
            public = asset(name, digest)
            packed = scratch / (public + ".gz")
            if source is not None:
                src = regular(source / packed.name)
                with src.open("rb") as stream, packed.open("xb") as out:
                    copy_checked(stream, size, pin, out)
            else:
                download(public, packed, size)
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
            (scratch / "index.html").write_text(page)
        # Exclusive links keep the previous city usable on errors and races.
        # Replace the entry point last, after the complete set is present.
        created = []
        try:
            for name in names:
                os.link(scratch / name, folder / name)
                created.append(name)
            if site:
                if site_inputs(folder, supplements=supplements) != snapshot:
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
    parser.add_argument("--source", type=Path, help="offline directory with all requested release archives")
    parser.add_argument("--supplements", action="store_true",
                        help="require both pinned 20261228c files in addition to the six layers")
    args = parser.parse_args()
    try:
        stage(args.mode, args.directory, args.source, supplements=args.supplements)
    except (OSError, EOFError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
