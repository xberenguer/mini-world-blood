"""Measure broad material changes without baking in the acquisition sun."""

from scipy import ndimage as nd

from .buildings import sw_wing
from .masks import mask
from .plate import CATEGORY, KEY, RGB
from .sources import HEIGHT, LEFT, TOP, WIDTH, np, project, world


def reserved_outlines(ways, buildings):
    # Include outlines that did not qualify for a new height. Do not
    # turn an uncertain building into a flat patch of sand or planting.
    roofs = [project(g) for _, g in buildings.values()]
    roofs += [
        project(g)
        for t, g in ways.values()
        if ("building" in t or "building:part" in t) and g.area > 0
    ]
    roofs.append(project(sw_wing()))
    return mask(roofs)


def substantial(m, minimum):
    groups, _ = nd.label(m)
    return m & (np.bincount(groups.ravel())[groups] >= minimum)


def earth(plan, ph, available):
    # Normalize away grey attenuation, then sample the fraction of
    # warm alluvium vs lighter grading at this spot. Only chromatic
    # ratios enter the soil mix, never brightness or a luminance edge.
    r, g, b, n = ph.bands()
    valid = (
        (ph.sand >= 15)
        & (ph.clear >= 21)
        & (r >= 150)
        & (n >= 120)
        & (ph.live <= 3)
        & (ph.aqua <= 1)
        & (r - g <= 0.207 * r)
        & (r - b < 0.46 * r)
    )
    # Reject isolated returns between other materials. Filtering uses
    # the full survey so a road exclusion cannot tint adjacent lots.
    groups, _ = nd.label(valid & available, structure=np.ones((3, 3)))
    j, i = np.nonzero(valid & available & (np.bincount(groups.ravel())[groups] >= 12))
    warmth = 100 * (r[j, i] - b[j, i]) / r[j, i]
    bins = np.clip(np.rint((warmth - 14) / 1.5), 0, 16) * 1.5 + 14
    table = RGB[[KEY[k] for k in ("fill", "graded", "sand", "alluvium")]]
    for channel in range(6):
        value = np.interp(bins, (14, 23, 31, 38), table[:, channel])
        plan.ink[j, i, channel] = np.rint(value).astype("u1")
    plan.role[j, i] = CATEGORY["soil"]


def apply(plan, ph, ways, buildings):
    outlines = reserved_outlines(ways, buildings)
    free = ~outlines & ~plan.blocked & (plan.rise == 0)
    earth(plan, ph, free)
    r, g, b, n = ph.bands()
    # Use true NIR vegetation as a grade material. No inference of a
    # tree trunk, species, shadow side or height from spectral response.
    live = substantial((ph.live >= 14) & (ph.clear >= 17) & (n >= 85), 2) & free
    plan.flat(live, "planting", "shrub")
    plan.flat(live & (ph.live >= 19), "planting", "grass")
    plan.flat(
        live & (ph.live >= 21) & ((n - r) * 100 > 53 * (n + r)), "planting", "foliage"
    )
    # Strong visible cyan and strong NIR absorption together distinguish
    # open pools from the blue court surfacing and blue metal roofs.
    pool = (ph.aqua >= 13) & (b > r + 42) & (g > 110) & (n < 72) & (g > 2 * n)
    plan.flat(substantial(pool, 3) & free, "water", "water")
    return outlines


def reject_obstacles(plan, pts):
    # A high return can be an unmodelled overhang or crown. Keep the
    # registered vegetation but never replace it with dry soil or pool.
    x, y = np.rint(world(pts[:, 0], pts[:, 1])).astype("i4")
    ok = (
        (x >= LEFT)
        & (x < LEFT + WIDTH)
        & (y >= TOP)
        & (y < TOP + HEIGHT)
        & (pts[:, 2] > 2.8)
    )
    i, j = x[ok] - LEFT, y[ok] - TOP
    skip = np.isin(plan.role[j, i], [CATEGORY[s] for s in ("soil", "water", "campus")])
    plan.role[j[skip], i[skip]] = 0
