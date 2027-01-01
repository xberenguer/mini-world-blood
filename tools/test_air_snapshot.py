"""Synthetic status, timing, HTTP and widget tests. No desktop or live requests."""
from datetime import datetime, timezone
from email.utils import format_datetime
import json
import math
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import vegas_air as air
import vegas_places as places


T = 1798243200000  # UTC epoch-day boundary
OUT = b"VFS2 810000 0 4 -1 0 -1 0 -1 -1 1 1"
POS = dict(hex="ffface", t="C172", category="A1", messages=1, mlat=[], tisb=[], type="adsb_icao", rssi=-1.0,
           seen=0.1, lat=36.08, lon=-115.15, seen_pos=1.5)


def packet(stamp=T, rows=None, **extra):
    if rows is None:
        rows = [POS]
    root = dict(ac=rows, now=stamp, ctime=stamp, ptime=4, msg="No error", total=len(rows))
    root.update(extra)
    return json.dumps(root).encode()


class Sources(unittest.TestCase):
    def test_explicit_origin_is_independent_of_legacy_and_other_fields(self):
        reports = b"VFS2 810000 0 3 4200 3 220000 4 210000 100 1 0"
        current = places.feed_rows(reports, 810000)
        legacy = places.feed_rows(b"VFS1" + reports[4:-4], 810000)
        self.assertEqual(current[0], ("adsb.fi · live reports", "4 s old"))
        self.assertEqual(legacy[0], ("ADS-B · live", "4 s old"))
        self.assertEqual(current[1:], legacy[1:])
        self.assertNotIsInstance(current, places._OutageRows)
        self.assertIn("stale", places.feed_rows(reports.replace(b"4200", b"19600"), 810001)[0][0])
        for raw in [reports[:-1]+b"1", reports[:-3]+b"2 0", reports.replace(b"4200", b"-1"),
                    reports.replace(b" 0 3 ", b" 1 3 "), OUT+b" 0", OUT[:-1]+b"2", OUT[:-4]]:
            self.assertIsNone(places.feed_rows(raw, 810000))

    def test_live_held_stale_modeled_and_empty_recovery(self):
        def status(offset, code, age, check=0, lag=0):
            tick = 810000 + offset
            raw = f"VFS2 {tick} 0 {code} {age} 0 -1 0 -1 -1 1 {check}".encode()
            return places.feed_rows(raw, tick + lag)

        # Same values as the native witness. The second packet is at +5500,
        # the failed refresh at +11000, and the primary retry at +1811000.
        self.assertEqual(status(10999, 3, 5499)[0], ("adsb.fi · live reports", "5 s old"))
        held = status(20500, 6, 15000)
        self.assertEqual(held[0], ("adsb.fi · held report", "15 s old"))
        self.assertNotIsInstance(held, places._OutageRows)
        self.assertEqual(status(25100, 6, 19600)[0][0], "adsb.fi · held report")
        self.assertEqual(status(25100, 6, 19600, lag=1)[0][0], "adsb.fi · stale")
        self.assertEqual(status(25101, 2, 19601)[0][0], "adsb.fi · stale")
        self.assertIsNone(status(20500, 6, 15000, check=1))
        self.assertIsNone(status(20500, 6, -1))
        modeled = status(41000, 4, 35500, check=1)
        self.assertEqual(modeled[0], ("MODELED · adsb.fi outage", "Report 35 s old"))
        self.assertIsInstance(modeled, places._OutageRows)
        self.assertNotIsInstance(status(1796000, 4, 1790500), places._OutageRows)
        self.assertEqual(status(1812000, 3, 0)[0], ("adsb.fi · live reports", "<1 s old"))
        for raw in (b"VFS1 810000 0 6 12000 0 -1 0 -1 -1", b"VFS2 810000 1 6 12000 0 -1 0 -1 -1 1 0"):
            self.assertIsNone(places.feed_rows(raw, 810000))

    def test_check_gate_is_brief_and_requires_a_modeled_outage(self):
        rows = places.feed_rows(OUT, 812000)
        self.assertIsInstance(rows, places._OutageRows)
        self.assertEqual(rows[0], ("MODELED · adsb.fi outage", ""))
        self.assertNotIsInstance(places.feed_rows(OUT, 812001), places._OutageRows)
        self.assertIsNone(places.feed_rows(OUT, 815001))
        self.assertNotIsInstance(places.feed_rows(OUT[:-1]+b"0", 810000), places._OutageRows)
        self.assertNotIsInstance(places.feed_rows(b"VFS1"+OUT[4:-4], 810000), places._OutageRows)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, XDG_RUNTIME_DIR=tmp):
            f = Path(tmp, places.FEED_NAME)
            f.write_bytes(OUT)
            f.chmod(0o600)
            with patch.object(places.time, "monotonic_ns", return_value=810000000000):
                self.assertIsInstance(places.read_feeds(), places._OutageRows)
                with patch.object(places.time, "time_ns", return_value=f.stat().st_mtime_ns+2000000001):
                    self.assertNotIsInstance(places.read_feeds(), places._OutageRows)

    def test_widget_never_queries_on_refresh_and_rechecks_when_clicked(self):
        button, group, glib = Mock(), Mock(), Mock()
        now = places.feed_rows(OUT, 810000)
        with patch.object(places, "read_feeds", return_value=now) as read, \
                patch.object(places.runpy, "run_path") as run, patch("threading.Thread") as worker:
            action = places._air_action(SimpleNamespace(Button=lambda: button), glib, group)
            action(True)
            action(True)
            worker.assert_not_called()
            click = button.connect.call_args.args[1]
            read.return_value = None
            click()
            worker.assert_not_called()
            read.return_value = now
            click()
            click()
            worker.assert_called_once()
            action(False)
            button.set_visible.assert_called_with(False)
            action(True)
            run.return_value = {"snapshot": lambda allowed: self.assertFalse(allowed())}
            job = worker.call_args.kwargs
            job["target"](*job["args"])
            callback, token, _ = glib.idle_add.call_args.args
            button.set_label.reset_mock()
            callback(token, ("1 position", T+210000, T))
            button.set_label.assert_not_called()
        r = ("2 positions", T+210000, T)
        self.assertEqual(places._air_label(r, T+2500), ("adsb.lol · 2 positions · packet 2 s old", False))
        self.assertNotIn("positions", places._air_label(r, T+19601)[0])
        self.assertTrue(places._air_label(r, T+210000)[1])


