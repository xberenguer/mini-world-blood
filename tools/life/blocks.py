"""Compare two native Vegas --zoom-views proofs of the same instant.

Keep each run's stderr and original PPM names together. Use identical maps,
weather, timetables and camera history, changing only the subject of the test.
For example, capture --zoom-views 1798488000000 6900 4400 128 in two folders.

    python3 -B tools/life/blocks.py old/view-proof-0.ppm new/view-proof-0.ppm \
        --before-log old/run.log --after-log new/run.log --quiet quiet

The masks are fixed before counting trips. They use *world* pixel edges at 1x.
City 1 source samples span two pixels. A camera pan is the world position of
the upper left corner at 1x. Wider fields keep its centre until a map edge
is reached. Count complete 5 by 7 cells with centres inside the mask. A
site narrower or shorter than a single cell instead includes every cell it
touches and is marked mixed. Such a change may come from outside that site.
Nested and overlapping masks are not independent evidence.

mean12 tests a change in a cell's average colour. glyph12 instead looks for
a redistributed stroke with at least three changed pattern pixels and RMS
luma change of 12 after removing the cell-wide shift. These are diagnostic
thresholds for reviewing footage, not a human perception model.

Geometry outside the illustrated plate uses the 26 Dec 2026 Geofabrik Nevada
extract (© OpenStreetMap contributors, ODbL, see MAP.md) and strip_xy /
site_origin. Four ordinary streets are closest by way midpoint to offsets
of ±0.0045 degrees on each axis around (36.01169, -115.16552). Belle Springs
is a holdout selected by the lowest SHA-256 of '2027-01-01:silverado:WAYID'
among the 42 candidate two-way residential midpoints within 750 m. These are
camera controls. Neither a mapped street nor one changed cell proves a trip.
"""

import argparse
from dataclasses import asdict, dataclass
from functools import lru_cache
import json
import math
from pathlib import Path
import re


WIDTH, HEIGHT = 2560, 1664
# src/valleytiles.blood and src/valleypan.blood. Last legal camera pan,
# not the far edge of the terrain. --zoom-views always selects ridge_pan.
X_RANGE = (-18944 * 2, 13824 * 2 - WIDTH)
Y_RANGE = (-10752 * 2, 10752 * 2 - HEIGHT)
# region_stop in src/citylens.blood. Fields below 128 are diagnostic
# enlargements, never evidence of visibility at the regular camera stops.
STOPS = (128, 160, 192, 224, 256, 320, 384, 512, 640, 768, 1024, 1280, 1536, 2048, 2560, 3072, 3309)
FIELDS = (32, 64) + STOPS
HEADER = b"P6\n2560 1664\n255\n"
FRAME = re.compile(r"(view-proof(?:-\d+)?\.ppm) · (\d+) × (\d+) · UTC ms (\d+) · camera (-?\d+),(-?\d+)")
LENS = re.compile(r"Lens (\d+)/128 · \d+ us · \d+ terrain misses")


def near(x, y, half_width=24, half_height=21):
    """A fixed world rectangle around the centre of a named 1x camera."""
    u, v = x + WIDTH // 2, y + HEIGHT // 2
    return u - half_width, v - half_height, u + half_width, v + half_height


