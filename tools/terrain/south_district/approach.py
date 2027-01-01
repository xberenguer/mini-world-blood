"""Approach roads east of LAS and the Boulevard between Bay and Bass Pro.

Fit complete footprints only. Working sheets may overlap. Where the two
display blocks meet, a 16-row collar on either side carries tall roofs
and the same reduction samples through the cross-city scale change.
"""

from pathlib import Path

import numpy as np
import shapely as sh
from scipy import ndimage as nd
from shapely.affinity import rotate

from . import boulevard, davis, grounds, recent, roofs
from .grid import APPROACH, BAY, SILVER, Grid, window, world

PANELS = (BAY, SILVER)
# Closed during the 2025 demolition. Keep the surveyed utilities building
# and its separate ring of equipment across Landing Strip Ave.
REMOVED = 1001239355


def assign(ways, stats):
    used = {r["key"] for r in stats} | boulevard.EXCLUDE
    decisions = {n: {} for n in APPROACH}
    regions = {n: window(spec).buffer(-2.4) for n, spec in APPROACH.items()}
    for k, (tags, p) in ways.items():
        if k in used or k in roofs.EXCLUDE or "building" not in tags or p.area < 43:
            continue
        if not p.is_valid or not p.geom_type.endswith("Polygon"):
            continue
        for name, region in regions.items():
            if not region.contains(p):
                continue
            x, y = world(*np.array(p.envelope.exterior.coords).T)
            # Avoid cut roofs at the outer limits of the two blocks.
            bounds = [
                panel for panel in PANELS if panel[1] <= max(y) and min(y) < panel[1] + panel[3]
            ]
            if not bounds or y.min() < BAY[1] + 18 or y.max() >= SILVER[1] + SILVER[3] - 1:
                break
            if (
                x.min() < max(q[0] for q in bounds) + 1
                or x.max() >= min(q[0] + q[2] for q in bounds) - 1
            ):
                break
            # A shared casing can have several parts. The two fields are
            # joined at grade before the painted receiver is projected.
            decisions[name][k] = (tags, p)
            break
    return decisions


def emit(grid, faces, region, canvas):
    x, y, w, h = region
    a, b = max(x, grid.left), max(y, grid.top)
    u = min(x + w, grid.left + grid.width)
    v = min(y + h, grid.top + grid.height)
    if u <= a or v <= b:
        return
    dest = canvas[2 * (b - y) : 2 * (v - y), 2 * (a - x) : 2 * (u - x)]
    rows = np.s_[2 * (b - grid.top) : 2 * (v - grid.top), 2 * (a - grid.left) : 2 * (u - grid.left)]
    patch = faces[rows]
    apply = grid.mask_valid[rows] & (patch[..., 0] != 0)
    # Prefer occupied upper floors and protected ground already mapped.
    overlay = (dest[..., 0] == 0) | ((dest[..., 1] == 0) & (patch[..., 1] > 0))
    apply &= overlay
    dest[apply] = patch[apply]


def glade(grid, out, field, roads):
    # Misty Glade Drive has no individual building ways in the December
    # extract. The opposite side is already registered. North-up boxes
    # follow the individual eaves in the 0.60 m survey, cross-checked in
    # the 2025 pass, including the last turn toward Nordic Lights Drive.
    # South of the street only. Reject a roof with insufficient returns.
    # 0 buff, 1 ochre, 2 rose, 3 tile.
    eaves = (
        (56, 86, 109, 187, 1),
        (122, 94, 171, 192, 0),
        (179, 102, 231, 185, 1),
        (235, 101, 287, 194, 0),
        (294, 110, 344, 207, 1),
        (349, 117, 398, 187, 2),
        (405, 120, 455, 212, 1),
        (460, 122, 506, 217, 1),
        (514, 125, 565, 227, 2),
        (571, 132, 618, 214, 0),
        (632, 137, 678, 206, 3),
        (693, 140, 802, 190, 0),
    )
    for l, t, r, b, tile in eaves:
        x = 4640.0 + 0.1 * (l + r)
        y = -2859.8 - 0.1 * (t + b)
        w = 0.1 * (r - l)
        h = 0.1 * (b - t)
        footprint = rotate(sh.box(x - w, y - h, x + w, y + h), -4.4, origin=(x, y))
        at, face, e, n = recent.local(grid, footprint)
        z = field.height[at]
        valid = (z >= 2.5) & (z <= 8)
        if np.count_nonzero(valid) < 0.53 * z.size:
            raise ValueError("Insufficient Misty Glade returns")
        cross = (
            abs((e - x) * 0.997 - (n - y) * 0.077)
            if h > w
            else abs((e - x) * 0.077 + (n - y) * 0.997)
        )
        ridge = cross < 0.87
        heights = np.clip(
            np.where(valid, z, np.median(z[valid])), *np.percentile(z[valid], [12, 91])
        )
        recent.insert(out, at, face, 62, heights, np.where(ridge, tile + 4, tile), ~roads[at])


