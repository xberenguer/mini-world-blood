"""Rehearse the seven original map sheets and verify plain road receivers."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from . import check_pavement as check, east_mask, inner_mask as m, lots

CAST = ("northcast.bin", 5716, "1b5d9b4160038afca32e282eadde7c2621b29d097f2385f28327408fede223b0")
CUTS = "b1a52c043d51f88c1d11b1d78468c74887e9df872da24cc52fe55bd257c91670"
VETTED = (54165504, "f0bf2f96ee15e0f90039706a8d77a6e35e4a7c50628a03ceb337436db324163e")
# Three ungraded brushes, each with the 13 possible texture offsets.
BRUSH = np.array(((136, 120, 115), (118, 102, 97), (120, 107, 104)), "i4")
GRAIN = np.repeat(BRUSH, 13, axis=0) + np.tile(np.arange(-6, 7), 3)[:, None]
DAY = np.vstack(([0, 0, 0], (GRAIN * 6 - [251, 234, 209]) // 5))
PACKED = DAY @ [65536, 256, 1]


def cuts():
    for i, (name, x, y, w, height) in enumerate(m.SHEETS):
        n = 4 if i < 2 else 1
        for j in range(n):
            stem = name.lower() + (str(j) if n > 1 else "")
            yield i, stem, x, y + height // n * j, w, height // n


def daylight(city, sheet, y, w, h):
    """BGR and BGRx exposures, including the two files with a second band."""
    source = ("summerlin", "west", "north", "north", "south", "valley", "valley")[sheet]
    n = 4 if sheet in (2, 3, 4) else 3
    skip = {3: 4224 * 1664, 5: 3200 * 1536}.get(sheet, 0)
    if sheet < 2:
        skip = (y - m.TOP) * w
    return np.memmap(city / (source + ".bin"), offset=32 + n * skip,
                     shape=(h, w, n), mode="r", dtype="u1")


def repairs(city):
    raw = np.memmap(city / "sun.bin", mode="r", dtype="u1")
    first = 32 + 2880 * 2432 * 2
    table = np.frombuffer(raw, "<u4", (len(raw) - 4 - first) // 4, first).reshape(-1, 3)
    offset = table[:, 0].astype("i4")
    return offset % 5760 - 867, offset // 5760 - 1664, table[:, 1], table[:, 2]


def clear_day(indices, day, correction, x, y, w, h):
    """Match solar_clear on sorted brush addresses and exact prior colors."""
    fixed = np.zeros(len(indices), bool)
    if not len(indices):
        return fixed
    px, py, old, new = correction
    subset = np.flatnonzero((px >= x) & (px < x + w) & (py >= y) & (py < y + h))
    address = (py[subset] - y) * w + px[subset] - x
    ids = np.minimum(len(indices) - 1, np.searchsorted(indices, address))
    apply = (indices[ids] == address) & (day[ids] == old[subset])
    day[ids[apply]] = new[subset[apply]] & 0xffffff
    fixed[ids[apply]] = True
    return fixed


def keep(brush, contact, ground, rgb, metadata):
    """Reject mixed road edges, zoning, foliage, lamps and non-road transport."""
    plain = ((brush & 63) != 0) & ((brush & 64) == 0)
    allowed = plain & ((contact & 191) == 1) & ground & (metadata == 0)
    return allowed, allowed & (PACKED[brush & 63] == rgb)


def filter_cuts(city, mask, tmp):
    foreground = np.memmap(mask, mode="r", dtype="u1", shape=(m.HEIGHT, m.WIDTH))
    sun = m.ground(city)
    patch = repairs(city)
    vetted = np.zeros_like(foreground, "u1")
    digest = hashlib.sha256()
    print("cut four_plain after_exclusions unmatched_day accepted restored")
    for i, name, x, y, w, h in cuts():
        u, v = x - m.LEFT, y - m.TOP
        tags = np.fromfile(tmp / (name + ".pave"), "u1").reshape(h, w)
        digest.update(tags)
        if np.any((tags & 63) > 39):
            raise ValueError("Unknown pavement brush")
        indices = np.flatnonzero(tags)
        b, a = np.divmod(indices, w)
        tag = tags[b, a]
        plate = daylight(city, i, y, w, h)
        rgb = plate[b, a, 2::-1].astype("i4") @ [65536, 256, 1]
        metadata = plate[b, a, 3] if plate.shape[2] == 4 else 0
        fixed = (clear_day(indices, rgb, patch, x, y, w, h) if i >= 2
                 else np.zeros(len(indices), bool))
        fg = foreground[v + b, u + a]
        allowed, safe = keep(tag, fg, sun[v + b, u + a], rgb, metadata)
        for left, top, right, bottom in check.RESERVED:
            blocked = (x + a >= left) & (x + a < right) & (y + b >= top) & (y + b < bottom)
            allowed &= ~blocked
            safe &= ~blocked
        # The old east mask predates the halo flag. Retain its faint
        # spill separately so coverage can be compared on every sheet.
        spill = ((fg & 64) != 0) | ((tag & 128) != 0)
        value = (tag & 63) | (fixed.astype("u1") << 6) | (spill.astype("u1") << 7)
        vetted[v + b[safe], u + a[safe]] = value[safe]
        print(name, len(indices), allowed.sum(), (allowed & ~safe).sum(),
              safe.sum(), (safe & fixed).sum())
    if digest.hexdigest() != CUTS:
        raise ValueError("Different supersample replay")
    vetted.tofile(tmp / "vetted.bin")
    lots.checked(tmp / "vetted.bin", *VETTED)


def negatives(city, mask, grid):
    """Probe bright and pale surfaces and exact color collisions off roads."""
    fg = np.memmap(mask, mode="r", dtype="u1", shape=(m.HEIGHT, m.WIDTH))
    paint = np.frombuffer(grid, "u1").reshape(fg.shape)
    palette = np.zeros(1 << 24, bool)
    palette[PACKED[1:]] = True
    totals = np.zeros(4, "i8")
    for i, _, x, y, w, h in cuts():
        u, v = x - m.LEFT, y - m.TOP
        plate = daylight(city, i, y, w, h)
        for row in range(0, h, 128):
            b, g, r = plate[row:row + 128, :, :3].astype("i4").transpose(2, 0, 1)
            at = np.s_[v + row:v + row + len(b), u:u + w]
            light = (r + 2 * g + b + 2) // 4
            off = (fg[at] & 1) == 0
            collision = palette[(r << 16) | (g << 8) | b]
            tests = (light >= 180, (light >= 136) & (light < 180) & (np.abs(r - b) <= 32),
                     (r - b >= 30) & (g <= r), off & collision)
            for j, sample in enumerate(tests):
                totals[j] += sample.sum()
                if np.any(paint[at][sample]):
                    raise ValueError("Reserved surface was classified")
    print("Unchanged bright, pale, warm, non-road palette matches", *totals)


def build(city, pbf, district, mask, output, blood="blood", controls=None):
    east_mask.private_output(output)
    lots.checked(pbf, *east_mask.PBF[1:])
    lots.checked(district, *m.DISTRICT)
    lots.checked(mask, *m.MASK)
    with tempfile.TemporaryDirectory(dir=output.resolve().parent) as path:
        tmp = Path(path)
        for name, size, digest in (*m.CITY, CAST, ("nevada-roofs.bin", *m.DISTRICT)):
            source = district if name == "nevada-roofs.bin" else city / name
            lots.checked(source, size, digest)
            shutil.copyfile(source, tmp / name)
            lots.checked(tmp / name, size, digest)
        runner = east_mask.compile_entry(tmp, blood, pbf, "pavementproof.main",
                                         ("pavement_main", "pavement_field", "pavement_light"))
        for name in ("summerlin", "west", "north", "south", "lower", "east"):
            subprocess.run([runner, name], cwd=tmp, check=True)
        filter_cuts(tmp, mask, tmp)
        if controls:
            grid = check.inspect(check.pins.read(controls, check.EDITION))
            negatives(tmp, mask, grid)
            (tmp / "controls.bin").write_bytes(grid)
            del grid
        mode = "--controls" if controls else "--exposures"
        subprocess.run([runner, mode], cwd=tmp, check=True)
        lots.checked(tmp / "loaded.bin", *check.SITES)
        os.link(tmp / "loaded.bin", output)
    print("Verified private pavement sites", *check.SITES)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("city", "pbf", "district", "mask", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--blood", default="blood")
    parser.add_argument("--controls", type=Path, metavar="VPM1")
    build(**vars(parser.parse_args()))
