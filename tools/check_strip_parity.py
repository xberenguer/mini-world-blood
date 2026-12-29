"""Offline registration checks for the Strip and Las Vegas Country Club.

    python3 -IB tools/check_strip_parity.py
    python3 -IB tools/check_strip_parity.py --maps SURVEY --maps DISTRICT --plates CITY
    python3 -IB tools/check_strip_parity.py --original strip-8k.jpg --web strip.bin.gz

The default check uses Python 3.11+ and the source tree. Each optional map
directory supplies north.bin and sun.bin. The optional City 1 check needs
strip.png, margins.png, PyGObject and GdkPixbuf 2.0. Only use artwork that
you are authorized to use. Nothing is downloaded, displayed or saved.
For a full geometry comparison with the pinned Nevada extract and pyosmium,
run OSMIUM_POOL_THREADS=1 python3 -IB tools/northgolf.py --check SURVEY.

For separate final-frame review, use pan (1190,38) for Grand Prix Plaza,
(1160,810) for Tropicana and (-228,-1289) for the Country Club. Repeat
in daylight and darkness, with a one-pixel pan and on the survey alone.
"""
import argparse
import gzip
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import northgolf as golf
from northgolf import require

ORIGINAL = "5ea98b10f2cb929f29b64e6ff26c3ab922b03823b8b10e3575b7f25b8bea18a1"
CITY = "7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3"
# Hash ordered (index, surface tags, original RGB, corrected RGB) records.
COURSE = "3437c63ead9ca2c62eab27d023c4e0fb2d1a798a32b084d3ff0807aa710f6c48"
CONTROLS = {
    "paddock": ((1228, 410, 1244, 460), 0x4a12eeeef1c882c1),
    "joinmap": ((1202, 810, 1232, 825), 0x4dca86f4f038dc64),
}


def sources():
    require(ORIGINAL in (ROOT / "web/illustration.sh").read_text(), "Original wallpaper pin")
    for name in ("web/illustration.sh", "web/edition.sh", "web/worker.js"):
        require(CITY in (ROOT / name).read_text(), f"City 1 pin in {name}")
    for name, (_, stamp) in CONTROLS.items():
        require(hex(stamp) in (ROOT / "src" / f"{name}.blood").read_text(), f"{name} registration")
    for name in ("src/plate.blood", "web/index.html"):
        text = (ROOT / name).read_text()
        for credit in ("Marcelo Eduardo Oliveira", "© Google", "© OpenStreetMap contributors", "ODbL"):
            require(credit in text, f"Missing {credit} credit in {name}")

    releases = {}
    for name in ("survey", "district"):
        manifest = (ROOT / "web/build" / f"{name}.sha256").read_text().splitlines()
        pins = {file: digest for digest, file in map(str.split, manifest)}
        require(pins["north.bin"] == golf.PINS["north.bin"], f"{name} north pin")
        releases[pins["sun.bin"]] = name
    require(releases.keys() == golf.SUNS.keys(), "Unexpected public sun release")

    code = (ROOT / "src/northgolf.blood").read_text()
    require(code.count(golf.START) == 1, "Missing or duplicate surface data")
    raw = "".join(re.findall(r'"([0-O]+)"', code.split(golf.START)[1]))
    tags = golf.decode(raw)
    require(len(tags) == 14621 and code.endswith(golf.body(golf.encode(tags))), "Surface spans")
    digest = hashlib.sha256()
    for k, mask in tags.items():
        before = golf.soil(k)
        after = golf.reference(k, mask, (before, 0, True))
        require(before != after, ("No surface change", golf.world(k)))
        digest.update(k.to_bytes(4, "little") + bytes([mask]))
        digest.update(before.to_bytes(3, "big") + after.to_bytes(3, "big"))
    require(digest.hexdigest() == COURSE, "Country Club material regression")
    print("Verified original and survey pins, credits and 14,621 surface changes")
    return releases, tags


def maps(root, releases, tags):
    digest = golf.check_maps(root)
    control = {golf.key(x, y) for x in range(800, 816) for y in range(-450, -434)}
    actual, restored = golf.corrected(root, control | tags.keys())
    require(golf.register(actual) == 0x70c4229795b80257, "Ground control after solar repairs")
    require(len(control & restored) == 6 and len(tags.keys() & restored) == 154, "Solar repair counts")
    for k in tags:
        require(actual[k] == (golf.soil(k), 0, True), ("Unexpected ground", golf.world(k)))
    print(f"Verified {releases[digest]} north and sun files, repairs, cover and ground")


def plates(root):
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf

    pair = hashlib.sha256()
    for name in ("strip.png", "margins.png"):
        file = str(root / name)
        info = GdkPixbuf.Pixbuf.get_file_info(file)
        require(info is not None and tuple(info[1:]) == (1280, 832), f"Unexpected {name} dimensions")
        image = GdkPixbuf.Pixbuf.new_from_file(file).add_alpha(False, 0, 0, 0)
        require(image.get_rowstride() == 5120, f"Unexpected {name} pitch")
        rgba = image.get_pixels()
        pair.update(rgba)
        if name == "strip.png":
            for label, ((left, top, right, bottom), expected) in CONTROLS.items():
                h = 14695981039346656037
                for y in range(top, bottom):
                    for x in range(left, right):
                        i = 4 * (1280*y + x)
                        h = ((h ^ int.from_bytes(rgba[i:i+3], "big")) * 1099511628211) & 0xffffffffffffffff
                require(h == expected, f"Unregistered {label} ground")
    require(pair.hexdigest() == CITY, "Unapproved City 1 pair")
    print("Verified decoded City 1 centre and margins and the roof and footer controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--maps", type=Path, action="append", default=[])
    parser.add_argument("--plates", type=Path)
    parser.add_argument("--original", type=Path, help="local City 1 desktop JPEG")
    parser.add_argument("--web", type=Path, help="local illustrated strip.bin.gz")
    args = parser.parse_args()
    releases, tags = sources()
    for root in args.maps:
        maps(root, releases, tags)
    if args.plates:
        plates(args.plates)
    if args.original:
        with args.original.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == ORIGINAL, "Unexpected JPEG")
        print("Verified original City 1 desktop JPEG")
    if args.web:
        size = 8 * 1280 * 832
        with gzip.open(args.web, "rb") as f:
            raw = f.read(size + 1)
        require(len(raw) == size and hashlib.sha256(raw).hexdigest() == CITY, "Unexpected web plate")
        print("Verified decoded web centre and margins")


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, ValueError) as error:
        raise SystemExit(str(error)) from None
