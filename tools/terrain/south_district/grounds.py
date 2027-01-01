"""Planar materials. Do not transfer the exposure at any source pixel."""

import numpy as np
from scipy import ndimage as nd

from .grid import AIRFIELD

# Ground kinds 1..13. The two upright families below 16 are distinct from
# roofs and use their own caster and open-sided wall handling in Blood.
(
    LOT,
    SLAB,
    PROMENADE,
    SAND,
    PLANT,
    POOL,
    APRON,
    SERVICE,
    EARTH,
    WORK,
    PAVED,
    ISLAND,
    RETAIN,
) = range(1, 14)
COLUMN, PYLON = 14, 15

# Reject lanes, rail, public crossings and water. Never generate lane
# information from coarse 2024 tone or change the vehicle graph.
CLEARANCE = {
    "motorway": 16,
    "trunk": 15,
    "primary": 15,
    "secondary": 13,
    "tertiary": 10,
    "residential": 5,
    "unclassified": 6,
    "service": 3.3,
    "pedestrian": 3,
    "footway": 1.2,
    "path": 1,
    "cycleway": 1.5,
    "steps": 1.5,
    "track": 3,
}
SILVER_ROWS = {196508109: 1, 196508110: 2, 196508106: 3, 1421473767: 4}
CLOSED = {698245953, 1357845889}
# Local area masks and curb layout. Empty land and the two columns remain
# independent of any proposal for a wheel, stadium or future resort.


def controls(grid):
    roads, water, keep, paving, air, taxi, runway, lots, brown, campus = (
        [] for _ in range(10)
    )
    for key, (t, p) in grid.ways.items():
        road = t.get("highway")
        if road and t.get("tunnel") != "yes" and t.get("layer", "0") != "-1":
            if t.get("service") == "parking_aisle":
                paving.append(p.buffer(2.9))
            else:
                roads.append(p.buffer(CLEARANCE.get(road, 6)))
        if t.get("railway") in ("rail", "tram", "monorail"):
            roads.append(p.buffer(4))
        if (
            t.get("leisure") == "swimming_pool"
            or t.get("natural") == "water"
            or t.get("water") == "pool"
        ) and p.area:
            water.append(p.buffer(0.8))
        if key in CLOSED:
            keep.append(p.buffer(2))
        if key in (1563859239, 543644831) or t.get("landuse") == "brownfield":
            brown.append(p)
        if (
            t.get("amenity") == "parking"
            and not t.get("building")
            and p.area > 80
            and key not in {906517755, 1161013373}
        ):
            lots.append((p, SILVER_ROWS.get(key, 5 if key == 29710034 else 6)))
        av = t.get("aeroway")
        if av == "aerodrome":
            campus.append(p)
        if av == "apron":
            air.append(p)
        if av in ("taxiway", "taxilane"):
            taxi.append(p.buffer(3))
        if av in ("runway", "stopway"):
            runway.append(p.buffer(26))
        if av in ("helipad", "jet_bridge", "parking_position"):
            keep.append(p.buffer(2))
    blank = grid.mask(keep + roads + water + runway)
    return (
        blank,
        grid.draw(lots),
        grid.mask(paving),
        grid.mask(brown),
        grid.mask(campus),
        grid.mask(air),
        grid.mask(taxi),
    )


def uprights(grid, out):
    e, n = grid.e, grid.n
    if grid.name == "bay":
        # Concrete pair. Sparse class-filtered returns cluster at 72.3–72.6 m.
        for east, north in ((597.4, 801.8), (591.4, 822.3)):
            dx, dy = e - east, n - north
            hit = (dx / 2.7) ** 2 + (dy / 2.3) ** 2 <= 1
            out[hit] = [COLUMN, 40, 0, 0]
            out[..., 3][hit] = np.rint(8 + dx[hit] * 2).astype("u1")
    if grid.name == "silver":
        # Silverton freeway pylon, measured width and thickness. No animation,
        # time series or LED content can be inferred from a point cloud.
        dx = e + 209.1
        dy = n - 74.1
        hit = (np.abs(dx) < 9.9) & (np.abs(dy) < 1.94)
        out[hit] = [PYLON, 20, 0, 0]
        out[..., 3][hit] = np.rint((dx[hit] + 10) * 9).astype("u1")


