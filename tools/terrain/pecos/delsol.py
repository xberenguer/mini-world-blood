"""Del Sol High School, metres from UTM 11N (671000, 3995000)."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd
from shapely.affinity import translate

from ..south_district.roofs import normal

SPORT, PAVING, STAND, SCHOOL = 86, 87, 88, 89
SITE = 27710183


def _ways(grid, key, e, n):
    geometry = translate(grid.ways[key][1], -671000, -3995000)
    return sh.contains_xy(geometry, e, n)


def _diamonds(grid, s, e, n):
    # The mapped pitch envelopes include parts of the old margins. Fit
    # the September fences inside the same school and leave the narrow
    # gravel strips between the new turf and adjacent paths.
    for key, home_e, home_n, clay, width, outline in (
        (
            134658219,
            -507,
            -335,
            2,
            3.8,
            [
                (-516, -234),
                (-457, -233),
                (-445, -234),
                (-432, -239),
                (-422, -246),
                (-414, -255),
                (-410, -264),
                (-407, -277),
                (-406, -339),
                (-465, -348),
                (-516, -350),
                (-522, -345),
                (-523, -306),
            ],
        ),
        (
            134658206,
            -300,
            -299,
            3,
            2.8,
            [
                (-310, -230),
                (-299, -229),
                (-285, -231),
                (-272, -235),
                (-260, -242),
                (-250, -250),
                (-241, -261),
                (-235, -274),
                (-232, -286),
                (-230, -305),
                (-302, -307),
                (-308, -303),
            ],
        ),
    ):
        fence = sh.Polygon(outline)
        s[_ways(grid, key, e, n)] = 13
        s[sh.contains_xy(fence, e, n)] = 7
        field = sh.contains_xy(fence.buffer(-width), e, n)
        s[field] = 11
        a = e - home_e + 0.023 * (n - home_n)
        b = n - home_n - 0.023 * (e - home_e)
        if clay == 2:
            # Turf inside the base paths, with a small red mound.
            r = np.hypot(a - 13, b - 13)
            island = (a > 1.8) & (a < 25) & (b > 1.8) & (b < 25)
            dirt = (r < 29) & (~island | (r < 2.7))
        else:
            dirt = np.hypot(a - 9, b - 9) < 18.5
        s[field & ((dirt & (a > -1.5) & (b > -1.5)) | (np.hypot(a, b) < 3.8))] = clay


def _grounds(grid, e, n, x, y):
    # Local surface codes below 20 are sports and landscaping, 20..23 paving. Unassigned
    # ground keeps its prior material, including the trees between fields.
    s = np.full(e.shape, -1, dtype=np.int8)

    def inside(points):
        return sh.contains_xy(sh.Polygon(points), e, n)

    # West and south parking have distinct axes and separate curb cuts.
    s[inside([(-705, -241), (-672, -240), (-670, -353), (-705, -362)])] = 21
    s[inside([(-705, -391), (-677, -389), (-673, -539), (-702, -540)])] = 22
    s[inside([(-704, -352), (-536, -348), (-536, -367), (-703, -371)])] = 20
    s[inside([(-684, -542), (-418, -535), (-416, -608), (-682, -617)])] = 20
    # Open courtyard, walks and the short paved strip under the stands.
    s[inside([(-597, -441), (-544, -440), (-543, -475), (-598, -476)])] = 23
    s[inside([(-455, -415), (-416, -415), (-413, -493), (-451, -493)])] = 23
    s[inside([(-520, -353), (-397, -348), (-397, -353), (-520, -358)])] = 23

    # Adjacent rectangles are different materials. The eight tennis
    # courts lie inside one green surround, north of six grey courts.
    # The former lawn south of the courts now has pale planting beds
    # around two tan triangles. Keep the service drive immediately south.
    s[_ways(grid, 134658189, e, n)] = 13
    s[inside([(-598, -307), (-609, -342), (-546, -340)])] = 14
    s[inside([(-635, -323), (-642, -339), (-626, -328)])] = 14
    s[inside([(-534, -360), (-464, -362), (-463, -392), (-532, -395)])] = 13
    s[_ways(grid, 134658202, e, n)] = 10
    for key in range(1434959085, 1434959093):
        s[_ways(grid, key, e, n)] = 8
    s[_ways(grid, 134658207, e, n)] = 9

    _diamonds(grid, s, e, n)
    # Practice is its own striped pitch. The access along each side and
    # the curve above the stadium stay out of the green rectangle.
    s[inside([(-400, -227), (-313, -225), (-311, -344), (-398, -347)])] = 13
    s[inside([(-392, -232), (-326, -231), (-324, -343), (-390, -344)])] = 12

    # The track is a pair of semicircles and two straights. The apron
    # intrudes into the green south end, leaving two green corners.
    distance = np.hypot(x, np.maximum(0, abs(y) - 39))
    s[(distance < 51) | ((abs(x) < 66) & (abs(y) < 42))] = 23
    s[(distance < 48) | ((x < -22) & (x > -48) & (y > 38) & (y < 77))] = 4
    s[distance < 38.5] = 5
    s[(distance < 39) & (y < -57) & (np.hypot(x, y + 78) < 20)] = 4
    s[(abs(x) < 29) & (abs(y) < 58)] = 6
    return s


def _roof(cells, at, hit, kind, metres, skin, rear=0):
    # Evaluate normals on a small native-lattice window, never on a
    # 1216 x 768 sheet for a single building. Preserve the packed edge.
    if not hit.any():
        return
    i, j = (axis[hit] for axis in at)
    i, j = i - i.min() + 6, j - j.min() + 6
    cover = np.zeros((i.max() + 7, j.max() + 7), dtype=bool)
    cover[i, j] = True
    axis, edge = normal(cover)
    if rear:
        # Suppress isolated returns without borrowing heights from the
        # neighbouring gym, yard or lower roof across a gap.
        local = np.zeros(cover.shape, dtype="f")
        local[i, j] = metres
        nearest = nd.distance_transform_edt(
            ~cover, return_distances=False, return_indices=True
        )
        metres = nd.median_filter(local[tuple(nearest)], 3)[i, j]
        skin = np.where(metres > 11.8, 2, np.where(metres >= 9.0, 1, 0))
    lift = np.maximum(1, np.rint(0.55 * metres)).astype("u1")
    if rear:
        # Only the back edge needs the minimum old lift. Lower decks
        # inside the footprint keep their independently measured level.
        lift[~cover[i - 1, j]] = np.maximum(lift[~cover[i - 1, j]], rear)
    cells[hit, 0] = kind
    cells[hit, 1] = lift
    cells[hit, 2] = skin
    cells[hit, 3] = axis[i, j] | (np.rint(edge[i, j]).clip(1, 15).astype(int) << 4)


def _school(grid, cells, at, free, e, n, z):
    # The three original registered outlines include a real gap around
    # the court. Keep their minimum rear lifts so no old top peeks out.
    for key, rear, maximum in (
        (382961540, 3, 11.7),
        (382961541, 4, 12.5),
        (382961542, 4, 14.2),
    ):
        hit = grid.mask([grid.ways[key][1]])[at] & free
        h = z[hit]
        good = np.isfinite(h) & (h > 4.0) & (h < 15.0)
        if not good.any() or good.mean() < 0.65:
            continue
        h = np.where(good, h, np.median(h[good])).clip(4.8, maximum)
        if key == 382961541:
            # The broad 9.8 m deck straddles the 5/6 lift threshold.
            h[(h >= 9.4) & (h < 10.5)] = 9.8
        _roof(cells, at, hit, SCHOOL, h, 0, rear)

    # Only the east end of the long narrow white strip is raised in B22.
    # The continuation in NAIP has no measured roof height.
    strip = (e > -482.5) & (e < -464) & (abs(n + 411 - 0.023 * (e + 473)) < 4.2)
    hit = strip & free
    confirmed = (z[hit] > 3.5) & (z[hit] < 5.0)
    if confirmed.any() and confirmed.mean() > 0.55:
        _roof(cells, at, hit, SCHOOL, np.median(z[hit][confirmed]), 3)


def _stands(cells, at, free, x, y, z):
    # B22 sections across the seats rise outwards from the track, with
    # a short higher back on the west. Reject isolated tall pole returns.
    for side, inside, outside, low, high, gradient in (
        (-1, 49, 64, -42, 35, 0.43),
        (1, 53, 66, -38, 37, 0.40),
    ):
        across = side * x
        hit = free & (across > inside) & (across < outside) & (y > low) & (y < high)
        observed = z[hit]
        reliable = (observed > 0.5) & (observed < 12.0)
        if not reliable.any() or reliable.mean() < 0.55:
            continue
        ramp = 0.8 + gradient * (across[hit] - inside)
        h = np.where(reliable, observed.clip(ramp - 0.8, ramp + 0.8), ramp)
        back = (side < 0) & (across[hit] > 61) & (abs(y[hit] + 4) < 7) & (observed > 8)
        h[back] = observed[back].clip(8, 11.2)
        _roof(cells, at, hit, STAND, h, np.where(back, 2, int(side > 0)))


def finish(grid, data, roads):
    """Apply the registered campus and return the number of changed half-samples."""
    if SITE not in grid.ways:
        return 0
    at = np.nonzero(grid.mask([grid.ways[SITE][1]]))
    cells = data[at]
    e, n = grid.e[at], grid.n[at]
    x = e + 366 + 0.023 * (n + 442)
    y = n + 442 - 0.023 * (e + 366)
    # Protect active detail, housing and the two existing red shelters.
    free = (cells[:, 0] < 16) & (cells[:, 1] == 0) & (cells[:, 3] == 0) & ~roads[at]
    free &= ~((abs(e + 424) < 20) & (abs(n + 505) < 6))
    free &= ~((abs(e + 309) < 19) & (abs(n + 525) < 6))
    if not free.any():
        return 0
    skin = _grounds(grid, e, n, x, y)
    grade = free & (skin >= 0)
    cells[grade, 0] = np.where(skin[grade] >= 20, PAVING, SPORT)
    cells[grade, 2] = skin[grade] % 20
    z = grid.height[at]
    _stands(cells, at, free, x, y, z)
    _school(grid, cells, at, free, e, n, z)
    changed = free & (cells[:, 0] >= SPORT)
    data[at[0][changed], at[1][changed]] = cells[changed]
    return int(changed.sum())
