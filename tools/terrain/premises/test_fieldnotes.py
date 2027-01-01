"""Registration and paint tests for the optional fieldnotes section.

Run with python -m unittest tools.terrain.premises.test_fieldnotes.
Tests below use in-memory geometry. The following figures are a separate
read-only check of the pinned 26 December 2026 Nevada ways against VPR1
inputs with city/rim trailer CRC32C f218c1c5/d03fb95c. Later coats may
reserve more addresses. Run add after earlier artwork and pass a directory
containing nevada-latest.osm.pbf. No new relief or runtime layer is needed.

1,719 single-sport polygon candidates in bounds yielded 494 readable courts.
Counts use the court centroid. City 198 tennis, 27 basketball, 45 pickleball, 10,597 new samples.
Rim 144 tennis, 41 basketball, 34 pickleball, 5 sand volleyball, 10,493 samples.
All samples had zero prior owners, height and night ink. Reapplication
produced zero additions. Of the accepted ways 55 supply surface tags.
The 8 x 8 paint integration gives around 8 native cells of surface on a
small pickleball court. Such a pitch reads as a patch at normal scale.
Equipment, occupancy, paint maintenance and lamp state remain unknown.

Camera checks (pan x,y at field 128, OSM way and nearby same-sport count)
    City tennis             -4063, -2360   1435090043   9
    City basketball          5810,   140     27737755   8
    City pickleball          5821,   255   1447183722  18
    Rim tennis              13738,  4564    135371725   6
    Rim basketball          -8204, -8320   1474350199   6
    Rim pickleball          14932,  4547   1412123206  10
    Rim sand volleyball     -6210, -5982   1560300419   4

At pan 8496,-1968, ways 910300975 and 910300980 span x=4893 and contribute
on both sheets. Check for an unpainted seam or doubled edge at field 128.
The earlier blue-green group by the Spanish Trail gate can be checked at
-2880,3984. Compare with the adjoining pools and preserve the night scene.
Dedicated park examples 1072948783 and 1560298584/85 stay under their
original artwork. The overlapping tennis and basketball ways 552414407
and 552414410 stay unresolved. See fieldnotes._eligible for all vetoes.
"""

import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh
from shapely.affinity import rotate

from ..south_district.grid import GEO, utm
from . import fieldnotes as fn
from .layers import LEFT, TOP, Layer, city, color


def pitch(key=1, kind="tennis", at=(900, 1200), dims=(11, 24), angle=27, **tags):
    e, n = utm(*at)
    w, h = np.array(dims) / 2
    shape = rotate(sh.box(e - w, n - h, e + w, n + h), angle)
    ring = sh.transform(shape, GEO, interleaved=False)
    return key, 1, dict(leisure="pitch", sport=kind, **tags), ring


def sample(*rows, reserves=(), members=(), roads=(), radii=()):
    return rows, reserves, set(members), roads, radii


class Ground:
    def __init__(self, kind=1, rise=0):
        self.code = kind
        self.height = rise

    def kind(self, x, y):
        assert not city(x, y).any()
        return np.full_like(x, self.code)

    def rise(self, x, y):
        return np.full_like(x, self.height)


def free(survey, x, y):
    assert city(x, y).all()
    return np.ones(len(x), bool)


