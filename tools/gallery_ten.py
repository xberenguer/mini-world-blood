"""Select registered 10 m terrain sections for matched public gallery views."""
from pathlib import Path


def visible(east, north, pitch):
    """Mirror mjz_window, including the transition and the interpolation tap."""
    if not 8 <= pitch < 20:
        raise ValueError("The 10 m layer is not visible at this pitch")
    x, y = east - 320000, 4032000 - north
    w, h = 640 * pitch, 416 * pitch
    if not (w <= x <= 384000 - w and h <= y <= 320000 - h):
        raise ValueError("The requested centre would be clamped")
    left, right = max(0, x - w - 266), min(383999, x + w + 266)
    top, bottom = max(0, y - h - 266), min(319999, y + h + 266)
    return {f"mojave-{4*i:02d}-{2*j:02d}-4x2.mjz"
            for j in range(top // 16000, bottom // 16000 + 1)
            for i in range(left // 32000, right // 32000 + 1)}


def sections(shots, register):
    """Both editions must have the same clock, framing and crop."""
    pairs = {}
    for row in shots.splitlines():
        if not row.startswith("mojave-"):
            continue
        key, *camera = row.split()
        if not key.endswith(("-ten0", "-ten1")):
            continue
        pair = pairs.setdefault(key[:-1], {})
        if key[-1] in pair or len(camera) != 12:
            raise ValueError(f"Bad comparison row {key}")
        pair[key[-1]] = camera
    if not pairs:
        raise ValueError("No 10 m comparisons")
    required = set()
    for key, pair in pairs.items():
        if pair.get('0') != pair.get('1'):
            raise ValueError(f"Unmatched terrain comparison {key}")
        camera = pair['0']
        required.update(visible(int(camera[1]), int(camera[2]), int(camera[-1])))
    pins = {}
    for row in register.splitlines():
        if not row or row.startswith("#"):
            continue
        name, size, digest, *_ = row.split()
        if name in pins:
            raise ValueError(f"Duplicate terrain registration {name}")
        pins[name] = int(size), digest
    if required.difference(pins):
        raise ValueError("Missing terrain registration")
    return [(name, *pins[name]) for name in sorted(required)]


def targets():
    root = Path(__file__).resolve().parent
    return sections((root / "mojave-shots.txt").read_text(encoding="ascii"),
                    (root / "mojave_10m_sections.txt").read_text(encoding="ascii"))