class Packet(unittest.TestCase):
    def test_fresh_positions_and_supported_empty_only(self):
        rows = [POS, dict(POS, lon=-115.55), dict(POS, seen_pos=10.01), dict(POS, lat=None)]
        self.assertEqual(air._summary(packet(rows=rows), T), (1, T))
        self.assertEqual(air._summary(packet(rows=[]), T), (0, T))
        for raw in (packet(T-11001), packet(T+1), packet(T//1000), packet(rows=[{}]), packet(total=True),
                    packet(total=0), packet(msg="error"), packet(rows=[dict(POS, seen_pos=-1)]),
                    packet()[:-1]+b',"now":1}', packet()[:-1], b"x"*(air._MAX+1), b'{"now":NaN}'):
            with self.assertRaises(ValueError):
                air._summary(raw, T)

    def test_four_field_circle_and_freshness_edges(self):
        self.assertEqual(places._air_label(None, T), ("Check adsb.lol once · Las Vegas · 14 NM", True))

        def north(nm):
            return dict(POS, lat=36.08 + math.degrees(nm * 1852 / 6371000))

        rows = [POS, dict(POS, lat=36.2107, lon=-115.1944),
                dict(POS, lat=35.972, lon=-115.135), dict(POS, lat=36.236, lon=-115.034),
                north(13.999), north(14.001)]
        self.assertEqual(air._summary(packet(rows=rows), T), (5, T))
        self.assertEqual(air._summary(packet(rows=[north(14.001)]), T), (None, T))
        self.assertEqual(air._summary(packet(), T+9500), (1, T))
        self.assertEqual(air._summary(packet(), T+9501), (None, T))

    def test_only_direct_public_civil_candidates_count(self):
        good = [POS, dict(POS, t="CL30", category="A2", dbFlags=0),
                dict(POS, t="B738", category="A3", dbFlags=2), dict(POS, t="R44", category="A7")]
        bad = [dict(POS, dbFlags=v) for v in (1, 4, 8, 3, None, False, 2.0, "0")]
        bad += [dict(POS, hex=v) for v in ("000000", "FfFfFf", "~ffface", "x00000", "12345")]
        bad += [dict(POS, type="tisb_icao"), dict(POS, type="mlat"), dict(POS, t=""),
                dict(POS, t=[]), dict(POS, t="ZZZZ"), dict(POS, category="C1"),
                dict(POS, category="A3"), dict(POS, mlat=["lat"]), dict(POS, tisb=["lon"])]
        self.assertEqual(air._summary(packet(rows=good + bad), T), (4, T))
        self.assertEqual(air._summary(packet(rows=bad), T), (None, T))

    def test_body_and_row_limits_are_independent(self):
        raw = packet(rows=[POS] * 255).ljust(262142)
        self.assertEqual(air._summary(raw, T), (255, T))
        with self.assertRaises(ValueError):
            air._summary(raw + b" ", T)
        self.assertEqual(air._summary(packet(rows=[POS] * 1024), T), (1024, T))
        with self.assertRaises(ValueError):
            air._summary(packet(rows=[POS] * 1025), T)

    def test_full_body_keeps_last_qualifying_position(self):
        rows = [dict(POS, seen_pos=11, padding="x" * 800)] * 254
        rows.append(dict(POS, lat=36.236, lon=-115.034))
        raw = packet(rows=rows).rjust(262142)
        self.assertEqual(len(raw), 262142)
        reply = MagicMock()
        reply.headers.get_content_type.return_value = "application/json"
        reply.getheader.side_effect = lambda name, default=None: default
        for length in (None, len(raw)):
            reply.length = length
            reply.read1.side_effect = [raw[i:i+16384] for i in range(0, len(raw), 16384)] + [b""]
            body = air._payload(reply, air.time.monotonic())
            self.assertEqual(air._summary(body, T), (1, T))

    def test_exact_https_request_and_no_redirect_following(self):
        response = MagicMock()
        response.getheader.return_value = None
        response.status = 302
        with patch.object(air.http.client, "HTTPSConnection") as https:
            conn = https.return_value
            conn.getresponse.return_value.__enter__.return_value = response
            self.assertEqual(air._one(lambda: True), (302, None, b""))
            https.assert_called_once()
            self.assertEqual(https.call_args.args, ("api.adsb.lol",))
            self.assertTrue(https.call_args.kwargs["context"].check_hostname)
            conn.request.assert_called_once()
            self.assertEqual(conn.request.call_args.args, ("GET", "/v2/point/36.08/-115.15/14"))
            self.assertEqual(set(conn.request.call_args.kwargs["headers"]), {"Accept", "Connection", "User-Agent"})
            response.read1.assert_not_called()
            conn.request.reset_mock()
            with self.assertRaises(ValueError):
                air._one(iter([True, False]).__next__)
            conn.request.assert_not_called()

    def test_declared_length_and_real_body_bound(self):
        response = MagicMock()
        response.status = 200
        response.headers.get_content_type.return_value = "application/json"
        response.getheader.side_effect = lambda name, default=None: default
        with patch.object(air.http.client, "HTTPSConnection") as https:
            https.return_value.getresponse.return_value.__enter__.return_value = response
            for declared, raw in ((10, b"only"), (None, b"x"*(air._MAX+1)), (air._MAX+1, b"")):
                response.length = declared
                response.read1.side_effect = [raw, b""]
                with self.assertRaises(ValueError):
                    air._one(lambda: True)
            response.length = len(packet())
            response.read1.side_effect = [packet(), b""]
            self.assertEqual(air._one(lambda: True)[2], packet())


class Ledger(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        marker = self.root / "LIVING-VEGAS"
        marker.write_bytes(b"personal-strip-v1\n")
        marker.chmod(0o600)
        self.ledger = self.root / air._NAME
        self.now, self.tick = T, 10000
        self.enterContext(patch.object(air, "_state", return_value=self.root))
        self.enterContext(patch.object(air, "_clocks", side_effect=lambda: (self.now, self.tick)))
        self.http = self.enterContext(patch.object(air, "_one", return_value=(200, None, packet())))
        self.allowed = lambda: True

    def advance(self, ms):
        self.now += ms
        self.tick += ms

    def test_missing_positions_charge_one_slot_then_throttle_survives_recovery(self):
        self.advance(41000)
        missing = POS.copy()
        missing.pop("seen_pos")
        missing["lastPosition"] = dict(lat=36.08, lon=-115.15, seen_pos=0.1, nic=1, rc=1)
        self.http.return_value = (200, None, packet(self.now, [
            missing, dict(POS, lat=None), dict(POS, seen_pos=10.01), dict(POS, lon=-115.55)]))
        result = air.snapshot(self.allowed)
        self.assertEqual(result, ("Positions unavailable", self.now+210000, self.now))
        label, enabled = places._air_label(result, self.now+1000)
        self.assertIn("Positions unavailable", label)
        self.assertNotIn("0 positions", label)
        self.assertFalse(enabled)
        self.advance(209999)
        self.assertEqual(air.snapshot(self.allowed)[0], "Budget paused")
        self.http.assert_called_once()
        self.advance(1)
        self.http.return_value = (200, None, packet(self.now, []))
        self.assertEqual(air.snapshot(self.allowed)[0], "0 positions")
        self.advance(210000)
        self.http.return_value = (200, None, packet(self.now-432))
        self.assertEqual(air.snapshot(self.allowed)[0], "1 position")
        self.advance(210000)
        self.http.return_value = (429, "90000", b"")
        retry = self.now + 90000000
        self.assertEqual(air.snapshot(self.allowed), ("Provider paused", retry, 0))
        self.assertEqual(air._quota(self.ledger.read_bytes(), self.now, self.tick), (4, 90000000))
        self.advance(T + 1812000 - self.now)
        self.assertEqual(air.snapshot(lambda: False), air._UNAVAILABLE)
        self.advance(41000)
        self.assertEqual(air.snapshot(self.allowed), ("Budget paused", retry, 0))
        self.advance(retry - self.now - 1)
        self.assertEqual(air.snapshot(self.allowed), ("Budget paused", retry, 0))
        self.assertEqual(self.http.call_count, 4)
        self.advance(1)
        self.http.return_value = (200, "600", packet(self.now, [missing]))
        self.assertEqual(air.snapshot(self.allowed), ("Positions unavailable", retry+600000, self.now))
        self.assertEqual(self.http.call_count, 5)
        self.assertEqual(air._quota(self.ledger.read_bytes(), self.now, self.tick), (1, 600000))

    def test_heartbeat_expiry_and_recovery_revoke_only_the_result(self):
        runtime = self.root / "runtime"
        runtime.mkdir(mode=0o700)
        path = runtime / places.FEED_NAME
        self.enterContext(patch.dict(os.environ, XDG_RUNTIME_DIR=str(runtime)))
        self.enterContext(patch.object(places.time, "time_ns", side_effect=lambda: self.now*1000000))
        self.enterContext(patch.object(places.time, "monotonic_ns", side_effect=lambda: self.tick*1000000))

        def publish(status):
            path.write_bytes(f"VFS2 {self.tick} 0 {status} 0 -1 0 -1 -1 1 {int(status.startswith('4 '))}".encode())
            path.chmod(0o600)
            os.utime(path, ns=(self.now*1000000, self.now*1000000))

        def eligible():
            return isinstance(places.read_feeds(), places._OutageRows)

        def complete(allowed):
            self.assertTrue(allowed())
            self.advance(500)
            publish("3 100")  # Primary recovered before the secondary completed.
            return 200, None, packet(self.now-432)

        for status in ("3 100", "6 15000", "2 19601"):
            publish(status)
            self.assertEqual(air.snapshot(eligible), air._UNAVAILABLE)
        publish("4 35500")
        self.advance(2001)
        self.assertEqual(air.snapshot(eligible), air._UNAVAILABLE)
        self.http.assert_not_called()
        self.assertFalse(self.ledger.exists())
        publish("4 37501")
        self.http.side_effect = complete
        self.assertEqual(air.snapshot(eligible), air._UNAVAILABLE)
        self.assertEqual(places.read_feeds()[0], ("adsb.fi · live reports", "<1 s old"))
        self.assertEqual(air._quota(self.ledger.read_bytes(), self.now, self.tick), (1, 210000))
        self.advance(41000)
        publish("4 41100")
        self.assertEqual(air.snapshot(eligible)[0], "Budget paused")
        self.http.assert_called_once()

    def test_malformed_and_expired_packets_cannot_release_the_day_reservation(self):
        for case in (lambda t: b"{", lambda t: packet(t, [{}]), lambda t: packet(t, ctime=False),
                     lambda t: packet(t, ptime=-1), lambda t: packet(t, [dict(POS, lat=True)]),
                     lambda t: packet(t, [dict(POS, mlat=None)]), lambda t: packet(t, total=2),
                     lambda t: packet(t, [dict(POS, seen_pos=-1)]),
                     lambda t: packet(t-11001), lambda t: packet(t+1)):
            self.http.return_value = (200, None, case(self.now))
            self.assertEqual(air.snapshot(self.allowed), ("Check unavailable", self.now+air._DAY, 0))
            self.advance(210000)
            self.assertEqual(air.snapshot(self.allowed)[0], "Budget paused")
            self.advance(air._DAY-210000)
        self.http.return_value = (200, "90000", b"{}")
        self.assertEqual(air.snapshot(self.allowed), ("Check unavailable", self.now+90000000, 0))

    def test_current_and_other_releases_share_one_state(self):
        release = self.root / "Releases"
        a, b = release / "A", release / "B"
        a.mkdir(parents=True)
        b.mkdir()
        current = self.root / "Current"
        current.symlink_to(a)
        expected = self.root / "State"
        expected.mkdir(mode=0o700)
        import runpy
        state = runpy.run_path(str(Path(air.__file__)))["_state"]
        for folder in (a, b, current):
            with patch.dict(state.__globals__, __file__=str(folder / "vegas_air.py")):
                self.assertEqual(state(), expected)
        with patch.dict(state.__globals__, __file__=str(self.root / "tools" / "vegas_air.py")):
            with self.assertRaises(ValueError):
                state()

    def test_concurrent_caller_and_restart_do_not_reopen_the_budget(self):
        def attempt(allowed):
            self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
            self.assertEqual(air._quota(self.ledger.read_bytes(), self.now, self.tick), (1, air._DAY))
            return 200, None, packet()
        self.http.side_effect = attempt
        self.assertEqual(air.snapshot(self.allowed), ("1 position", T+210000, T))
        self.assertEqual(self.ledger.stat().st_mode & 0o777, 0o600)
        self.assertEqual(len(self.ledger.read_bytes()), air._RECORD.size+4)
        self.http.side_effect = None
        self.advance(209999)
        self.assertEqual(air.snapshot(self.allowed)[0], "Budget paused")
        self.http.assert_called_once()
        self.advance(1)
        self.http.return_value = (200, None, packet(self.now, []))
        self.assertEqual(air.snapshot(self.allowed)[0], "0 positions")
        self.assertEqual(self.http.call_count, 2)

    def test_failed_reservation_or_no_permission_never_connects(self):
        self.assertEqual(air.snapshot(lambda: False), air._UNAVAILABLE)
        self.assertFalse(self.ledger.exists())
        with patch.object(os, "fsync", side_effect=OSError):
            self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
        self.http.assert_not_called()

    def test_bad_state_links_or_schemas_fail_closed(self):
        for bad in (b"", b"corrupt", b"x"*60):
            self.ledger.write_bytes(bad)
            self.ledger.chmod(0o600)
            self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
            self.assertEqual(self.ledger.read_bytes(), bad)
        self.ledger.unlink()
        self.ledger.symlink_to(self.root / "LIVING-VEGAS")
        self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
        self.ledger.unlink()
        self.ledger.hardlink_to(self.root / "LIVING-VEGAS")
        self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
        self.ledger.unlink()
        os.mkfifo(self.ledger, 0o600)
        self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
        self.http.assert_not_called()

    def test_transport_failure_keeps_reservation_across_utc_rollover(self):
        self.http.side_effect = TimeoutError
        self.now = T + air._DAY - 1
        self.assertEqual(air.snapshot(self.allowed), air._UNAVAILABLE)
        self.advance(210001)
        self.assertEqual(air.snapshot(self.allowed)[0], "Budget paused")
        self.http.assert_called_once()

    def test_http_throttle_and_retry_after_larger_than_day(self):
        self.http.return_value = (429, "90000", b"")
        self.assertEqual(air.snapshot(self.allowed), ("Provider paused", T+90000000, 0))
        self.advance(air._DAY+1)
        self.assertEqual(air.snapshot(self.allowed)[0], "Budget paused")
        self.http.assert_called_once()
        end = datetime.fromtimestamp(T/1000 + 90000, timezone.utc)
        self.assertEqual(air._wait(503, format_datetime(end, usegmt=True), T), 90000000)
        for code in (400, 401, 403, 404, 429):
            self.assertEqual(air._wait(code, "5", T), air._DAY)

    def test_cap_and_date_jumps_and_reboot(self):
        fd = os.open(self.ledger, os.O_CREAT|os.O_RDWR, 0o600)
        directory = os.open(self.root, os.O_RDONLY|os.O_DIRECTORY)
        try:
            air._charge(directory, fd, T, 10000, air._GAP, air._CAP)
        finally:
            os.close(fd)
            os.close(directory)
        raw = self.ledger.read_bytes()
        self.assertEqual(air._quota(raw, T+air._GAP, 220000), (420, air._DAY-air._GAP))
        self.assertGreater(air._quota(raw, T+air._DAY, 10001)[1], 0)
        self.assertGreater(air._quota(raw, T+air._DAY, 9000)[1], 0)
        self.assertGreater(air._quota(raw, T-1, 999999)[1], 0)
        self.assertEqual(air._quota(raw, T+air._DAY, 220000), (0, 0))
        self.assertEqual((air._DAY-1)//air._GAP+1, 412)
        with self.assertRaises(ValueError):
            air._quota(raw[:-1]+bytes([raw[-1]^1]), T, 0)


if __name__ == "__main__":
    unittest.main()
