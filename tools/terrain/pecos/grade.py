"""Pecos rear yards, residential streets and observed lot edges."""

import numpy as np
from scipy import ndimage as nd

from .roofs import COURT, MCLEOD

# 11,12 retail. 15 is reserved for ground-only turning heads.
LOT, WALK, YARD, SOIL, PLANT, POOL, PAD, WALL, DECK, COURT_GRADE = range(1, 11)
OFFICE = 78
# West side of APN 162-25-411-035, approximate footprint from the plan.
RUSSELL = [
    (-983, 201.7),
    (-972.1, 202.3),
    (-972.4, 207.2),
    (-971.9, 207.2),
    (-972.2, 213.3),
    (-972.7, 213.3),
    (-973, 218.7),
    (-973.3, 218.6),
    (-973.8, 229.8),
    (-984.1, 229.3),
    (-983.6, 218.1),
    (-983.9, 218.1),
]


def additions(grid, data, roads):
    from ..south_district.roofs import normal

    old = grid.mask([grid.ways[1236460624][1]])
    parcel = grid.mask([grid.russell_site()])
    mask = grid.mask([grid.local(RUSSELL)])
    # Both storeys span the full footprint. Never cut a drive through
    # them or erase a new road reservation to make the outline fit.
    if not parcel[mask].all() or roads[mask].any():
        raise ValueError("Recheck 2882 E Russell footprint and driveway clearance")
    at = np.nonzero(parcel & ~roads)
    e, n = grid.e[at], grid.n[at]
    east = e + 0.05 * (n - 202)
    porch = (east >= -972.4) & (east < -970.5) & (n >= 207) & (n <= 213.5)
    stalls = ((east > -969) & (east < -964)) | ((east > -956) & (east < -951.8))
    strip = (east > -969) & (n >= 202) & (n < 243)
    ground = np.where(strip, LOT, WALK)
    ground[(east < -970) & (n < 201.7)] = PLANT
    edge = (np.abs((n + 0.7) % 2.8 - 1.4) < 0.48) & strip & stalls
    data[at] = (
        np.column_stack((ground, np.zeros(e.shape), edge, old[at] * 255))
    ).astype("u1")
    data[at[0][porch], at[1][porch]] = (OFFICE, 2, 1, 17)
    # The two floors and roof type are known. The vertical profile is
    # approximate. Preserve the long-axis ridge and lower porch.
    i, j = np.nonzero(mask)
    box = np.s_[i.min() - 4 : i.max() + 5, j.min() - 4 : j.max() + 5]
    az, depth = normal(mask[box])
    obj = data[box]
    hit = mask[box]
    rise = np.where(depth >= 2, 5, 4)
    obj[..., 0][hit] = OFFICE
    obj[..., 1][hit] = rise[hit]
    obj[..., 2][hit] = 0
    obj[..., 3][hit] = (np.minimum(15, depth[hit]).astype("u1") << 4) | az[hit].astype(
        "u1"
    )
    # Remove only verified portions of the old continuous mass. A path
    # through the open court must receive direct sunshine again.
    cut = grid.mask([grid.local(COURT)])
    keep = cut & ~roads & (data[..., 1] == 0)
    data[keep] = (COURT_GRADE, 0, 0, 255)
    planted = grid.green() & keep
    data[planted, 2] = 1
    apron = grid.mask([grid.local(MCLEOD).buffer(8)])
    data[apron & ~roads & (data[..., 0] == 0) & ~grid.green()] = (PAD, 0, 0, 0)


