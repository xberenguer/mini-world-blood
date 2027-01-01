"""Register aerial classifications and above-grade returns on one world grid."""

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..south_district import grid, grounds, roofs
from .sources import BLOCK, WINDOWS, verified

EAST, NORTH = 671000, 3995000


class Grid(grid.Lattice):
    def __init__(self, folder):
        self.extent(*BLOCK)
        self.ways = grid.read_ways(folder, check=verified)
        v, u = np.indices(self.shape, dtype="i4")
        e, n = grid.utm(self.left + u * 0.5 - 0.25, self.top + v * 0.5 - 0.25)
        self.n = (n - NORTH).astype("f")
        self.e = (e - EAST).astype("f")
        self.height = np.zeros(self.shape, "f")
        self.bands = np.zeros((4, *self.shape), "u1")
        self.valid = np.zeros(self.shape, bool)
        for name, (_, x0, y0, nx, ny) in WINDOWS.items():
            # Split each 54 m overlap halfway. Do the filtering on the
            # original sheet, before selecting a world-space sample.
            x = e - x0
            y = n - y0
            at = np.nonzero((x >= 27) & (y >= 27) & (x < 1323) & (y < 1323))
            if not at[0].size:
                continue
            i = (x[at] / grid.SPACING).astype("i")
            j = (y[at] / grid.SPACING).astype("i")
            z = np.load(verified(folder / f"{name}-z.npy"), allow_pickle=False)
            if z.shape != (ny, nx):
                raise ValueError("Unexpected height dimensions")
            z = roofs.fill(z, z > -100)
            self.height[at] = nd.median_filter(z, 3)[j, i] * 0.1
            for tag, offset in (("rgb", 0), ("nir", 3)):
                with Image.open(verified(folder / f"{name}-{tag}.png")) as image:
                    if image.size != (nx, ny):
                        raise ValueError("Unexpected raster dimensions")
                    for k, band in enumerate(image.split()):
                        field = nd.uniform_filter(np.asarray(band)[::-1].astype("f"), 3)
                        self.bands[offset + k][at] = np.rint(field[j, i])
            self.valid[at] = True
        # No roof or material patch touches the plan boundary. The top
        # margin also covers the maximum permitted rise for this area.
        self.valid[:30] = False
        self.valid[-6:] = False
        self.valid[:, :6] = False
        self.valid[:, -6:] = False

    def russell_site(self):
        # APN 162-25-411-035. The rounded east edge just clips the neighbour.
        parcel = self.local([(-990, 195), (-951, 197), (-953, 248), (-992, 246)])
        return parcel.difference(self.ways[1236460623][1])

    def roads(self):
        """Conserve the current mapped carriageways and paths."""
        lines = []
        for key, (t, p) in self.ways.items():
            road = t.get("highway")
            if road and t.get("tunnel") != "yes" and t.get("layer") != "-1":
                width = grounds.CLEARANCE.get(road, 6)
                if road == "service" and t.get("service") == "parking_aisle":
                    width = 2.65
                clearance = p.buffer(width, quad_segs=4)
                if key == 574415014 and t == {"highway": "service"}:
                    # 2882 E Russell, 2026 plan. The former west spur ends
                    # behind the new office. Keep the north-south drive at
                    # its junction and every independently buffered way.
                    junction = (670042.664, 3995207.730)
                    spur = sh.LineString([junction, (670014.033, 3995207.052)])
                    drive = self.ways.get(574415016)
                    if (
                        p.equals_exact(spur, 0)
                        and self.russell_site().covers(clearance)
                        and drive
                        and drive[0].get("highway") == "service"
                        and drive[1].covers(sh.Point(junction))
                    ):
                        continue
                lines.append(clearance)
            if t.get("railway") in ("rail", "tram", "monorail"):
                lines.append(p.buffer(4))
            if t.get("water") in ("reservoir", "basin"):
                lines.append(p)
        return self.mask(lines)

    def zones(self, items):
        return self.mask(
            p
            for t, p in self.ways.values()
            if p.area > 0 and any(t.get(key) in group for key, group in items.items())
        )

    def green(self):
        r, g, b, ir = self.bands.astype("i2")
        return ((ir - r) * 100 > 17 * (ir + r)) & (ir > 48) & (g >= b - 5)

    def local(self, points):
        return sh.Polygon([(EAST + e, NORTH + n) for e, n in points])
