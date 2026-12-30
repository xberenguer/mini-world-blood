"""Offline synthetic harbor tests, independent of any AIS feed or private traffic file."""
import datetime as dt
import io
import stat
import struct
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import shapely as sh

if __package__:
    from .port_observations import HEADER, RECORD, category, crc32c, pack, sample
    from .port_receiver import FIELDS, Radio, Receiver, Sidecar, run
else:
    from port_observations import HEADER, RECORD, category, crc32c, pack, sample
    from port_receiver import FIELDS, Radio, Receiver, Sidecar, run


T = 1798514508
START = T//86400*86400
SEA = sh.box(-6200, -48800, 11100, -30000)


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()


def row(t=T, **kwargs):
    return {**dict(key="test", base_date_time=iso(t), longitude=-118.24, latitude=33.68,
                   sog=8, cog=4, heading=4, vessel_type=70, status="0", length=142, width=23), **kwargs}


def line(t=T, **kwargs):
    data = row(t, **kwargs)
    return ",".join(str(data[k]) for k in FIELDS)+"\n"


def vdm(pyais, msg_type, **values):
    from inspect import signature
    args = (dict(talker_id="AIVDM") if "talker_id" in signature(pyais.encode_dict).parameters
            else dict(sentence_type="VDM"))
    return pyais.encode_dict(dict(msg_type=msg_type, mmsi=1, **values), seq_id=1, **args)