def clear(grid, out, roads):
    # Five vertical half-samples in the uncorrected SUN1. Clear its
    # former image as well as the ground. Leave the surrounding drives.
    was = grid.mask([grid.ways[REMOVED][1].buffer(2.2)])
    exposed = was.copy()
    for offset in range(1, 6):
        exposed[:-offset] |= was[offset:]
    # Tag the former footprint separately from its projected face. A
    # coarse SUN1 cell can also touch a drive or the smaller roof south
    # of the bend. Only this footprint retires the old five-tap peak.
    out[exposed & ~roads] = [grounds.SLAB, 0, 2, 255]
    out[was & ~roads] = [grounds.SLAB, 0, 2, 254]


def ground(grid, out, field, roads, parking, aisles, buildings):
    # Change only the surfaces of immediate, reviewed blocks. Never
    # replace a street, parking aisle geometry, fountain or moving car.
    r, g, b, ir = field.red, field.green, field.blue, field.nir
    e, n = grid.e, grid.n
    active = np.zeros(grid.shape, bool)
    if grid.name in ("davis", "russell"):
        active = (e < 5860) & (e > 5400) & (n >= -1460) & (n < 190)
    if grid.name in ("sunset", "spencer"):
        active = (n >= -2240) & (n < -1580) & (e < 5500)
    if grid.name in ("welcome", "town", "outlet", "village", "martin"):
        active = (e >= -380) & (e <= 1100) & (n > -5100) & (n < -450)
        if grid.name == "welcome":
            # Do not project into the runways and the current taxi network.
            active &= e < 560
    if grid.name == "robin":
        active = (e > 4610) & (e < 4890) & (n > -3100) & (n < -2750)
    keep = active & ~roads & ~buildings & (field.height < 2.4)
    vegetation = (ir > r * 1.34) & (ir > r + 25) & (g > b + 6) & (g >= r - 14) & (r < 162)
    foliage = (nd.uniform_filter(vegetation.astype("f"), 3) > 0.48) & (field.height < 16)
    # Do not replace the town park or its modelled jets. The local traffic
    # and park activity layers still own every street and water channel.
    paved = keep & (parking > 0)
    out[paved] = [grounds.LOT, 0, 6, 0]
    out[paved & aisles] = [grounds.LOT, 0, 6, 1]
    garden = active & ~roads & ~buildings & foliage & ~aisles
    if grid.name == "davis":
        garden &= ~grid.mask([grid.ways[27750945][1]])
    out[garden] = [grounds.PLANT, 0, 0, 0]
    out[..., 2][garden] = np.clip(np.rint(field.height[garden]), 0, 14).astype("u1")
    if grid.name == "robin":
        glade(grid, out, field, roads)
    if grid.name == "davis":
        davis.finish(grid, out, field, roads, buildings)


def extend(root: Path, ways, bay, silver, stats, observations):
    selected = assign(ways, stats)
    for name in APPROACH:
        grid = Grid(name, (1024, 112, 2800, 2416), None, ways)
        field = observations(root, grid)
        roads, parking, aisles, _, airport, _, _ = grounds.controls(grid)
        buildings = grid.mask(
            shape.buffer(1.2)
            for t, shape in grid.ways.values()
            if "building" in t and shape.area >= 25
        )
        full = grid.ways
        grid.ways = selected[name]
        roof, _ = roofs.buildings(grid, field, stats)
        grid.ways = full
        out = np.zeros_like(roof)
        ground(grid, out, field, roads | airport, parking, aisles, buildings)
        mask = roof[..., 1] != 0
        out[mask] = roof[mask]
        boulevard.extend(grid, out, field, roads | airport)
        for region, tile in zip(PANELS, (bay, silver)):
            emit(grid, out, region, tile)
        print(name, np.count_nonzero(out[..., 0]), "approach samples", flush=True)
        del field, roof, out, grid
    # Both projections must see the same source in the collar. Neither
    # block may invent a second face when a visible roof crosses the join.
    x = 2 * (SILVER[0] - BAY[0])
    rows = 2 * (BAY[1] + BAY[3] - SILVER[1])
    if not np.array_equal(bay[-rows:, x : x + silver.shape[1]], silver[:rows]):
        raise ValueError("Diverging approach seam")
