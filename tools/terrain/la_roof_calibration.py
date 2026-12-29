"""Re-estimate the LAM1 cross-track correction and evaluate withheld roofs."""
import argparse
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import la_registration, la_roofs
else:
    import la_registration
    import la_roofs


def sites(packs, data):
    """Select a broad upper tier and search well beyond the deployed prior."""
    for _, index, group in la_roofs.bodies(packs):
        if group[-1][0] < 200 and index % 19:
            continue
        plans = [la_registration.floorplan(tier[-1]) for tier in group]
        threshold = max(110, min(1000, plans[0].area*.15))
        level = max((i for i, plan in enumerate(plans) if plan.area >= threshold), default=0)
        shape, h = plans[level], group[level][0]/10
        if shape.area < 120 or h > 240:
            continue
        west, south, east, north = shape.bounds
        x0, y0 = int((west+4750)//2)-2, int((south+4750)//2)-2
        x1, y1 = int((east+4750)//2)+3, int((north+4750)//2)+3
        y, x = np.ogrid[y0:y1, x0:x1]
        if sh.contains_xy(shape, x*2-4749, y*2-4749).sum() < 45:
            continue
        radius = max(4, int(h*.27+2))
        score = la_roofs.scores(shape, data, 0, 0, radius, calibration=True)
        if score is None or round(float(score.max()), 3) < .31:
            continue
        i, j = np.unravel_index(score.argmax(), score.shape)
        dx, dy, peak = int(j-radius)*2, int(i-radius)*2, round(float(score[i, j]), 3)
        score[max(0, i-3):i+4, max(0, j-3):j+4] = -1
        if peak >= round(float(score.max()), 3)+.10 and abs(dy) <= .15*h+2:
            yield round(shape.centroid.x, 1), h, dx, dy, index % 5 == 0 or h < 20


def estimate(rows):
    x, h, dx, dy, hold = np.asarray(rows, dtype=float).T
    for west, east in ((-5000, -2850), (-2850, 1400), (1400, 2100)):
        inside = (x >= west) & (x < east)
        train = inside & (hold == 0)
        if not train.any():
            print("No calibration at", west)
            continue
        options = []
        for distance in range(3600, 6701, 50):
            axis = np.median((x-dx*(distance-h)/h)[train])
            error = abs(dx-(x-axis)*h/(distance-h))
            options.append((np.minimum(error[train], 4).mean(), distance, round(axis)))
        _, distance, axis = min(options)
        print("Range", west, east, "training", train.sum(), "axis", axis, "distance", distance)
        shift = (x-axis)*h/(distance-h)
        for minimum in (20, 50):
            test = inside & (hold > 0) & (h >= minimum)
            if test.any():
                old = np.median(np.hypot(dx, dy)[test])
                new = np.median(np.hypot(dx-shift, dy)[test])
                print("Held", test.sum(), "at least", minimum, "m", round(old, 3), round(new, 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("packs", type=Path)
    args = parser.parse_args()
    estimate(list(sites(args.packs, la_roofs.bands(args.sources))))


if __name__ == "__main__":
    main()
