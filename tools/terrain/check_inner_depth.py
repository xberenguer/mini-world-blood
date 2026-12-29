"""Independently audit the depth-aware VIB1 against the previous city edition."""
import argparse
from collections import defaultdict
from pathlib import Path

if __package__:
    from . import check_inner_gaps as previous
else:
    import check_inner_gaps as previous

homes, roads, pins = previous.homes, previous.roads, previous.pins
EDITION = (2206836, "4fdb5581ab92097f2a7e598c1c5a0202a89d6ed57e1bf7f76a748f86b7531d22")
CRC = 0xcf65be46
COUNTS = (49743, 270474, 1127217)
PROJECTED = 1610348
COLORED = 240603
EARLIER_LOSS = (3549, 9555, 183)
NEW_LOSS = (4090, 10825, 191)
SHADE = (797, 1475)


def groups(raw, earlier):
    """Split repeated row signatures by x extent, then verify every seed.

    A single top row and seed do not identify a roof across the city.
    Two missing columns allow for thin diagonal corners in the older data.
    This partition must reproduce both published counts independently.
    """
    retained = {(x, y, bytes(row)) for _, x, y, row in homes.spans(earlier)}
    sections = defaultdict(list)
    for _, x, y, row in homes.spans(raw):
        row = bytes(row)
        known = (x, y, row) in retained
        if known:
            retained.remove((x, y, row))
        sections[known, y - row[6], row[3:6], row[7]].append((x, y, row[2]))
    if retained:
        raise ValueError("Missing or altered earlier span")
    counts = [0, 0]
    for (known, top, style, size), spans in sections.items():
        right = -100000
        parts = []
        for x, y, width in sorted(spans):
            if x > right + 2:
                parts.append([])
            parts[-1].append((x, y, width))
            right = max(right, x + width)
        for part in parts:
            n = sum(row[2] for row in part)
            first = part[0][0] + 18944
            start = top + 10752
            seed = ((first * 7381 + start * 1877 + n * 131) ^ (first * 113 + start * 563) // 17) & 255
            lo, hi = min(row[1] for row in part), max(row[1] for row in part)
            if seed != style[0] or lo != top or hi != top + size - 1:
                raise ValueError("Unresolved building signature")
            if not known and (n < 10 or not 3 <= style[1] <= 12 or style[2] < 16):
                raise ValueError("Invalid new area, height or missing roof material")
            counts[int(known)] += 1
            yield known, (style[1] + 1) // 3, part
    if sum(counts) != homes.HEADER.unpack_from(raw)[3] or counts[1] != homes.HEADER.unpack_from(earlier)[3]:
        raise ValueError("Unresolved building count")


def projection(rows, lift):
    """The frontmost foundation along a column covers earlier walls."""
    cells = {}
    for x, y, width in rows:
        first = (y - roads.TOP) * roads.WIDTH + x - roads.LEFT
        for z in range(1, lift + 2):
            for index in range(first, first + width):
                cells[index] = max(z, cells.get(index, 0))
            first -= roads.WIDTH
    return cells


def layer(raw):
    """Replay depth with one byte per receiver, independent of span order."""
    result = bytearray(homes.MASK[0])
    for _, x, y, row in homes.spans(raw):
        top = homes.bounds(x, y, row)
        for point, level in projection([(x, y, row[2])], y - top).items():
            if result[point] == level:
                raise ValueError("Conflicting ground positions")
            result[point] = max(result[point], level)
    return result


def check_visibility(samples, depth, lift, earlier):
    """Use integer lower bounds. Count visible roofs separately from walls."""
    concealed = roofs = hidden = 0
    for key, level in samples.items():
        if depth[key] < level:
            raise ValueError("Missing visible surface")
        covered = depth[key] > level
        concealed += covered
        if level == lift + 1:
            roofs += 1
            hidden += covered
    if not roofs or (10 if earlier else 5) * hidden > roofs or 4 * concealed > len(samples):
        raise ValueError("Excessive building occlusion")
    return concealed, hidden


def protected(samples, terrain):
    touched = changed = 0
    for index in samples:
        v, u = divmod(index, roads.WIDTH)
        x, y = u + roads.LEFT, v + roads.TOP
        if any(l <= x < r and t <= y < b for l, t, r, b in previous.ground.RESERVED):
            raise ValueError("Reserved site")
        if terrain:
            mask, shade, sky = terrain
            if not previous.clear(mask[index], shade[index]) or not homes.clear_ground(sky, u, v):
                raise ValueError("Blocked foreground or solar tap")
            touched += shade[index] != 0
            changed += shade[index]
    if changed > 12 or changed * 2 > len(samples):
        raise ValueError("Excessive shade")
    return touched, changed


def replay(raw, earlier, terrain=None):
    depth = layer(raw)
    touched = subpixels = 0
    losses = [[0, 0, 0], [0, 0, 0]]
    for known, lift, part in groups(raw, earlier):
        samples = projection(part, lift)
        lost, hidden = check_visibility(samples, depth, lift, known)
        if not known:
            contact, changed = protected(samples, terrain)
            touched += contact
            subpixels += changed
        side = losses[int(known)]
        side[0] += lost > 0
        side[1] += lost
        side[2] += hidden
    return tuple(losses[1]), tuple(losses[0]), (touched, subpixels)


def check(pack, prior, terrain=None, materials=None):
    raw = pins.read(pack, EDITION)
    earlier = pins.read(prior, previous.EDITION)
    if pins.crc32c(raw) != CRC or homes.inspect(raw, COUNTS) != (PROJECTED, COLORED):
        raise ValueError("Unexpected VIB1 depth edition")
    inputs = None
    if terrain:
        city, mask, shade = terrain
        sky = [pins.read(city / name, (size, sha)) for name, size, sha in homes.SKY]
        inputs = pins.read(mask, homes.MASK), pins.read(shade, previous.SHADE), sky
    old, added, shaded = replay(raw, earlier, inputs)
    if old != EARLIER_LOSS or added != NEW_LOSS or (terrain and shaded != SHADE):
        raise ValueError("Unexpected visibility or shadow coverage")
    if materials:
        pavement, ground = materials
        street = roads.inspect(pins.read(pavement, roads.EDITION))
        surface = previous.ground.inspect(pins.read(ground, previous.ground.EDITION), pavement=street)
        roads.clear_houses(street, raw)
        roads.clear_houses(surface, raw)
    print("Verified VIB1", *EDITION)
    print("Buildings, spans, ground, projected, colored spans", *COUNTS, PROJECTED, COLORED)
    print("Earlier outlines affected, hidden samples, hidden roof samples", *old)
    print("New outlines affected, hidden samples, hidden roof samples", *added)
    if terrain:
        print("New shade contacts and subpixels counted per outline", *shaded)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("prior", type=Path)
    parser.add_argument("--terrain", nargs=3, type=Path, metavar=("CITY", "MASK", "SHADE"))
    parser.add_argument("--materials", nargs=2, type=Path, metavar=("PAVEMENT", "GROUND"))
    check(**vars(parser.parse_args()))