def main(grid, data, roads):
    additions(grid, data, roads)
    free = (data[..., 0] == 0) & grid.valid & ~roads
    green = grid.green()
    r, g, b, ir = grid.bands.astype("i2")
    z = grid.height
    use = grid.zones
    housing = use({"landuse": {"residential"}})
    business = use(
        {
            "landuse": {"industrial", "commercial", "retail"},
            "amenity": {"school", "place_of_worship", "parking"},
        }
    )
    parked = use({"amenity": {"parking", "parking_space"}})
    yards = use(
        {"landuse": {"grass", "recreation_ground"}, "leisure": {"garden", "park"}}
    )
    # Distinct blue basins, never the brighter paint on a hard court.
    # Reject isolated car roofs and narrow, discontinuous colour noise.
    wet = (g > r + 14) & (b > r + 22) & (g > 80) & (ir < 102) & (z < 1.0) & free
    wet &= ~use({"leisure": {"pitch", "playground", "sports_centre"}})
    labels, _count = nd.label(wet, np.ones((3, 3)))
    areas = np.bincount(labels.ravel())
    inside = wet & (areas[labels] >= 6) & (areas[labels] < 300)
    deck = nd.binary_dilation(inside, iterations=1) & ~inside & (z < 0.85) & ~green
    # No brightness from an individual photo point enters the palette.
    # Use broad material classes on mapped interior land. Warm scrub
    # remains open even when a parcel has a future development proposal.
    near = nd.maximum_filter((data[..., 1] > 0).astype("u1"), size=19) > 0
    mature = (nd.uniform_filter(green.astype("f"), 3) > 0.30) & green
    angular = (r - g >= 5) & (g - b > 9) & (r - b > 24)
    cool = (abs(r - g) < 12) & (abs(g - b) < 17) & (r < 177)
    asphalt = (
        (nd.uniform_filter(cool.astype("f"), 5) > 0.52)
        & (parked | business)
        & (z < 1.0)
    )
    concrete = (r > 160) & (abs(r - g) < 21) & (g - b < 22) & (z < 0.85)
    pale = nd.uniform_filter(concrete.astype("f"), 3) > 0.42
    # Preserve quiet real gaps rather than extrapolating a density rule.
    broad = ~near & (nd.uniform_filter((angular & (z < 0.7)).astype("f"), 9) > 0.60)
    soil = (broad | ((housing | business | near) & angular)) & (z < 1.4)
    flavor = nd.uniform_filter((r - g).astype("f"), 5)

    def put(mask, kind, shade=0):
        fill = free & mask
        data[fill, 0] = kind
        data[fill, 2] = shade if np.isscalar(shade) else shade[fill]

    put(soil, SOIL, np.where(flavor > 18, 1, 0))
    put(housing & near & (z < 1.0) & ~angular, YARD)
    put((business | parked) & (z < 1.1) & (cool | pale), PAD)
    put(asphalt, LOT)
    put(pale & ~asphalt & near & (z < 1.1), WALK)
    put((yards | housing | near) & mature & (z < 1.3), PLANT, 1)
    put(mature & (z >= 1.3), PLANT, np.where(z >= 5.3, 3, 2))
    put(deck, DECK)
    put(inside, POOL, np.where((b > g + 16), 1, 0))
    walls = [
        p.buffer(0.6, quad_segs=2)
        for t, p in grid.ways.values()
        if t.get("barrier") == "wall"
    ]
    put(grid.mask(walls) & ~green & ~inside, WALL)
    print(
        "pool groups",
        int(np.sum((areas >= 6) & (areas < 300))),
        "clear grade",
        int((data[..., 3] == 255).sum()),
        flush=True,
    )


def join(valid, data):
    """Share ground cover across the survey margin. Keep each solid roof.

    Spread the four native taps over a 140-tap band. A fixed 2 x 2
    distribution keeps the same fractional coverage at every sun angle
    and overview level. Cut no raised surface, opening or turn head.
    """
    depth = nd.distance_transform_cdt(valid, metric="chessboard")
    kind = data[..., 0]
    yard = (kind >= LOT) & (kind <= DECK) & (data[..., 1] == 0) & (data[..., 3] != 255)
    y, x = np.ogrid[: valid.shape[0], : valid.shape[1]]
    # Stagger the four transition distances in each world cell. The
    # UTM bands keep the graded edges from tracing a new rectangle.
    quarter = np.array([[0, 2], [3, 1]], "i")[y % 2, x % 2]
    band = ((x // 2 * 5 + y // 2 * 3) % 11) * 3 + 2
    leave = yard & (depth < band + quarter * 35)
    data[leave] = 0
    print("shared margin taps", int(leave.sum()), flush=True)
