"""Independently replay the original ground brushes before making VGM1."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from . import check_ground as check, east_mask, ground_land as land, inner_mask as m
from . import lots, pavement_mask as asphalt

SHAPE = (m.HEIGHT, m.WIDTH)
ZONES = (m.HEIGHT * m.WIDTH, "172b9a47fbefca828c335d9a9ac79dcad85b48d3df0a22ed46a3e3065983fe56")
CUTS = "baf6ac25a278b50c253b708ca489d501ec2e3085095314c9b71e5f14ce5f5157"


def survey_land(pbf, ranges, blocks):
    zones = land.land(pbf)
    land.protect(zones, check.pins.read(blocks, check.homes.EDITION), ranges)
    if hashlib.sha256(zones).hexdigest() != ZONES[1]:
        raise ValueError("Unexpected protected land")
    return zones


def filters(city, mask, zones, tmp):
    lots.checked(mask, *m.MASK)
    foreground = np.memmap(mask, mode="r", dtype="u1", shape=SHAPE)
    solar = m.ground(city)
    eligible = np.zeros(SHAPE, "u1")
    digest = hashlib.sha256()
    for i, name, x, y, width, height in asphalt.cuts():
        u, v = x - m.LEFT, y - m.TOP
        ix = np.s_[v:v + height, u:u + width]
        tags = np.fromfile(tmp / (name + ".earth"), "u1").reshape(height, width)
        digest.update(tags)
        if np.any(tags > 97):
            raise ValueError("Unregistered ground brush")
        plate = asphalt.daylight(city, i, y, width, height)
        ok = ((foreground[ix] & 191) == 0) & solar[ix] & ((zones[ix] & land.PROTECTED) == 0)
        if plate.shape[2] == 4:
            ok &= plate[:, :, 3] == 0
        eligible[ix] = np.where(ok, tags, 0)
        print(name, "plain, clear", np.count_nonzero(tags), np.count_nonzero(eligible[ix]))
    if digest.hexdigest() != CUTS:
        raise ValueError("Unexpected terrain replay")
    for l, t, r, b in check.RESERVED:
        eligible[t - m.TOP:b - m.TOP, l - m.LEFT:r - m.LEFT] = 0
    eligible.tofile(tmp / "eligible.bin")


def registered(tmp, zones):
    valid = np.fromfile(tmp / "verified.bin", "u1").reshape(SHAPE)
    if np.any(valid > 97):
        raise ValueError("Invalid ground tag")
    valid[(valid != 0) & ((zones & land.DEVELOPED) != 0)] |= 128
    return valid


def build(city, pbf, district, ranges, blocks, mask, output, blood="blood", controls=None):
    east_mask.private_output(output)
    zones = survey_land(pbf, ranges, blocks)
    with tempfile.TemporaryDirectory(dir=output.resolve().parent) as path:
        tmp = Path(path)
        for name, size, sha in (*m.CITY, asphalt.CAST):
            lots.checked(city / name, size, sha)
        lots.checked(district, *m.DISTRICT)
        # Release the compiler cache, survey extract and supersample tags
        # before opening a fresh private copy of the daylight plates.
        with tempfile.TemporaryDirectory(dir=tmp) as scratch:
            bake = Path(scratch)
            shutil.copyfile(district, bake / "nevada-roofs.bin")
            lots.checked(bake / "nevada-roofs.bin", *m.DISTRICT)
            runner = east_mask.compile_entry(bake, blood, pbf, "groundproof.main",
                                             ("ground_main", "ground_field", "ground_light"))
            for name in ("summerlin", "west", "north", "south", "lower", "east"):
                subprocess.run([runner, name], cwd=bake, check=True)
            filters(city, mask, zones, bake)
            os.link(runner, tmp / "extract")
            os.link(bake / "eligible.bin", tmp / "eligible.bin")
        for name, size, sha in (*m.CITY, asphalt.CAST):
            shutil.copyfile(city / name, tmp / name)
            lots.checked(tmp / name, size, sha)
        if controls:
            pack = check.pins.read(controls, check.EDITION)
            (tmp / "controls.bin").write_bytes(check.inspect(pack))
        subprocess.run([tmp / "extract", "--controls" if controls else "--plates"], cwd=tmp, check=True)
        valid = registered(tmp, zones)
        valid.tofile(tmp / "private.bin")
        lots.checked(tmp / "private.bin", *check.SITES)
        os.link(tmp / "private.bin", output)
    print("Verified private soil registration", *check.SITES)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("city", "pbf", "district", "ranges", "blocks", "mask", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--blood", default="blood")
    parser.add_argument("--controls", type=Path, metavar="VGM1")
    build(**vars(parser.parse_args()))