def classify(grid, field, buildings):
    e, n = grid.e, grid.n
    r, g, b, ir = field.red, field.green, field.blue, field.nir
    h = field.height
    blocked, row, aisle, brown, airport, apron, taxi = controls(grid)
    out = np.zeros(grid.shape + (4,), "u1")
    if grid.name in AIRFIELD:
        from .airfield import pavement

        pavement(grid, out, field, blocked, buildings, airport, apron, taxi, row, aisle)
        return out
    kind, _rise, plan, facet = np.moveaxis(out, -1, 0)
    if grid.name == "silver":
        roads = blocked.copy()
        precinct = ((e < -128) & (e > -935) & (n > -390) & (n < 222)) | (
            (e >= -934) & (e <= -400) & (n > 238) & (n < 562)
        )
        # Do not project the grade through the highway or interpret the
        # neighbouring residential/RV development as an open parking lot.
        closed = (
            (e > -148)
            | ((n > 96) & (n < 274) & (e > -300) & (n > (-0.47 * e - 6)))
            | ((n < -215) & (e > -739) & (e < -374))
        )
        blocked |= closed
        walks = (e > -345) & (e < -175) & (n > -87) & (n < -31)
        hotel = (e > -690) & (e < -124) & (n > -107) & (n < 202)
    else:
        precinct = (
            ((e > -185) & (e < 470) & (n > 58) & (n < 904))
            | ((e > 504) & (e < 904) & (n > -360) & (n < 1295))
            | ((e > 905) & (e < 1307) & (n > 326) & (n < 1655))
            | ((e > -509) & (e < -302) & (n > -338) & (n < 323))
        )
        # Retain the dated county and MGM areas, in-progress redevelopments,
        # reserved rail and the campus of private aviation outside the review.
        blocked |= (
            ((e > 272) & (e < 428) & (n > 300) & (n < 446))
            | ((e < -245) & (n > 310))
            | ((e < 892) & (n > 1280))
        )
        walks = (e > 139) & (e < 469) & (n > 366) & (n < 813)
        hotel = (e > -185) & (e < 469) & (n > 58) & (n < 904)
    free = precinct & ~airport & ~buildings
    # Coarse mineral colour and independently mapped use must agree. No
    # luminance gradients: shadows, scattered cars, trailers and speculars
    # cannot become part of the permanent surface.
    low = h < 1.6
    warm = (r > b + 14) & (r > 151)
    neutral = (np.abs(r - g) <= 10) & (r < 156) & (r > 64) & (b + 20 >= r)
    grit = nd.uniform_filter(warm.astype("f"), 6) > 0.66
    asphalt = nd.uniform_filter(neutral.astype("f"), 6) > 0.67
    # Only larger contiguous ground units. Exclude deep shadows and allow
    # grade to follow the shared weather and sun as the viewer moves.
    kind[free & grit & low & ~walks] = SAND
    kind[free & asphalt & low] = PAVED
    kind[free & brown & grit & low] = EARTH
    kind[free & walks & (r > 155) & (g > 132) & (b < g + 5) & low] = PROMENADE
    kind[free & hotel & ~walks & (r > 168) & (g > 152) & (r - b < 24) & low] = SLAB
    lot = (row != 0) & ~buildings & (h < 4) & ~airport
    kind[lot] = LOT
    plan[lot] = row[lot]
    facet[lot & aisle] = 1
    # 2024 concrete joints and unpaved infield boundaries in the airfield.
    # Discrete slab families use broad neighbourhood votes. Reserve taxi
    # centerlines, runway shoulders, service roads and parking stands.
    if grid.name in ("corridor", "bay", "hangar"):
        concrete = (g > 178) & (r > 182) & (r - b < 30)
        paving = nd.uniform_filter(concrete.astype("f"), 5) > 0.57
        airport &= ~buildings & (e > 863) & (n < 1660)
        infield = airport & ~apron & (e > 1100) & (n > -378)
        kind[infield & ~paving] = ISLAND
        # The strips on the runway margins use two other aggregate types.
        # Reject individual tyre marks, shadows and dated parked aircraft.
        bare = (kind == ISLAND) & (h < 1)
        light_soil = (r > 166) & (r - b > 12) & (g > 139)
        dark_soil = (r > 87) & (r < 145) & (g > b + 6) & (r > b + 6)
        plan[bare & (nd.uniform_filter(light_soil.astype("f"), 8) > 0.69)] = 1
        plan[bare & (nd.uniform_filter(dark_soil.astype("f"), 8) > 0.69)] = 2
        kind[infield & paving] = SLAB
        kind[apron & airport] = APRON
        plan[(kind == APRON) & paving] = 1
        # The asphalt around the Janet terminal and adjacent parking rows
        # has a different surface from its neighbours.
        west = airport & (e < 1220) & (n > 512) & (n < 867) & ~buildings
        kind[west & (asphalt | (row > 0))] = PAVED
        kind[west & (row > 0)] = LOT
        plan[west & (row > 0)] = 6
        blocked |= taxi & airport
        # Fade into the older surface across the outer margins, never at
        # the two internal tile joins. Four ordered coverage taps stay
        # fixed in world coordinates as the camera moves.
        margin = 1660 - n
        soften = airport & (margin < 96) & np.isin(kind, (ISLAND, SLAB, APRON))
        if soften.any():
            v, u = np.nonzero(soften)
            lattice = np.array([[0, 2], [3, 1]])
            rank = lattice[v % 2, u % 2]
            weight = np.clip(margin[soften] / 96, 0, 1)
            discard = rank + 0.5 > 4 * weight * weight * (3 - 2 * weight)
            out[v[discard], u[discard]] = 0
        # Use the same joined classification on both sides of the old
        # apron boundary, including A and B gates and the landside split.
        if grid.name in ("corridor", "hangar"):
            from .airfield import pavement

            fresh = np.zeros_like(out)
            active = controls(grid)
            pavement(
                grid,
                fresh,
                field,
                active[0],
                buildings,
                active[4],
                active[5],
                active[6],
                row,
                aisle,
            )
            use = (e >= 1900) & (n < 1660) & (fresh[..., 0] != 0)
            out[use] = fresh[use]
    # Near-IR breaks the ambiguity between warm pavement and foliage.
    vegetation = (
        (ir > r * 1.33)
        & (ir >= r + 27)
        & (g > b + 5)
        & (r < 160)
        & (h < 15)
        & (g >= r - 14)
    )
    growth = (
        (nd.uniform_filter(vegetation.astype("f"), 3) > 0.44)
        & (precinct | lot)
        & ~buildings
        & ~airport
    )
    kind[growth] = PLANT
    plan[growth] = np.clip(np.rint(h[growth]), 0, 14).astype("u1")
    from . import aprons, frontage

    if grid.name == "silver":
        frontage.silver(grid, out, blocked, buildings, h)
    if grid.name in ("bay", "north"):
        frontage.east_strip(grid, out, blocked, buildings)
    if grid.name == "hangar":
        # The Onyx pool south of the apartment. The short north inlet
        # stops before the building and the deck remains clear of Reno.
        pool = ((e > 1060.9) & (e < 1074.7) & (n > 1307.6) & (n < 1311.3)) | (
            (e > 1063.9) & (e < 1066.4) & (n > 1311.0) & (n < 1313.1)
        )
        out[pool] = [POOL, 0, 0, 0]
    aprons.fill(grid, out, blocked, buildings)
    out[(blocked & (kind != RETAIN)) | buildings] = 0
    if grid.name == "silver":
        from . import village

        village.finish(grid, out, field, roads, buildings)
    uprights(grid, out)
    return out
