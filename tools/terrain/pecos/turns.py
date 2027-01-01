"""Offline, grade-only pavement at verified Pecos turning heads.

The Nevada extract supplies positions and connectivity. A node alone is
insufficient evidence of a disk. See docs/PECOS-TURNS.md for the review.
"""

import hashlib
import json
import os
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter

PBF = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
NODES = "d2fe424653dfd88d75033d547a758cd4fde28729aa9a4faa2a4748efd22eaffd"
WAYS = "6c922106729a6864dd11f3c0e2ede973046b0c69cc51c15cd253fdb516b0a153"
TILES = "32edd2cdab269cd636c78fc622cdef25d36f1ea269c4db066273fa34b05dbe8d"
FILE = "pecos-turns.json"
KIND = 15


def _digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256")


def _checked(file, pin):
    if file.is_symlink() or _digest(file).hexdigest() != pin:
        raise ValueError(f"Wrong Pecos edition: {file.name}")
    return file


def circles(pbf, path):
    """Write one deterministic private node/way index outside the checkout."""
    import osmium

    output = Path(path) / FILE
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError("Keep the turning survey outside the checkout")
    _checked(Path(pbf), PBF)
    if output.exists():
        return _checked(output, NODES)
    pool = osmium.io.ThreadPool(1)
    nodes = {}
    stream = osmium.FileProcessor(str(pbf), osmium.osm.NODE, thread_pool=pool)
    for n in stream.with_filter(osmium.filter.TagFilter(("highway", "turning_circle"))):
        e = (n.lon + 115.1728) * 90000
        a = (n.lat - 36.1142) * 111000
        x = 830.8245 + 0.277079 * e - 0.267761 * a
        y = 513.8031 - 0.186376 * e - 0.195327 * a
        if 2904.5 <= x < 3983.5 and -397 <= y < 157.5:
            nodes[n.id] = [n.id, n.location.x, n.location.y, []]
    # No full Nevada location map. Vertex indices match the pinned ways.
    stream = osmium.FileProcessor(str(pbf), osmium.osm.WAY, thread_pool=pool)
    for way in stream.with_filter(osmium.filter.KeyFilter("highway")):
        for i, ref in enumerate(way.nodes):
            if ref.ref in nodes:
                nodes[ref.ref][3].append(
                    [way.id, i, way.tags.get("access", ""), way.tags.get("width", "")]
                )
    raw = json.dumps(sorted(nodes.values()), separators=(",", ":")).encode("ascii")
    if hashlib.sha256(raw).hexdigest() != NODES:
        raise ValueError("Unexpected turning-circle records")
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as f:
        f.write(raw)
    try:
        os.link(f.name, output)
    finally:
        Path(f.name).unlink()
    return output


