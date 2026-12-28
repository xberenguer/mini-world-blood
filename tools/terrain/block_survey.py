"""Add registered outer-valley buildings and heights to the verified VLT1 layer.

The original edition is reconstructed from its pinned Microsoft source.
Never move a surviving outline or infer street access from a rooftop.
"""
import argparse
from collections import Counter
import hashlib
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import lots, outer_source
    from .export import HOMES, FOOTPRINT_SURVEY
else:
    import lots
    import outer_source
    from export import HOMES, FOOTPRINT_SURVEY


def baseline(folder, source):
    for name, size, digest in FOOTPRINT_SURVEY[:5]:
        lots.checked(folder/name, size, digest)
    shapes = lots.select(folder, lots.outlines(source))
    raw = lots.encode(shapes)
    if len(raw) != lots.ORIGINAL[1] or hashlib.sha256(raw).hexdigest() != lots.ORIGINAL[2]:
        raise ValueError("Original outlines differ from the published registration")
    return shapes


def visible(geometry):
    """Constrain an entire simple ring, including space above raised eaves."""
    x, y, u, v = sh.bounds(geometry).T
    l, t, r, b = lots.OLD
    ok = (x >= 1) & (u < lots.WIDTH-1) & (y >= 14) & (v < lots.HEIGHT-1)
    ok &= (u <= l-2) | (x >= r+2) | (v <= t-2) | (y >= b+14)
    ok &= (u-x < 200) & (v-y < 160)
    a = sh.area(geometry)
    ok &= (a >= 4.5) & (a < 5200)
    ok &= (sh.get_type_id(geometry) == 3) & (sh.get_num_interior_rings(geometry) == 0)
    return ok & sh.is_valid(geometry)


def observed(height):
    """0 is unknown. Ignore outliers and curb-height ML detections."""
    return np.where(np.isfinite(height) & (height >= 2.5) & (height <= 40),
                    np.floor(height+.5), 0).astype('u1')


def inventory(t):
    shapes = sh.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))
    projected = sh.transform(shapes, lots.project)
    ids = np.flatnonzero(visible(projected))
    if not len(ids):
        return None
    sub = t.take(ids)
    records = sub['sources'].to_pylist()
    if any(not v or v[0]['property'] != '' or v[0]['license'] != 'ODbL-1.0' or
           v[0]['dataset'] not in ('OpenStreetMap', 'Microsoft ML Buildings') for v in records):
        raise ValueError('Unexpected building provenance')
    manual = np.array([v[0]['dataset'] == 'OpenStreetMap' for v in records])
    confidence = np.array([v[0]['confidence'] or 0 for v in records])
    ok = ~sub['is_underground'].fill_null(False).to_numpy(zero_copy_only=False)
    # A parent with multiple child heights needs a separate model.
    ok &= ~sub['has_parts'].fill_null(False).to_numpy(zero_copy_only=False)
    ok &= sub['min_height'].fill_null(0).to_numpy(zero_copy_only=False) <= 0
    ok &= ~np.isin(sub['class'].to_numpy(zero_copy_only=False),
                   ['construction', 'demolished', 'proposed', 'roof', 'shelter', 'ruins'])
    ok &= manual | (confidence >= .90)
    height = observed(sub['height'].to_numpy(zero_copy_only=False))
    # ESA 2021 is useful corroboration but predates many development sites.
    # For an exception require a mapped outline or a high-confidence
    # footprint with a plausible height. Neither overrules a water veto.
    independent = manual | ((confidence >= .95) & (height != 0))
    return projected[ids[ok]], height[ok], manual[ok], independent[ok]


def merge_elevations(previous, index, extra, heights, match, elevation):
    """Choose one height per old polygon by maximum intersection over union."""
    overlap = np.zeros(len(extra), dtype=bool)
    a, b = index.query(extra, predicate="intersects")
    if not len(a):
        return overlap
    shared = sh.area(sh.intersection(extra[a], previous[b]))
    overlap[a[shared > 0]] = True
    union = sh.area(extra[a])+sh.area(previous[b])-shared
    score = shared/union
    for i in np.flatnonzero((score >= .70) & (heights[a] != 0)):
        if score[i] > match[b[i]]:
            match[b[i]] = score[i]
            elevation[b[i]] = heights[a[i]]
    return overlap


