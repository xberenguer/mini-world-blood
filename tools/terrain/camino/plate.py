"""Restrained, unlit endpoint materials. Only the renderer supplies shade."""

from .sources import SHAPE, X, Y, np

# Material codes are assigned from area measurements. No pixels from an
# orthophoto, cast tones, night lamps, window patterns or objects in motion.
PALETTE = {
    "alluvium": (0xC69F7B, 0x202134),
    "sand": (0xD5B28B, 0x232437),
    "graded": (0xDAC1A0, 0x242539),
    "fill": (0xE0CAAD, 0x25263A),
    "gravel": (0xB7A188, 0x202134),
    "shrub": (0x8A845A, 0x1A202A),
    "foliage": (0x586B45, 0x10191F),
    "grass": (0x637D47, 0x101B20),
    "worn": (0x83845B, 0x182129),
    "water": (0x448092, 0x0B2335),
    "paving": (0x92857C, 0x1E1F32),
    "apron": (0xB0A092, 0x222337),
    "walk": (0xC6B7A4, 0x27283A),
    "lot": (0x776D6A, 0x1A1C2D),
    "yard": (0x807673, 0x1D1E30),
    "stripe": (0xBEB6A6, 0x292939),
    "pad": (0x999892, 0x232737),
    "infield": (0xB47654, 0x2A1D25),
    "clay": (0xBF916C, 0x2B232B),
    "dirt": (0xBA8056, 0x2C2026),
    "court": (0x655C79, 0x171827),
    "mat": (0x536F58, 0x101D24),
    "chalk": (0xB3B3A0, 0x292932),
    "turf": (0x405F43, 0x0A151B),
    "green": (0x557940, 0x0E191C),
    "navy": (0x3C485D, 0x0F1322),
    "north_paint": (0x827358, 0x201D25),
    "south_paint": (0x95835C, 0x252226),
    "track": (0xA4564D, 0x23191F),
    "trackline": (0xA96755, 0x281C23),
    "rail": (0x958C82, 0x202234),
    "seating": (0xC9C3B6, 0x313143),
    "civic": (0xD2C8B5, 0x303044),
    "civic_cap": (0xDAD0BD, 0x343449),
    "cladding": (0xBFB4A0, 0x292A3C),
    "light_roof": (0xE4DDCE, 0x39394B),
    "white_roof": (0xEBE6DC, 0x3D3E50),
    "tile": (0xB38468, 0x2B2231),
    "red_tile": (0xAB715A, 0x271E2A),
    "taupe_roof": (0xB39E90, 0x262637),
    "gray_roof": (0x9F948D, 0x232435),
    "cool_roof": (0xBDBBB3, 0x2B2B3D),
    "blue_roof": (0x586E83, 0x161B2D),
}
KEY = {k: i for i, k in enumerate(PALETTE)}
RGB = np.array(
    [
        [(color >> shift) & 255 for color in pair for shift in (16, 8, 0)]
        for pair in PALETTE.values()
    ],
    "u1",
)

TYPES = (
    "untouched",
    "soil",
    "planting",
    "water",
    "campus",
    "playing_surface",
    "heliport",
    "medical_roof",
    "school_roof",
    "small_roof",
)
CATEGORY = {s: i for i, s in enumerate(TYPES)}


class Patch:
    """One ground-plan owner per pixel. Explicit features override soil."""

    def __init__(self, guard):
        self.guard = guard
        self.blocked = guard.reserve()
        self.role = np.zeros(SHAPE, "u1")
        self.ink = np.zeros((*SHAPE, 6), "u1")
        self.rise = np.zeros(SHAPE, "u1")
        self.audit = []

    def flat(self, area, kind, tone):
        ok = area & ~self.blocked & (self.rise == 0)
        self.role[ok] = CATEGORY[kind]
        self.ink[ok] = RGB[KEY[tone]]

    def mixed(self, j, i, kind, samples):
        # Fine geometry and paint get integrated before the night/day
        # endpoints are packed. No line is expanded to a full world cell.
        assert not np.any(self.blocked[j, i]) and not np.any(self.rise[j, i])
        self.role[j, i] = CATEGORY[kind]
        self.ink[j, i] = np.rint(RGB[samples].mean(axis=1)).astype("u1")

    def roof(self, j, i, kind, tone, code, minimum=1):
        assert 1 <= code <= 18 and not np.any(self.blocked[j, i])
        assert not np.any(self.rise[j, i]) and not np.any(self.guard.rise[j, i])
        # Do not place a projected face across a reserved road, an existing
        # building, or a landmark. One native row is two half-rows of rise.
        ok = np.ones(len(j), bool)
        for step in range(1, 1 + (code + 1) // 2):
            ok &= (j >= step) & ~self.blocked[np.maximum(j - step, 0), i]
        j, i = j[ok], i[ok]
        if len(j) < minimum:
            return 0
        self.ink[j, i] = RGB[KEY[tone]]
        self.role[j, i] = CATEGORY[kind]
        self.rise[j, i] = code
        return len(j)

    def rows(self):
        j, i = np.nonzero(self.role)
        x, y = X[0, i], Y[j, 0]
        # Neutral, nondirectional map grain keyed to the absolute grid.
        # It is intentionally much smaller than the difference between
        # two neighbouring material classes.
        a = x.astype("u4") * 747796405 + y.astype("u4") * 2891336453
        v = ((a >> ((a >> 28) + 4)) ^ a) * 277803737
        grain = (((v >> 22) ^ v) % 9).astype("i2") - 4
        rgb = self.ink[j, i].astype("i4")
        rgb[:, :3] += grain[:, None]
        rgb[:, 3:] += np.trunc(grain[:, None] / 3).astype("i4")
        assert np.min(rgb) >= 0 and np.max(rgb) < 256
        values = rgb.reshape(-1, 2, 3) @ np.array([65536, 256, 1], "i4")
        return np.column_stack((x, y, values, self.rise[j, i])).astype("i4")