SITES = {
    # Illustrated Strip. Use the registered berth from docs/RIDERS.md
    # (856.27,529.01) and the Rio surface lot, source [340,450) x [550,650).
    "paris": (1683, 1035, 1743, 1083),
    "rio": (680, 1100, 900, 1300),
    # Separate the Hotel Rio Drive approach and first parking row
    # (venuedrive.blood, rio_drive) from the west-row walk in venue.blood.
    # The north-east corner of the illustrated lot is outside both paths.
    "riogate": (684, 1118, 736, 1206),
    "rioaisle": (722, 1180, 782, 1208),
    "riofoot": (714, 1210, 758, 1264),
    "riocorner": (846, 1106, 886, 1148),
    # Miracle Mile, source 937–968 by 578–607 inclusive. The larger
    # strip_curb bounds include the bend at x936.48 and edge glyphs.
    "miracle": (1874, 1156, 1938, 1216),
    "sidewalk": (1866, 1150, 1942, 1220),
    # src/rtc202curb.blood, curb202_stop. Include shelter, doors and approach.
    "stop957": (1668, 967, 1708, 999),
    "stop958": (1539, 1029, 1579, 1061),
    "stop996": (730, 1523, 770, 1555),
    "stop950": (813, 1461, 853, 1493),
    # OSM 1083812171, 1083812169, 14323625, 1374790236. Separate
    # mid-block samples avoid assigning the same turn to both streets.
    "antimony": near(6983, 4614, 15, 14),
    "spelter": near(7044, 4630, 19, 16),
    "pyle": near(7163, 4611, 24, 18),
    "gilespie": near(7066, 4422),
    "park": (8060, 5124, 8212, 5240),  # 164841090 and aisle 639812357
    "stall": near(6856, 4331, 11, 9),  # 428980007, source (4067.933,2581.123)
    # Walks in src/ranchroute.blood, excluding the parked car.
    "forecourt": (8064, 5128, 8124, 5160),  # 355755709
    "parkpath": (8136, 5173, 8176, 5210),  # 355755721 and 355755711
    "crossing": (8162, 5124, 8212, 5164),  # 1482335416 and both driveways
    "southpoint": (7642, 5448, 7732, 5542),  # east lot, crossings and door
    "bay2": near(6403, 4650, 10, 9),  # point_pin(218.7,44.1,0), way 775419073
    "walmer": near(7001, 4216),  # 14319776
    "rickshaw": near(6596, 4206),  # 368689012
    "ryan": near(7140, 4594),  # 1327828938, includes part of nearby Pyle
    "giles": near(6598, 4541),  # 937417384
    "belle": near(6286, 4445),  # 1010158388
    "retail": near(6355, 4471, 46, 42),  # 464679764
    "i15": near(5697, 4614, 42, 35),  # 610451317 and 619098605
    "quiet": near(6910, 4550, 16, 12),  # 1433205781, sand south of park
}


