"""Fetch or validate the pinned original-city USDA NAIP analysis windows."""
import argparse
import os
from pathlib import Path

from . import rim_source

INVENTORY = Path(__file__).with_name("inner_naip.txt")
MANIFEST = "808f52580f9a6bec40e7e3a0a03dfc909358903b5808f2b7b0ff6c77f55dafa3"


def windows():
    return rim_source.read_windows(INVENTORY, MANIFEST)


def survey(folder):
    for key, pins in windows().items():
        yield folder, key, pins


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    rim_source.fetch_windows(parser.parse_args().folder, windows())
