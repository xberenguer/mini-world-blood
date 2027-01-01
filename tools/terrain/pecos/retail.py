"""Three Pecos retail sites. East and north metres from UTM 11N 671000, 3995000."""

import numpy as np
import shapely as sh

from ..south_district.roofs import normal

LOT, APRON = 11, 12
PLAZA, DEPOT, CLUB, COVER = 90, 91, 92, 93
DECK, EQUIPMENT, TILE, ORANGE, PALE, SHADE, CREST, TRIM = range(8)


class _Site:
    """Work on one small set of half-samples, including its old mapped edges."""

    def __init__(self, grid, at, kind):
        self.at = at
        self.kind = kind
        self.e, self.n = grid.e[at], grid.n[at]
        self.z = grid.height[at]
        self.ways = grid.ways
        self.mapped = np.zeros(self.e.size, bool)
        self.cells = np.zeros((self.e.size, 4), dtype="u1")
        self.metres = np.zeros(self.e.size, dtype="f")

    def way(self, key):
        # Track only known, replaced outlines. A neighboring generic building
        # inside a paving envelope must keep its own roof.
        if key not in self.ways:
            return np.zeros_like(self.mapped)
        geom = self.ways[key][1]
        hit = sh.contains_xy(geom, self.e + 671000, self.n + 3995000)
        self.mapped |= hit
        return hit

    def box(self, west, south, east, north):
        return (self.e >= west) & (self.e < east) & (self.n >= south) & (self.n < north)

    def polygon(self, points):
        return sh.contains_xy(sh.Polygon(points), self.e, self.n)

    def pave(self, hit, kind=LOT):
        self.cells[hit] = (kind, 0, self.kind - PLAZA, 0)

    def bays(self, cross, along, axes, start, end, angled=False):
        # The observed aisle centres determine where each double bank ends.
        # Store only the soft contribution of narrow stall paint, never cars.
        idx = np.searchsorted(axes, cross)
        inside = (idx > 0) & (idx < len(axes)) & (along > start) & (along < end)
        idx = idx.clip(1, len(axes) - 1)
        delta = cross - (np.take(axes, idx) + np.take(axes, idx - 1)) / 2
        hit = inside & (abs(delta) < 5.45) & (self.cells[:, 0] == LOT)
        line = along[hit]
        if angled:
            # The two banks beside the middle drive have the same slant.
            sign = np.where(idx[hit] % 2 == 1, 1, -1)
            sign[idx[hit] >= 6] *= -1
            line = 0.84 * line - 0.545 * sign * delta[hit]
        d = abs(line - 2.8 * np.rint(line / 2.8))
        ink = np.maximum(0, 1 - d / 1.12)
        spine = np.maximum(0, 1 - abs(delta[hit]) / 1.1)
        self.cells[hit, 3] = np.rint(16 * np.maximum(ink, spine))

    def roof(self, hit, h, skin=DECK, kind=None):
        self.metres[hit] = h
        self.cells[hit] = (kind or self.kind, round(h * 0.55), skin, 0)

    def write(self, data, roads):
        # The generic outline can straddle both sides of the fit, most
        # visibly on the west service recess at Sam's Club.
        old = data[self.at]
        k, h, _, detail = old.T
        generic = (k >= 72) & (k <= 85) & (h > 0)
        replace = self.mapped & generic
        cells = self.cells
        self.pave(replace & (cells[:, 0] == 0), APRON)
        roof = cells[:, 1] > 0
        free = (k < LOT) & (h == 0) & (detail == 0) & (k != 5) & (k != 6)
        # Keep tree crowns and isolated high returns out of the lot paint.
        free &= roof | ~(self.z > 2.5)
        write = (
            (replace | free | (roof & generic)) & ~roads[self.at] & (cells[:, 0] != 0)
        )
        if not write.any():
            return 0
        if roof.any():
            i, j = (a[roof] for a in self.at)
            i, j = i - i.min() + 6, j - j.min() + 6
            mask = np.zeros((i.max() + 7, j.max() + 7), bool)
            mask[i, j] = True
            direction, depth = normal(mask)
            edge = np.rint(depth[i, j]).clip(1, 15).astype(int)
            cells[roof, 3] = direction[i, j] | (edge << 4)

            # Use the actual interior laser peaks. Rim heights and lower
            # awnings are independent of the mechanical equipment.
            z = self.z
            limit = {PLAZA: 10.2, DEPOT: 10.8, CLUB: 12.3}[self.kind]
            plant = (cells[:, 2] == DECK) & (cells[:, 3] >= 32) & roof
            plant &= (z > self.metres + 1.25) & (z <= limit + 0.1)
            cells[plant, 1] = np.rint(0.55 * z[plant])
            cells[plant, 2] = EQUIPMENT
        # Only a newly open portion of the old outline may replace
        # a closed ground tap. Preserve the low stripe byte separately.
        cut = replace & ~roof & ((cells[:, 0] == LOT) | (cells[:, 0] == APRON))
        if (cells[cut, 3] > 16).any():
            raise ValueError("Unexpected retail paving detail")
        cells[cut, 3] |= 128
        data[tuple(axis[write] for axis in self.at)] = cells[write]
        return int(write.sum())