def origin(pos, limits, size, field):
    """Absolute left or upper edge in 1/64 world pixel ticks.

    Mirror lens_anchor, zoom_band and region_origin. The closest lens
    interpolates to the survey edge, the widest adds two small gutters.
    Blood truncates signed integer division towards zero.
    """
    lo, last = limits
    if not lo <= pos <= last:
        raise ValueError("pan outside the Vegas survey")
    remaining = (last - lo + 2 * size) * 64 - size * field
    if remaining <= 0:
        return lo * 64 + remaining // 2
    centre = pos + size
    near = min(pos - lo, last - pos)
    if field <= 256 and near < size:
        delta = math.trunc(size * (field - 128) / 128)
        shift = math.trunc(delta * (size - near) / size)
        centre += shift if pos - lo < last - pos else -shift
    return lo * 64 + min(remaining, max(0, (centre - lo) * 64 - size * field // 2))


@dataclass(frozen=True)
class View:
    ms: int
    x: int
    y: int
    field: int

    def mixed(self, box):
        a, b, c, d = box
        return (c - a) * 128 < self.field * 5 or (d - b) * 128 < self.field * 7

    def cells(self, box):
        """Return half-open grid indices. Omit clipped or offscreen sites."""
        # Rows 0 and 237 of the screen each lose a line.
        left, top, right, bottom = box
        x = origin(self.x, X_RANGE, WIDTH // 2, self.field)
        y = origin(self.y, Y_RANGE, HEIGHT // 2, self.field)
        a, b = [(u * 64 - x) * 2 / self.field for u in (left, right)]
        c, d = [(v * 64 - y) * 2 / self.field for v in (top, bottom)]
        if a < 0 or b > WIDTH or c < 6 or d > HEIGHT - 6:
            return None
        # Column i spans [5i,5i+5), row j spans [7j-1,7j+6).
        if self.mixed(box):
            return math.floor(a / 5), math.floor((c + 1) / 7), math.ceil(b / 5), math.ceil((d + 1) / 7)
        i, k = [math.ceil((z - 2.5) / 5) for z in (a, b)]
        j, m = [math.ceil((z - 2.5) / 7) for z in (c, d)]
        return i, j, k, m


def logged_view(log, name, dimensions=(WIDTH, HEIGHT)):
    """Each Lens line applies to one output. viewproof emits none at 128."""
    lens = None
    views = []
    for line in log.splitlines():
        if line.startswith("Lens "):
            match = LENS.fullmatch(line)
            if not match or lens is not None:
                raise ValueError("malformed or ambiguous lens entry")
            lens = int(match[1])
        elif line.startswith("view-proof"):
            match = FRAME.fullmatch(line)
            if not match:
                raise ValueError("malformed frame entry")
            if match[1] == name:
                if (int(match[2]), int(match[3])) != dimensions:
                    raise ValueError("capture does not match the requested frame dimensions")
                views.append(View(int(match[4]), int(match[5]), int(match[6]),
                                  128 if lens is None else lens))
            lens = None
    if len(views) != 1 or lens is not None:
        raise ValueError(f"need one unambiguous log entry for {name}")
    if views[0].field not in FIELDS:
        raise ValueError(f"expected one of {FIELDS}")
    return views[0]


def pixels(path, dimensions=(WIDTH, HEIGHT)):
    width, height = dimensions
    header = f"P6\n{width} {height}\n255\n".encode()
    size = width * height * 3
    with path.open("rb") as f:
        if f.read(len(header)) != header:
            raise ValueError(f"expected native {width} × {height} RGB PPM")
        data = f.read(size + 1)
    if len(data) != size:
        raise ValueError("truncated or oversized PPM")
    return data


@lru_cache(maxsize=1)
def glyphs():
    # The projector verifies the whole frame before exporting. Check the
    # sampled regions again to catch shifted or rescaled inputs afterwards.
    source = Path(__file__).resolve().parents[2] / "src" / "font.blood"
    font = {int(c): int(m) for c, m in re.findall(r"(?m)^\s*(\d+)\s*=>\s*(\d+),", source.read_text())}
    if sorted(font) != list(range(32, 127)):
        raise ValueError("could not read the complete printable Blood font")
    return set(font.values()) | {((1 << 35) - 1) ^ mask for mask in font.values()}


def cell(data, col, row):
    start = ((7 * row - 1) * WIDTH + col * 5) * 3
    return b"".join(data[p:p + 15] for p in range(start, start + WIDTH * 21, WIDTH * 3))


def luma(c):
    return (54 * c[0] + 183 * c[1] + 19 * c[2]) >> 8


@lru_cache(maxsize=8192)
def measure(raw):
    """Per-cell mean RGB (floor), luma sum, squared sum, peak and vivid pixels."""
    a = b = raw[:3]
    mask = count = 0
    for i in range(35):
        rgb = raw[3 * i:3 * i + 3]
        if rgb != a:
            if b != a and rgb != b:
                raise ValueError("more than two colours")
            b = rgb
            mask |= 1 << i
            count += 1
    if mask not in glyphs():
        raise ValueError("unrecognised printable glyph")
    # The same weights and vivid cutoff as src/screen.blood and tonecheck.
    n = 35 - count
    lo, hi = luma(a), luma(b)
    mean = tuple((n * x + count * y) // 35 for x, y in zip(a, b))
    vivid = n * (max(a) - min(a) >= 90) + count * (max(b) - min(b) >= 90)
    return mean, n * lo + count * hi, n * lo * lo + count * hi * hi, max(lo, hi), vivid


@dataclass
class Tone:
    total: int = 0
    squared: int = 0
    peak: int = 0
    vivid: int = 0

    def add(self, raw):
        rgb, total, squared, peak, vivid = measure(raw)
        self.total += total
        self.squared += squared
        self.peak = max(self.peak, peak)
        self.vivid += vivid
        return rgb

    def report(self, count):
        avg = self.total / (35 * count)
        rms = math.sqrt(max(0, self.squared / (35 * count) - avg * avg))
        return dict(mean_luma=round(avg, 3), peak_luma=self.peak,
                    rms_contrast=round(rms, 3), vivid_pixels=self.vivid)


def stroke(a, b):
    """Return pattern difference and RMS of the mean-centred luma delta.

    Two printable characters may have identical bitmaps. Compare visible
    regions rather than guessing a code point or ink/paper polarity.
    """
    different = total = squared = 0
    for i in range(0, 105, 3):
        first, last = a[i:i + 3], b[i:i + 3]
        different += (first != a[:3]) != (last != b[:3])
        delta = luma(last) - luma(first)
        total += delta
        squared += delta * delta
    return min(different, 35 - different), math.sqrt(35 * squared - total * total) / 35


def neighbors(x, y):
    return [(i, j) for j in range(max(0, y - 1), min(119, y + 2))
            for i in range(max(0, x - 1), min(128, x + 2)) if (x, y) != (i, j)]


def patch_tones(data, region):
    """Mirror tone_review in src/tonecheck.blood on affected 4×2-cell patches."""
    @lru_cache(maxsize=None)
    def patch(x, y):
        light = spread = squared = vivid = 0
        top, end = max(0, 14 * y - 1), min(HEIGHT, 14 * y + 13)
        for j in range(top, end):
            at = 3 * (j * WIDTH + x * 20)
            for i in range(at, at + 60, 3):
                rgb = data[i:i + 3]
                value = luma(rgb)
                chroma = max(rgb) - min(rgb)
                light += value
                squared += value * value
                spread += chroma
                vivid += chroma >= 90
        n = 20 * (end - top)
        rms = math.sqrt(max(0, squared / n - (light / n) ** 2))
        return (light + n // 2) // n, (spread + n // 2) // n, rms, vivid

    flags = []
    peak = spread = vivid = 0
    contrast = 0.0
    for x, y in sorted(region):
        light, colour, rms, points = patch(x, y)
        peak, spread = max(peak, light), max(spread, colour)
        contrast = max(contrast, rms)
        vivid += points
        if light < 80 and colour < 45:
            continue
        refs = [patch(i, j) for i, j in neighbors(x, y)]
        dl = light - sum(p[0] for p in refs) // len(refs)
        dc = colour - sum(p[1] for p in refs) // len(refs)
        if light >= 226 or colour >= 128 or dl >= 63 or dc >= 44:
            flags.append((20 * x, max(0, 14 * y - 1)))
    return dict(peak_patch_luma=peak, peak_patch_chroma=spread, peak_patch_rms=round(contrast, 3),
                vivid_pixels=vivid, flags=flags)


def tone_review(before, after, patches):
    # A changed patch can also raise or clear a flag in one of its eight
    # neighbours. Deduplicate sites and compare exactly the same areas.
    if not patches:
        return dict(changed=0, reviewed=0, new_flags=[], cleared_flags=[])
    region = patches | {p for x, y in patches for p in neighbors(x, y)}
    old, new = patch_tones(before, region), patch_tones(after, region)
    a, b = set(old["flags"]), set(new["flags"])
    return dict(changed=len(patches), reviewed=len(region), before=old, after=new,
                new_flags=sorted(b - a), cleared_flags=sorted(a - b))


def compare(before, after, box, footprint=None, ink=None, patches=None):
    left, top, right, bottom = box
    old, new = Tone(), Tone()
    raw = mean12 = peak = 0
    peak_sample = None
    patterns = glyph12 = 0
    peak_rms, peak_cell = 0.0, None
    for row in range(top, bottom):
        for col in range(left, right):
            a, b = cell(before, col, row), cell(after, col, row)
            try:
                first, last = old.add(a), new.add(b)
            except ValueError as error:
                raise ValueError(f"bad cell ({col},{row}) with {error}") from error
            if a != b:
                raw += 1
                if patches is not None:
                    patches.add((col // 4, row // 2))
                delta = max(abs(x - y) for x, y in zip(first, last))
                mean12 += delta >= 12
                if delta > peak:
                    peak = delta
                    peak_sample = dict(cell=(col, row), before=first, after=last)
                if footprint is not None and delta >= 12:
                    footprint.add((col, row))
                changed, rms = stroke(a, b)
                patterns += changed > 0
                if changed >= 3 and rms >= 12:
                    glyph12 += 1
                    if ink is not None:
                        ink.add((col, row))
                if rms > peak_rms:
                    peak_rms, peak_cell = rms, (col, row)
    count = (right - left) * (bottom - top)
    return dict(grid=box, cells=count, raw=raw, mean12=mean12, peak_channel_delta=peak, peak_sample=peak_sample,
                patterns=patterns, glyph12=glyph12, peak_stroke_rms=round(peak_rms, 3),
                peak_stroke_cell=peak_cell,
                before=old.report(count), after=new.report(count))


def audit(before, after, before_log, after_log, only=(), quiet=(), active=()):
    view = logged_view(before_log.read_text(), before.name)
    if view != logged_view(after_log.read_text(), after.name):
        raise ValueError("UTC time, pan and field must match")
    if set(quiet) & set(active):
        raise ValueError("a site cannot be both quiet and active")
    a, b = pixels(before), pixels(after)
    required = set(only) | set(quiet) | set(active)
    sites, failures, patches = {}, [], set()
    for name, box in SITES.items():
        if only and name not in required:
            continue
        grid = view.cells(box)
        if grid is None:
            if name in required:
                raise ValueError(f"{name} is clipped or outside the view")
            continue
        result = compare(a, b, grid, patches=patches)
        result["mixed"] = view.mixed(box)
        sites[name] = result
        if name in quiet and result["raw"]:
            failures.append(f"{name} changed during a quiet comparison")
        if name in active and not result["mean12"]:
            failures.append(f"{name} has no cell reaching the 12-level threshold")
    if not sites:
        raise ValueError("no complete site in the view")
    return dict(view=asdict(view), sites=sites, failures=failures, tone=tone_review(a, b, patches))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare aligned 5 × 7 cells in fixed Vegas blocks.")
    parser.add_argument("before", nargs="?", type=Path)
    parser.add_argument("after", nargs="?", type=Path)
    for arg in ("before-log", "after-log"):
        parser.add_argument("--" + arg, type=Path)
    for arg, help_text in (("only", "restrict comparison to named sites"),
                           ("quiet", "require zero changed cells"),
                           ("active", "require a mean channel delta of at least 12")):
        parser.add_argument("--" + arg, action="append", default=[], choices=SITES, help=help_text)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--list", action="store_true", help="list half-open 1x world rectangles")
    args = parser.parse_args(argv)
    if args.list:
        print(json.dumps(SITES, indent=2))
        return 0
    if None in (args.before, args.after, args.before_log, args.after_log):
        parser.error("provide both PPMs and --before-log and --after-log")
    try:
        result = audit(args.before, args.after, args.before_log, args.after_log,
                       args.only, args.quiet, args.active)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result))
    else:
        v = result["view"]
        print(f"UTC ms {v['ms']}  camera {v['x']},{v['y']}  field {v['field']}/128")
        print("Site           cells  raw  mean12  glyph12  peak Δ  mean luma / peak / RMS contrast / vivid pixels")
        for name, s in result["sites"].items():
            tones = [f"{q['mean_luma']:.2f}/{q['peak_luma']}/{q['rms_contrast']:.2f}/{q['vivid_pixels']}"
                     for q in (s["before"], s["after"])]
            label = name + ("*" if s["mixed"] else "")
            print(f"{label:12} {s['cells']:7} {s['raw']:4} {s['mean12']:7} {s['glyph12']:8} {s['peak_channel_delta']:7}  "
                  + " -> ".join(tones))
        if any(s["mixed"] for s in result["sites"].values()):
            print("* Mixed cells include surrounding activity. The site is smaller than one cell on at least one axis.")
        tone = result["tone"]
        print(f"Adjacent tone patches reviewed {tone['reviewed']}, new flags {tone['new_flags']}, "
              f"cleared flags {tone['cleared_flags']}")
        print("A threshold crossing alone cannot establish recognizable motion.")
        for message in result["failures"]:
            print(message)
    return int(bool(result["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