class TrafficTests(unittest.TestCase):
    def test_categories_and_position_validation(self):
        self.assertEqual([category(k) for k in [70, 85, 60, 52, 50, 37]], [11, 2, 3, 4, 5, 8])
        for args in [dict(cog=360, heading=511), dict(length=0), dict(width=88), dict(sog=48),
                     dict(longitude=-119), dict(latitude=float("nan")), dict(vessel_type=0)]:
            self.assertIsNone(sample(row(**args)))
        self.assertEqual(sample(row(sog=0, status="5")).state, 1)
        self.assertEqual(sample(row(sog=0, status="1")).state, 2)
        self.assertEqual(sample(row(sog=3, status="5")).state, 0)

    def test_packing_has_no_names_and_preserves_timeline(self):
        p = sample(row())
        buf = pack([[p]], SEA, T+8, True, verbose=False)
        self.assertEqual(HEADER.unpack_from(buf), (b"PAI1", 56, T+8, 1, 2))
        self.assertEqual(RECORD.unpack_from(buf, 28)[:2], (0, 22))
        self.assertEqual(struct.unpack_from("<I", buf, 52)[0], crc32c(buf[:-4]))
        self.assertNotIn(b"test", buf)
        before = replace(p, time=START+59, angle=359)
        after = replace(p, time=START+61, angle=1)
        day = pack([[after, before]], SEA, START, False, verbose=False)
        self.assertEqual(HEADER.unpack_from(day), (b"PAI1", len(day), START, 1440, 1))
        i, j, k = struct.unpack_from("<3I", day, 20)
        self.assertEqual((j-i, k-j), (24, 24))
        self.assertEqual(RECORD.unpack_from(day, i)[:2], (59, 60))
        self.assertEqual(RECORD.unpack_from(day, j)[4:6], (0, 10))

    def test_bad_times_crossland_and_teleport_are_omitted(self):
        p = sample(row())
        obstruction = sh.box(p.east-180, p.north+80, p.east+180, p.north+95)
        for tracks, sea in [([replace(p, time=T+1)], SEA), ([replace(p, time=T-21)], SEA),
                            ([p, replace(p, time=T-1)], SEA), ([p, p], SEA), ([p], SEA-obstruction),
                            ([replace(p, time=T-4, east=p.east+500), p], SEA)]:
            with self.assertRaises(ValueError):
                pack([tracks], sea, T, True, verbose=False)
        for q in [replace(p, time=T+121), replace(p, angle=170, time=T+20)]:
            with self.assertRaises(ValueError):
                pack([[p, q]], SEA, START, False, verbose=False)

    def test_receiver_monotone_through_dropout(self):
        feed = Receiver(SEA)
        self.assertFalse(feed.feed("bad packet", T))
        self.assertTrue(feed.feed(line(), T))
        for msg in [line(), line(T+4), line(T-1), line(T+1, longitude=-118.23)]:
            self.assertFalse(feed.feed(msg, T+1))
        self.assertEqual(len(feed.snapshot(T+1)), 56)
        self.assertIsNone(feed.snapshot(T+21))
        self.assertTrue(feed.feed(line(T+40), T+40))
        self.assertFalse(feed.feed(line(T+39, key="other"), T+39))

    def test_private_atomic_publication_and_disconnect(self):
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            f = Sidecar(directory)
            f.write(b"one")
            self.assertEqual(stat.S_IMODE(f.path.stat().st_mode), 0o600)
            with self.assertRaises(FileExistsError):
                Sidecar(directory)
            f.write(b"two")
            self.assertEqual(f.path.read_bytes(), b"two")
            f.path.write_bytes(b"external change")
            with self.assertRaises(FileExistsError):
                f.write(b"three")
            f.close()
            self.assertEqual(f.path.read_bytes(), b"external change")
            f.path.unlink()
            f.path.symlink_to(directory / "missing")
            with self.assertRaises(FileExistsError):
                Sidecar(directory)
            f.path.unlink()
            source = io.StringIO("x"*5000+"\n"+line())
            run(source, Receiver(SEA), f, lambda:T)
            self.assertEqual(list(directory.iterdir()), [])

    def test_never_infer_box_decks_from_a_cargo_code(self):
        for code in range(70, 80):
            self.assertEqual(category(code), 11)
            self.assertEqual(category(code, "container"), 1)
            self.assertEqual(category(code, "bulk"), 10)
            self.assertEqual(category(code, "unknown"), 11)
        self.assertEqual(category(82, "container"), 2)
        self.assertEqual(category(36, "bulk"), 7)
        for code, kind in ((30, 6), (36, 7), (37, 8), (33, 9), (53, 9), (51, 9), (90, 12)):
            p = sample(row(vessel_type=code, length=7, width=2, heading=0))
            self.assertEqual((p.kind, p.size, p.beam), (kind, 7, 2))
            self.assertLess(p.angle, 1.3)
            record = RECORD.unpack_from(pack([[p]], SEA, T, True, verbose=False), 28)
            self.assertEqual(record[6:9], (70, 20, kind))

    def test_drifting_craft_never_use_course_as_a_parked_heading(self):
        for h in ("", 511, None):
            self.assertIsNone(sample(row(vessel_type=37, sog=0, heading=h, cog=22)))
            self.assertIsNotNone(sample(row(vessel_type=36, sog=3.7, heading=h, cog=22)))
        for length, width in ((3.9, 2), (4.0, 1.1), (6.0, 4.0), (12.0, 0.0)):
            self.assertIsNone(sample(row(vessel_type=30, length=length, width=width)))

    def test_nmea_class_b_static_join_and_extended_position(self):
        try:
            import pyais
        except ImportError:
            self.skipTest("optional pyais required for local radio")
        def encode(msg_type, **values):
            return vdm(pyais, msg_type, **values)
        dims = dict(ship_type=36, to_bow=7, to_stern=4, to_port=2, to_starboard=1)
        pos = dict(lon=-118.24, lat=33.68, heading=511, course=80, speed=3.2, second=T%60)
        feed = Receiver(SEA, Radio())
        boat = encode(18, **pos)[0]
        self.assertFalse(feed.feed(boat, T))
        self.assertFalse(feed.feed(encode(24, partno=0)[0], T))
        self.assertFalse(feed.feed(boat, T))
        self.assertFalse(feed.feed(encode(24, partno=1, **dims)[0], T))
        self.assertFalse(feed.feed(encode(1, **pos)[0], T))
        self.assertTrue(feed.feed(boat, T))
        self.assertEqual(RECORD.unpack_from(feed.snapshot(T), 28)[6:10], (110,30,7,0))
        self.assertFalse(feed.feed(boat, T+900))
        fresh = Receiver(SEA, Radio())
        result = [fresh.feed(line, T) for line in encode(19, **pos, **dict(dims, ship_type=37))]
        self.assertTrue(result[-1])
        self.assertEqual(RECORD.unpack_from(fresh.snapshot(T), 28)[8:10], (8,0))

    def test_nmea_class_a_and_equipment_expiry(self):
        try:
            import pyais
        except ImportError:
            self.skipTest("optional pyais required for local radio")
        def encode(msg_type, **values):
            # Use an invalid one-digit test identity, never a real ship.
            return vdm(pyais, msg_type, **values)
        feed = Receiver(SEA, Radio())
        a, b = encode(5, ship_type=70, to_bow=113, to_stern=29, to_port=12, to_starboard=11)
        def pos(t=T, k=1):
            return encode(k, lon=-118.24, lat=33.68, heading=4, course=4, speed=8, second=t%60)[0]
        self.assertFalse(feed.feed(pos(), T))
        for x in [b, a, b]:
            self.assertFalse(feed.feed(x, T))
        self.assertFalse(feed.feed(iso(T-60)+"\t"+pos(), T))
        self.assertFalse(feed.feed(pos()[:-2]+"FF", T))
        self.assertFalse(feed.feed(pos(T-24), T))
        for j in range(3):
            self.assertTrue(feed.feed(pos(T+j, j+1), T+j))
        self.assertEqual(len(feed.snapshot(T+2)), 56)
        self.assertFalse(feed.feed(pos(T+900), T+900))


if __name__ == "__main__":
    unittest.main()
