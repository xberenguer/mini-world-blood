"""Registered day tones for clear ground. No image samples enter VGM1."""
import numpy as np
from scipy.ndimage import minimum_filter

from . import east_naip, inner_mask as m, inner_source, lots, pavement_tones as roads

# Zero is transparent. Original daylight brush indices are 1..47 (blocks),
# 48..80 (unmapped earth), 81..97 (sand). Bit 7 protects developed land
# from all 10 m substitutions, even inside a plain ground brush.
BASE = np.repeat(np.array([[189, 164, 147], [210, 181, 158], [230, 193, 163]]), [47, 33, 17], axis=0)
SHIFT = np.r_[np.arange(-23, 24), np.arange(-16, 17), np.arange(-8, 9)]
RAW = BASE + SHIFT[:, None]
DAY = np.vstack(([0, 0, 0], (RAW * 6 - [251, 234, 209]) // 5)).astype("i2")
DX, DY = (a.ravel() for a in np.meshgrid(np.arange(-2, 3), np.arange(-2, 3)))
CENTER = np.flatnonzero((np.abs(DX) <= 1) & (np.abs(DY) <= 1))


def warm(light, redness):
    """Five brightness bands per family. Reserve low saturation for neutrals."""
    rust = 11 + np.searchsorted([142, 168, 187, 201], light, side="right")
    tan = 6 + np.searchsorted([143, 168, 189, 207], light, side="right")
    return np.where(redness >= 53, rust, tan).astype("u1")


def observations(image, u, v):
    """Same ground center, a 3x3 reading, and support from its 5x5 neighborhood."""
    if (len(u) and (u.min() < 2 or v.min() < 2 or u.max() + 2 >= image.shape[1] or
                    v.max() + 2 >= image.shape[0])):
        raise ValueError("Truncated ground observation")
    chip = image[v[:, None] + DY, u[:, None] + DX].astype("i2")
    r, g, b, ir = chip.transpose(2, 0, 1)
    ndvi = (ir - r) * 100 // (ir + r + 1)
    lum = (r + g * 2 + b + 2) // 4
    clipped = (r >= 254) | (g >= 254) | (b >= 254) | (ir >= 254)
    wet = (b > r + 15) & (g > r + 12) & (ir * 100 < g * 65)
    valid = ~(clipped | wet) & (lum >= 65) & (lum < 231) & (ir >= 40)
    foliage = valid & (ndvi >= 27) & (ir >= 100) & (g * 100 >= r * 92)
    bare = valid & (ndvi < 18) & (lum >= 96) & (g * 100 <= r * 112) & (r >= b - 13)
    ordered = np.sort(lum, axis=1)
    iqr = ordered[:, 18] - ordered[:, 6]
    spread = ordered[:, 22] - ordered[:, 2]
    shifted = np.array([np.sort(lum[:, CENTER + k], axis=1)[:, 4] for k in [0, -5, 5, -1, 1]])
    delta = shifted.max(axis=0) - shifted.min(axis=0)
    med = np.sort(chip[:, CENTER], axis=1)[:, 4]
    r, g, b, ir = med.T
    light = (r + g * 2 + b + 2) // 4
    ndvi = (ir - r) * 100 // (ir + r + 1)
    plants = (foliage.sum(axis=1) >= 16) & (foliage[:, CENTER].sum(axis=1) >= 8) & foliage[:, 12]
    plants &= (ndvi >= 31) & (g + 1 >= r) & (g >= b + 7) & (ir >= 135) & (ir < 250)
    plants &= (light >= 65) & (light <= 156) & (iqr <= 28) & (delta <= 18)
    ground = (valid.sum(axis=1) >= 21) & (bare.sum(axis=1) >= 19)
    ground &= (bare[:, CENTER].sum(axis=1) >= 8) & bare[:, 12]
    ground &= (ndvi <= 16) & (light >= 100) & (light <= 222) & (iqr <= 24)
    ground &= (spread <= 48) & (delta <= 18) & (np.abs(lum[:, 12] - light) <= 20)
    mineral = ground & (r - g >= 5) & (g - b >= 6) & (r - b >= 19) & (r - b <= 98) & (r - g <= 60)
    gray = ground & (np.abs(r - g) <= 9) & (np.abs(g - b) <= 11) & (np.abs(r - b) <= 15)
    tone = np.zeros(len(med), "u1")
    tone[plants] = 1 + (light[plants] >= 90).astype("u1")
    tone[gray] = 3 + np.searchsorted([137, 172], light[gray], side="right")
    tone[mineral] = warm(light[mineral], r[mineral] - b[mineral])
    # A mapped, coherent dry region can still contain unrecorded wet or hard
    # surfaces. One conflicting finer reading vetoes the broad prediction.
    dry = (valid.sum(axis=1) >= 19) & (bare.sum(axis=1) >= 16)
    dry &= (bare[:, CENTER].sum(axis=1) >= 6) & bare[:, 12] & (foliage.sum(axis=1) < 4)
    dry &= (iqr <= 30) & (delta <= 22) & (r - b >= 16)
    weak = (iqr > 18) | (delta > 14)
    return np.column_stack((tone, med[:, :3], light, dry, weak)).astype("u1")


def knots(index):
    """Nearest registered 4x2 knot, retaining the one-knot ridge border."""
    y, x = np.divmod(index, m.WIDTH)
    return ((y + lots.OLD[1] + 1) // 2 + 1) * 8195 + (x + lots.OLD[0] + 2) // 4 + 1


def spectrum(words):
    """ESA classes, paired Sentinel red/green, NDVI and brightness."""
    return tuple(((words >> shift) & mask).astype("i2")
                 for shift, mask in ((0, 15), (4, 31), (9, 15), (13, 7)))


def dry_knots(words):
    kind, red, leaf, bright = spectrum(words)
    ok = ((kind == 5) | (kind == 1) | (kind == 2)) & (red >= 8) & (red <= 23)
    return ok & (leaf <= 4) & (bright >= 3), red, bright


# Rounded brightness medians at surveyed dry ground within each retained
# Sentinel light band. Only sufficiently bare non-urban knots can enter.
LIGHT = np.array([0, 0, 0, 154, 177, 195, 206, 217], "i2")


def regional(relief, index):
    """Use the knot itself and at least three consistent cardinal neighbors."""
    at = knots(index)
    ok, red, light = dry_knots(relief[at])
    votes = np.zeros(len(at), "i2")
    sum_red, sum_light = 4 * red, 4 * light
    for off in (-8195, -1, 1, 8195):
        valid, r, n = dry_knots(relief[at + off])
        valid &= (np.abs(red - r) <= 5) & (np.abs(light - n) <= 1)
        votes += valid
        sum_red += np.where(valid, r, red)
        sum_light += np.where(valid, n, light)
    # The red-minus-blue separation rises roughly five levels per
    # spectral bin at the center of the observed dry ground distribution.
    tone = warm(LIGHT[(sum_light + 4) // 8], (sum_red * 5 + 4) // 8 - 21)
    power = 1 + ((votes == 4) & (red >= 10) & (light >= 4)).astype("u1")
    return np.where(ok & (votes >= 3), tone + 16 * power, 0)


def broad(sites, relief):
    # Require an entire 7x5 patch of undeveloped, solar-clear earth. A
    # classified block or man-made site cannot borrow a regional reading.
    clear = minimum_filter((sites >= 48) & (sites <= 97), size=(5, 7), mode="constant", cval=0)
    grid = np.zeros(sites.shape, "u1")
    for row in range(0, m.HEIGHT, 64):
        ids = np.flatnonzero(clear[row:row + 64]).astype("i4") + row * m.WIDTH
        grid.ravel()[ids] = regional(relief, ids)
    return grid


def evidence(reading, spectrum_at):
    tone = reading[:, 0]
    kind, rock, leaf, light = spectrum(spectrum_at)
    clear = (kind != 7) & (kind != 8) & (rock > 0)
    plant = (tone > 0) & (tone <= 2)
    clear &= np.where(plant, (kind != 0) & (leaf >= 4), leaf <= 5)
    consistent = (reading[:, 5] > 0) & (np.abs(reading[:, 4] - LIGHT[light]) <= 32)
    return np.where(clear, tone, 0), consistent


def direct(index, codes, edge, weak, shape):
    """Avoid singletons. Fade one survey window into the union of its neighbors."""
    active = np.flatnonzero(codes)
    clean = codes[active]
    support = np.zeros(len(active), "u1")
    for adjacent in roads.adjacent(index[active], clean, shape):
        support += adjacent == clean
    margin = edge[active]
    power = np.searchsorted([8, 18, 32], margin, side="right").astype("u1")
    moderate = (support < 2) | weak[active] | (clean <= 2)
    power[moderate] = np.minimum(power[moderate], 2)
    use = (support > 0) & (power > 0)
    return index[active[use]], clean[use] + 16 * power[use]


def prepare(index):
    coords = roads.coordinates(index)
    order = np.argsort(coords[:, 0]).astype("i4")
    group = ((index % m.WIDTH // 12 + index // m.WIDTH // 12) % 2).astype("u1")
    return coords, order, coords[order, 0], group


def covered(sites, windows):
    """Visit each location once, keeping memory independent of the window count."""
    result = []
    for row in range(0, m.HEIGHT, 192):
        index = np.flatnonzero(sites[row:row + 192]).astype("i4") + row * m.WIDTH
        points, order, x, _ = prepare(index)
        covered = np.zeros(len(index), bool)
        for key in windows:
            ids, _, _ = roads.window(points, key, order, x)
            covered[ids] = True
        result.append(index[covered])
    return np.concatenate(result)


def local(key, prepared):
    points, order, x, groups = prepared
    ids, u, v = roads.window(points, key, order, x)
    return ids, u, v, groups[ids]


def read(image, u, v, shifts, groups):
    """Apply registration only from the opposite set of road controls."""
    dx, dy = shifts[groups].T
    reading = np.empty((len(u), 7), "u1")
    for start in range(0, len(u), 16000):
        part = slice(start, start + 16000)
        reading[part] = observations(image, u[part] + dx[part], v[part] + dy[part])
    return reading


class Survey:
    def __init__(self, index, relief):
        self.index = index
        self.spectral = relief[knots(index)]
        self.tone = np.zeros(len(index), "u1")
        self.rgb = np.zeros((len(index), 3), "u1")
        self.weak = np.zeros(len(index), bool)
        self.veto = np.zeros(len(index), bool)
        self.visits = np.zeros(len(index), "u1")
        self.edge = np.zeros(len(index), "u1")
        self.aligned = 0
        self.held = None
        self.repeats = []

    def observe(self, key, ids, margin, sample):
        tone, dry = evidence(sample, self.spectral[ids])
        if key == roads.WITHHELD:
            self.held = ids, tone, sample[:, 1:4].copy()
            return
        self.aligned += 1
        self.veto[ids] |= ~dry
        self.weak[ids] |= sample[:, 6] > 0
        repeat = self.visits[ids] > 0
        if np.any(repeat):
            # Measure agreement before applying the consensus veto.
            matched = ids[repeat]
            changed = self.tone[matched] != tone[repeat]
            self.repeats.append((matched, self.tone[matched], tone[repeat], sample[repeat, 1:4]))
            self.tone[matched[changed]] = 0
        first = ids[~repeat]
        self.tone[first] = tone[~repeat]
        self.rgb[first] = sample[~repeat, 1:4]
        self.edge[ids] = np.maximum(self.edge[ids], np.clip(margin, 0, 255))
        self.visits[ids] += 1

    def combine(self, regional_grid):
        """Keep one broad prediction across the coverage boundary."""
        result = regional_grid.copy()
        code = self.tone.copy()
        code[regional_grid.ravel()[self.index] != 0] = 0
        result.ravel()[self.index[self.veto]] = 0
        ids, direct_codes = direct(self.index, code, self.edge, self.weak, result.shape)
        result.ravel()[ids] = direct_codes
        return result


def survey(sites, anchors, relief, photos):
    """Measure aligned, hash-checked 0.9 m RGB and NIR observations offline."""
    index = covered(sites, inner_source.windows())
    study = Survey(index, relief)
    controls = prepare(np.flatnonzero(anchors).astype("i4"))
    terrain = prepare(index)
    for folder, key, pins in inner_source.survey(photos):
        _, x, y, reference = local(key, controls)
        image = east_naip.observation(folder, key, pins)
        hard, _ = roads.neutral(image)
        fit = roads.offsets(hard, x, y, reference)
        if fit is None:
            continue
        shifts = np.stack([fit[:, np.flatnonzero(reference == k)[0]] for k in (0, 1)])
        ids, u, v, groups = local(key, terrain)
        margin = np.minimum.reduce((u, v, key[3] - 1 - u, key[4] - 1 - v)) - 14
        study.observe(key, ids, margin, read(image, u, v, shifts, groups))
    if study.held is None or study.aligned != 175:
        raise ValueError("Unexpected ground registration")
    return study
