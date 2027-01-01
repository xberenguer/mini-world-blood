"""One unbroken height solution for LAS buildings crossing the NAIP windows."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd

from . import recent, roofs
from .grid import BAY, Lattice, utm, world
from .grounds import APRON, ISLAND, LOT, PAVED, PLANT, SLAB

# Include only the contiguous access loops and their immediate frontage.
# The OSM aerodrome outline cuts through the centre of Terminal 1.
LANDSIDE = sh.union_all(
    [
        sh.box(666185, 3994510, 667180, 3995450),
        sh.box(666660, 3994860, 669150, 3995754),
    ]
)
LIMIT = sh.box(664460, 3993420, 669425, 3996740)


def buildings(ways):
    site = ways[218427190][1]
    coverage = sh.union_all([site, LANDSIDE])
    result = {}
    for key, (tags, shape) in ways.items():
        if (
            "building" not in tags and key != 372750541 and key not in roofs.T1_TANKS
        ) or shape.area < 43:
            continue
        p = shape.centroid
        # Retain the separate construction and west apron treatments.
        if (p.x <= 665900 and p.y >= 3994620) or (
            key not in roofs.T1_TANKS and not coverage.intersects(shape)
        ):
            continue
        if (
            not LIMIT.contains(shape)
            or not shape.is_valid
            or not shape.geom_type.endswith("Polygon")
        ):
            continue
        result[key] = (tags, shape)
    return result


class Campus(Lattice):
    """Keep observations only long enough to fit whole, uncut roof polygons."""

    name = "las"
    bounds = LIMIT

    def __init__(self, ways):
        self.ways = buildings(ways)
        extent = sh.total_bounds([g for _, g in self.ways.values()])
        left, bottom, right, top = extent
        x, y = world([left, right, right, left], [bottom, bottom, top, top])
        # Limit the projected cache to a small collar around the selected roofs.
        bx, by, bw, bh = BAY
        a = max(bx, int(x.min()) - 3)
        b = max(by, int(y.min()) - 3)
        self.extent(a, b, min(bx + bw, int(x.max()) + 4) - a, min(by + bh, int(y.max()) + 4) - b)
        self.mask_valid = np.zeros(self.shape, bool)
        self.inside = self.mask_valid
        self.profiles = np.zeros((4, *self.shape), np.float32)
        for key, (_, g) in self.ways.items():
            a, b = world(*np.array(g.envelope.exterior.coords).T)
            if (
                a.min() < self.left
                or b.min() < self.top
                or a.max() >= self.left + self.width
                or b.max() >= self.top + self.height
            ):
                raise ValueError(f"LAS footprint outside destination: {key}")

    def take(self, grid, field):
        x = max(grid.left, self.left)
        y = max(grid.top, self.top)
        w = min(grid.left + grid.width, self.left + self.width) - x
        h = min(grid.top + grid.height, self.top + self.height) - y
        if w <= 0 or h <= 0:
            return

        def crop(view):
            return np.s_[
                2 * (y - view.top) : 2 * (y + h - view.top),
                2 * (x - view.left) : 2 * (x + w - view.left),
            ]

        src, dst = crop(grid), crop(self)
        mask = grid.inside[src]
        if np.any(self.mask_valid[dst] & mask):
            raise ValueError(f"Overlapping survey cells on {grid.name}")
        self.mask_valid[dst] |= mask
        for layer, sensor in zip(self.profiles, (field.height, field.red, field.green, field.blue)):
            layer[dst][mask] = sensor[src][mask]

    def coords(self, box):
        v, u = np.mgrid[box] if isinstance(box[0], slice) else box
        e, n = utm(self.left + u * 0.5 - 0.25, self.top + v * 0.5 - 0.25)
        return e - 664000, n - 3995000

    def finish(self, data, stats):
        field = roofs.Surface(*self.profiles, None)
        raised, _ = roofs.buildings(self, field, stats)
        recent.airport(self, raised)
        row = 2 * (self.top - BAY[1])
        col = 2 * (self.left - BAY[0])
        patch = data[row : row + self.shape[0], col : col + self.shape[1]]
        visible = raised[..., 0] > 0
        if (visible & ~self.mask_valid).any():
            raise ValueError("Missing LAS returns at a sheet boundary")
        patch[visible] = raised[visible]


def pavement(grid, out, field, blocked, buildings, airport, apron, taxi, row, aisle):
    """Continue concrete changes and infield aggregates to the two 26 ends.

    A paired photo vote may separate concrete from gravel but never assign
    a painted centerline, ground vehicle, parked aircraft or emitted light.
    """
    e, n = grid.e, grid.n
    # Restrict the gravel and apron treatments to the access loop.
    # Houses north of the loop keep their own streets, gardens and pools.
    landside = grid.mask([LANDSIDE]) & ~airport & (n < 434) & (e < 4380)
    landside &= ~((n > 300) & (e < 2720))
    clear = ~blocked & ~buildings
    air = clear & airport & ~taxi
    active = air | (landside & clear)
    r, g, b, ir = field.red, field.green, field.blue, field.nir
    concrete = (g > 178) & (r > 182) & (r - b < 30)
    dark = (r < 156) & (b > r - 18) & (r > 70) & (np.abs(g - r) < 15)
    paving = nd.uniform_filter(concrete.astype("f"), 5) > 0.57
    asphalt = nd.uniform_filter(dark.astype("f"), 6) > 0.65
    low = field.height < 1.6
    apron = air & apron
    # Large terminal stands are lightly divided concrete. The underlying
    # taxi paths, gate marks, jet bridges and terminal roads are reserved.
    out[apron] = [APRON, 0, 1, 0]
    exposed = apron & low & asphalt
    out[exposed] = [APRON, 0, 5, 0]
    out[apron & low & paving] = [APRON, 0, 6, 0]
    infield = active & ~apron & low
    out[infield & paving] = [SLAB, 0, 2, 0]
    out[infield & asphalt] = [PAVED, 0, 0, 0]
    bare = infield & ~paving & ~asphalt
    light_soil = (r > 166) & (r - b > 12) & (g > 139)
    dark_soil = (r > 87) & (r < 145) & (g > b + 6) & (r > b + 6)
    out[bare] = [ISLAND, 0, 0, 0]
    out[bare & (nd.uniform_filter(light_soil.astype("f"), 8) > 0.69)] = [ISLAND, 0, 1, 0]
    out[bare & (nd.uniform_filter(dark_soil.astype("f"), 8) > 0.69)] = [ISLAND, 0, 2, 0]
    # Rust-coloured aggregate on either side of the Paradise interchange.
    red_soil = (r - b > 28) & (r - g > 19) & (r > 114)
    out[bare & (n > -175) & (e > 2400) & (nd.uniform_filter(red_soil.astype("f"), 6) > 0.65)] = [
        ISLAND,
        0,
        3,
        0,
    ]
    lot = active & ~apron & (row != 0) & (field.height < 4)
    out[lot] = [LOT, 0, 6, 0]
    out[lot & aisle] = [LOT, 0, 6, 1]
    leaf = (ir > r * 1.33) & (ir >= r + 27) & (g > b + 5) & (r < 160) & (g >= r - 14)
    tree = active & ~apron & (nd.uniform_filter(leaf.astype("f"), 3) > 0.47) & (field.height < 15)
    out[tree] = [PLANT, 0, 0, 0]
    out[..., 2][tree] = np.clip(np.rint(field.height[tree]), 0, 14).astype("u1")
    out[blocked | buildings | (taxi & airport)] = 0
    ramp_detail(grid, out, field, air)


def ramp_detail(grid, out, field, air):
    # Large polygons at D/E and individual openings at A/B/C have very
    # different age and wear. Only low, neutral, sunlit consensus taps
    # contribute. Exclude painted aircraft, windows, deep shadows, roofs
    # and small highlights from all of the broad material decisions.
    kind, _, plan, detail = np.moveaxis(out, -1, 0)
    east, north = grid.e, grid.n
    ramp = air & ((kind == SLAB) | (kind == APRON))
    if not np.any(ramp):
        return
    r, g, b = field.red, field.green, field.blue
    neutral = (
        (g > 132)
        & (g < 229)
        & (np.abs(g - r) < 15)
        & (b - g < 9)
        & (g - b < 26)
        & (field.height < 1.3)
    )
    coverage = nd.uniform_filter(neutral.astype("f"), 11)
    local = nd.uniform_filter(np.where(neutral, g, 0), 11) / np.maximum(0.1, coverage)
    valid = ramp & (coverage >= 0.62)
    # New concrete, mid grey slab, scuffed apron, older repairs.
    kind[valid] = APRON
    plan[valid] = np.searchsorted([179, 197, 213], local[valid]) + 7
    # The 2025 east cargo slab replaces the 2024 surface on both sides
    # of the middle/delta join. Its east edge here stops about 16 m west
    # of taxiway 480523516. See docs/LAS-EAST-SLAB.md.
    cargo = grid.ways.get(183291238)
    if cargo is not None and cargo[0].get("aeroway") == "apron":
        extension = (east >= 4310) & (east < 4338 - 0.019 * (north + 198))
        slab = grid.inside & air & (north >= -525) & (north < -198)
        slab &= (grid.mask([cargo[1]]) | extension) & (ramp | (kind == ISLAND))
        ramp |= slab
        kind[slab] = APRON
        plan[slab] = 9
    # Use normal to the slab courses in the terminal arms. Freeze the
    # reference axes, not the color of the aerial image.
    apron = ramp & (kind == APRON)
    delta = (east > 3338) & (east < 4042) & (north < -151) & (north > -678)
    abc = (east > 2010) & (east < 3000) & (north > -652) & (north < 263)
    detail[apron] = 16
    detail[apron & delta] = 32
    detail[apron & abc] = 48
    detail[apron & (east < 2050)] = 64
    # Ground wear is confined to shoulders, never the painted centre
    # or the envelope of an aircraft sampled on one particular date.
    stands = []
    for tags, p in grid.ways.values():
        if tags.get("aeroway") != "parking_position" or p.length < 22:
            continue
        c = p.centroid
        if (666030 < c.x < 666980 and 3994350 < c.y < 3995270) or (
            667300 < c.x < 668200 and 3994300 < c.y < 3995100
        ):
            stands.append(p)
    if stands:
        worn = grid.mask(p.buffer(4.9, cap_style="flat") for p in stands)
        hit = apron & worn
        detail[hit] += 1
        detail[hit & valid & (local < 198)] += 1
