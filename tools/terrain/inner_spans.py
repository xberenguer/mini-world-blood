"""VIB1 reuses the VLB1 directory and span records, with an inline roof code."""
import numpy as np
import shapely as sh

from . import check_roof_colors as pins
from . import east_clearance as clear, lots, roof_colors

EAST_COUNT, EAST_ROWS, EAST_FEET, EAST_COLORS = 8201, 47353, 205028, 39830


def records(raw):
    return np.frombuffer(raw, "u1", offset=clear.RECORDS).reshape(-1, 8)


def previous(blocks, colors):
    """Read only the original-city portion of the registered VLB1 and VRC1."""
    raw = pins.read(blocks, pins.VLB)
    paint = pins.read(colors, pins.VRC)
    x, y, width, _ = clear.spans(raw)
    keep = (x >= clear.X) & (x < clear.Z) & (y >= clear.Y) & (y < clear.BOTTOM)
    old = records(raw)[keep].copy()
    start = pins.HEADER.size + (pins.SPANS[0] + 1) // 2
    code = np.frombuffer(paint, "u1", offset=start)
    codes = np.column_stack((code & 15, code >> 4)).ravel()[:len(x)]
    if (len(old) != EAST_ROWS or width[keep].sum() != EAST_FEET or
            np.count_nonzero(codes[keep]) != EAST_COLORS or np.any(old[:, 5] > 3)):
        raise ValueError("Unexpected east-side registration")
    old[:, 5] |= codes[keep] << 4
    return x[keep], y[keep], old


def recover(shapes, heights, prior, count=None):
    """Resolve old source polygons by every span, ignoring only the new color."""
    if count is None:
        count = EAST_COUNT
    x, y, old = prior
    keys = y * lots.WIDTH + x
    order = np.argsort(keys)
    if len(np.unique(keys)) != len(keys):
        raise ValueError("Duplicate older span origins")
    raw = lots.encode(shapes, heights)
    xx, yy, _, _ = clear.spans(raw)
    owners = roof_colors.owners(shapes, raw)
    near = np.searchsorted(keys[order], yy * lots.WIDTH + xx)
    same = order[np.minimum(near, len(keys) - 1)]
    unpainted = old[same].copy()
    unpainted[:, 5] &= 15
    match = (x[same] == xx) & (y[same] == yy) & (unpainted == records(raw)).all(axis=1)
    keep = np.ones(len(shapes), dtype=bool)
    keep[owners[~match]] = False
    if (keep.sum() != count or
            not np.array_equal(np.sort(same[keep[owners]]), np.arange(len(keys)))):
        raise ValueError("Cannot resolve every previous outline exactly once")
    return keep


def finish(x, y, rows, count):
    """Sort by section, row, column. Only bits 4 through 7 carry roof color."""
    tile = y // 256 * 128 + x // 256
    order = np.lexsort((x, y, tile))
    directory = np.zeros(10753, dtype="<u4")
    directory[1:] = np.cumsum(np.bincount(tile, minlength=10752))
    header = np.array([128, 84, count, len(x), rows[:, 2].sum(), 256, 8], dtype="<u4")
    return b"VIB1" + header.tobytes() + directory.tobytes() + rows[order].tobytes()


def build(shapes, heights, colors, prior, count=None):
    if count is None:
        count = EAST_COUNT
    if len(colors) != len(shapes) or colors.dtype != np.uint8 or np.any(colors > 15):
        raise ValueError("Invalid roof codes")
    raw = lots.encode(shapes, heights)
    owners = roof_colors.owners(shapes, raw)
    x, y, _, _ = clear.spans(raw)
    rows = records(raw).copy()
    rows[:, 5] |= colors[owners] << 4
    old_x, old_y, old = prior
    return finish(np.r_[old_x, x], np.r_[old_y, y], np.r_[old, rows], count + len(shapes))


def verify(source, shapes, heights, colors, prior):
    """Independently re-encode all rings and prove exact ground and body isolation."""
    x, y, old = prior
    plain = lots.encode(source, heights[:len(source)])
    sx, sy, _, _ = clear.spans(plain)
    clean = old.copy()
    clean[:, 5] &= 15
    if not (np.array_equal(x, sx) and np.array_equal(y, sy) and np.array_equal(clean, records(plain))):
        raise ValueError("Previous geometry changed")
    combined = np.concatenate((source, shapes))
    i, j = sh.STRtree(combined).query(combined, predicate="intersects")
    pair = i < j
    if np.any(sh.area(sh.intersection(combined[i[pair]], combined[j[pair]])) > 0):
        raise ValueError("Positive overlap between source polygons")
    ok, data, body = clear.encode(combined, heights)
    if not np.all(ok):
        raise ValueError("Unresolved building")
    keys = body.keys()
    if np.unique(keys[body.foot]).size != body.foot.sum():
        raise ValueError("Two buildings share a ground sample")
    index = np.argsort(keys)
    if np.any((np.diff(keys[index]) == 0) & (np.diff(body.owner[index]) != 0)):
        raise ValueError("Two projected buildings share a receiver")
    result = build(shapes, heights[len(source):], colors, prior)
    undecorated = bytearray(result)
    records(undecorated)[:, 5] &= 15
    if undecorated[4:] != data[4:]:
        raise ValueError("Color altered shape registration")
    print("Unique positions including raised buildings", len(np.unique(keys)))
    return result, body
