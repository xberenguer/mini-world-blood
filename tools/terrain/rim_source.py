"""Fetch or check the frozen 2024 outer-valley NAIP observations."""
import argparse
import hashlib
import os
from pathlib import Path

from . import east_naip


INVENTORY = Path(__file__).with_name("rim_naip.txt")
MANIFEST = "ead8ff10bd565c8c2b0001fbeb022ccfd70e7e9745ae420483670947bd4b5302"
DATES = {"20240516", "20240519", "20240601"}


def windows():
    return read_windows(INVENTORY, MANIFEST)


def read_windows(inventory, manifest):
    lines = inventory.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(lines).hexdigest() != manifest:
        raise ValueError("Unexpected outer observation inventory")
    rows = {}
    for line in lines.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        date, raster, x, y, w, h, rgb, rsha, nir, nsha = line.split()
        key = tuple(map(int, (raster, x, y, w, h)))
        if (date not in DATES or key in rows or not 640000 <= key[1] <= 700000 or
                not 3970000 <= key[2] <= 4030000 or min(key[3:]) < 42 or max(key[3:]) > 2048):
            raise ValueError("Unexpected outer NAIP window")
        pins = ((int(rgb), rsha), (int(nir), nsha))
        if any(length <= 0 or length > 10 << 20 or len(bytes.fromhex(sha)) != 32 for length, sha in pins):
            raise ValueError("Invalid observation size or digest")
        rows[key] = pins
    return rows


def fetch(folder):
    fetch_windows(folder, windows())


def fetch_windows(folder, registry):
    if folder.is_symlink() or folder.resolve().is_relative_to(east_naip.ROOT):
        raise ValueError("Use a private verification cache outside Git")
    folder.mkdir(exist_ok=True, parents=True)
    count = 0
    for key, (rgb, nir) in registry.items():
        count += len(east_naip.read(folder, key, True, rgb, fetch=True))
        count += len(east_naip.read(folder, key, False, nir, fetch=True))
    print(f"{count:,} bytes verified in {len(registry)} dated USDA NAIP windows")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    fetch(parser.parse_args().folder)
