"""Compare recorded brightness with vegetation departures in a pinned MJM1.

This is an offline calibration check. It uses grade to keep observations
with full brightness support separate from the steep sites under study.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter

import pack_mojave_material as mjm


def counts(words, elevation):
    """Count tree and shrub samples by grade band, greenness and brightness."""
    table = np.zeros((3, 16, 32), dtype="i8")
    for start in range(0, len(words), 64):
        stop = min(start + 64, len(words))
        # The packer takes a centred grade and then a 3 by 3 maximum.
        lo, hi = max(0, start - 2), min(len(words), stop + 2)
        z = elevation(np.arange(lo, hi))
        grade = maximum_filter(np.hypot(*np.gradient(z, 50.)), 3)[start-lo:stop-lo]
        band = (grade > .06).astype("i4") + (grade >= .22)
        samples = words[start:stop]
        valid = (samples & 15) <= 1
        green = (samples >> 7) & 15
        bright = samples >> 11
        index = (band * 16 + green) * 32 + bright
        table += np.bincount(index[valid], minlength=table.size).reshape(table.shape)
    return table


def report(table):
    green = np.arange(-8, 8)[:, None]
    light = 2 * np.arange(-16, 16)[None, :]
    prediction = np.where(green > 1, -4 * (green-1), np.maximum(0, -green-1))
    eligible = np.abs(green) > 1
    for label, group in zip(("full", "taper", "suppressed"), table):
        selected = group * eligible
        print(label, "eligible sites", int(selected.sum()))
        if label == "suppressed" or not selected.sum():
            continue
        for sign, mask in (("greener", green > 1), ("less green", green < -1)):
            total = (mask * group).sum()
            match = (mask * group * (green * light < 0)).sum()
            print(f"  {sign}: {match}/{total} expected sign")
        # Hide the brightness term and estimate it from greenness alone.
        neutral = (selected * np.abs(light)).sum() / selected.sum()
        estimate = (selected * np.abs(light - prediction)).sum() / selected.sum()
        print(f"  mean absolute gain error /128: neutral {neutral:.3f}, estimate {estimate:.3f}")
    # Before runtime snow, daylight, protected classes and scale attenuation.
    changed = eligible & (green * light <= 0) & (np.abs(light) < np.abs(prediction))
    print("candidate sites", int((table * changed).sum()))


def cameras(folder):
    """Check the camera centres against every released MJN1 line segment."""
    from terrain import mojave_network_check as roads

    network = folder / "mojave-network.bin"
    mjm.base.checked(network, roads.SIZE, roads.DIGEST)
    points, graph = roads.unpack(network.read_bytes())
    edges = [(points[i], points[j]) for i, adj in enumerate(graph) for j in adj if i < j]
    start, end = np.array(edges, dtype="f8").transpose(1, 0, 2)
    line = end - start
    square = (line * line).sum(axis=1)
    # The caller verified the tiled MJV1 pack before building the relief grid.
    base = np.memmap(folder / "mojave.bin", mode="r", offset=64, dtype="u1",
                     shape=(25, 30, 64, 64, 24))
    for east, north in ((652925, 3903875), (666175, 3943225), (635075, 3998075),
                        (498375, 3783425), (620295, 3816158), (617169, 4014930)):
        delta = (east, north) - start
        t = np.clip((delta * line).sum(axis=1) / square, 0, 1)
        distance = np.linalg.norm(delta - line * t[:, None], axis=1).min()
        x, y = (east-320000)//200, (4032000-north)//200
        site = base[y//64, x//64, y%64, x%64]
        curve = (site[6:18].astype("i4")-40) / 200
        print(f"{east} {north}: {distance:.0f} m from MJN1, {site[5] & 15} supported months,",
              "NDVI anchors", " ".join(f"{value:.3f}" for value in curve))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local MJV1, MJR2 and MJM1 files")
    parser.add_argument("--cameras", action="store_true", help="Also check controls with MJN1")
    args = parser.parse_args()
    root = args.folder
    relief = root / "mojave-relief.bin"
    material = root / "mojave-material.bin"
    mjm.base.checked(relief, mjm.extent.WIDE_SIZE, mjm.extent.RELEASE)
    mjm.base.checked(material, mjm.SIZE, mjm.RELEASE)
    grid = mjm.relief_grid(relief.read_bytes(), mjm.base.coarse(root / "mojave.bin"))
    sites = np.memmap(material, mode="r", offset=64, dtype="<u2", shape=(mjm.HEIGHT, mjm.WIDTH))
    report(counts(sites, grid))
    if args.cameras:
        cameras(root)
