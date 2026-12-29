"""Offline checks for the local VLT1 extension. All geometry here is synthetic."""
import contextlib
import io
import re
import struct
import unittest

import numpy as np
import shapely as sh

if __package__:
    from . import lot_infill as infill, lots
else:
    import lot_infill as infill
    import lots


def encode(rings, heights):
    with contextlib.redirect_stdout(io.StringIO()):
        return lots.encode(np.array(rings), np.asarray(heights, dtype='u1'))


class Infill(unittest.TestCase):
    def test_order_and_unchanged_base(self):
        old = [sh.box(261, 260, 265, 263), sh.box(250, 255, 253, 260)]
        extra = [sh.box(257, 259, 260, 264), sh.box(254, 270, 259, 276)]
        data = infill.merge(encode(old, [0, 5]), encode(extra, [40, 0]))
        self.assertEqual(data, encode(old+extra, [0, 5, 40, 0]))
        self.assertEqual(struct.unpack_from('<I', data, 12)[0], 4)

    def test_pavement_veto_spans_both_axes_across_seams(self):
        # Feet x=254..257, y=268..270. A 40 m eave reaches y=255.
        data = encode([sh.box(254, 268, 258, 271)], [40])
        for x, y in [(254, 268), (257, 270), (256, 255), (255, 263),
                     (253, 254), (258, 254), (258, 271)]:
            with self.subTest(x=x, y=y), self.assertRaisesRegex(ValueError, "pavement conflict"):
                infill.veto(data, [y*lots.WIDTH+x])
        for x, y in [(252, 255), (259, 268), (256, 253), (257, 272)]:
            infill.veto(data, [y*lots.WIDTH+x])

    def test_reject_unreviewed_pavement(self):
        with self.assertRaisesRegex(ValueError, "pavement edition"):
            infill.pavement_rows(b"namespace projector\n")

    def test_native_worker_and_offline_pins_match(self):
        native = (infill.ROOT / "src/valleylots.blood").read_text()
        pins = dict(re.findall(r"^const LOT_INFILL_(\w+):u32=(\w+)$", native, re.M))
        self.assertEqual([int(pins[k], 0) for k in ("FOOTPRINTS", "SPANS", "SAMPLES", "CRC")],
                         [215367, 1145208, 4789543, 0x80c6f2b5])
        worker = (infill.ROOT / "web/worker.js").read_text()
        block = re.search(r"const infillLots = \{([^}]+)\}", worker)[1]
        fields = dict(re.findall(r"(bytes|crc32c|sha256):\s*'?([0-9a-fx]+)'?,", block))
        self.assertEqual(int(fields['crc32c'], 0), int(pins['CRC'], 0))
        self.assertEqual(int(fields['bytes']), infill.START+8*int(pins['SPANS']))
        self.assertEqual((int(fields['bytes']), fields['sha256']), infill.INFILL[1:])
        self.assertNotEqual(infill.INFILL[1], infill.HOMES[1])


if __name__ == "__main__":
    unittest.main()
