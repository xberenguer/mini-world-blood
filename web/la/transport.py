"""Reversible, same-length byte layouts for the large hosted LA downloads."""
import gzip
import hashlib
import struct
import subprocess


def lanes(data, width):
    """Keep adjacent records of the same type together in the gzip window."""
    if len(data) % width:
        raise ValueError("Misaligned data")
    return b"".join(data[i::width] for i in range(width))


def edge_deltas(points, span):
    """Factor a small, southwest-relative ring into a heading and edges.

    Each coordinate attains zero. Given signed steps, subtracting the
    minimum of each accumulated axis restores the exact first vertex.
    The slope only predicts a byte. All deviations survive, including on
    diagonal and irregular rings which need not turn at right angles.
    """
    if not 0 < span <= 63:
        return None
    x, y = points[::2], points[1::2]
    if min(x) or min(y) or max(max(x), max(y)) > 2*span:
        return None
    # Most surveyed buildings alternate between two nearly perpendicular
    # axes. Fold vertical edges toward horizontal to estimate the common
    # slope in sixteenths, weighting long edges more heavily. The first
    # axis and this slope fit in one byte of the vacated first pair.
    horizontal = abs(x[1]-x[0]) >= abs(y[1]-y[0])
    first = int(horizontal)
    numerator = denominator = 0
    steps = []
    for i in range(1, len(x)):
        u, v = x[i]-x[i-1], y[i]-y[i-1]
        if abs(u) >= abs(v):
            numerator += u*v
            denominator += u*u
        else:
            numerator -= u*v
            denominator += v*v
        steps.append((u, v) if horizontal else (v, -u))
        horizontal = not horizontal
    slope = (16*numerator + denominator//2) // max(1, denominator)
    result = bytearray(((2*slope+first) & 255, 0))
    for u, v in steps:
        result.append(u & 255)
        result.append((v - ((slope*u+8) >> 4)) & 255)
    return result


def buildings(data, *, edges=False):
    # LAH1 has fixed-width directory entries followed by variable-length
    # polygons. Separate the ten header fields and the two vertex lanes.
    # Extra ring counts and wide vertices are also pairs of bytes.
    if len(data) < 64 or data[:4] != b"LAH1" or struct.unpack_from("<I", data, 4)[0] != len(data):
        raise ValueError("Invalid LAH1 header")
    cols, rows, units, count = struct.unpack_from("<4I", data, 40)
    start = 64 + 16 * cols * rows
    if not cols or not rows or units != 2 or start + count * 16 > len(data):
        raise ValueError("Invalid LAH1 size")
    heads, first, tail = bytearray(), bytearray(), bytearray()
    pos = start
    for _ in range(count):
        if pos + 10 > len(data):
            raise ValueError("Missing LAH1 record")
        n = data[pos + 1]
        stride = 4 if data[pos + 3] & 128 else 2
        heads.extend(data[pos:pos+10])
        pos += 10
        before = pos
        if not n:
            if pos + 2 > len(data):
                raise ValueError("Missing LAH1 rings")
            rings = struct.unpack_from("<H", data, pos)[0]
            pos += 2
            if not 1 <= rings <= 640 // 3 or pos + 2*rings > len(data):
                raise ValueError("Invalid LAH1 rings")
            sizes = struct.unpack_from(f"<{rings}H", data, pos)
            if min(sizes) < 3:
                raise ValueError("Short LAH1 ring")
            n = sum(sizes)
            pos += 2*rings
        if not 3 <= n <= 640 or pos + n*stride > len(data):
            raise ValueError("Invalid LAH1 vertex count")
        pos += n*stride
        points = data[before:pos]
        if edges:
            # LAH1 reserves bits 12 and 13. Bit 12 in this transport
            # marks simple rings whose half-metre steps fit signed bytes.
            if heads[-7] & 48:
                raise ValueError("Reserved LAH1 flags")
            if heads[-9] and stride == 2:
                steps = edge_deltas(points, heads[-10])
                if steps is not None:
                    heads[-7] |= 16
                    points = steps
            first.extend(points[:2])
            points = points[2:]
        tail.extend(points)
    if pos != len(data):
        raise ValueError("Trailing LAH1 data")
    return data[:64] + lanes(data[64:start], 16) + lanes(heads, 10) + lanes(first + tail, 2)


def north(values, width):
    return bytes((v-u) & 255 for v, u in zip(values, bytes(width) + values))


def surface(data, *, relief=False):
    # Original surface layout differences each height/class lane north
    # to south. Relief also predicts low-byte slopes from the west.
    if (len(data) != 58372868 or data[:4] != b"LAG1" or
            struct.unpack_from("<2I", data, 20) != (4000, 3000)):
        raise ValueError("Invalid LAG1 basin")
    out = bytearray(data)
    start = 64
    for w, h in ((4000, 3000), (1000, 750)):
        n = w*h
        for k in (0, 1):
            values = data[start+k:start+2*n:2]
            pos = start+k*n
            field = north(values, w)
            if relief and k == 0:
                field = bytes((v-u) & 255 if i % w else v
                              for i, (v, u) in enumerate(zip(field, b"\0" + field)))
            out[pos:pos+n] = field
        if relief:
            # Split RGB565 into green and two signed differences relative
            # to green. Bias common values toward the lower four bits
            # and keep the fifth bits with green, including outliers.
            green, chroma = bytearray(), bytearray()
            for (word,) in struct.iter_unpack("<H", data[start+2*n:start+4*n]):
                g = (word >> 5) & 63
                r = ((word >> 11) - (g >> 1) + 5) & 31
                b = ((word & 31) - (g >> 1) + 10) & 31
                green.append(g | ((r & 16) << 2) | ((b & 16) << 3))
                chroma.append((r & 15) | ((b & 15) << 4))
            out[start+2*n:start+3*n] = north(green, w)
            out[start+3*n:start+4*n] = chroma
        start += 4*n
    if relief:
        climate = data[start:-4]
        for i in range(24):
            values = climate[i::24]
            if 7 <= i < 18:  # Monthly vegetation relative to the preceding month.
                values = bytes((v-u) & 255 for v, u in zip(values, climate[i-1::24]))
            out[start:start+len(values)] = values
            start += len(values)
    return out


def links(data):
    """Store LRS1 endpoints as deltas in 11-bit tile coordinates."""
    if (len(data) != 5319704 or data[:4] != b"LRS1" or
            struct.unpack_from("<2I", data, 52) != (883534, 18500)):
        raise ValueError("Invalid LRS1 roads")
    tail = bytearray()
    east = northing = 0
    for lo, hi in struct.iter_unpack("<IH", data[18500:]):
        # Start at the previous segment's end, then step to this end.
        # Bias signed deltas so short steps leave the upper bits zero.
        x, y = lo & 2047, (lo >> 11) & 2047
        dx, dy = (x-east+128) & 2047, (y-northing+128) & 2047
        east = (lo >> 22) | ((hi & 1) << 10)
        northing = (hi >> 1) & 2047
        u, v = (east-x+128) & 2047, (northing-y+128) & 2047
        # The four high zone bits travel alongside the two pairs of deltas.
        tail.extend((dx & 255, dy & 255, u & 255, v & 255,
                     (dx >> 8) | ((dy >> 8) << 3) | ((hi >> 14) << 6),
                     (u >> 8) | ((v >> 8) << 3) | (((hi >> 12) & 3) << 6)))
    return data[:18500] + lanes(tail, 6)


def layer_gzip(packed, *, compact):
    wire = gzip.compress(packed, compresslevel=6, mtime=0)
    if not compact or len(wire) < 256 * 1024:
        return wire
    # Work after the reversible survey transform and before deriving the
    # archive key shared with the Vegas and I-15 weather controls.
    candidate = subprocess.run(
        ["libdeflate-gzip", "-12", "-c"], input=packed,
        stdout=subprocess.PIPE, check=True, timeout=180,
    ).stdout
    if len(candidate) >= len(wire):
        return wire
    if gzip.decompress(candidate) != packed:
        raise ValueError("Changed LA layer after compression")
    print(f"LA layer saved {len(wire) - len(candidate):,} bytes", flush=True)
    return candidate


def hosted(folder, name, data, *, compact=False):
    mode, packed = "raw", data
    if data[:4] == b"LAH1":
        mode, packed = "edges", buildings(data, edges=True)
    elif name == "la-basin.bin" and data[:4] == b"LAG1":
        mode, packed = "relief", surface(data, relief=True)
    elif name == "la-regional-roads.bin" and data[:4] == b"LRS1":
        mode, packed = "links", links(data)
    if len(packed) != len(data):
        raise ValueError("Changed layer size")
    raw = hashlib.sha256(data).hexdigest()
    wire = layer_gzip(packed, compact=compact)
    archive = hashlib.sha256(wire).hexdigest()
    file = folder / (archive + ".gz")
    with file.open("xb") as stream:
        stream.write(wire)
    file.chmod(0o644)
    return (f'<script type="application/octet-stream" data-size="{len(data)}" '
            f'data-archive="{archive}" data-codec="{mode}" data-digest="{raw}"></script>')
