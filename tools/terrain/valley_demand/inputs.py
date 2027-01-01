"""Verify the input editions before assigning any retention rates."""

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"

# Public survey inputs are supplied separately from the program. Pins apply
# to the actual file bytes. No private ledgers or derived maps ship here.
PINS = {
    "ways": "f9623e44d76b1bc8a4e919fa6c57b8e1a1b6902ae75449753e34d0984a5cb410",
    "stations": "601c0bbb442fce36efc420d955bd07c7112cee5e1409e57ea892b50b258b4bda",
    "anchors": "29e80b9bfda2d16ce0540189012da123de5693cf4857a7e3f0913dd285f40260",
    "regional": "a3969a407e4d82201cac976267be327abf67502586ceb2d22cc4a4f5acf6a575",
    "city": "c58a0b2dabe903c5d7902e31c4eae015bbd77e199898969f2c71d3952bdcdc80",
    "mountain-traffic.bin": "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004",
    "city-traffic.bin": "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af",
    "district-traffic.bin": "3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2",
    "neighborhood-trips.bin": "d8f90904f804b0bcc31dd05a28275d9d83919b0ca60dbb239d9588130dda7907",
    "passages": "cbd6014af6a9b57354e56070612b9166ed21ed60e55087cc737812b000b0268c",
    "fragments": "6caebebf3efaf6f4d872665c52647e334de4dad6c781eb816a2ae41b8bf2c5b6",
    "ramps": "d3f3de7917157ad1fd05b376ee5f65a6632f6b49cf90ad09e0eb7cf2e503e596",
    "src/rimaccess.blood": "0a1d7b7b8c2c317c802de29dfeafc9a84c8e667f5d6ad37913db275e5b6fdf62",
    "src/anthem.blood": "4f6a848a72b0056c7c69874a7a6a6cc6085c0cb7b8d3db8eedd220c652b9e974",
    "src/rimpercent.blood": "d48f2adb0c41eb0c5c58dc8da1228274731e1c8c3320cecb36514a2f0d126d09",
    "freeway-interior.bin": "5fcb67d9983e29d24202d950702aa824480684de45917369d0528303a815af3a",
    "src/measuredsunset.blood": "7c313dbbf13593baefff2b82dabf24b0daa87913ca774bddd2f287252cdab24b",
}
SOURCES = (
    "ways",
    "passages",
    "fragments",
    "stations",
    "anchors",
    "ramps",
    "regional",
    "city",
)


def checked(files, name):
    path = files[name]
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != PINS[name]:
        raise ValueError(f"Unregistered {name} input ({digest})")
    return path


def inputs(args):
    paths = {name: getattr(args, name) for name in SOURCES}
    paths.update({name: args.packets / name for name in PINS if name.endswith(".bin")})
    paths.update({name: ROOT / name for name in PINS if name.startswith("src/")})
    return {name: checked(paths, name) for name in PINS}


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")
