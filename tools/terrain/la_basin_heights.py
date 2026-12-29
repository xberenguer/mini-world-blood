"""Check unusually tall county records against public 3DEP returns."""
from functools import lru_cache
import io

import laspy
import numpy as np
import pyproj
import shapely as sh

if __package__:
    from . import la_basin_county as county
else:
    import la_basin_county as county


def requires_check(height_dm, width_q1, depth_q1):
    """Check all peaks and slender masses in this regional survey."""
    return (height_dm >= 1200 or
            height_dm >= 350 and min(width_q1, depth_q1) < 50 or
            height_dm >= 200 and height_dm > 15*max(width_q1, depth_q1))


def supported(cloud, shape, dm):
    """Require two elevated returns inside, and four nearby ground points.

    XY in half metres, Z in centimetres. This deliberately loose lower
    bound allows sparse roof sampling, terrace steps and survey changes.
    A positive check retains the County height. It never fabricates one.
    """
    x, y, z, classification = cloud.T
    x0, y0, x1, y1 = shape.bounds
    local = (x >= x0-40) & (x <= x1+40) & (y >= y0-40) & (y <= y1+40)
    box = (x > x0) & (x < x1) & (y > y0) & (y < y1)
    ground = z[local & ~box & (classification == 2)]
    if len(ground) < 4:
        return False
    delta = z - np.median(ground)
    candidate = (box & ((classification == 1) | (classification == 6))
                 & (delta >= dm*5.5) & (delta < dm*14.5+1000))
    return np.count_nonzero(sh.contains_xy(shape, x[candidate], y[candidate])) >= 2


class PeakSurvey:
    def __init__(self, folder, inventory=None, subfolder="b23", accept=supported):
        self.files, self.sites = county.peak_inventory() if inventory is None else inventory
        self.folder = folder / subfolder
        self.accept = accept
        self.seen = set()
        self.transform = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)

    @lru_cache(maxsize=3)
    def tile(self, key):
        size, sha = self.files[key]
        raw = county.source(self.folder / f"{key}.laz", size, sha)
        data = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
        x, y = self.transform.transform(np.asarray(data.x), np.asarray(data.y))
        return np.column_stack((x*2, y*2, np.rint(np.asarray(data.z)*100),
                                np.asarray(data.classification)))

    def check(self, key, shape, dm, east, north):
        if key not in self.sites or key in self.seen:
            raise ValueError("Unexpected or duplicate height check")
        self.seen.add(key)
        x0, y0, x1, y1 = shape.bounds
        pieces = []
        for node in self.sites[key]:
            cloud = self.tile(node)
            x = cloud[:, 0]-east*2
            y = cloud[:, 1]-north*2
            keep = (x >= x0-40) & (x <= x1+40) & (y >= y0-40) & (y <= y1+40)
            pieces.append(cloud[keep]-[east*2, north*2, 0, 0])
        return self.accept(np.concatenate(pieces), shape, dm)
