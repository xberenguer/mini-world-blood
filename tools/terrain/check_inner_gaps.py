"""Check the expanded VIB1 against the first release, landscape and ground."""
import argparse
from pathlib import Path

if __package__:
    from . import check_ground as ground
else:
    import check_ground as ground

homes, roads, pins = ground.homes, ground.roads, ground.pins
EDITION = (1934060, "840b791367946d9fd9af03fee9d08d3b4dc52137956982ea3b92cc56741f0e7d")
CRC = 0x6cb68aec
COUNTS = (43200, 236377, 988485)
PROJECTED = 1413806
COLORED = 206506
SHADE = (homes.MASK[0], "adcee136bbffa904639a1348e83662fe185d763e667b32746c669b12404f2d47")
SHADED = (1823, 3398)


def clear(mark, shade):
    """Permit faint spill and only the measured single-pass shade subpixels."""
    if mark & 175:
        return False
    if mark & 16:
        return 1 <= shade <= 4
    return shade == 0


def retained(raw, original, terrain=None):
    """Reserve every prior wall and raised roof, including adjoining sections."""
    seen = bytearray(homes.MASK[0])
    previous = set()
    for _, x, y, row in homes.spans(original):
        top = homes.bounds(x, y, row)
        previous.add((x, y, row))
        for v in range(top, y + 1):
            start = (v - roads.TOP) * roads.WIDTH + x - roads.LEFT
            seen[start:start + row[2]] = bytes([1]) * row[2]
    touched = subpixels = points = 0
    owners, groups = {}, {}
    for _, x, y, row in homes.spans(raw):
        top = homes.bounds(x, y, row)
        key = x, y, row
        if key in previous:
            previous.remove(key)
            continue
        # Across this particular revision, first row, seed, height,
        # colored style and depth identify all new buildings uniquely.
        # Verify the grouping against the header and the VLT1 seed below.
        identity = y - row[6], row[3:6], row[7]
        counts = groups.setdefault(identity, [x, 0, 0, 0, 0])
        counts[0] = min(counts[0], x)
        counts[1] += row[2]
        counts[2] |= 1 << row[6]
        for v in range(top, y + 1):
            start = (v - roads.TOP) * roads.WIDTH + x - roads.LEFT
            for at in range(start, start + row[2]):
                if seen[at] == 1:
                    raise ValueError("New projection reaches an earlier building")
                if seen[at]:
                    if owners[at] != identity:
                        raise ValueError("Two new projections share a receiver")
                    continue
                seen[at] = 2
                owners[at] = identity
                counts[3] += 1
                points += 1
                if terrain:
                    contact, field, sky = terrain
                    if not clear(contact[at], field[at]):
                        raise ValueError("New projection reaches protected foreground")
                    if not homes.clear_ground(sky, at % roads.WIDTH, v - roads.TOP):
                        raise ValueError("New projection reaches a solar caster")
                    touched += field[at] != 0
                    subpixels += field[at]
                    counts[4] += field[at]
    if previous:
        raise ValueError("Missing or changed span from the first VIB1")
    added = homes.HEADER.unpack_from(raw)[3] - homes.HEADER.unpack_from(original)[3]
    if len(groups) != added:
        raise ValueError("Cannot resolve the added outlines uniquely")
    for (y, style, depth), (x, feet, rows, body, shade) in groups.items():
        u, v = x + 18944, y + 10752
        seed = ((u * 7381 + v * 1877 + feet * 131) ^ (u * 113 + v * 563) // 17) & 255
        if seed != style[0] or feet < 4 or not (rows & 1) or rows.bit_length() != depth:
            raise ValueError("Incomplete footprint or wrong seed")
        if style[1] > 12:
            raise ValueError("New roof exceeds the height limit")
        if shade > 12 or 2 * shade > body:
            raise ValueError("Excessive shade under added building")
    for l, t, r, b in ground.RESERVED:
        for y in range(t - roads.TOP, b - roads.TOP):
            if 2 in seen[y * roads.WIDTH + l - roads.LEFT:y * roads.WIDTH + r - roads.LEFT]:
                raise ValueError("New projection reaches a reserved site")
    return points, touched, subpixels


def check(pack, first, terrain=None, materials=None):
    raw = pins.read(pack, EDITION)
    initial = pins.read(first, homes.EDITION)
    if pins.crc32c(raw) != CRC or homes.inspect(raw, COUNTS) != (PROJECTED, COLORED):
        raise ValueError("Unexpected VIB1 revision")
    fields = None
    if terrain:
        city, mask, shade = terrain
        sky = [pins.read(city / name, (size, digest)) for name, size, digest in homes.SKY]
        fields = pins.read(mask, homes.MASK), pins.read(shade, SHADE), sky
    count, sites, taps = retained(raw, initial, fields)
    if count + homes.PROJECTED != PROJECTED or (terrain and (sites, taps) != SHADED):
        raise ValueError("Unexpected projection or shade coverage")
    if materials:
        pavement, soil = materials
        street = roads.inspect(pins.read(pavement, roads.EDITION))
        surface = ground.inspect(pins.read(soil, ground.EDITION), pavement=street)
        roads.clear_houses(street, raw)
        roads.clear_houses(surface, raw)
    print("Verified VIB1", *EDITION, f"{CRC:08x}")
    print("Buildings, spans, ground, projected, colored spans", *COUNTS, PROJECTED, COLORED)
    if terrain:
        print("New projected samples, shaded samples and subpixels", count, sites, taps)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("first", type=Path)
    parser.add_argument("--terrain", type=Path, nargs=3, metavar=("CITY", "MASK", "SHADE"))
    parser.add_argument("--materials", type=Path, nargs=2, metavar=("PAVEMENT", "GROUND"))
    check(**vars(parser.parse_args()))
