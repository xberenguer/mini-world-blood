"""Synthetic transition tests. No desktop, external requests or real state."""
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import vegas_air as air
import vegas_places as places
from test_air_snapshot import OUT, T


class Rejoin(unittest.TestCase):
    def test_modeled_gate_cannot_be_younger_than_playback_pool(self):
        for age in (0, 19600, 22399):
            raw = OUT.replace(b" 4 -1 ", f" 4 {age} ".encode())
            self.assertIsNone(places.feed_rows(raw, 810001))
        for age in (-1, 22400, 1820001):
            raw = OUT.replace(b" 4 -1 ", f" 4 {age} ".encode())
            self.assertIsInstance(places.feed_rows(raw, 810001), places._OutageRows)
        self.assertIsNone(places.feed_rows(OUT, 809999))

    def test_suspend_ages_live_and_held_but_never_advances_replay(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, XDG_RUNTIME_DIR=tmp), \
                patch.object(places.time, "monotonic_ns", return_value=810000000000):
            path = Path(tmp, places.FEED_NAME)

            def status(raw, lag):
                path.write_bytes(raw)
                path.chmod(0o600)
                os.utime(path, ns=(T*1000000, T*1000000))
                with patch.object(places.time, "time_ns", return_value=(T+lag)*1000000):
                    return places.read_feeds()

            for code in (3, 6):
                raw = f"VFS2 810000 0 {code} 18000 0 -1 0 -1 -1 1 0".encode()
                self.assertNotIn("stale", status(raw, 1600)[0][0])
                self.assertIn("stale", status(raw, 1601)[0][0])
            replay = b"VFS1 810000 1 5 -1 0 -1 4 1200 100"
            self.assertEqual(status(replay, 4900)[2][1], "1 s old")
            self.assertIsNone(status(replay, 5001))
            self.assertIsNone(status(OUT, -1))

    def _widget(self):
        button, glib = Mock(), Mock()
        self.now = T
        self.enterContext(patch.object(places.time, "time_ns", side_effect=lambda: self.now*1000000))
        self.enterContext(patch.object(places, "read_feeds", return_value=places.feed_rows(OUT, 810000)))
        self.enterContext(patch.object(places.runpy, "run_path", return_value={
            "snapshot": lambda allowed: ("2 positions", T+210000, T)}))
        self.worker = self.enterContext(patch("threading.Thread"))
        self.show = places._air_action(SimpleNamespace(Button=lambda: button), glib, Mock())
        self.show(True)
        self.click = button.connect.call_args.args[1]
        self.click()
        self.label = lambda: button.set_label.call_args.args[0]
        self.enabled = lambda: button.set_sensitive.call_args.args[0]
        job = self.worker.call_args.kwargs
        job["target"](*job["args"])
        cb, token, value = glib.idle_add.call_args.args
        return lambda: cb(token, value)

    def test_recovery_revokes_result_but_retains_retry(self):
        done = self._widget()
        done()
        self.assertIn("2 positions", self.label())
        self.show(False)
        self.now += 41001
        self.show(True)
        self.assertNotIn("positions", self.label())
        self.assertIn("169 s left", self.label())
        self.assertFalse(self.enabled())
        self.click()
        self.worker.assert_called_once()
        self.now = T+210000
        self.show(True)
        self.assertTrue(self.enabled())

    def test_late_callback_after_replay_retains_only_deadline(self):
        done = self._widget()
        self.show(False)
        self.show(True)
        done()
        self.show(True)
        self.assertNotIn("positions", self.label())
        self.assertFalse(self.enabled())

    def test_clock_reversal_does_not_revive_expired_count(self):
        self._widget()()
        for age in (19601, 500):
            self.now = T+age
            self.show(True)
            self.assertNotIn("positions", self.label())
            self.assertFalse(self.enabled())

    def test_truncated_body_still_honors_longer_retry(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(air, "_state", return_value=tmp), \
                patch.object(air, "_clocks", return_value=(T, 10000)) as clock, \
                patch.object(air.http.client, "HTTPSConnection") as client:
            marker = Path(tmp, "LIVING-VEGAS")
            marker.write_bytes(b"personal-strip-v1\n")
            marker.chmod(0o600)
            response = client.return_value.getresponse.return_value.__enter__.return_value
            response.status, response.length = 200, 100
            response.headers.get_content_type.return_value = "application/json"
            response.getheader.side_effect = lambda k, d=None: "90000" if k == "Retry-After" else d
            response.read1.side_effect = [b"{", b""]
            self.assertEqual(air.snapshot(lambda: True), ("Check unavailable", T+90000000, 0))
            self.assertEqual(air._quota(Path(tmp, air._NAME).read_bytes(), T, 10000), (1, 90000000))
            clock.return_value = T+86400001, 86410001
            self.assertEqual(air.snapshot(lambda: True), ("Budget paused", T+90000000, 0))
            client.assert_called_once()

    def test_two_hour_primary_hold_preview_and_empty_rejoin(self):
        # Synthetic mailbox matching the long-pause native witness.
        def state(ms, code, age, gate=0):
            tick = 810000 + ms
            raw = f"VFS2 {tick} 0 {code} {age} 0 -1 0 -1 -1 1 {gate}".encode()
            return places.feed_rows(raw, tick)

        self.assertNotIsInstance(state(29999, 1, -1), places._OutageRows)
        long_pause = state(1820001, 4, -1, 1)
        self.assertIsInstance(long_pause, places._OutageRows)
        self.assertEqual(long_pause[0], ("MODELED · adsb.fi outage", ""))
        replay = places.feed_rows(b"VFS1 2630001 1 5 -1 0 -1 0 -1 -1", 2630001)
        self.assertNotIsInstance(replay, places._OutageRows)
        self.assertEqual(replay[0], ("Airport model · replay", ""))
        self.assertNotIsInstance(state(7185000, 4, -1), places._OutageRows)
        recovered = state(7200000, 3, 0)
        self.assertNotIsInstance(recovered, places._OutageRows)
        self.assertEqual(recovered[0], ("adsb.fi · live reports", "<1 s old"))


if __name__ == "__main__":
    unittest.main()
