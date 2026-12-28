"""Offline VXD1 checks. Synthetic Q64 positions and road rows only."""
from dataclasses import replace
from hashlib import sha256
import struct
import unittest
from unittest.mock import patch

import lamp_source as ls
import outer_details as d
import outer_joins as joins
import outer_lights as lights


class Selection(unittest.TestCase):
    def setUp(self):
        self.p = ls.Lamp(1, -8000 * 64, 0, "OSM", "")
        self.r = lights.Roadside(gap=1.5, highway=24, masts=1, adjacent=2)
        self.mast = {"lamp_mount": "high_mast"}

    def test_conflicts_precede_positive_evidence(self):
        for field in ("why", "blocked", "close"):
            p = replace(self.p, **{field: "municipal" if field == "why" else True})
            self.assertEqual(lights.choose(p, self.mast, self.r), "conflict")
        for reason, fields in (
            ("conflict", dict(close=True)),
            ("road", dict(gap=1.499, unlit=16, hazard=13)),
            ("terrain", dict(dark=True, building=True)),
            ("existing", dict(glow=True, bright=True)),
            ("isolated", dict(highway=24.001, masts=0)),
        ):
            for key, value in fields.items():
                with self.subTest(key=key):
                    site = replace(self.r, **{key: value})
                    self.assertEqual(lights.choose(self.p, self.mast, site), reason)
        for tag in ({"camera:type": "fixed"}, {"support": "ceiling"}, {"note": ""}):
            self.assertEqual(lights.choose(self.p, self.mast | tag, self.r), "mixed")

    def test_mast_vs_tower_and_inclusive_edges(self):
        r = replace(self.r, unlit=16.001, hazard=13.001)
        self.assertEqual(lights.choose(self.p, self.mast, r), "mast")
        for tag in ({"tower:type": "lighting"}, {"description": "freeway mast light"}):
            self.assertEqual(lights.choose(self.p, tag, r), "tower")
            self.assertEqual(lights.choose(self.p, tag, replace(r, masts=0)), "isolated")

    def test_post_needs_cluster_or_a_real_street_match(self):
        r = lights.Roadside(gap=9, adjacent=2)
        tag = {"support": "pole"}
        self.assertEqual(lights.choose(self.p, {}, r), "other")
        self.assertEqual(lights.choose(self.p, tag, r), "post")
        for site in (replace(r, gap=9.001), replace(r, adjacent=1)):
            self.assertEqual(lights.choose(self.p, tag, site), "other")
        info = ("Test", "primary", 10, "width", "", 5, "yes")
        hit = ls.Hit(8, 2, 0, 3, 4, 0.5, "L", info)
        p = replace(self.p, best=hit, second=11)
        r = replace(r, gap=3)
        self.assertEqual(lights.choose(p, tag, r), "street")
        self.assertEqual(lights.choose(replace(p, second=10.999), {}, r), "other")
        self.assertEqual(lights.choose(p, self.mast, r), "isolated")


# Independently packed fixture. Cell 0 has 298 diagonal positions, cell 1
# repeats local (0,0), and the last cell takes the largest 28-bit location.
FIXTURE_SHA = "da39c91a42e5809e7e308bf3619ce2c6ae5ba9d39241a972cb3cd8ee006672cf"
LEFT, TOP = -18944 * 64, -10752 * 64
RIGHT, BOTTOM = 13824 * 64, 10752 * 64
POINTS = [(LEFT+i, TOP+i, int(i < 213)) for i in range(298)] + [
    (LEFT+16384, TOP, 0), (RIGHT-1, BOTTOM-1, 0)]
PAIRS = [(i, 0, 2) for i in range(66)] + [(10751, 1023, 0)]