def _sites(path):
    ways = json.loads(_checked(path / "ways.json", WAYS).read_bytes())
    nodes = json.loads(_checked(path / FILE, NODES).read_bytes())
    tiles = {}
    for key, _, _, refs in nodes:
        arms = []
        for way, at, access, _ in refs:
            _, coords, _ = ways[str(way)]
            xy = np.array(coords[at])
            for j in (at - 1, at + 1):
                if 0 <= j < len(coords):
                    arms.append(np.array(coords[j]) - xy)
        # Prefer the tile with a full 27 m observation collar in the overlap.
        i, j = ((xy - [669060 + 27, 3993330 + 27]) // 1296).astype(int)
        tiles.setdefault(f"p{i}{j}", []).append((key, xy, arms, access))
    check = hashlib.sha256()
    for tile in sorted(tiles):
        for ext in ("-rgb.png", "-nir.png", "-z.npy"):
            check.update(_digest(path / (tile + ext)).digest())
    if check.hexdigest() != TILES:
        raise ValueError("Pecos NAIP or laser edition mismatch")
    return tiles


# Measured against the 60 cm curb returns. Five small southern courts
# end in flat crossbars. The other square pads have independent sizes.
# Half width, distance behind the node and distance toward the throat, m.
FLAT = {
    137290070: (10.8, 11.4, 9.6),
    137463020: (10.8, 10.8, 9.6),
    1985980495: (7.5, 6.9, 3.9),
    1985980506: (7.5, 6.9, 3.9),
    1985980522: (7.5, 6.9, 3.9),
    1985980542: (7.5, 6.9, 3.9),
    1985980545: (7.5, 6.9, 3.9),
    137447397: (8.1, 3.3, 4.2),
    137744573: (6.6, 4.8, 4.2),
    305099780: (7.2, 1.2, 5.4),
    7934285983: (7.5, 3.6, 4.8),
}
# Centers relative to the mapped node, east/north and radius in metres.
# These four weak or eccentric arcs were read from the registered imagery.
CURBS = {
    137551464: (-3.0, 3.0, 9.6),
    137575212: (-2.7, 3.0, 10.8),
    305100415: (-3.3, 5.4, 15.0),
    305809784: (-5.4, 0.0, 11.1),
}
ISLANDS = {137290070: (-3.0, 0.0, 5.7), 137463020: (0.0, 1.5, 3.6)}
# Concealed throats, narrow gates, changed alignments and bare shoulders.
HOLD = {137513294, 137546074, 137554106, 137674933, 137715832, 4869655982, 7043516290}


def _sample(a, p):
    i, j = np.moveaxis(np.rint(p + 48).astype(int), -1, 0)
    return a[j, i]


def _width(light, axis):
    # Trace the two longitudinal curb edges independently along 10 m
    # of approach. A median limits the influence of cars and driveways.
    stations = np.arange(23, 40)[:, None, None] * axis
    radii = np.arange(4, 15)
    widths = []
    for side in (-1, 1):
        across = axis[::-1] * [side, -side]
        p = stations + radii[:, None] * across
        step = _sample(light, p + across) - _sample(light, p - 2 * across)
        strength = np.median(step, axis=0)
        if strength.max() < 9:
            return None
        widths.append(radii[strength.argmax()])
    return sum(widths) * 0.6


def _round(light):
    # Search +/-3 m for the actual curb center. The approach is an open
    # arc. A car, driveway or tree can hide part of the remaining return.
    angles = np.arange(64) * (np.pi / 32)
    unit = np.column_stack((np.cos(angles), np.sin(angles)))
    offsets = np.stack(np.meshgrid(np.arange(-5, 6), np.arange(-5, 6)), axis=-1)
    offsets = offsets.reshape(-1, 1, 1, 2)
    radii = np.arange(9, 29)
    p = offsets + radii[None, :, None, None] * unit
    outer = _sample(light, p + 0.5 * unit)
    inner = _sample(light, p - 2.5 * unit)
    arc = np.clip((outer - inner - 6) / 30, 0, 1).mean(axis=-1)
    score = arc - 0.0015 * (offsets**2).sum(axis=-1).reshape(-1, 1)
    i, j = np.unravel_index(score.argmax(), score.shape)
    return offsets[i, 0, 0], radii[j], score[i, j]


def _paint(grid, data, key, xy, axis, light, green, height, center):
    width = _width(light, axis)
    flat = FLAT.get(key)
    if not flat and key not in CURBS:
        shift, radius, score = _round(light)
        if score < 0.38 or radius < 14 or (width and radius * 1.2 < width + 2):
            return 0
    # Only visit a small window. Grid coordinates are in metres relative
    # to (671000,3995000), independent of the camera and plate boundaries.
    x, y = xy - [671000, 3995000]
    dist = (grid.e[::32, ::32] - x) ** 2 + (grid.n[::32, ::32] - y) ** 2
    j, i = np.unravel_index(dist.argmin(), dist.shape)
    box = np.s_[max(0, 32 * j - 44) : 32 * j + 45, max(0, 32 * i - 44) : 32 * i + 45]
    e, n = grid.e[box] - x, grid.n[box] - y
    # Convert the tile-pixel center back to metres before sampling.
    a, b = center
    u, v = axis
    along, across = u * e - v * n, np.abs(v * e + u * n)
    if flat:
        side, back, front = flat
        edge = np.minimum(np.minimum(side - across, back + along), front - along)
        if key in ISLANDS:
            de, dn, keep = ISLANDS[key]
            edge = np.minimum(edge, np.hypot(e - de, n - dn) - keep)
    elif key in CURBS:
        de, dn, size = CURBS[key]
        edge = size - np.hypot(e - de, n - dn)
    else:
        dx, dy = shift * 0.6
        edge = (radius - 0.9) * 0.6 - np.hypot(e - a - dx, n - b + dy)
    # Do not cut a hole wider than the existing maproads Street brush.
    # An unresolved approach still retains its existing narrow center.
    core = min(width or 5.0, 8.0) / 2
    edge = np.minimum(edge, np.maximum(across - core, -along))
    target = data[box]
    rows, cols = np.nonzero((edge > -0.65) & ~(target != 0).any(axis=-1))
    i = np.rint((e[rows, cols] - a) / 0.6).astype(int) + 48
    j = np.rint((b - n[rows, cols]) / 0.6).astype(int) + 48
    # At least one nearby near-grade return. Keep walls, vegetation,
    # parked objects and missing laser patches out of the new pavement.
    z = maximum_filter(height, 3)[j, i]
    ok = (z >= -6) & (z <= 9) & ~green[j, i]
    rows, cols = rows[ok], cols[ok]
    if not len(rows):
        return 0
    # One robust material per end. Never transfer fixed aerial shadows.
    tone = int(np.clip(np.median(light[43:54, 43:54]), 72, 168))
    weight = np.clip(np.rint((edge[rows, cols] + 0.65) * (255 / 1.3)), 1, 255)
    target[rows, cols, :3] = (KIND, 0, tone)
    target[rows, cols, 3] = weight.astype("u1")
    return len(rows)


def finish(grid, data, path):
    """Fill empty ground only. Return the number of half-samples changed."""
    if data.shape != (*grid.shape, 4) or data.dtype != np.uint8:
        raise ValueError("Expected a four-byte Pecos plan")
    path = Path(path)
    count = 0
    for tile, sites in sorted(_sites(path).items()):
        x0 = 669060 + int(tile[1]) * 1296
        y1 = 3993330 + int(tile[2]) * 1296 + 1350
        # The relief writer indexes northing from the south edge, while
        # the imagery and the chip below count rows from the north edge.
        z = np.load(path / (tile + "-z.npy"), mmap_mode="r", allow_pickle=False)[::-1]
        with (
            Image.open(path / (tile + "-rgb.png")) as rgb,
            Image.open(path / (tile + "-nir.png")) as ir,
        ):
            for key, xy, arms, access in sites:
                if len(arms) != 1 or key in HOLD or access == "no":
                    continue
                axis = arms[0] * [1, -1] / np.linalg.norm(arms[0])
                col, row = np.floor((xy - [x0, y1]) / [0.6, -0.6]).astype(int)
                center = (
                    x0 + 0.6 * (col + 0.5) - xy[0],
                    y1 - 0.6 * (row + 0.5) - xy[1],
                )
                box = (col - 48, row - 48, col + 48, row + 48)
                patch = rgb.crop(box)
                light = np.asarray(patch.convert("L"), dtype="f")
                red = np.asarray(patch)[:, :, 0].astype("f")
                green = np.asarray(ir.crop(box)) > red * 1.32 + 8
                # Neighboring tiles overlap by 54 m. All probes fit inside
                # 45 pixels, but the diagnostic window has a 3-pixel rim.
                height = np.full((96, 96), -1000, dtype=np.int16)
                height[3:93, 3:93] = z[row - 45 : row + 45, col - 45 : col + 45]
                count += _paint(grid, data, key, xy, axis, light, green, height, center)
    return count
