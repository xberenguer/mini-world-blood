"""Dated building outlines confirmed with above-grade returns.

Samples are categorical. Never reproduce the aerial exposure, its fixed
shadow direction, individual cars or window lights.
"""

import numpy as np
import shapely as sh
from scipy import ndimage as nd

from .. import outer_source
from ..south_district.grid import XY
from ..south_district.roofs import normal

PITCH, FLAT, COVER, MEMBRANE, PROJECT, EQUIPMENT = range(72, 78)
# OSM 1236460620 encloses a planted court. Keep the roof tongue on its east wing.
COURT = [
    (-794, 140),
    (-742, 140),
    (-742, 132),
    (-761, 132),
    (-761, 114),
    (-742, 114),
    (-742, 105),
    (-794, 105),
]
# McLeod, APN 162-36-601-056. Outline of the stepped foundation confirmed
# under the completed membrane in the September 2025 imagery.
MCLEOD = [
    (-783, -240),
    (-737, -239),
    (-736, -303),
    (-781, -304),
    (-781, -298),
    (-787, -298),
    (-787, -286),
    (-781, -286),
    (-782, -258),
    (-788, -258),
    (-788, -246),
    (-783, -246),
]


def outlines(grid, folder):
    import pyarrow as pa

    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    # Use one outline per building. A second, independently mapped outline
    # contributes only if it adds a distinct roof.
    skips = {1236460624}
    mapped = {
        k: (t, p)
        for k, (t, p) in grid.ways.items()
        if k not in skips
        and t.get("building") not in (None, "no", "construction", "ruins")
        and p.area >= 12
        and t.get("location") != "underground"
    }
    court = grid.local(COURT)
    office = sh.box(670010, 3995195, 670049, 3995248)
    warehouse = grid.local(MCLEOD)
    exclusions = sh.union_all([court, office, warehouse])
    known = [p for t, p in mapped.values()] + [exclusions]
    tree = sh.STRtree(known)
    for group in outer_source.groups(folder):
        polys = sh.from_wkb(group["geometry"].to_numpy(zero_copy_only=False))
        centres = sh.centroid(polys)
        x, y = sh.get_x(centres), sh.get_y(centres)
        ii = np.flatnonzero((x > -115.13) & (x < -115.07) & (y > 36.064) & (y < 36.111))
        if not len(ii):
            continue
        local = sh.transform(polys[ii], XY, interleaved=False)
        for row, p in zip(ii, local):
            j = int(row)
            x, y = p.centroid.coords[0]
            if not (669060 < x < 673002 and 3993330 < y < 3997272):
                continue
            if (
                group["is_underground"][j].as_py()
                or (group["min_height"][j].as_py() or 0) > 1
            ):
                continue
            if not p.is_valid:
                p = p.buffer(0)
            if p.area < 14:
                continue
            if any(
                known[i].intersection(p).area > min(known[i].area, p.area) * 0.33
                for i in tree.query(p)
            ):
                continue
            yield p, 0, group["class"][j].as_py() or ""
    for k, (t, p) in sorted(mapped.items(), key=lambda item: -item[1][1].area):
        if k == 1236460620:
            p = p.difference(court)
        yield p, k, t.get("building")
    yield warehouse, -1, "warehouse"


def tint(r, g, b):
    """Material family from the lit part of a roof. No copied RGB values."""
    if b - r > 15 and g - r > 9:
        return 8
    if r - g > 33 and b < g - 5:
        return 0
    if r - g > 19 and b < g - 10:
        return 1
    if r > 210 and g > 199 and b > 172:
        return 6
    if r - g > 10 and b < g - 9:
        return 2 if r < 190 else 3
    if r > 166:
        return 5
    if r < 115:
        return 7
    return 4