class Details(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Replace only the edition identity while encoding these fictional rows.
        with patch.object(d, "SHA", FIXTURE_SHA):
            cls.raw = d.encode(POINTS[::-1], PAIRS)

    def test_layout_and_canonical_order(self):
        self.assertEqual(len(self.raw), 23180)
        self.assertEqual(sha256(self.raw).hexdigest(), FIXTURE_SHA)
        self.assertEqual(struct.unpack_from("<4H", self.raw, 64), (0, 298, 299, 299))
        self.assertEqual(struct.unpack_from("<2I", self.raw, 21572), (0x10000000, 0x10004001))
        self.assertEqual(struct.unpack_from("<I", self.raw, 22768)[0], 0xfffffff)
        self.assertEqual(struct.unpack_from("<3H", self.raw, 23168), (10751, 1023, 0))
        self.assertEqual(struct.unpack_from("<I", self.raw, 23176)[0], 0x3b564baf)
        with patch.object(d, "SHA", FIXTURE_SHA):
            self.assertEqual(d.encode(POINTS, PAIRS), self.raw)

    def test_real_pin_and_checksum_are_distinct_guards(self):
        self.assertEqual(d.SHA, "f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20")
        with self.assertRaisesRegex(ValueError, "Unreviewed detail edition"):
            d.validate(self.raw)
        bad = bytearray(self.raw)
        bad[21572] ^= 1
        with self.assertRaisesRegex(ValueError, "checksum"):
            d.validate(bad)
        for bad in (self.raw[:-1], self.raw + b"0", b"VXD2" + self.raw[4:]):
            with self.assertRaisesRegex(ValueError, "header"):
                d.validate(bad)

    def test_encoder_count_position_and_flag_limits(self):
        for pts, pairs in ((POINTS[:-1], PAIRS), (POINTS, PAIRS[:-1])):
            with self.assertRaisesRegex(ValueError, "survey counts"):
                d.encode(pts, pairs)
        for point in ((LEFT-1, TOP, 1), (LEFT, TOP-1, 1), (RIGHT, TOP, 1),
                      (LEFT, BOTTOM, 1), (LEFT, TOP, -1), (LEFT, TOP, 2)):
            with self.subTest(point=point), self.assertRaisesRegex(ValueError, "position"):
                d.encode([point] + POINTS[1:], PAIRS)

    def reject(self, offset, fmt, fields, reason):
        # Repair CRC so a checksum or SHA failure cannot mask a missing guard.
        raw = bytearray(self.raw)
        struct.pack_into("<" + fmt, raw, offset, *fields)
        struct.pack_into("<I", raw, d.END, d.crc32c(raw[:d.END]))
        with self.subTest(offset=offset, fields=fields), self.assertRaisesRegex(ValueError, reason):
            d.validate(raw)

    def test_registration_directory_and_flags(self):
        for offset in (8, 12, 16, 20):  # road, street, light and lot registrations
            self.reject(offset, "I", (0,), "header")
        for offset in (64, d.POLES-2, d.END-2):
            self.reject(offset, "H", (1,), "padding")
        self.reject(68, "H", (297,), "directory")
        self.reject(66, "H", (301,), "directory")
        self.reject(64 + 2*d.CELLS, "H", (299,), "totals")
        self.reject(d.POLES, "I", (0,), "totals")
        for bit in (29, 30, 31):
            self.reject(d.POLES, "I", (1 << bit,), "Unknown or duplicate")
        # The same position with a different kind is still a duplicate.
        self.reject(d.POLES+4, "I", (0,), "Unknown or duplicate")
        self.reject(d.POLES+4, "I", (0x10010000,), "Unknown or duplicate")

    def test_join_limits_order_and_reuse(self):
        for triple in ((0, 2, 2), (0, 0, 1), (0, 0, 1024), (0, 1024, 0)):
            self.reject(d.TABLE, "3H", triple, "invalid road")
        self.reject(d.TABLE + 66*6, "3H", (10752, 0, 2), "invalid road")
        self.reject(d.TABLE + 6, "3H", (0, 0, 4), "Unordered")
        self.reject(d.TABLE + 6, "3H", (0, 2, 4), "Reused road")
        self.reject(d.TABLE + 6, "3H", (0, 4, 0), "Reused road")
        self.reject(d.TABLE + 6, "6H", (0, 3, 5, 0, 6, 8), "Reused road")


class ThroughRoad(unittest.TestCase):
    def setUp(self):
        self.rows = [((-1024, 0), (0, 0), 74, 4, 8),
                     ((1280, 1280), (1792, 1792), 74, 4, 8),
                     ((0, 0), (1024, 0), 74, 4, 8)]
        self.tags = {"name": "Test", "ref": "A", "lanes": "2"}
        self.a = (1, (-1024, 0), 7, 11, 4, self.tags)
        self.b = (0, (1024, 0), 7, 12, 4, self.tags)

    def test_matching_coordinate_alone_is_insufficient(self):
        a, b = self.a, self.b
        for hits, reason in (
            ([b, a], "through"), ([], "missing"), ([a, b, b], "degree"),
            ([a, b[:2] + (8,) + b[3:]], "different-id"),
            ([a, (1,) + b[1:]], "direction-or-edge"),
            ([a, (0, (1023, 0)) + b[2:]], "direction-or-edge"),
            ([a, b[:4] + (5, self.tags)], "direction-or-edge"),
            ([a, b[:-1] + (self.tags | {"ref": "B"},)], "identity"),
        ):
            with self.subTest(hits=hits):
                self.assertEqual(joins.provenance(self.rows, 0, 2, hits), reason)

    def test_controls_and_transitions(self):
        hit = [self.a, self.b]
        self.assertEqual(joins.protected(hit, [(7, {"maxspeed": "30"})], set()), "")
        self.assertEqual(joins.protected(hit, [], {7}), "via-node")
        self.assertEqual(joins.protected(hit, [(7, {"highway": "stop"})], set()), "node-control")
        for key, value in (("lanes", "3"), ("turn:lanes", "right"), ("oneway", "yes"),
                           ("motor_vehicle", "no"), ("junction", "roundabout")):
            b = self.b[:-1] + (self.tags | {key: value},)
            reason = "special-way" if key == "junction" else "tag-transition"
            self.assertEqual(joins.protected([self.a, b], [], set()), reason)

    def test_straight_seam_and_protected_samples(self):
        def sample(section, x, overlap=False):
            ox, oy = joins.origin(section)
            p = ox + x*64, oy + 64*64
            def shift(q):
                return p[0] + q[0], p[1] + q[1]
            rows = [(shift(a), shift(b), *rest) for a, b, *rest in self.rows]
            return joins.quality(p, section, 0, 2, rows, rows[:1] if overlap else [])

        reason, errors = sample(0, 64)
        self.assertEqual(reason, "approved")
        self.assertEqual(len(errors), 6)
        self.assertTrue(all(0 <= after < before for before, after in errors))
        self.assertEqual(sample(0, 0), ("tile-edge", []))
        self.assertEqual(sample(5440, 64), ("city-edge", []))
        self.assertEqual(sample(0, 64, True), ("overlap", []))


if __name__ == "__main__":
    unittest.main()
