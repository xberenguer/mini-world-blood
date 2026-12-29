"""Disjoint omission counts and a common regional grid for the VLB1 survey."""
import csv

import numpy as np
import shapely as sh

from . import lots


REGIONS = ("west", "north", "south", "east", "M")
TILES = 128 * 84


def positions(centers):
    """Assign the outer corner regions to the two long east and west strips."""
    x, y = centers.T
    if np.any((x < 0) | (x >= lots.WIDTH) | (y < 0) | (y >= lots.HEIGHT)):
        raise ValueError("Center outside regional survey")
    left, top, right, bottom = lots.OLD
    region = np.select((x < left, x >= right, y < top, y >= bottom), (0, 3, 1, 2), default=4)
    tile = (y.astype("i4") // 256) * 128 + x.astype("i4") // 256
    return region, tile


class Ledger:
    """An omission counts once at the first failed gate. Notes can overlap."""

    def __init__(self, shapes):
        self.centers = sh.get_coordinates(sh.centroid(shapes))
        self.region, self.tile = positions(self.centers)
        self.active = np.ones(len(shapes), dtype=bool)
        self.grid = {}
        self.counts = {}
        self.removed = []
        self.note("surveyed", self.active)

    def _save(self, name, region, tile):
        if name in self.grid:
            raise ValueError(f"Repeated coverage field {name}")
        self.grid[name] = np.bincount(tile, minlength=TILES)
        self.counts[name] = np.bincount(region, minlength=len(REGIONS))

    def existing(self, name, shapes):
        self._save(name, *positions(sh.get_coordinates(sh.centroid(shapes))))

    def note(self, name, ids):
        self._save(name, self.region[ids], self.tile[ids])

    def reject(self, name, veto, ids=None):
        if ids is None:
            ids = np.arange(len(self.active))
        if veto.dtype != bool or veto.shape != ids.shape:
            raise ValueError("Unregistered omission mask")
        rejected = ids[self.active[ids] & veto]
        self.active[rejected] = False
        self.removed.append(name)
        self.note(name, rejected)

    def accept(self, name):
        self.note(name, self.active)
        return np.flatnonzero(self.active)

    def finish(self):
        self.accept("added")
        for table in (self.grid, self.counts):
            total = table["added"] + sum(table[k] for k in self.removed)
            if not np.array_equal(total, table["surveyed"]):
                raise ValueError("Unaccounted outlines")
        print("centers", *REGIONS, "total")
        for key, counts in self.counts.items():
            print(key, *counts, counts.sum())

    def write(self, path):
        # No names, per-building coordinates or source metadata. A tile
        # straddling the old city can contain counts on both sides.
        with path.open("x", newline="", encoding="ascii") as stream:
            out = csv.writer(stream)
            out.writerow(["sample_left", "sample_top", *self.grid])
            for tile in range(TILES):
                left = lots.LEFT + tile % 128 * 256
                top = lots.TOP + tile // 128 * 256
                out.writerow([left, top, *(column[tile] for column in self.grid.values())])