def paint(grid, data, roads, folder):
    sources = list(outlines(grid, folder))
    labels = grid.draw(((p, j + 1) for j, (p, _, _) in enumerate(sources)), "int32")
    count = np.zeros(4, "i")
    totals = np.zeros(6, "i")
    rows = []
    for i, box in enumerate(nd.find_objects(labels)):
        if box is None:
            continue
        p, key, tag = sources[i]
        a, b = box
        # Pad before measuring the distance to the outside and the roof
        # slope. Nearby buildings have their own normal even when abutting.
        if (
            a.start < 3
            or b.start < 3
            or a.stop > grid.shape[0] - 3
            or b.stop > grid.shape[1] - 3
        ):
            continue
        box = np.s_[a.start - 3 : a.stop + 3, b.start - 3 : b.stop + 3]
        mask = labels[box] == i + 1
        if not grid.valid[box][mask].all():
            continue
        free = mask & ~roads[box] & (data[box][..., 0] == 0)
        if free.sum() < 6:
            continue
        z = grid.height[box]
        r, g, blue, ir = grid.bands[:, box[0], box[1]].astype("i2")
        foliage = (ir - r) * 100 > 17 * (ir + r)
        sample = mask & ~foliage & (z > 2.0) & (z < 36.0)
        accepted = sample.sum() / mask.sum()
        if key == -1:
            # Later roof has no laser returns. Preserve the stepped plan.
            # The 7.32 m minimum internal clearance sets a lower bound.
            # Allow about one metre for the deck and edge assembly.
            mid = 8.3
            tone = 6
        else:
            if sample.sum() < 5 or accepted < (0.34 if key else 0.48):
                count[2] += 1
                continue
            mid = float(np.median(z[sample]))
            light = sample & (g >= np.median(g[sample]) * 0.84)
            rgb = [int(np.median(c[light])) for c in (r, g, blue)]
            tone = tint(*rgb)
        if mid < 2.35 or mid > 32:
            continue
        shadow = tag in ("roof", "carport")
        angle, edge = normal(mask)
        depth = np.clip(np.rint(edge), 1, 15).astype("u1")
        # Estimate the shape from the measured vertical profile, rather
        # than implying that all residential roofs have the same ridge.
        z0 = np.where(sample, z, mid)
        smooth = nd.gaussian_filter(z0, 0.74)
        q = np.percentile(z[sample], (16, 83)) if key != -1 else [mid, mid]
        pitched = (
            not shadow
            and q[1] - q[0] > 0.64
            and mid < 12.5
            and (p.area < 740 or tone <= 3)
        )
        if key == -1:
            kind = PROJECT
        elif shadow:
            kind = COVER
        elif pitched:
            kind = PITCH
        elif p.area > 650:
            kind = MEMBRANE
        else:
            kind = FLAT
        rise = np.clip(
            np.rint((mid + np.clip(smooth - mid, -1.6, 1.7)) * 0.55), 1, 19
        ).astype("u1")
        skin = np.full(mask.shape, tone, "u1")
        if pitched:
            # 16 azimuths. Derivatives of the smoothed height field face
            # downhill. A nearly level ridge has no directional code.
            dv, du = np.gradient(smooth)
            dy = 0.267761 * du + 0.195327 * dv
            dx = -0.277079 * du + 0.186376 * dv
            normal_id = (np.rint(np.arctan2(dy, dx) * (8 / np.pi)).astype("i") % 16) + 1
            skin += np.where(dx * dx + dy * dy > 0.0025, normal_id * 12, 0).astype("u1")
        dest = data[box]
        dest[..., 0][free] = kind
        dest[..., 1][free] = rise[free]
        dest[..., 2][free] = skin[free]
        dest[..., 3][free] = (depth[free] << 4) | angle[free].astype("u1")
        # Only keep raised service islands where both height and extent
        # differ from the parent deck. Individual units have no new lamps.
        if kind == MEMBRANE:
            bumps = free & sample & (z > mid + 1.1) & (z < mid + 3.7) & (edge > 2.4)
            dest[..., 0][bumps] = EQUIPMENT
            dest[..., 1][bumps] = np.clip(np.rint(z[bumps] * 0.55), 1, 20)
        totals[kind - PITCH] += 1
        count[0 if key > 0 else 1 if key == 0 else 3] += 1
        rows.append(
            (
                key,
                kind,
                round(p.centroid.x, 2),
                round(p.centroid.y, 2),
                round(mid, 2),
                int(free.sum()),
            )
        )
    print(
        "roofs OSM, Overture, unsupported, newer",
        *count,
        "families",
        *totals,
        flush=True,
    )
    return rows
