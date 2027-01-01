"""Verify or prepare the local Pecos and Russell measurements. Offline by default."""

import argparse
from functools import partial
from pathlib import Path

import shapely as sh

from ..south_district import sources as src
from ..south_district.grid import SPACING
from . import turns

BLOCK = (2816, -512, 1216, 768)
WINDOWS = {
    f"p{i}{j}": (126216, 669060 + i * 1296, 3993330 + j * 1296, 2250, 2250)
    for i in range(3)
    for j in range(3)
}
LAS = "f088faff80264876eb2ba8ac16c47f379b2d9555b2ea89da60bb4fd938747e21"
PINS = dict(
    line.split()[::-1]
    for line in Path(__file__).with_name("sources.txt").read_text().splitlines()
    if line
)
verified = partial(src.verified, pins=PINS)


def prepare(folder, pbf, fetch=False):
    if folder.is_symlink() or folder.resolve().is_relative_to(src.ROOT):
        raise ValueError("Keep the survey outside the checkout")
    folder.mkdir(exist_ok=True, parents=True)
    src.roads(
        pbf,
        folder / "ways.json",
        zone=sh.box(669000, 3993250, 673100, 3997350),
        geo=(-115.14, 36.05, -115.06, 36.13),
        pins=PINS,
    )
    turns.circles(pbf, folder)
    cloud = src.Cloud(folder, fetch)
    cloud.verify(WINDOWS, {}, 1090, LAS)
    for name, spec in WINDOWS.items():
        for key in ("rgb", "nir"):
            url = src.naip_url(spec, key == "rgb", step=SPACING)
            src.obtain(folder / f"{name}-{key}.png", url, fetch, 14 << 20, pins=PINS)
        src.relief(cloud, name, folder / f"{name}-z.npy", spec=spec, pins=PINS)
        print(name, "verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("nevada", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    prepare(args.directory, args.nevada, args.fetch)
