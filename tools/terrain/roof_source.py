"""Fetch or verify the extra USDA NAIP windows for roof classification."""
import argparse
import hashlib
import os
from pathlib import Path

from . import east_naip, rim_source

INVENTORY = Path(__file__).with_name("roof_naip.txt")
MANIFEST = "58171bc948c9c609f8e088aba9cef7868faedb296e98680e2ec3a5cbec88ee8c"


def windows():
    raw = INVENTORY.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != MANIFEST:
        raise ValueError("Unregistered roof observations")
    seen = set()
    for line in raw.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        day, dm, raster, x, y, w, h, rgb, a, nir, b = line.split()
        key = tuple(map(int, (raster, x, y, w, h)))
        if (day not in rim_source.DATES or dm not in ("9", "18") or (dm, key) in seen or
                not 640000 <= key[1] <= 700000 or not 3970000 <= key[2] <= 4030000 or
                min(key[3:]) < 42 or max(key[3:]) > 2048):
            raise ValueError("Unexpected roof observation")
        seen.add((dm, key))
        pins = ((int(rgb), a), (int(nir), b))
        if any(not 0 < n <= 10 << 20 or len(bytes.fromhex(sha)) != 32 for n, sha in pins):
            raise ValueError("Invalid roof observation pin")
        yield int(dm), key, pins


def survey(east, rim, extra):
    """Visit the finer observations first. All files are checked offline."""
    for key, pins in east_naip.windows().items():
        yield east, 9, key, pins
    for key, pins in rim_source.windows().items():
        yield rim, 9, key, pins
    for dm, key, pins in windows():
        yield extra / str(dm), dm, key, pins


def fetch(folder):
    if folder.is_symlink() or folder.resolve().is_relative_to(east_naip.ROOT):
        raise ValueError("Use a private verification cache outside Git")
    count = 0
    for dm, key, pins in windows():
        sub = folder / str(dm)
        if sub.is_symlink():
            raise ValueError("Use a regular observation directory")
        sub.mkdir(exist_ok=True, parents=True)
        for color, pin in zip((True, False), pins):
            count += len(east_naip.read(sub, key, color, pin, fetch=True, step=dm / 10))
    print(f"{count:,} bytes verified for the roof study")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    fetch(parser.parse_args().folder)