def unpack(part):
    k = part["key"]
    x = LEFT + ((k >> 16) % 128 * 256 + k % 256).astype(int)
    y = TOP + ((k >> 16) // 128 * 256 + (k >> 8) % 256).astype(int)
    return x, y


class FieldNotes(unittest.TestCase):
    def test_tiny_map_one_pass(self):
        import osmium

        # In-memory OSM checks the same location index as the pinned extract.
        xml = b"""<osm version="0.6">
            <node id="1" lat="36.0000" lon="-115.0000"/>
            <node id="2" lat="36.0002" lon="-115.0000"/>
            <node id="3" lat="36.0002" lon="-115.0001"/>
            <node id="4" lat="36.0000" lon="-115.0001"/>
            <way id="20" version="3"><nd ref="1"/><nd ref="2"/><nd ref="3"/>
              <nd ref="4"/><nd ref="1"/><tag k="leisure" v="pitch"/>
              <tag k="sport" v="tennis"/></way>
            <way id="21"><nd ref="1"/><nd ref="3"/><tag k="highway" v="path"/></way>
            <way id="22"><nd ref="2"/><nd ref="3"/><nd ref="4"/><nd ref="2"/>
              <tag k="amenity" v="school"/></way>
            <way id="23"><nd ref="2"/><nd ref="1"/><tag k="leisure" v="pitch"/>
              <tag k="sport" v="tennis"/></way>
            <relation id="30"><member type="way" role="outer" ref="20"/>
              <tag k="type" v="multipolygon"/></relation>
            </osm>"""
        data = fn._read(osmium.io.FileBuffer(xml, "osm"))
        rows, reserves, members, roads, radii = data
        self.assertEqual([r[:2] for r in rows], [(20, 3)])
        self.assertEqual(members, {20})
        self.assertEqual((len(reserves), len(roads), len(radii)), (1, 1, 1))
        self.assertFalse(fn._eligible(data)[0])

    def test_registered_ground_quarters(self):
        # First two columns of each sheet share the same caster address.
        class Bytes:
            def __init__(self, offset, bits):
                self.offset, self.bits = offset, bits

            def __getitem__(self, key):
                np.testing.assert_array_equal(key, self.offset)
                return np.full_like(key, self.bits)

        survey = Ground()
        off = 33 + 6 * 2688 * 4864
        survey.sun = Bytes(33, 1)
        survey.west = [Bytes(off, 2), Bytes(off, 8)]
        x = np.repeat([-867, -3555, -6243], 4) + np.tile([0, 1, 0, 1], 3)
        y = np.tile([-1664, -1664, -1663, -1663], 3)
        self.assertEqual(np.flatnonzero(fn._ground(survey, x, y)).tolist(), [0, 5, 11])

    def test_ambiguous_or_unmapped_courts_stay_out(self):
        for way in fn.UNCERTAIN:
            self.assertEqual(fn._eligible(sample(pitch(way)))[2]["uncertain_survey"], 1)
        self.assertFalse(fn._outdoor({"sport": "tennis"}))
        self.assertFalse(
            fn._outdoor({"leisure": "pitch", "sport": "tennis;pickleball"})
        )
        self.assertTrue(
            fn._profile({"sport": "beachvolleyball", "surface": "sand"}, 9, 18)
        )
        self.assertFalse(fn._profile({"sport": "volleyball"}, 9, 18))

    def test_geometry_vetoes(self):
        rows = [
            pitch(1, indoor="yes"),
            pitch(2, layer="1"),
            pitch(3, covered="yes"),
            pitch(4, at=(-352, 2040)),
            pitch(5, at=(1600, 210)),
            pitch(1072948783),
            pitch(7, dims=(36, 36)),
            pitch(8, "basketball", dims=(15, 27), hoops="1"),
            pitch(9, "pickleball", dims=(18, 36)),
            pitch(10, "tennis", building="yes"),
            pitch(11),
            pitch(12, "volleyball", dims=(9, 18)),
        ]
        candidates, counts, holds = fn._eligible(sample(*rows, members=[11]))
        self.assertEqual(candidates, [])
        self.assertEqual(sum(holds.values()), len(rows))
        self.assertEqual(sum(counts.values()), len(rows))
        self.assertEqual(holds["registered_site"], 3)
        self.assertIsNone(fn._frame(sh.Polygon([(0, 0), (24, 0), (0, 11)])))
        self.assertIsNone(
            fn._frame(sh.box(0, 0, 24, 11).difference(sh.box(2, 2, 3, 3)))
        )

    def test_registered_schools_and_duplicate_shapes(self):
        a, b = pitch(), pitch(2)
        self.assertFalse(fn._eligible(sample(a, reserves=[a[3].buffer(0.001)]))[0])
        self.assertEqual(fn._eligible(sample(a, b))[2]["overlap"], 2)

    def test_unresolved_outer_sport_and_measured_inner_courts(self):
        a = pitch()
        b = pitch(2, "basketball", dims=(17, 33.5))
        plans, _, holds = fn._eligible(sample(a, b))
        self.assertFalse(plans)
        self.assertEqual(holds["mixed_use"], 1)
        singles = pitch(3, "pickleball", dims=(6.1, 13.4))
        group = pitch(4, "pickleball", dims=(17.2, 36))
        plans, _, _ = fn._eligible(sample(group, singles))
        self.assertEqual([item[0] for item in plans], [3])

    def test_polygon_integration_and_rotated_stripes(self):
        for angle in (0, 38, 92, 151):
            item = fn._eligible(sample(pitch(angle, angle=angle)))[0][0]
            _, _, _, shape, (_, axes, w, h), _ = item
            self.assertAlmostEqual(w, 11, places=4)
            self.assertAlmostEqual(h, 24, places=4)
            a = np.deg2rad(angle)
            self.assertAlmostEqual(abs(axes[0] @ [np.cos(a), np.sin(a)]), 1, places=5)
            x, y, sums, taps = fn._samples(item)
            self.assertTrue(
                sh.intersects(shape, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)).all()
            )
            self.assertLess(abs(taps.sum() / 64 - shape.area), 0.04 * shape.area)
            self.assertGreater(np.ptp(sums[:, 0] / taps), 18)
            self.assertTrue(np.any((taps < 64) & (taps > 0)))

    def test_measured_slab_and_scale_limits(self):
        # Only the larger measured slab has runoff outside the doubles lines.
        s = fn._tones(
            {"sport": "tennis"}, np.array([0, 2, 8]), np.array([0, 3, 9]), 18, 36
        )
        self.assertLess(s[0, 1], s[1, 1])
        self.assertNotEqual(s[1].tolist(), s[2].tolist())
        tiny = fn._tones(
            {"sport": "pickleball"}, np.array([0, 1]), np.array([0, 3]), 6.1, 13.4
        )
        np.testing.assert_array_equal(tiny[0], tiny[1])
        key = fn._tones(
            {"sport": "basketball"}, np.array([1, 5]), np.array([10, 10]), 15, 26
        )
        self.assertLess(key[0, 0], key[1, 0])

    def test_road_brush_including_unindexed_core(self):
        a = pitch()
        x, y = a[3].centroid.coords[0]
        line = sh.LineString([(x - 0.002, y), (x + 0.002, y)])
        candidates, _, _ = fn._eligible(sample(a, roads=[line.wkb], radii=[0.8]))
        item = candidates[0]
        self.assertEqual(len(item[-1]), 1)
        x, y, _, _ = fn._samples(item)
        self.assertGreater(len(x), 0)
        path, radius = item[-1][0]
        self.assertGreater(
            sh.distance(path, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)).min(), radius
        )

    @patch.object(fn, "_city_free", free)
    def test_owned_receiver_rejects_whole_court(self):
        eligible = fn._eligible(sample(pitch()))
        x, y, _, _ = fn._samples(eligible[0][0])
        for night, height in [(0, 0), (0x445566, 0), (0, 5), (0, 128)]:
            layer = Layer()
            layer.add(x[:1], y[:1], 0x102030, night, 180, height)
            original = layer.parts[0][0].copy()
            report = fn._render(layer, Ground(), *eligible)
            self.assertEqual(report["held"]["earlier_art"], 1)
            self.assertEqual(report["samples"], 0)
            self.assertEqual(len(layer.parts[0]), 1)
            np.testing.assert_array_equal(layer.parts[0][0], original)

    def test_rim_needs_finished_ground_and_open_sky(self):
        eligible = fn._eligible(sample(pitch(at=(6000, 5600))))
        for kind, rise in [(-1, 0), (0, 0), (2, 0), (3, 0), (4, 0), (11, 0), (1, 3)]:
            self.assertEqual(
                fn._render(Layer(), Ground(kind, rise), *eligible)["samples"], 0
            )
        self.assertGreater(fn._render(Layer(), Ground(), *eligible)["rim"], 0)

    @patch.object(fn, "_city_free", free)
    def test_both_sheets_order_revisit_and_night(self):
        a, b = pitch(9), pitch(8, "basketball", (-7200, 3200), (15, 27))
        one, two = Layer(), Layer()
        with patch.object(fn, "_survey", return_value=sample(a, b)) as read:
            report = fn.add(one, Ground(), "inputs")
            read.assert_called_once_with("inputs")
        self.assertEqual(report, fn._render(two, Ground(), *fn._eligible(sample(b, a))))
        self.assertEqual(report["courts"], 2)
        self.assertGreater(min(report["city"], report["rim"]), 0)
        for sheet in range(2):
            first = one.parts[sheet][0]
            np.testing.assert_array_equal(first, two.parts[sheet][0])
            self.assertEqual(len(np.unique(first["key"])), len(first))
            self.assertTrue((city(*unpack(first)) == (sheet == 0)).all())
            self.assertFalse(first["night"].any())
            self.assertTrue((first["day"] >> 24 <= 230).all())
            self.assertLessEqual(color(first["day"] & 0xFFFFFF).max(), 193)
        self.assertEqual(
            fn._render(one, Ground(), *fn._eligible(sample(a, b)))["samples"], 0
        )

    @patch.object(fn, "_city_free", free)
    def test_budget_before_emission(self):
        layer = Layer()
        with patch.object(fn, "CITY_LIMIT", 0), self.assertRaises(ValueError):
            fn._render(layer, Ground(), *fn._eligible(sample(pitch())))
        self.assertEqual(layer.parts, [[], []])

    @patch.object(fn, "_city_free", free)
    def test_single_court_crossing_city_rim_boundary(self):
        eligible = fn._eligible(sample(pitch(at=(4893, -568), dims=(18, 36))))
        layer = Layer()
        report = fn._render(layer, Ground(), *eligible)
        self.assertEqual(report["courts"], 1)
        self.assertGreater(min(report["city"], report["rim"]), 0)
        city_keys, rim_keys = (p[0] for p in layer.parts)
        self.assertEqual(unpack(city_keys)[0].max(), 4892)
        self.assertEqual(unpack(rim_keys)[0].min(), 4893)
        self.assertFalse(np.intersect1d(city_keys["key"], rim_keys["key"]).size)
        # A previous rim coat vetoes both halves of the same court.
        occupied = Layer()
        occupied.parts[1].append(rim_keys[:1])
        again = fn._render(occupied, Ground(), *eligible)
        self.assertEqual(again["samples"], 0)
        self.assertEqual(again["held"]["earlier_art"], 1)
        self.assertEqual(occupied.parts[0], [])

    def test_shared_edge_one_weighted_record(self):
        v = np.array([20, 20])
        rgb = np.array([[90, 120, 130], [120, 150, 110]]) * 32
        _, _, day, alpha = fn._coalesce(v, v, rgb, np.array([32, 32]))
        self.assertEqual(day.size, 1)
        self.assertEqual(color(day)[0].tolist(), [105, 135, 120])
        self.assertEqual(int(alpha[0]), 230)
        with self.assertRaises(ValueError):
            fn._coalesce(v, v, rgb, np.array([40, 40]))


if __name__ == "__main__":
    unittest.main()
