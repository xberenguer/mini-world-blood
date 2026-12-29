"""Synthetic registration, geometry, provenance and corruption tests without a cache."""
import contextlib
import gzip
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

import numpy as np
import shapely as sh

from tools.terrain import check_la_buildings as check
from tools.terrain import la_buildings as lab
from tools.terrain import la_profiles as fit
from tools.terrain import la_registration as survey
from tools.terrain import la_sources as sources


def small(center=lab.CENTER):
    base = sh.box(-26, -12, 22, 18).difference(sh.box(-12, -3, 0, 3))
    upper = sh.box(3, -4, 12, 14)
    blocks = {88: fit.Block(base, [(102, base), (405, upper)], "terraced")}
    with contextlib.redirect_stdout(io.StringIO()):
        data = lab.pack(blocks, center)
    gz = lab.compressed(data)
    entry = check.Edition(len(data), hashlib.sha256(data).hexdigest(), len(gz),
                          hashlib.sha256(gz).hexdigest(), check.crc32c(data),
                          center, (1, 2, 3, 12, 8))
    return data, gz, entry


class SourceTests(unittest.TestCase):
    def test_omitted_towers_need_ground_confirmation_on_held_out_cells(self):
        attrs = [{"OBJECTID": 1164837}, {"OBJECTID": 1865765}]
        points = np.zeros((735, 4), np.int32)
        points[:, 0] = 1000
        points[:95, 0] = 0
        points[616:628, 0] = 0
        points[[0, 1, 616], 2] = 300
        offsets = [0, 616, 735]
        self.assertEqual(survey.unsupported(attrs, [0, 0], points, offsets), {1164837, 1865765})
        points[616:628, 2] = 2100
        with self.assertRaises(ValueError):
            survey.unsupported(attrs, [0, 0], points, offsets)

    def test_fixed_numeric_queries_and_inventory(self):
        for district, n, returns, bbox in (
            (sources.CIVIC, 420, 17304350, "383288,3766814,387288,3770814"),
            (sources.SOUTH, 269, 9983848, "380538,3764064,384538,3768064"),
            (sources.ECHO, 102, 2544789, "381788,3769064,385788,3773064"),
        ):
            query = parse_qs(urlsplit(sources.county_query("0", district)).query)
            self.assertEqual(query["geometry"], [bbox])
            self.assertEqual(query["outSR"], ["32611"])
            self.assertEqual(query["outFields"],
                             ["OBJECTID,HEIGHT,ELEV,AREA,STATUS,DATE_,SOURCE,CODE"])
            rows = list(sources.inventory(district))
            self.assertEqual(n, len(rows))
            self.assertEqual(n, len({r[0] for r in rows}))
            self.assertEqual(returns, sum(k for key, k, _, _ in rows if "-" in key))

    def test_modified_or_linked_data_never_reaches_decoder(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            cache = folder / "b23"
            cache.mkdir()
            raw = b"numeric test"
            sha = hashlib.sha256(raw).hexdigest()
            path = cache / "1-0-0-0.laz"
            path.write_bytes(raw)
            self.assertEqual(sources.source(folder, "1-0-0-0", len(raw), sha), raw)
            path.write_bytes(raw[::-1])
            with self.assertRaises(ValueError):
                sources.source(folder, "1-0-0-0", len(raw), sha)
            (cache / "2-0-0-0.laz").symlink_to(path)
            with self.assertRaises(ValueError):
                sources.source(folder, "2-0-0-0", len(raw), sha)

    def test_only_older_duplicate_retires(self):
        years = [{"DATE_": 2008}, {"DATE_": 2020}]
        shapes = np.array([sh.box(0, 0, 10, 10), sh.box(.2, .1, 10.1, 10.1)])
        self.assertEqual(lab.repeated(shapes, years), {0})
        with self.assertRaises(ValueError):
            lab.repeated(shapes, [years[0], years[0]])
        shapes[1] = sh.box(5, 0, 15, 10)
        with self.assertRaises(ValueError):
            lab.repeated(shapes, years)


class ProfileTests(unittest.TestCase):
    def test_station_boathouse_and_small_shapes_excluded(self):
        polygons = np.array([sh.box(x, 0, x + 6, 5) for x in range(0, 50, 10)])
        polygons[3] = sh.box(30, 0, 32, 2)
        attrs = [{"OBJECTID": n} for n in (lab.STATION, lab.BOATHOUSE, 3, 4, 5)]
        with contextlib.redirect_stdout(io.StringIO()):
            chosen = lab.profiles(attrs, polygons, np.array([10, 12, 1, 5, 8]),
                                  np.zeros(5), np.zeros((0, 4)), np.zeros(6, dtype=int))
        self.assertEqual(list(chosen), [5])

    def test_held_out_metres_do_not_fit_the_terrace(self):
        body = sh.box(-20, -20, 20, 20).difference(sh.box(-16, -14, -12, -10))
        x, y = np.mgrid[-19750:20000:500, -19750:20000:500].reshape(2, -1)
        valid = sh.contains_xy(body, x / 1000, y / 1000)
        x, y = x[valid], y[valid]
        z = np.where((abs(x) < 8000) & (abs(y) < 8000), 13600, 11000)
        rows = np.column_stack((x, y, z, np.ones_like(z)))
        first = fit.fit(body, 36, 100, rows)
        rows[fit.withheld(rows), 2] = 17000
        second = fit.fit(body, 36, 100, rows)
        self.assertEqual(first.levels, second.levels)
        self.assertEqual([h for h, _ in first.levels], [100, 360])
        self.assertTrue(first.levels[1][1].contains(sh.Point(0, 0)))
        self.assertFalse(first.levels[1][1].contains(sh.Point(13, 13)))
        for _, p in first.levels:
            self.assertFalse(p.contains(sh.Point(-14, -12)))

    def test_elevated_deck_requires_independent_interior_ground(self):
        shape = sh.box(0, 0, 30, 6)
        x, y = np.mgrid[1000:30000:1000, 1000:6000:1000].reshape(2, -1)
        low = np.column_stack((x, y, x * 0 + 10000, x * 0 + 2))
        high = np.column_stack((x, y, x * 0 + 11500, x * 0 + 1))
        self.assertIsNone(fit.deck(shape, high, 100))
        survey_rows = np.vstack((low, high))
        self.assertEqual(fit.deck(shape, survey_rows, 100), 150)
        self.assertIsNone(fit.deck(shape, survey_rows, 108))
        block = fit.fit(shape, 80, 100, survey_rows)
        self.assertEqual(block.clearance, 60)
        self.assertEqual(block.levels, [(150, shape)])


class WireTests(unittest.TestCase):
    def test_world_position_courtyard_and_registration_survive_retiling(self):
        for center in (lab.CENTER, lab.PARK):
            raw, archive, entry = small(center)
            self.assertEqual(gzip.decompress(archive), raw)
            group, = check.decode(raw, entry)
            self.assertEqual([level[0] for level in group], [102, 405])
            self.assertEqual(group[0][3], group[1][3])
            shape = survey.floorplan(group[0][-1])
            self.assertEqual(shape.bounds, (-26, -12, 22, 18))
            self.assertEqual(shape.area, 48 * 30 - 12 * 6)
            self.assertTrue(shape.covers(survey.floorplan(group[1][-1])))
            self.assertFalse(shape.contains(sh.Point(-6, 0)))

    def test_reject_bad_pointers_counts_bounds_ring_winding_and_tier(self):
        raw, _, entry = small()
        first = 64 + 16 * 256
        directory = first + 40
        for index in (0, 4, 12, 20, 44, 56, 64, first, first + 4, first + 8,
                      first + 12, first + 26, first + 30, directory + 4):
            with self.subTest(index=index), self.assertRaises(ValueError):
                bad = bytearray(raw)
                bad[index] ^= 255
                check.decode(bad, entry)
        for damaged in (raw[:-1], raw + bytes(4), raw[:64]):
            with self.assertRaises(ValueError):
                check.decode(damaged, entry)
        start = directory + 16
        bad = bytearray(raw)
        bad[start:start + 16] = b"".join(raw[i:i + 4] for i in range(start + 12, start - 1, -4))
        with self.assertRaises(ValueError):
            check.decode(bad, entry)

    def test_exact_raw_and_gzip_identity(self):
        raw, archive, entry = small()
        self.assertEqual(check.crc32c(b"123456789"), 0xe3069283)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "small.bin"
            for payload in (raw, archive):
                path.write_bytes(payload)
                self.assertEqual(check.verified(path, entry), raw)
                path.write_bytes(payload[:-1] + bytes([payload[-1] ^ 1]))
                with self.assertRaises(ValueError):
                    check.verified(path, entry)


if __name__ == "__main__":
    unittest.main()
