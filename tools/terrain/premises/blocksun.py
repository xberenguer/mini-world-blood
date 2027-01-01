"""Ground footprints for newly drawn buildings in the SUN1 survey.

The source gridded relief stays immutable. A short difference table has
the two original bytes per tile, the new ones and the CRC of the exact
material sheet. The native loader either accepts the entire set or none.
"""

import struct

import google_crc32c
import numpy as np
import shapely as sh

from .layers import STAMP

NX, NY = 2880, 2432
X0, Y0 = -867, -1664
ENTRY = np.dtype(
    [
        ("address", "<u4"),
        ("from_h", "u1"),
        ("from_open", "u1"),
        ("to_h", "u1"),
        ("to_open", "u1"),
    ]
)


class Footprints:
    def __init__(self):
        self.raised = {}
        self.cover = {}
        self.removed = {}

    def cleared(self, rows):
        # Only the 201 registered tiles at Jewel. No neighbouring retained
        # roof can be opened by changing the limits of the work site.
        if (
            rows.dtype != ENTRY
            or len(rows) != 201
            or google_crc32c.value(rows.tobytes()) != 0xABBD95DE
        ):
            raise ValueError("Wrong Jewel relief footprint")
        self.removed = {int(row[0]): tuple(map(int, row.tolist())) for row in rows}

    def restore(self, source, sun):
        # Rebind previously registered relief to a later incremental bake.
        # A stale patch must never silently follow a replacement sheet.
        path = source / "premises-relief.bin"
        if not path.exists():
            return
        data = path.read_bytes()
        with (source / "premises-city.bin").open("rb") as f:
            f.seek(-4, 2)
            plate = struct.unpack("<I", f.read(4))[0]
        if (
            not 36 <= len(data) <= 28 + 8 * 65536
            or (len(data) - 28) % 8
            or struct.unpack_from("<4s5I", data)
            != (b"VSC1", STAMP, plate, NX, NY, (len(data) - 28) // 8)
            or google_crc32c.value(data[:-4])
            != struct.unpack_from("<I", data, len(data) - 4)[0]
        ):
            raise ValueError("Unmatched relief table")
        rows = np.frombuffer(data, ENTRY, offset=24, count=(len(data) - 28) // 8)
        opened = (rows["from_h"] > rows["to_h"]) | (
            (rows["to_open"] & ~rows["from_open"]) != 0
        )
        if np.any(opened):
            self.cleared(rows[opened])
        for k, h, mask, high, after in rows[~opened].tolist():
            if high != h:
                self.raised[k] = high
            if after != mask:
                self.cover[k] = mask ^ after
        if (
            rows["address"].max() >= NX * NY
            or np.any((rows["to_h"] > 40) & (rows["to_h"] != rows["from_h"]))
            or np.any((rows["to_open"] ^ rows["from_open"]) & 240)
            or not np.array_equal(self.table(sun), rows)
        ):
            raise ValueError("Stale shadow or receiver")

    def solid(self, footprint, height):
        """Test the tile centre at grade, never at projected roof position."""
        polygon = sh.Polygon(footprint)
        if not polygon.is_valid or not 0 < height <= 40:
            raise ValueError("Bad caster")
        ax, ay, bx, by = polygon.bounds
        if bx < X0 or by < Y0 or ax >= X0 + 2 * NX or ay >= Y0 + 2 * NY:
            return
        y, x = np.mgrid[
            max(0, int((ay - Y0) // 2)) : min(NY, int((by - Y0) // 2) + 1),
            max(0, int((ax - X0) // 2)) : min(NX, int((bx - X0) // 2) + 1),
        ]
        hit = sh.contains_xy(polygon, X0 + 2 * x + 0.5, Y0 + 2 * y + 0.5)
        for k in (NX * y[hit] + x[hit]).tolist():
            self.raised[k] = max(self.raised.get(k, 0), round(height))

    def receivers(self, x, y):
        """Four independent ground flags exclude projected walls and roofs."""
        x, y = x - X0, y - Y0
        inside = (x >= 0) & (x < 2 * NX) & (y >= 0) & (y < 2 * NY)
        x, y = x[inside], y[inside]
        for k, n in zip(
            (y // 2 * NX + x // 2).tolist(), (x % 2 + 2 * (y % 2)).tolist(), strict=True
        ):
            self.cover[k] = self.cover.get(k, 0) | (1 << n)

    def table(self, sun):
        if len(sun) < 32 + NX * NY * 2 or struct.unpack_from("<4sI", sun) != (
            b"SUN1",
            STAMP,
        ):
            raise ValueError("Wrong solar source")
        grid = np.frombuffer(sun, dtype="u1", offset=32, count=NX * NY * 2).reshape(
            -1, 2
        )
        rows = []
        for k in sorted(set(self.raised) | set(self.cover) | set(self.removed)):
            h, mask = map(int, grid[k])
            if k in self.removed:
                row = self.removed[k]
                if (h, mask) != row[1:3] or k in self.raised or k in self.cover:
                    raise ValueError("Conflicting footprint at Jewel")
                rows.append(row)
                continue
            new_height = max(self.raised.get(k, 0), h)
            new_mask = mask & ~self.cover.get(k, 0)
            if h != new_height or mask != new_mask:
                rows.append((k, h, mask, new_height, new_mask))
        return np.array(rows, dtype=ENTRY)

    def write(self, sun, path):
        rows = self.table(sun)
        if not 0 < len(rows) <= 65536:
            raise ValueError("Unexpected local relief coverage")
        with (path / "premises-city.bin").open("rb") as f:
            f.seek(-4, 2)
            plate = struct.unpack("<I", f.read(4))[0]
        data = (
            struct.pack("<4s5I", b"VSC1", STAMP, plate, NX, NY, len(rows))
            + rows.tobytes()
        )
        (path / "premises-relief.bin").write_bytes(
            data + struct.pack("<I", google_crc32c.value(data))
        )
        return {
            "tiles": len(rows),
            "cleared": len(self.removed),
            "raised": int((rows["from_h"] < rows["to_h"]).sum()),
            "masked": int((rows["from_open"] != rows["to_open"]).sum()),
        }
