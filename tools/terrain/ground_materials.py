"""Build VGM1 from registered 0.9 m observations and 10 m open ground."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np

from . import check_ground as check, east_mask, ground_tones as tones, inner_mask as m, lots

RELIEF = (352548900, "c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2")
RGB = np.array([
    (0, 0, 0), (77, 86, 57), (97, 106, 73), (121, 123, 119), (155, 154, 147), (192, 194, 185),
    (149, 134, 115), (172, 158, 137), (196, 182, 160), (216, 201, 176), (229, 217, 194),
    (167, 128, 101), (189, 159, 125), (205, 178, 142), (222, 196, 159), (229, 208, 173)
], "i2")
SHAPE = (m.HEIGHT, m.WIDTH)


def read_grid(path, pin):
    lots.checked(path, *pin)
    return np.memmap(path, mode="r", dtype="u1", shape=SHAPE)


def encode(grid):
    """World-sorted rows. Each u32 run holds x, tone, strength, width minus one."""
    if grid.shape != SHAPE or grid.dtype != np.uint8:
        raise ValueError("Incorrect ground grid")
    index = np.flatnonzero(grid).astype("i4")
    code = grid.ravel()[index]
    if not len(index) or np.any((code < 16) | (code >= 64) | ((code & 15) == 0)):
        raise ValueError("Invalid ground tone or weight")
    split = (np.diff(index) != 1) | (np.diff(code) != 0) | (index[1:] % m.WIDTH == 0)
    first = np.flatnonzero(np.r_[True, split]).astype("i4")
    width = np.diff(first, append=len(index))
    if np.any(width > 4096):
        count = (width + 4095) // 4096
        owner = np.repeat(np.arange(len(first)), count)
        offset = np.arange(len(owner)) - (np.cumsum(count) - count)[owner]
        first = first[owner] + offset * 4096
        width = np.diff(first, append=len(index))
    y, x = np.divmod(index[first], m.WIDTH)
    rows = np.bincount(y, minlength=m.HEIGHT)
    runs = x.astype("u4") | (code[first].astype("u4") << 14) | ((width.astype("u4") - 1) << 20)
    strengths = np.bincount(code >> 4, minlength=4)[1:]
    header = check.HEADER.pack(*check.PREFIX, len(first), len(index), np.count_nonzero(rows),
                               *strengths, 0)
    directory = np.r_[0, np.cumsum(rows)].astype("<u4")
    return header + directory.tobytes() + runs.astype("<u4").tobytes()


def blend(day, code, palette):
    """Same integer rounding as the shared twilight mix at three strengths."""
    power = (code.astype("i2") >> 4)[:, None]
    return (power * palette[code & 15] + (4 - power) * day + 2) // 4


def medians(study, grid):
    """Unshaded per-channel medians over accepted locations with a fine reading."""
    use = study.visits > 0
    observed = study.rgb[use]
    codes = grid.ravel()[study.index[use]] & 15
    palette = np.zeros((16, 3), "i2")
    for i in range(1, 16):
        values = observed[codes == i]
        if not len(values):
            raise ValueError("Missing ground calibration")
        palette[i] = np.rint(np.median(values, axis=0))
    return palette


def windows():
    return (*m.SHEETS, ("camera East", 3613, 704, 1280, 832),
            ("camera Bossa", -5759, -684, 1280, 832))


def area(region):
    name, x, y, w, h = region
    return np.s_[y - m.TOP:y - m.TOP + h, x - m.LEFT:x - m.LEFT + w]


def inside(region, index):
    _, l, t, w, h = region
    v, u = np.divmod(index, m.WIDTH)
    return ((u >= l - m.LEFT) & (u < l - m.LEFT + w) &
            (v >= t - m.TOP) & (v < t - m.TOP + h))


def compare(label, index, prediction, observation, before, after, rgb):
    """State both denominators. Repeated tiles also inform the abstention rule."""
    print(label, "joint, equal, final joint, mean absolute RGB error before and after")
    joint = (prediction > 0) & (observation > 0)
    for region in (("all", m.LEFT, m.TOP, m.WIDTH, m.HEIGHT), *windows()):
        ok = joint & inside(region, index)
        painted = ok & (after != 0)
        counts = ok.sum(), np.sum(ok & (prediction == observation)), painted.sum()
        if not np.any(painted):
            print(region[0], *counts, "-", "-")
            continue
        day = tones.DAY[before[painted] & 127]
        final = blend(day, after[painted], RGB)
        print(region[0], *counts, *(round(np.abs(sample - rgb[painted]).mean(), 3)
                                   for sample in (day, final)))


def seams(sites, study, broad, grid):
    """Cross every horizontal and vertical boundary of the aligned window union."""
    aligned = np.zeros(sites.shape, bool)
    aligned.ravel()[study.index[study.visits > 0]] = True
    eligible = sites != 0
    count = direct = jump = peak = 0
    for a, b in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        edge = (aligned[a] != aligned[b]) & eligible[a] & eligible[b]
        count += np.count_nonzero(edge)
        deltas = []
        for ix in (a, b):
            day = tones.DAY[sites[ix][edge] & 127]
            code = grid[ix][edge]
            direct += np.count_nonzero((code != 0) & (broad[ix][edge] == 0))
            deltas.append(blend(day, code, RGB) - day)
        difference = np.abs(deltas[0] - deltas[1]).max(axis=1)
        jump += int(difference.sum())
        peak = max(peak, int(difference.max(initial=0)))
    if direct:
        raise ValueError("A direct reading crosses an image boundary")
    print("Window boundaries, direct readings, mean and peak channel step",
          count, direct, round(jump / max(count, 1), 3), peak)


def report(sites, study, broad, grid):
    print("Scope, plain, aligned, direct, broad")
    for region in windows():
        key = area(region)
        covered = inside(region, study.index) & (study.visits > 0)
        wide = np.count_nonzero((grid[key] != 0) & (broad[key] != 0))
        print(region[0], np.count_nonzero(sites[key]), covered.sum(),
              np.count_nonzero(grid[key]) - wide, wide)
    print("Direct and wide", np.count_nonzero((grid != 0) & (broad == 0)),
          np.count_nonzero((grid != 0) & (broad != 0)))
    print("Tone histogram", *np.bincount(grid.ravel() & 15, minlength=16)[1:])
    ids, control, rgb = study.held
    index = study.index[ids]
    print("Withheld positions, assigned", len(ids), np.count_nonzero(grid.ravel()[index]))
    compare("Withheld window", index, grid.ravel()[index] & 15, control,
            sites.ravel()[index], grid.ravel()[index], rgb)
    ids, first, other, rgb = (np.concatenate(values) for values in zip(*study.repeats))
    index = study.index[ids]
    compare("Repeat before consensus", index, first, other, sites.ravel()[index],
            grid.ravel()[index], rgb)
    ids = np.flatnonzero((study.visits > 0) & (broad.ravel()[study.index] != 0))
    index = study.index[ids]
    compare("Coarse versus fine", index, broad.ravel()[index] & 15, study.tone[ids],
            sites.ravel()[index], grid.ravel()[index], study.rgb[ids])
    seams(sites, study, broad, grid)


def build(sites, road_sites, ridge, photos, output):
    east_mask.private_output(output)
    ground = read_grid(sites, check.SITES)
    roads = read_grid(road_sites, check.roads.SITES)
    lots.checked(ridge, *RELIEF)
    relief = np.memmap(ridge, mode="r", dtype="<u2").reshape(-1, 2)[:, 1]
    study = tones.survey(ground, roads, relief, photos)
    wide = tones.broad(ground, relief)
    grid = study.combine(wide)
    if not np.array_equal(medians(study, grid), RGB):
        raise ValueError("Unexpected measured palette")
    report(ground, study, wide, grid)
    raw = encode(grid)
    if (len(raw), hashlib.sha256(raw).hexdigest()) != check.EDITION:
        raise ValueError("Unexpected VGM1 data")
    if check.inspect(raw, ground.ravel()) != grid.tobytes():
        raise ValueError("Ground runs changed the source assignment")
    with output.open("xb") as stream:
        stream.write(raw)
    print("Verified VGM1", *check.EDITION)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("sites", "road_sites", "ridge", "photos", "output"):
        parser.add_argument(key, type=Path)
    build(**vars(parser.parse_args()))
