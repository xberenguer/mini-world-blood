"""Reversible, same-length byte layouts for the large hosted LA downloads."""
import gzip
import hashlib
import struct


def lanes(data, width):
    """Keep adjacent records of the same type together in the gzip window."""
    if len(data) % width:
        raise ValueError("Misaligned data")
    return b"".join(data[i::width] for i in range(width))


def buildings(data):
    # LAH1 has fixed-width directory entries followed by variable-length
    # polygons. Separate the ten header fields and the two vertex lanes.
    # Extra ring counts and wide vertices are also pairs of bytes.
    if len(data) < 64 or data[:4] != b"LAH1" or struct.unpack_from("<I", data, 4)[0] != len(data):
        raise ValueError("Invalid LAH1 header")
    cols, rows, units, count = struct.unpack_from("<4I", data, 40)
    start = 64 + 16 * cols * rows
    if not cols or not rows or units != 2 or start + count * 16 > len(data):
        raise ValueError("Invalid LAH1 size")
    heads, tail = bytearray(), bytearray()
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
        tail.extend(data[before:pos])
    if pos != len(data):
        raise ValueError("Trailing LAH1 data")
    return data[:64] + lanes(data[64:start], 16) + lanes(heads, 10) + lanes(tail, 2)


def surface(data):
    # Rows run north to south. Each byte of the two-byte height/class
    # field uses the byte immediately north as a predictor. RGB565,
    # climate measurements and the CRC stay in their original layout.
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
            out[pos:pos+n] = bytes((v-u) & 255 for v, u in zip(values, bytes(w) + values))
        start += 4*n
    return out


def hosted(folder, name, data):
    mode, encode = "raw", bytes
    if data[:4] == b"LAH1":
        mode, encode = "outline", buildings
    if name == "la-basin.bin" and data[:4] == b"LAG1":
        mode, encode = "surface", surface
    packed = encode(data)
    if len(packed) != len(data):
        raise ValueError("Changed layer size")
    raw = hashlib.sha256(data).hexdigest()
    wire = gzip.compress(packed, compresslevel=6, mtime=0)
    archive = hashlib.sha256(wire).hexdigest()
    file = folder / (archive + ".gz")
    with file.open("xb") as stream:
        stream.write(wire)
    file.chmod(0o644)
    return (f'<script type="application/octet-stream" data-size="{len(data)}" '
            f'data-archive="{archive}" data-codec="{mode}" data-digest="{raw}"></script>')
