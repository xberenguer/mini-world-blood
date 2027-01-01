"""Measured additions only. No filling of gaps in existing building plans."""

from collections import defaultdict

from .masks import mask
from .sources import LEFT, TOP, ZONE, np, project, sh

HOSPITAL = (658140.0, 3995689.8)
DURANGO = (657634.8, 3995470.2)
SAWYER = (658560.0, 3995460.0)
EARL = (658530.0, 3996270.0)


def local(g, site):
    """North-up 60 cm ortho pixel boundaries to UTM 11N."""
    return sh.transform(
        g, lambda u, v: (site[0] + 0.6 * u, site[1] - 0.6 * v), interleaved=False
    )


def sw_wing():
    # The main Overture polygon stops at the hinge. This diagonal bright
    # block in NAIP has four B22 returns, separate from the tan roof.
    return local(
        sh.Polygon(
            [
                (198, 655),
                (206, 635),
                (317, 570),
                (337, 567),
                (341, 587),
                (340, 613),
                (222, 688),
                (211, 677),
            ]
        ),
        HOSPITAL,
    )


def selected(pts, shape):
    return pts[sh.contains_xy(shape, pts[:, 0], pts[:, 1])]


def insert(plan, heading, key, material, hits, j, i):
    meters = float(np.median(hits[:, 2]))
    code = int(0.55 * meters + 0.5)
    assert len(hits) >= 2 and 1 <= code <= 18
    ok = ~plan.blocked[j, i] & (plan.guard.rise[j, i] == 0) & (plan.rise[j, i] == 0)
    minimum = 0.80 * len(i) if key == "small_roof" else 1
    count = plan.roof(j[ok], i[ok], key, material, code, minimum)
    if count:
        plan.audit.append(
            {
                "source": heading,
                "material": material,
                "hits": len(hits),
                "height_m": round(meters, 2),
                "code": code,
                "raw": len(i),
                "written": count,
            }
        )
    return count


def primary(plan, buildings, pts, ph):
    medical = buildings[5, 8268][1]
    school = max(sh.get_parts(buildings[5, 7101][1]), key=lambda p: p.area)
    wing = sw_wing()
    assert not wing.intersects(medical)

    # Each height break follows the large rectangular roof joins. Keep
    # the original irregular outline and recesses, including the L at
    # the high school. Its two detached eastern blocks already exist.
    def paint(name, site, outline, divisions, kind):
        h = selected(pts, outline)
        j, i = np.nonzero(mask([project(outline)]))
        u, v = (ph.e[j, i] - site[0]) / 0.6, (site[1] - ph.n[j, i]) / 0.6
        a, b = (h[:, 0] - site[0]) / 0.6, (site[1] - h[:, 1]) / 0.6
        used = np.zeros(len(j), int)
        for label, color, count, choose in divisions:
            m = choose(u, v)
            hits = h[choose(a, b)]
            used += m
            assert len(hits) == count and ph.white[j[m], i[m]].mean() > 13
            written = insert(plan, name + label, kind, color, hits, j[m], i[m])
            assert written > 0.78 * m.sum()
        assert np.all(used == 1)

    paint(
        "5/8268 ",
        HOSPITAL,
        medical,
        [
            ("west", "civic_cap", 8, lambda u, v: u < 422),
            ("east", "civic", 4, lambda u, v: (u >= 422) & (v < 616)),
            ("annex", "civic", 2, lambda u, v: (u >= 422) & (v >= 616)),
        ],
        "medical_roof",
    )
    paint(
        "NAIP ",
        HOSPITAL,
        wing,
        [("SW wing", "light_roof", 4, lambda u, v: u > 0)],
        "medical_roof",
    )
    paint(
        "5/7101 ",
        DURANGO,
        school,
        [
            ("west", "white_roof", 10, lambda u, v: u < 300),
            ("north", "light_roof", 3, lambda u, v: u >= 300),
        ],
        "school_roof",
    )


def small_material(rgbn):
    r, g, b, _ = np.median(rgbn, axis=0)
    if r > 210 and g > 205 and b > 190:
        return "light_roof"
    if b > r + 16:
        return "blue_roof"
    if r > 200 and b > 155:
        return "civic"
    if r > g + 28 and g > b + 8:
        return "red_tile" if r < 160 else "tile"
    if r > b + 18:
        return "taupe_roof"
    return "cool_roof" if g > 158 else "gray_roof"


def small(plan, buildings, pts, ph):
    # Have at least two spatially distinct returns INSIDE this specific
    # outline. Reject tree crowns, pools, deep shade, any prior structure
    # and any outline without a coherent height. No Overture height
    # estimates or nearest-neighbour extrapolation.
    records = sorted(buildings)
    tree = sh.STRtree([buildings[k][1] for k in records])
    by_key = defaultdict(list)
    for first in range(0, len(pts), 16384):
        points, keys = tree.query(
            sh.points(pts[first : first + 16384, :2]), predicate="within"
        )
        for index, k in zip(points, keys):
            by_key[records[k]].append(first + int(index))
    blocked = plan.blocked
    existing = plan.guard.home | plan.guard.occupied
    for key in sorted(by_key):
        indices = by_key[key]
        meta, outline = buildings[key]
        if (
            len(indices) < 2
            or meta[0] not in (None, "house", "retail", "commercial")
            or outline.geom_type != "Polygon"
            or not 55 <= outline.area <= 1800
            or not ZONE.contains(outline)
        ):
            continue
        xmin, ymin, xmax, ymax = project(outline).bounds
        x, y = max(0, int(np.floor(xmin)) - LEFT), max(0, int(np.floor(ymin)) - TOP)
        q = np.s_[y : int(np.ceil(ymax)) + 1 - TOP, x : int(np.ceil(xmax)) + 1 - LEFT]
        j, i = np.nonzero(sh.contains_xy(outline, ph.e[q], ph.n[q]))
        j, i = j + y, i + x
        if (
            len(i) < 6
            or np.any(existing[j, i])
            or np.any(plan.rise[j, i])
            or blocked[j, i].mean() > 0.2
        ):
            continue
        hits = selected(pts[indices], outline.buffer(-0.9))
        if len(hits) < 2 or np.hypot(*np.ptp(hits[:, :2], axis=0)) < 3:
            continue
        med = np.median(hits[:, 2])
        if not 2.3 <= med <= 15 or np.mean(np.abs(hits[:, 2] - med) < 1.8) < 0.8:
            continue
        dry = (ph.live[j, i] < 6) & (ph.aqua[j, i] < 4) & (ph.clear[j, i] > 16)
        if dry.mean() < 0.8:
            continue
        tone = small_material(ph.rgbn[j[dry], i[dry]])
        insert(plan, f"{key[0]}/{key[1]}", "small_roof", tone, hits, j, i)


def apply(plan, buildings, pts, ph):
    primary(plan, buildings, pts, ph)
    small(plan, buildings, pts, ph)
