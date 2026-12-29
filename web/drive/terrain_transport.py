"""Reversible tile layouts for the two hosted I-15 terrain surveys."""
import struct


TILES = 7020
BATCH = 64
GRID = (32611, 380928, 3763200, 576, 480, 512, TILES)
LAND = struct.pack("<4s15I", b"TRL1", 19198144, *GRID, 553024, 2656, 8, 32, 4, 2024, 2021)
HEIGHT = struct.pack("<4s15I", b"TRH1", 35942464, *GRID, 64, 5120, 8, 4, 2, 4, 0xa7743ed1)


def difference(data, width):
    """Subtract the previous row, wrapping in the byte lane."""
    return bytes((v-u) & 255 for v, u in zip(data, bytes(width) + data))


def slopes(low, width):
    # First row and column start at zero outside each tile.
    rows = difference(low, width)
    out = bytearray(difference(rows, 1))
    out[::width] = rows[::width]
    return out


def land_batch(data):
    materials, low, high, seasons = (bytearray() for _ in range(4))
    for i in range(0, len(data), 2656):
        tile = data[i:i+2656]
        materials.extend(tile[:2048])
        low.extend(slopes(tile[2048:2560:2], 16))
        high.extend(difference(tile[2049:2560:2], 16))
        seasons.extend(tile[2560:])
    # Four 24-byte climate samples per tile, grouped by field.
    out = materials + low + high
    for i in range(24):
        lane = seasons[i::24]
        if 7 <= i < 18:
            lane = bytes((v-u) & 255 for v, u in zip(lane, seasons[i-1::24]))
        out.extend(lane)
    return out


# Each 2 by 4 rectangle shares an anchor. The low byte of the actual
# surface varies more smoothly than the signed offsets at block edges.
ANCHOR = tuple((y//4)*32+x//2 for y in range(64) for x in range(64))
CORNER = tuple(y*64+x for y in range(0, 64, 4) for x in range(0, 64, 2))
NEIGHBORS = (0, 1, 64, 65, 128, 129, 192, 193)


def height_batch(data):
    correction, high, surface = bytearray(), bytearray(), bytearray()
    for i in range(0, len(data), 5120):
        tile = data[i:i+5120]
        low = tile[:1024:2]
        high.extend(tile[1:1024:2])
        heights = bytes((r+low[a]) & 255 for r, a in zip(tile[1024:], ANCHOR))
        surface.extend(slopes(heights, 64))
        for anchor, corner in zip(low, CORNER):
            # Unwrap around the first point. Keep the prediction error
            # even on steep ground where the span exceeds half a byte cycle.
            origin = heights[corner]-128
            group = [(heights[corner+k]-origin) & 255 for k in NEIGHBORS]
            midpoint = (min(group)+max(group)+1)//2
            correction.append((anchor-origin-midpoint) & 255)
    return correction + high + surface


def hosted(data):
    if data[:4] == b"TRH1":
        codec, header, start, stride, convert = "height", HEIGHT, 64, 5120, height_batch
    elif data[:4] == b"TRL1":
        codec, header, start, stride, convert = "land", LAND, 553024, 2656, land_batch
    else:
        return None, data
    if data[:64] != header or len(data) != start + TILES*stride:
        raise ValueError("Invalid drive terrain survey")
    # Preserve the header and sparse index. Batching lets the browser
    # undo the conversion in place with at most 320 KiB of scratch.
    packed = bytearray(data[:start])
    for i in range(start, len(data), BATCH*stride):
        packed.extend(convert(data[i:i+BATCH*stride]))
    if len(packed) != len(data):
        raise ValueError("Changed drive terrain size")
    return codec, packed
