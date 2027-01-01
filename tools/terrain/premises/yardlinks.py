"""Add the westblocks yard treatment to the earlier district survey.

Append yardlinks after backyards and mesapools. Point the section input at
the pinned older directory, or its parent containing older/. No new sources.
The audit keeps districts.surface's candidate labels. Only city, rim and
total count final, distinct new material addresses for each panel.
"""

from pathlib import Path

import numpy as np

from tools.terrain.premises import districts, districtsurvey
from tools.terrain.premises.layers import HEIGHT, LEFT, TOP, WIDTH, Layer, tile


def _panels(root):
    root = Path(root)
    if (root / "older").is_dir():
        root = root / "older"
    specs = districtsurvey.panels(root)
    names = districts.REGIONS + districts.EXTRA
    if len(set(names)) != len(names) or set(names) != set(specs):
        raise ValueError("Missing, duplicate or unexpected district label")
    return root, [(name, specs[name]) for name in names]


def _index(layer):
    # Unpacked plates are sorted. Newly added sections may be in arbitrary
    # draw order. Never reorder the caller's records, even for duplicate keys.
    runs = []
    for sheet in layer.parts:
        for part in sheet:
            key = part["key"]
            if len(key):
                runs.append(np.sort(key) if np.any(key[1:] < key[:-1]) else key)
    return runs


def _window(runs, geo):
    """Select occupied tile rows, including up to six rows of roof lift."""
    x, y = map(int, geo.origin)
    h, w = geo.shape
    left, right = max(LEFT, x), min(LEFT + WIDTH - 1, x + w - 1)
    top, bottom = max(TOP, y - 6), min(TOP + HEIGHT - 1, y + h - 1)
    if right < left or bottom < top:
        raise ValueError("District outside the regional plates")
    rows = np.arange(top // 256, bottom // 256 + 1) * 256
    bounds = np.column_stack((tile(left, rows), tile(right, rows) + 1))
    bounds = (bounds * 65536).astype("u4")
    pieces = [
        keys[a:b] for keys in runs for a, b in np.searchsorted(keys, bounds) if a < b
    ]
    if not pieces:
        return np.empty(0, "u4")
    keys = np.concatenate(pieces)
    keys.sort()
    return keys


def _receivers(parts, occupied):
    # A yard fragment can also qualify as a full clump. Match Layer.finish
    # within this panel only. Earlier panels and both existing plates win.
    rows = np.concatenate(parts)[::-1]
    _, index = np.unique(rows["key"], return_index=True)
    result = rows[index]
    if len(occupied):
        hit = np.searchsorted(occupied, result["key"]).clip(max=len(occupied) - 1)
        result = result[occupied[hit] != result["key"]]
    return result


def add(layer, survey, root):
    root, panels = _panels(root)
    runs = _index(layer)
    staged = Layer()
    report = {}
    for name, spec in panels:
        # Keep the complete masks and labels for connected components. The
        # district reader checks each pinned vector archive and aerial pair.
        geo = districtsurvey.Geometry(name, spec)
        geo.layout(root)
        keys = _window(runs, geo)
        panel = Layer()
        # Empty mineral table disables the legacy El Camino soil exception.
        audit = districts.surface(panel, survey, root, geo, keys, (), yards=True)
        del geo
        counts = {}
        for sheet, parts, target in zip(
            ("city", "rim"), panel.parts, staged.parts, strict=True
        ):
            counts[sheet] = 0
            if parts:
                cells = _receivers(parts, keys)
                if len(cells):
                    runs.append(cells["key"])
                    target.append(cells)
                    counts[sheet] = len(cells)
        report[name] = {k: int(v) for k, v in audit.items()}
        report[name].update(counts, total=sum(counts.values()))
        del panel, keys
    # A late pin or layout failure leaves every existing part untouched.
    for target, parts in zip(layer.parts, staged.parts, strict=True):
        target.extend(parts)
    return report
