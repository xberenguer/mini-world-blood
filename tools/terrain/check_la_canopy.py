"""Recheck the public street inventory against the two pinned LAC1 surveys.

This is an offline verifier. It emits aggregate counts only. Pass the public
survey directory and the unmodified May 3, 2026 ZIP linked in CANOPY.md.
"""

import argparse
import hashlib
from pathlib import Path
import re
import struct
import zipfile

from pyproj import Transformer

SHA = {
    "la-cover.bin": "1363095a59afa4181e988663d89b5b404c6ec37af64633971e9d19c43f15db54",
    "la-south-cover.bin": "d890e4a21955b2eefe741c4cc5a893252ae8964e5f8538a83b1004ec5f71c9d3",
    "inventory": "88ff41997fc6c1c21262ebd9cdc7a2e881d7a1975741f47d22f51428cbee32df",
}

# Lower and upper bounds in two-metre cells, data file, first sample.
ROWS = (
    (-1000, -1000, 1000, 125, 0, 0),
    (-1750, 125, 1000, 1000, 0, 2250000),
    (-1750, 1000, 250, 2125, 0, 4656250),
    (-2375, -2375, -375, -1000, 1, 0),
    (-2375, -1000, -1000, -375, 1, 2750000),
)


def checked(path, name):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise ValueError(f"Unexpected source {name}")
    return data


def tree(grids, x, y):
    for left, bottom, right, top, slot, start in ROWS:
        if left <= x < right and bottom <= y < top:
            at = start + (y - bottom) * (right - left) + x - left
            code = grids[slot][64 + at // 2] >> (4 * (at & 1)) & 15
            return code in (12, 13)
    return False


def site(grids, east, north):
    candidates = []
    x0, y0 = int(east // 2), int(north // 2)
    for x in range(x0 - 2, x0 + 3):
        for y in range(y0 - 2, y0 + 3):
            dist = (2 * x + 1 - east) ** 2 + (2 * y + 1 - north) ** 2
            if dist > 9 or not tree(grids, x, y):
                continue
            neighbors = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if sum(tree(grids, i, j) for i, j in neighbors) >= 2:
                candidates.append((dist, x, y))
    return min(candidates, default=None)


def records(archive):
    project = Transformer.from_crs(4326, 32611, always_xy=True)
    with zipfile.ZipFile(archive) as z, z.open("la_street_trees.shp") as shp, z.open("la_street_trees.dbf") as dbf:
        shp.read(100)
        count, header, stride = struct.unpack_from("<IHH", dbf.read(97), 4)
        if (count, header, stride) != (925735, 97, 99):
            raise ValueError("Inventory layout changed")
        for _ in range(count):
            lon, lat = struct.unpack_from("<2d", shp.read(28), 12)
            row = dbf.read(stride)
            if not (-118.296 <= lon < -118.216 and 34.008 <= lat < 34.095):
                continue
            name = row[19:].strip().upper()
            if row[0] != 32 or b"SITE" in name or b"STUMP" in name:
                continue
            x, y = project.transform(lon, lat)
            east, north = x - 385288, y - 3768814
            for index, (e, n) in enumerate(((0, 0), (-1500, 2250), (-2750, -2750))):
                if -2000 <= east - e < 2000 and -2000 <= north - n < 2000:
                    yield index, round(east, 3), round(north, 3), name == b"JACARANDA"
                    break


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("atlas", type=Path)
    args.add_argument("inventory", type=Path)
    options = args.parse_args()
    checked(options.inventory, "inventory")
    grids = [checked(options.atlas / key, key) for key in SHA if key.endswith(".bin")]
    totals = [0] * 3
    flowers = [0] * 3
    accepted = 0
    clusters = {}
    for index, east, north, jacaranda in records(options.inventory):
        totals[index] += 1
        if jacaranda:
            flowers[index] += 1
            match = site(grids, east, north)
            if match is None:
                continue
            accepted += 1
            dist, x, y = match
            key = x // 4, y // 4
            if key not in clusters or dist < clusters[key][0]:
                clusters[key] = (dist, x, y)
    if (totals, flowers, accepted) != ([9060, 8995, 11350], [410, 574, 619], 343):
        raise ValueError("District counts do not match")
    path = Path(__file__).resolve().parents[2] / "src/lajacarandas.blood"
    array = path.read_text().split("fn canopy_sites()", 1)[1].split("{", 1)[1].split("}", 1)[0]
    actual = [int(a) for a in re.findall(r"-?\d+", array.replace("i16", ""))]
    cells = sorted((y, x) for _, x, y in clusters.values())
    if len(cells) != 337 or actual != [value for y, x in cells for value in (x, y)]:
        raise ValueError("Bloom sites disagree with surveyed canopy")
    print(f"{sum(totals)} trees, {sum(flowers)} jacarandas, {accepted} matches, {len(cells)} clusters")


if __name__ == "__main__":
    main()