def _plaza(s):
    s.pave(s.box(-260, 79, -42, 179))
    s.pave(s.box(-288, 15, -43, 80), APRON)
    e = s.e + 0.011 * (s.n - 83)
    s.bays(e, s.n, [-256, -237, -217, -199, -181, -160], 87, 165)
    s.bays(e, s.n, [-160, -142, -123, -104], 87, 116)
    s.bays(e, s.n, [-104, -85], 87, 165)
    for key in (1417441552, 1417441551, 1417441550, 1417441549, 1265032021):
        s.way(key)
    # EōS, short west annex and stepped east shops. The service recess
    # behind the lower connector remains open.
    main = s.polygon(
        [
            (-250, 18),
            (-242, 16),
            (-157, 17),
            (-157, 41),
            (-124, 41),
            (-124, 25),
            (-77, 26),
            (-77, 18),
            (-57, 18),
            (-58, 69),
            (-157, 69),
            (-157, 73),
            (-163, 73),
            (-163, 78),
            (-219, 77),
            (-219, 72),
            (-242, 72),
            (-242, 74),
            (-263, 74),
            (-263, 48),
            (-242, 48),
            (-242, 29),
            (-249, 29),
        ]
    )
    s.roof(main, 7.8)
    s.roof(main & (s.e < -242) & (s.n > 40), 5.4)
    s.roof(main & (s.e >= -157), 5.6)
    s.roof(main & (s.e >= -124) & (s.e < -77), 6.7)
    s.roof(main & (s.n > 72), 6.4, TILE)
    s.roof(s.box(-209, 73, -177, 75), 10.7, CREST)
    s.roof(s.box(-157, 69, -124, 73), 4.1, TILE, COVER)
    s.roof(s.box(-124, 69, -58, 73), 6.3, TILE)
    s.roof(s.box(-59, 18, -55, 69), 5.5, TILE)
    west = s.way(1265032022)
    s.roof(west, 5.1)
    s.roof(west & (s.e > np.where(s.n > 135, -265, -270)), 6.8, TILE)
    for key, height in ((1250692872, 6.2), (1250692873, 6.1), (1250692874, 5.1)):
        s.roof(s.way(key), height, PALE if key == 1250692874 else DECK)


def _depot(s):
    s.pave(s.box(-105, -522, -29, -333))
    s.pave(s.box(-190, -516, -105, -341), APRON)
    n = s.n - 0.02 * (s.e + 100)
    s.bays(n, s.e, [-388, -368, -349], -97, -40)
    s.bays(n, s.e, [-510, -490, -470, -451, -433], -100, -40)
    for key in (1253791504, 1253791507):
        s.way(key)
    s.roof(
        s.polygon(
            [
                (-189.5, -342),
                (-114, -341),
                (-111.5, -474),
                (-168, -475),
                (-168, -479),
                (-186.5, -480),
            ]
        ),
        8.1,
    )
    # Distinguish the narrow raised fascia from the two lower east eaves.
    s.roof(s.box(-114, -403, -110, -345), 4.8, TRIM, COVER)
    s.roof(s.box(-114, -381, -99, -356), 5.4, ORANGE, COVER)
    s.roof(s.box(-112, -471, -109, -433), 4.8, TRIM, COVER)
    s.roof(s.box(-113.4, -470, -111.6, -437), 11.2, TRIM)
    # The garden parcel extends farther south than its roofs.
    s.roof(
        s.polygon([(-168, -475), (-112, -474), (-112, -485), (-168, -485)]),
        7.4,
        ORANGE,
        COVER,
    )
    s.roof(s.box(-120, -502, -113, -485), 5.0, PALE, COVER)
    s.roof(s.box(-154, -501, -123, -485), 4.0, SHADE, COVER)


def _club(s):
    s.pave(
        s.polygon(
            [
                (-327, 1449),
                (-289, 1363),
                (-203, 1366),
                (-133, 1373),
                (-141, 1503),
                (-327, 1503),
            ]
        )
    )
    s.pave(s.box(-125, 1305, -76, 1343))
    s.pave(s.box(-271, 1246, -133, 1361), APRON)
    e = s.e + 0.035 * (s.n - 1370)
    n = s.n - 0.035 * (s.e + 203)
    s.bays(
        e,
        n,
        [-292, -272, -255, -239, -222, -202, -185, -167, -151, -134],
        1376,
        np.where(e < -255, 1449, 1494),
        angled=True,
    )
    s.way(273397864)
    s.roof(
        s.polygon(
            [
                (-270, 1246),
                (-133, 1253),
                (-138, 1360),
                (-257, 1354),
                (-256, 1325),
                (-247, 1325),
                (-243.5, 1260),
                (-271, 1259),
            ]
        ),
        8.9,
    )
    s.roof(s.box(-170, 1359, -147, 1364), 5.4, PALE, COVER)
    s.roof(s.box(-170, 1364, -147, 1366), 9.7, CREST)
    s.roof(s.way(1017043159), 4.8, PALE, COVER)


def finish(grid, data, roads):
    """Refine surveyed retail roofs and open lots. Return changed half-samples."""
    count = 0
    for kind, paint, west, south, east, north in (
        (PLAZA, _plaza, -292, 12, -39, 182),
        (DEPOT, _depot, -194, -525, -25, -330),
        (CLUB, _club, -331, 1241, -73, 1507),
    ):
        at = np.nonzero(
            (grid.e >= west) & (grid.e <= east) & (grid.n >= south) & (grid.n <= north)
        )
        if at[0].size:
            site = _Site(grid, at, kind)
            paint(site)
            count += site.write(data, roads)
    return count
