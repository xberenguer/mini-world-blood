"""Area-integrated ground finishes. No sampled shadows, light sources or rise."""

import numpy as np

from ..premises.layers import project
from . import grid as g
from .survey import require

S = 4
# Absolute material colours before the runtime sky and night exposure.
# Order follows the survey layers from substrate to narrow point features.
PAINT = {
    "bank": (0xB79C80, 0x20202C),
    "dam": (0xAD9680, 0x1D1D29),
    "beach": (0xD6BD97, 0x232331),
    "rough": (0x607039, 0x0D151C),
    "fairway": (0x518237, 0x0D151B),
    "green": (0x769A48, 0x111B1F),
    "tee": (0x6F9444, 0x10191C),
    "bunker": (0xD6BD92, 0x22212E),
    "path": (0xABA08B, 0x1F1F29),
    "pond": (0x224946, 0x091119),
    "lake": (0x225050, 0x081019),
    "inner": (0x194445, 0x080F16),
    "open": (0x153C3E, 0x070E14),
    "pier": (0x958779, 0x1B1C27),
}
CODE = {k: i for i, k in enumerate(PAINT)}
WET = CODE["pond"]
SEASON = {"fairway": 6, "green": 7, "tee": 7, "rough": 8}


def substrate(a, j, i):
    # Bilinear interpolation of physical cover signals only. WorldCover 7
    # can be water beyond a narrow bank. Do not tint the land using that
    # water's spectral reading, or the dark part of an old aerial image.
    vec = np.zeros((j.size, 3), "f4")
    mass = np.zeros(j.size, "f4")
    for r in (0, 1):
        for c in (0, 1):
            x = a[j // 2 + r, i // 4 + c]
            k, iron, leaf, pale = x >> 16 & 15, x >> 20 & 31, x >> 25 & 15, x >> 29
            w = ((2 - abs(j % 2 - 2 * r)) * (4 - abs(i % 4 - 4 * c))).astype("f4")
            w *= (iron > 0) & (k != 7) & (k != 4)
            mass += w
            vec[:, 0] += np.clip(iron.astype("f4") - 14, -7, 7) * w
            vec[:, 1] += np.clip(leaf.astype("f4") - 4, 0, 10) * w
            vec[:, 2] += (pale.astype("f4") - 3.5) * w
    iron, leaf, pale = (vec / np.maximum(1, mass[:, None])).T
    return np.column_stack(
        (
            iron - 3 * leaf + 3 * pale,
            -iron - leaf + 3 * pale,
            -1.4 * iron - 2 * leaf + 3 * pale,
        )
    )


def mix(a, j, i, samples):
    # Six bytes per endpoint pair. Aggregate one channel at a time.
    palette = np.asarray(
        [
            [word >> s & 255 for word in pair for s in (16, 8, 0)]
            for pair in PAINT.values()
        ],
        "u1",
    )
    color = np.empty((len(j), 6), "f4")
    for c in range(6):
        color[:, c] = palette[samples, c].mean(axis=1, dtype="f4")
    dry = (samples <= CODE["dam"]).mean(axis=1, dtype="f4")
    dry_rows = dry > 0
    color[dry_rows, :3] += substrate(a, j[dry_rows], i[dry_rows]) * dry[dry_rows, None]
    packed = np.clip(np.rint(color), 0, 255).astype("i4").reshape(-1, 2, 3)
    return packed @ np.array([65536, 256, 1], "i4")


def finish(folder, layers):
    kind, protected = g.packets(folder)
    a = g.land(folder)
    columns, roads = g.registered(folder)
    protected |= columns | roads
    controls = [(project(p), 1) for p in layers["protected"]]
    protected |= g.scan(controls, touch=True).astype(bool)
    lake = layers["lake"][0]
    # Purely optical adjacency to the measured bank. Never a depth, height
    # or level change. No waves, fixed highlights or inferred island rings.
    layers["inner"] = [lake.buffer(-3)]
    layers["open"] = [lake.buffer(-9)]
    centre = g.scan([(project(lake), 1)]).astype(bool)
    shore = [lake, *layers["pond"]]
    near = g.scan([(project(p.buffer(12)), 1) for p in shore]).astype(bool)
    strokes = [
        (project(p), CODE[role])
        for role in PAINT
        if role != "bank"
        for p in layers[role]
        if not p.is_empty and p.area > 0
    ]
    plan = g.scan(strokes, scale=S).reshape(g.H, S, g.W, S).transpose(0, 2, 1, 3)
    # Clear a fringe left by the older water raster only where there is
    # registered wet support. No decorative outline along unrelated shore.
    land = ((a >> 16) & 15).astype("u1")
    coarse = land[(np.arange(g.H)[:, None] + 1) // 2, (np.arange(g.W) + 2) // 4]
    fringe = near & ((kind == 2) | ((kind <= 0) & (coarse == 7)))
    j, i = np.nonzero((plan.any(axis=(2, 3)) | fringe | centre) & ~protected)
    samples = plan[j, i].reshape(-1, S * S)
    # Keep seasonal greens, fairways and rough in the original renderer
    # wherever the whole tap already has the correct material.
    keep = np.ones(len(j), bool)
    for mark, old in SEASON.items():
        keep &= ~((kind[j, i] == old) & (samples == CODE[mark]).all(axis=1))
    seasonal = int((~keep).sum())
    # A thin stroke outside the feature must not replace a whole native
    # cell with unverified fill. Do retain mapped shore corrections.
    keep &= ((samples != 0).sum(axis=1) >= 4) | fringe[j, i] | centre[j, i]
    j, i, samples = j[keep], i[keep], samples[keep]
    ink = mix(a, j, i, samples)
    rows = np.column_stack((i + g.X, j + g.Y, ink, np.zeros(len(i), "i4"))).astype("i4")
    mask = np.zeros(g.SHAPE, bool)
    mask[j, i] = centre[j, i] & ~(samples == CODE["pier"]).any(axis=1)
    require(not (mask & (protected | ~centre)).any(), "wave exclusion")
    require((kind[mask] == 2).all(), "BSN1 water confirmation")
    require(not protected[j, i].any(), "protected foreground")
    require(not (centre & ~near).any(), "disconnected lake")
    count = {k: int((samples == v).any(axis=1).sum()) for k, v in CODE.items()}
    count.update(
        {
            "lake_centres": int(centre.sum()),
            "wave": int(mask.sum()),
            "excluded": int(protected.sum()),
            "registered_road": int(roads.sum()),
            "preserved_season": seasonal,
            "old_water_outside": int(
                ((kind[j, i] == 2) & (samples < WET).all(axis=1)).sum()
            ),
        }
    )
    return rows, mask, count