def clear_ground(basin, relief, candidate, newer):
    """Check exact raster samples, not bounding boxes or building centres."""
    if not len(candidate):
        return np.zeros(0, bool), np.zeros(0, bool)
    pts, ids = sh.get_coordinates(candidate, return_index=True)
    k, y, x, end = lots.spans(pts, ids)
    line, px, py = lots.unpack(y, x, end)
    kind, land = lots.surfaces(basin, relief, px, py)
    labels = k[line]

    def count(mask):
        return np.bincount(labels[mask], minlength=len(candidate))

    n = np.bincount(labels, minlength=len(candidate))
    old_vote = (n > 0) & (count(land == 4)*4 >= n)
    good = (n >= 4) & (old_vote | newer)
    good &= count((kind == 3) | (kind == 2) | (land == 7)) == 0
    good &= count(kind >= 5)*2 < n
    return good, old_vote

def distinct(shapes, mapped, heights):
    """Stable priority by mapped source, valid height and input order."""
    if not len(shapes):
        return np.empty(0, dtype='i4')
    order = np.lexsort((np.arange(len(shapes)), heights == 0, ~mapped))
    a = shapes[order]
    i, j = sh.STRtree(a).query(a, predicate="intersects")
    select = i < j
    i, j = i[select], j[select]
    block = sh.area(sh.intersection(a[i], a[j])) > 0
    keep = np.ones(len(a), bool)
    for l, r in sorted(zip(i[block], j[block])):
        if keep[l]:
            keep[r] = False
    return order[keep]


def combine(folder, source, previous):
    tree = sh.STRtree(previous)
    match = np.zeros(len(previous))
    levels = np.zeros(len(previous), 'u1')
    basin = np.memmap(folder/'basin.bin', dtype='u1', mode='r')
    relief = np.memmap(folder/'ridge.bin', dtype='u1', mode='r').reshape(-1,4)
    summary = Counter()
    pending = []
    for group in outer_source.groups(source):
        entry = inventory(group)
        if entry is None:
            continue
        extra, h, mapped, corroborated = entry
        summary["within limits"] += len(extra)
        fresh = ~merge_elevations(previous, tree, extra, h, match, levels)
        summary["no old overlap"] += int(fresh.sum())
        clear, vote = clear_ground(basin, relief, extra[fresh], corroborated[fresh])
        if clear.any():
            pending.append((extra[fresh][clear], h[fresh][clear], mapped[fresh][clear], vote[clear]))
    # Do not let an upward extrusion enter the historical painted district,
    # even if a matching 3 m old footprint originally cleared that border.
    x, y, u, v = sh.bounds(previous).T
    l, t, r, b = lots.OLD
    levels[(x < r) & (u >= l) & (y >= b) & (y-(levels+1)//3 < b)] = 0
    levels[np.ceil(y) < (levels+1)//3] = 0
    del tree, basin, relief
    if not pending:
        raise ValueError("No additional buildings in the selected region")
    new, height, mapped, vote = [np.concatenate(a) for a in zip(*pending)]
    summary["clear surface"] = len(new)
    clear = ~lots.road_conflicts(folder, new)
    accepted = np.flatnonzero(clear)
    summary["outside pavement"] = len(accepted)
    use = accepted[distinct(new[clear], mapped[clear], height[clear])]
    summary["matched heights"] = int(np.count_nonzero(levels))
    summary["additional buildings"] = len(use)
    summary["additional heights"] = int(np.count_nonzero(height[use]))
    summary["mapped outlines"] = int(mapped[use].sum())
    summary["without 2021 vote"] = int((~vote[use]).sum())
    print(dict(summary))
    return np.concatenate((previous, new[use])), np.concatenate((levels, height[use]))


def build(folder, original, source, target):
    if target.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep generated data outside the source tree")
    shapes, heights = combine(folder, source, baseline(folder, original))
    raw = lots.encode(shapes, heights)
    digest = hashlib.sha256(raw).hexdigest()
    print(len(raw), digest)
    if HOMES != ("lots.bin", len(raw), digest):
        raise ValueError("The derived supplement differs from this edition")
    with target.open('xb') as dest:
        dest.write(raw)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("region", type=Path, help="First five verified region layers")
    p.add_argument("microsoft", type=Path, help="Pinned Nevada.geojson")
    p.add_argument("ranges", type=Path, help="Verified outer_source.py directory")
    p.add_argument("output", type=Path, help="New lots.bin")
    args = p.parse_args()
    build(args.region, args.microsoft, args.ranges, args.output)
