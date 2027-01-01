"""Site details smaller or more recent than the common ground classifier."""

import numpy as np
import shapely as sh

from .grounds import LOT, PAVED, PLANT, PROMENADE, RETAIN, SAND, SLAB

# Kerb-to-kerb only. The two skewed west approaches use a different marking.
# Ground coordinates from the pinned extract, cross-checked with NAIP 126221.
CROSSINGS = (
    1420110076,
    1374235965,
    1420110083,
    1420110075,
    1420110051,
    1420110052,
    1420110053,
    1420110054,
)


def silver(grid, out, blocked, buildings, z):
    k, _, row, facet = np.moveaxis(out, -1, 0)
    e, n = grid.e, grid.n
    # The cross-drive splits seven pairs of long banks. Test only the
    # inner portion of each short island. Leave the actual travel gap open.
    for x, y in (
        (1086, 1467),
        (1118, 1467),
        (1150, 1466),
        (1183, 1466),
        (1215, 1465),
        (1247, 1464),
        (1278, 1464),
        (1086, 1490),
        (1118, 1489),
        (1150, 1489),
        (1183, 1488),
        (1215, 1488),
        (1247, 1487),
        (1278, 1486),
    ):
        dx = e - ((x + 0.5) * 0.6 - 964)
        dy = n - (690 - (y + 0.5) * 0.6)
        inner = (dx / 2.6) ** 2 + dy**2 <= 1
        keep = inner & (k == LOT) & (row == 1) & (facet == 0) & ~blocked
        out[keep] = [PLANT, 0, 2, 0]
    median = sh.LineString(
        [
            (663673.5, 3989927.1),
            (663680.7, 3989925.9),
            (663689.1, 3989924.1),
            (663696.3, 3989922.3),
            (663704.1, 3989920.5),
        ]
    )
    spine = grid.mask([median.buffer(0.61, cap_style="flat")])
    garden = spine & ~blocked & ~buildings & (z < 2) & ((k == PROMENADE) | (k == 0))
    out[garden] = [PLANT, 0, 1, 0]
    # Rotate the short row against the store. Other rows retain the long
    # axis. The 2.78 m dash spacing is a paint aggregate, not a stall count.
    row[(k == LOT) & (row == 1) & (n > -101.8)] = 7
    # Store and garage crossings are intentional exceptions to the road
    # mask. Do not sample the elevated garage or draw beyond either kerb.
    for key in CROSSINGS:
        _, path = grid.ways[key]
        hit = grid.mask([path.buffer(1.55, cap_style="flat")]) & ~buildings & (z < 2)
        points = sh.points(e[hit] + 664000, n[hit] + 3990000)
        station = sh.line_locate_point(path, points)
        k[hit] = RETAIN
        row[hit] = 0
        facet[hit] = np.rint(16 * station % 24).astype("u1")


def east_strip(grid, out, blocked, buildings):
    # Bare festival site and the two standing SkyVue piers. The boundaries
    # come from the extract. The operator's temporary ground graphic went
    # away between the 2024 and 2025 overheads. It is not permanent paint.
    e, n = grid.e, grid.n

    def parcel(key):
        shape = grid.ways.get(key)
        return grid.mask([shape[1]]) if shape else np.zeros(grid.shape, bool)

    clear = ~blocked & ~buildings
    dry = parcel(543644831) & clear
    out[dry] = [SAND, 0, 0, 0]
    lane = ((n > 763) & (n < 772) & (e < 695)) | ((e > 693) & (e < 704) & (n > 770))
    west = (e >= 525) & (e < 582) & (n >= 726) & (n <= 843)
    out[dry & lane] = [PAVED, 0, 0, 0]
    out[dry & west] = [LOT, 0, 9, 0]
    pad = (e > 570) & (e < 604) & (n > 797) & (n < 833)
    out[dry & pad] = [SLAB, 0, 0, 0]
    # Former Village grounds. The NE memorial parcel was only starting
    # earthwork in October 2026. No architectural rendering is carried in.
    village = parcel(1563859239) & clear
    out[village] = [LOT, 0, 8, 0]
    memorial = village & (e >= 639) & (e <= 689) & (n >= 1093) & (n < 1279)
    out[memorial] = [SAND, 0, 1, 0]
    # The White Sands parcel predates the demolition in the lidar. Ignore
    # all sampled building heights and keep the pale demolition perimeter.
    sands = parcel(1540376037) & clear
    out[sands] = [SAND, 0, 1, 0]
    out[sands & (e > 542) & (e < 609) & (n > 1147) & (n < 1169)] = [PAVED, 0, 0, 0]
