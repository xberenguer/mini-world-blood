"""Whole-outline clearance for the four regions beyond the original city."""
import numpy as np
import shapely as sh

from . import east_clearance as clear, lots, rim_mask


def footprint_samples(shapes, basin, relief):
    """Count baked roofs separately from the explicitly surveyed VLT1."""
    for start in range(0, len(shapes), 12000):
        batch = shapes[start:start + 12000]
        owner, row, x, end = lots.spans(*sh.get_coordinates(batch, return_index=True))
        i, u, v = lots.unpack(row, x, end)
        kind, land = lots.surfaces(basin, relief, u, v)
        label = owner[i]

        def count(ok):
            return np.bincount(label[ok], minlength=len(batch))

        yield (np.bincount(label, minlength=len(batch)), count(kind == 3),
               count((kind == 2) | (land == 7)), count(land == 4))


def landuse(pbf):
    """Reuse the residential and conflicting land-use rules from VST1."""
    from . import circuits
    homes, other = [], []
    for way in circuits.streets.ways(pbf, circuits.HOME + circuits.VETO):
        if way.tags.get("highway") is not None:
            continue
        ring = circuits.ring(way)
        if ring is not None:
            veto = any(way.tags.get(k) == v for k, v in circuits.VETO)
            (other if veto else homes).append(ring)
    return np.asarray(homes, dtype=object), np.asarray(other, dtype=object)


def residential(shapes, homes, blocked):
    """Require a residential center and an outline clear of conflicting land."""
    scaled = sh.transform(shapes, lots.ground)
    seen = np.zeros(len(shapes), bool)
    i, _ = sh.STRtree(homes).query(sh.centroid(scaled), predicate="within")
    seen[i] = True
    i, _ = sh.STRtree(blocked).query(scaled, predicate="intersects")
    seen[i] = False
    return seen


def prior_body(keys, raw):
    """Compare the complete body with another edition at its actual heights."""
    x, y, width, height = clear.spans(raw)
    # A span is at most 200 samples wide, and lift never exceeds 13.
    # Only these four destination tiles can receive any part of the body.
    nearby = np.zeros(10752, bool)
    nearby[(keys // lots.WIDTH // 256) * 128 + keys % lots.WIDTH // 256] = True
    left, right = x // 256, (x + width - 1) // 256
    foot = (y // 256) * 128
    top = ((y - (height.astype("i4") + 1) // 3) // 256) * 128
    if np.any(top < 0) or np.any(right >= 128):
        raise ValueError("Unregistered prior body")
    ids = np.flatnonzero(nearby[foot + left] | nearby[foot + right] |
                         nearby[top + left] | nearby[top + right])
    used = np.zeros(len(keys), bool)
    for start in range(0, len(ids), 40000):
        take = ids[start:start + 40000]
        raised = clear.columns(take, x[take], y[take], width[take], height[take])
        used |= np.isin(keys, raised.keys(), kind="sort")
    return used


def registered(body, n, basin, relief, previous):
    """Yield a separate audit row for each existing foreground layer."""
    kind, land = lots.surfaces(basin, relief, body.x, body.y)

    def any_tap(selector):
        return np.bincount(body.owner[selector], minlength=n) > 0

    yield "raised_water", any_tap((kind == 2) | (land == 7))
    yield "raised_baked", any_tap(kind == 3)
    yield "vegetation", any_tap(kind >= 5)
    keys, inverse = np.unique(body.keys(), return_inverse=True)
    for name, data in previous:
        yield name, any_tap(prior_body(keys, data)[inverse])


def foreground(body, selected, mask, basin, relief):
    """Reject road, sidewalk, building, water, landscape, lamp or land marks.

    Low lamp spill alone may fall on a facade. The projection checks the
    complete body, including raised columns above other ground.
    """
    take = selected[body.owner]
    owner, x, y = body.owner[take], body.x[take], body.y[take]
    flags = rim_mask.sample(mask, x, y)
    kind, _ = lots.surfaces(basin, relief, x, y)
    if np.any((kind == 4) & ((flags & 96) == 0)):
        raise ValueError("Packed glow missing from foreground replay")

    def found(value):
        return np.bincount(owner[(flags & value) != 0], minlength=len(selected)) > 0

    return {name: found(bit) for name, bit in (
        ("street", 1), ("curb", 2), ("structure", 4), ("mapped_water", 8),
        ("foliage_or_shade", 16), ("lamp_core", 32), ("reserved_land", 128),
        ("low_glow", 64))}


def distance(shapes, streets):
    centers = sh.transform(sh.centroid(shapes), lots.ground)
    nearest = sh.STRtree(streets).nearest(centers)
    return sh.distance(centers, streets[nearest])
