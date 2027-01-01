"""Recover stopped-down roof steps from 3DEP, never intensity or cast shade."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage as nd

from . import podium
from .grid import APPROACH, world

# Material families shared with districtmaterials.blood. Separate the
# two towers and the paired garage decks, which each have a distinct plan.
BAY, W, PODIUM, CONVENTION, ARENA, GARAGE, SEASONS, PORCH = range(16, 24)
STORE, BERKLEY, SILVER_DECK, HYATT, HANGAR, TERMINAL, HOTEL, SHED = range(24, 32)
RETAIL, TANK, RESIDENTIAL, CANOPY, LODGE, SERVICE, CLUB, BRIDGE = range(32, 40)
VACANT = 40
T1, ABC, DELTA, T3, GARAGE1, GARAGE3, TOWER, FREIGHT, DOME = range(41, 50)
# These eight outlines have man_made=storage_tank, without building tags.
# The north service yard is just outside the mapped aerodrome polygon.
T1_TANKS = (
    172577641,
    172577643,
    172577649,
    172577650,
    172577653,
    172577658,
    172577659,
    172577662,
)
OASIS = 51
ONYX = 1243659015
FAMILY = {
    **dict.fromkeys(T1_TANKS, TANK),
    543168097: T1,
    18544876: ABC,
    543168103: ABC,
    18545080: ABC,
    143887543: DELTA,
    372750541: DOME,
    143878600: T3,
    372750765: GARAGE1,
    111394030: GARAGE1,
    111339177: GARAGE1,
    142900604: GARAGE3,
    340018195: TOWER,
    340018196: FREIGHT,
    340018197: FREIGHT,
    172577656: FREIGHT,
    172577665: FREIGHT,
    18543937: FREIGHT,
    172577642: FREIGHT,
    172577652: FREIGHT,
    263951420: FREIGHT,
    370207420: OASIS,
    # Three Town Square garages and the two outlet roofs.
    206891069: 60,
    182524936: 60,
    206891065: 60,
    38358961: 61,
    38358962: 61,
    172591730: SHED,
    1126371341: CLUB,
    965787571: HOTEL,
    555026235: HOTEL,
    410464969: HOTEL,
    1036286386: HOTEL,
    829268735: HOTEL,
    829269423: HOTEL,
    38620558: HOTEL,
    38618733: HOTEL,
    38618742: HOTEL,
    1390842060: RETAIL,
    1266697928: HOTEL,
    1266697929: HOTEL,
    1266697930: HOTEL,
    1266697931: HOTEL,
    1266697932: HOTEL,
    1226060322: 55,
    1226060323: 55,
    1226060324: 55,
    1420101579: 55,
    1420101580: 55,
    1266403166: 56,
    457939120: VACANT,
    457939128: VACANT,
    27858550: BAY,
    118347176: W,
    116660358: PODIUM,
    116660354: CONVENTION,
    27858551: ARENA,
    111394032: GARAGE,
    502624676: SEASONS,
    364846553: PORCH,
    196508094: STORE,
    1036290086: BERKLEY,
    196508107: SILVER_DECK,
    1036290862: HYATT,
    196508099: LODGE,
    1037220077: SERVICE,
    1424222042: SERVICE,
    399368725: BRIDGE,
    29710490: GARAGE,
    73540518: GARAGE,
    463885980: HANGAR,
    463885977: HANGAR,
    882171190: HANGAR,
    296687564: HANGAR,
    172577666: HANGAR,
    297836711: HANGAR,
    1459549405: HANGAR,
    118369027: HANGAR,
    118369028: HANGAR,
    118369029: HANGAR,
    118361200: HOTEL,
    118362767: HOTEL,
    118363803: HOTEL,
    118366175: HOTEL,
    133897094: HOTEL,
    364846548: HOTEL,
    364846546: HOTEL,
    364846547: HOTEL,
    133903810: CLUB,
    128158172: CLUB,
    399554454: CLUB,
    364846554: PORCH,
    364846555: CLUB,
    364846557: CLUB,
    ONYX: RESIDENTIAL,
    463885982: SHED,
}
# Both recent work sites and separate registered surfaces. Never restore
# an older building or impose geometry from a redevelopment drawing.
EXCLUDE = {
    1001239355,
    1266403165,
    691478555,
    1249542290,
    1246172350,
    27858544,
    1468590525,
    399368722,
    399368723,
    135297591,
    722990701,
    116770006,
    115645149,
    128025409,
    172577645,
    172577647,
    172577648,
    1420110079,
    118344867,
    118344870,
    118344871,
    118345157,
    127712208,
    115646918,
}
# Metres above the fitted terrain. Restrict neighbouring tower returns,
# atria, parked vehicles and road-level returns crossing outline edges.
RANGE = {
    T1: (4.5, 38.5),
    ABC: (5.5, 17),
    DELTA: (6, 24),
    DOME: (12, 24),
    T3: (8, 25),
    GARAGE1: (10, 42),
    GARAGE3: (18, 31),
    TOWER: (99, 110),
    FREIGHT: (3, 26),
    OASIS: (4.4, 9),
    60: (4.0, 25),
    61: (4.0, 19),
    BAY: (129, 146),
    W: (145, 151),
    PODIUM: (10, 36),
    ARENA: (16, 26),
    CONVENTION: (10, 41),
    GARAGE: (2, 25),
    PORCH: (5, 22),
    SEASONS: (7, 21),
    STORE: (4, 17),
    BERKLEY: (44, 56),
    SILVER_DECK: (11, 16),
    HYATT: (6, 25),
    SHED: (3, 26),
    HANGAR: (4, 24),
    TERMINAL: (4, 16),
    HOTEL: (3, 56),
    RETAIL: (2.5, 19),
    TANK: (10, 19),
    RESIDENTIAL: (3, 11),
    LODGE: (5, 20),
    CLUB: (3, 15),
    SERVICE: (4, 32),
    BRIDGE: (4, 17),
}


def family(key, tags):
    if key in FAMILY:
        return FAMILY[key]
    if 1414161010 <= key <= 1414161026:
        return RESIDENTIAL
    kind = tags.get("building")
    if tags.get("aeroway") == "hangar" or kind == "hangar":
        return HANGAR
    if tags.get("aeroway") == "terminal" or kind == "transportation":
        return TERMINAL
    if kind == "storage_tank":
        return TANK
    if tags.get("tourism") in ("hotel", "motel") or kind in ("hotel", "motel"):
        return HOTEL
    if kind in (
        "house",
        "detached",
        "terrace",
        "semidetached_house",
        "apartments",
        "residential",
    ):
        return RESIDENTIAL
    if kind in ("industrial", "warehouse") or 1266403153 <= key <= 1266403155:
        return SHED
    if kind == "roof":
        return CANOPY
    return RETAIL


def protected_zone(grid, key, p):
    e, n = p.centroid.x - 664000, p.centroid.y - 3995000
    if grid.name == "las" or key == 370207420 or grid.name in APPROACH:
        return False
    if grid.name == "silver":
        # Exclude the changing development parcel and I-15 interchanges.
        return (e > -80 and n < -4720) or (-720 < e < -337 and -5380 < n < -5200)
    if key in FAMILY:
        return False
    # Luxor, the stadium, the former Tropicana site, active redevelopments
    # and the registered central illustration have separate ownership.
    return (
        (e < -265 and 300 < n < 900)
        or (-230 < e < 470 and n > 885)
        or (470 < e < 885 and n > 965)
        or (e < 875 and n > 1270)
        or (275 < e < 430 and 320 < n < 452)
        or (510 < e < 715 and 75 < n < 248)
    )


@dataclass
class Surface:
    height: np.ndarray
    red: np.ndarray
    green: np.ndarray
    blue: np.ndarray
    nir: np.ndarray


def fill(z, usable):
    """Nearest observed return at voids, then remove isolated edge spikes."""
    if usable.all():
        return z
    index = nd.distance_transform_edt(
        ~usable, return_distances=False, return_indices=True
    )
    return z[tuple(index)]


def normal(footprint):
    # Outward normals from a smoothed signed edge in the native lattice,
    # transformed as covectors into local east/north. Quantize in 22.5° steps.
    inside = nd.distance_transform_edt(footprint)
    distance = inside - nd.distance_transform_edt(~footprint)
    smooth = nd.gaussian_filter(distance, 1.65)
    dv, du = np.gradient(smooth)
    direction = np.arctan2(
        0.267761 * du + 0.195327 * dv, -0.277079 * du + 0.186376 * dv
    )
    return (np.rint(direction * (8 / np.pi)).astype("i") % 16), inside


def materials(kind, heights, c, edge, e, n):
    r, g, b = c
    m = np.zeros(heights.shape, "u1")
    cool = (g - r >= 6) & (b - r > -6) & (g < 221)
    # Express whole membrane classes, not continuous photo brightness.
    # No per-pixel darkening from occlusion or the old acquisition sun.
    if kind in (CONVENTION,):
        # In the SE hall the panels are navy with light east/west aisles.
        # The long silver fields farther west have much less chroma.
        se = (e >= 230) & (n < 288)
        west = ~se & (r > 126) & (r < 194) & (np.abs(g - r) < 10) & (g - b < 15)
        m[west] = 4
        m[se & (b > r + 12) & (b > 75) & (r < 144)] = 5
        m[(m == 0) & (r > 126) & (r < 177) & (r > g + 4)] = 2
    elif kind in (T1, ABC, DELTA, DOME, T3, GARAGE1, GARAGE3, FREIGHT, TOWER):
        # Light membranes, grey equipment, the metal-framed blue canopies
        # and the paired salmon deck coverings are material classes. Avoid
        # copying the deep shade cast by the tower and edge returns.
        m[(r >= 140) & (r <= 209) & (np.abs(r - g) < 14)] = 2
        m[(g >= r + 6) & (b >= r + 3) & (b > 122)] = 11
        if kind in (GARAGE1, T1):
            m[(r > 124) & (r - g >= 22) & (r - b >= 18)] = 14
        if kind == DOME:
            m[:] = 11
        if kind == TOWER:
            m[:] = 0
    elif kind in (GARAGE, SILVER_DECK, 60):
        m[:] = 9
    elif kind == PODIUM:
        podium.finish(m, e, n)
    elif kind in (BAY, W):
        # The oblique NAIP view includes facade pixels here. Discard them.
        m[heights >= (143 if kind == BAY else 149.5)] = 2
    elif kind == STORE:
        # White fields flank a long central gable. N/S ridge plus smaller
        # pitched masses wrapping back around the east and front porches.
        m[(r > 130) & (r < 219) & (g > r + 5) & (b > r + 1)] = 6
        m[(e > -261) & (e < -241) & (n > -34) & (n < 28)] = 8
        m[(m == 0) & (r < 207) & (r > 113)] = 2
    elif kind in (SEASONS, PORCH, CLUB, LODGE, CANOPY):
        m[(r < 207) & (r > 110)] = 2
        m[cool | ((r < 205) & (g >= r) & (g - b > 12))] = 6
        if kind == PORCH:
            m[(edge <= 3.0) | cool] = 6
    elif kind in (HANGAR, SHED, TERMINAL):
        m[(r < 212) & (r > 133)] = 2
        m[cool] = 11
    elif kind == RESIDENTIAL:
        m[(r - g > 18) & (r > 122)] = 14
        m[(g >= r) & (r < 175)] = 13
    elif kind not in (ARENA, TANK):
        m[(r < 199) & (r > 128)] = 2
        m[cool] = 11
    # Local peaks on a roof are service equipment, not painted shadows.
    relief = heights - nd.grey_opening(heights, size=(5, 5))
    if kind not in (STORE, PORCH, LODGE, GARAGE, SILVER_DECK, ARENA, TANK):
        m[(relief > 1.6) & (edge > 1.4) & (m == 0)] = 3
    m[(edge <= 1.04) & (m != 6) & (m != 8)] = 1
    if kind == CONVENTION:
        podium.finish_halls(m, e, n)
    if kind in (CONVENTION, PODIUM):
        podium.beach(m, e, n, kind == CONVENTION)
    return m


def buildings(grid, field, stats, reserved=()):
    candidates = []
    blocked = []
    for key, (tags, p) in grid.ways.items():
        if not ("building" in tags or key in FAMILY) or p.area < 25:
            continue
        if key == 502624676:
            # Cut the open court before ownership, height fitting and normals.
            p = p.difference(podium.pool_court())
        blocked.append(p.buffer(1.3))
        if (
            key in EXCLUDE
            or key in reserved
            or tags.get("building") in ("no", "construction", "ruins")
            or "construction" in tags
            or protected_zone(grid, key, p)
        ):
            continue
        # Process a shared boundary on both sheets, even when the centroid
        # lies on the opposite side of the overlap. Grid.inside resolves it.
        if p.area < 43 or not grid.bounds.intersects(p):
            continue
        kind = family(key, tags)
        if (
            grid.name in ("spencer", "robin")
            and kind == RETAIL
            and not tags.get("name")
            and p.area < 420
        ):
            kind = RESIDENTIAL
        if (
            grid.name == "las"
            and kind == RETAIL
            and tags.get("building") == "yes"
            and p.area < 510
            and (
                p.centroid.y > 3995450
                or (p.centroid.x > 668402 and p.centroid.y > 3995170)
            )
        ):
            # Homes north of the airport access road. Generic outlines in
            # this district have no evidence for retail bay illumination.
            kind = RESIDENTIAL
        candidates.append((key, p, kind))
    # Physical priority, not OSM file order. Resolve overlapping podiums
    # and garage polygons before exposing their higher occluding towers.
    candidates.sort(key=lambda item: (-item[1].area, item[0]))
    owner = grid.draw([(p, k) for k, p, _ in candidates], "int32")
    footprints = grid.mask(blocked)
    out = np.zeros(grid.shape + (4,), "u1")
    for key, p, kind in candidates:
        # Use the complete boundary for each building, even where a taller
        # wing will hide it. Work locally to keep peak memory bounded.
        x, y = p.exterior.xy if p.geom_type == "Polygon" else p.envelope.exterior.xy
        a, b = world(x, y)
        sx = slice(
            max(0, int((min(a) - grid.left) * 2) - 5),
            min(grid.shape[1], int((max(a) - grid.left) * 2) + 7),
        )
        sy = slice(
            max(0, int((min(b) - grid.top) * 2) - 5),
            min(grid.shape[0], int((max(b) - grid.top) * 2) + 7),
        )
        box = sy, sx
        cover = owner[box] == key
        if cover.sum() < 5:
            continue
        z = field.height[box]
        lo, hi = RANGE.get(kind, (2.5, 15))
        if key == ONYX:
            # Keep the entire measured slab, above the normal house ceiling.
            # No change to the lower houses beside the LAS approach.
            lo, hi = 3, 26
        good = cover & grid.mask_valid[box] & (z >= lo) & (z <= hi)
        if np.count_nonzero(good) < max(4, cover.sum() * 0.36):
            continue
        occupied = np.count_nonzero(cover & grid.inside[box])
        if not occupied:
            continue
        axis, edge = normal(cover)
        h = fill(z, good)
        h = nd.median_filter(h, 3)
        # Remove single-sample lidar pits on the narrow tower returns.
        if kind in (BAY, W, BERKLEY, HYATT):
            h = nd.grey_closing(h, size=(3, 3))
        c = (field.red[box], field.green[box], field.blue[box])
        surf = materials(kind, h, c, edge, *grid.coords(box))
        if key == 399554454:
            # Warm white roof above the beach and the two stepped arcs.
            e, n = grid.coords(box)
            radius = np.hypot(e - 230, n - 541)
            surf[:] = 26
            surf[(radius > 46) & (radius < 55)] = 27
            surf[edge < 1.1] = 28
        if key == ONYX:
            # The long flat membrane has a return along the lower east wing
            # and a thin line of equipment along the main crest. Treat the
            # complete apartment as one footprint, including its recesses.
            e, n = grid.coords(box)
            dx = e + 0.039 * (n - 1388) - 1062.5
            surf[:] = 20
            surf[(np.abs(dx) < 1.4) & (n > 1324) & (n < 1441)] = 22
            surf[edge < 1.42] = 21
        if kind == HYATT:
            # The returns fall 4–6 m east of the registered way. Transfer
            # the lateral profile onto its outline, retaining its grade and
            # its junction with the existing arrival and circulation.
            e, n = grid.coords(box)
            along = -n - 298.0
            across = e + 313.25 - 0.0396 * along
            deck = (h >= 17.4) & (h <= 19.6) & cover
            if np.count_nonzero(deck) < 180:
                raise ValueError("Unresolved Hyatt roof")
            h = np.clip(h, np.median(h[deck]) - 0.5, 20.5)
            west = (across < 3.6) & (along >= 13) & (along < 33.5)
            east = (across > 18.8) & (along >= 57) & (along < 77.5)
            h[across < 1.8] = 20.5
            h[along > 83.8] = 21.6
            h[west] = 21.8 + 3.1 * (along[west] - 13) / 20.5
            h[east] = 21.8 + 3.2 * (77.5 - along[east]) / 20.5
            surf = np.where(west | east, 1, np.where(h > 19.5, 2, 0))
        # Reserve upper nibble for coarse distance to the outer parapet.
        face = axis | (np.minimum(15, np.rint(edge)).astype("i") << 4)
        rise = np.rint(h * 0.55).clip(1, 96).astype("u1")
        region = out[box]
        region[cover] = np.stack([np.full_like(rise, kind), rise, surf, face], -1)[
            cover
        ]
        stats.append(
            {
                "key": key,
                "sheet": grid.name,
                "kind": kind,
                "samples": int(occupied),
                "metres": np.round(np.percentile(h[cover], [5, 50, 95]), 1).tolist(),
            }
        )
    return out, footprints
