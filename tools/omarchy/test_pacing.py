"""Exercise wallpaper visibility with synthetic compositor replies."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pacing


class Visibility(unittest.TestCase):
    def setUp(self):
        self.monitor = dict(name="DP-2", id=8, x=-1280, y=100, width=2560, height=1440,
                            scale=2, transform=0, reserved=[0, 20, 0, 0],
                            activeWorkspace={"id": 7}, specialWorkspace={})
        self.space = dict(monitor="DP-2", id=7, windows=2)
        self.windows = [self.window(-1280, 640), self.window(-640, 640)]
        self.replies = {"monitors": [self.monitor], "workspaces": [self.space],
                        "clients": self.windows}
        self.queries = []
        replacement = patch.object(pacing, "OPAQUE", {"browser"})
        replacement.start()
        self.addCleanup(replacement.stop)

    def window(self, x, width):
        return {"class": "browser", "initialClass": "browser", "visible": True,
                "address": hex(-x), "at": [x, 120], "size": [width, 700],
                "monitor": 8, "mapped": True, "hidden": False, "workspace": {"id": 7}}

    def request(self, key):
        self.queries.append(key)
        if key in self.replies:
            return self.replies[key]
        if key.startswith("getoption decoration:"):
            return {"float": 1.0}
        if key.startswith("getprop address:"):
            return {key.split()[-1]: 1.0}
        self.fail(f"Unexpected query {key}")

    def choose(self, idle=True):
        return pacing.choose(idle, self.request, self.monitor["name"])

    def test_visible_screen_and_other_displays(self):
        self.space["windows"] = 0
        self.replies["workspaces"].append(dict(monitor="DP-1", id=8, hasfullscreen=True))
        self.assertEqual(self.choose(), "D")
        self.assertNotIn("clients", self.queries)
        self.assertTrue(pacing.internal("eDP-2"))
        self.assertFalse(pacing.internal("DP-2"))
        self.assertEqual(pacing.choose(True, self.request, "absent"), "BG")

    def test_activity_and_exact_coverage(self):
        self.assertEqual(self.choose(False), "BG")
        self.assertNotIn("clients", self.queries)
        self.assertEqual(self.choose(), "OFF")
        self.windows[0]["size"][0] -= 1
        self.assertEqual(self.choose(), "BG")
        self.windows[0]["size"][0] += 2
        self.assertEqual(self.choose(), "OFF")

    def test_region_union_rejects_even_a_single_missing_pixel(self):
        rects = [(0, 0, 3, 4), (3, 0, 4, 3)]
        self.assertFalse(pacing.fills(rects, 0, 0, 4, 4))
        self.assertTrue(pacing.fills(rects + [(3, 3, 5, 5)], 0, 0, 4, 4))
        self.assertFalse(pacing.fills([], 0, 0, 4, 4))

    def test_unknown_and_invisible_windows(self):
        for key, value in (("monitor", 2), ("hidden", True), ("mapped", False),
                           ("class", "other"), ("visible", False), ("pinned", True),
                           ("workspace", {"id": 6}), ("address", "invalid")):
            with self.subTest(key=key), patch.dict(self.windows[0], {key: value}):
                self.assertEqual(self.choose(), "BG")

    def test_opacity_and_incomplete_metadata(self):
        for key, value in (("getoption decoration:inactive_opacity", {"float": 0.9}),
                           ("getprop address:0x500 opacity", {"opacity": 0.7}),
                           ("getprop address:0x280 opacity_inactive", {}),
                           ("clients", [{}])):
            with self.subTest(key=key), patch.dict(self.replies, {key: value}):
                self.assertEqual(self.choose(), "BG")

    def test_power_special_and_fullscreen_states(self):
        self.space["hasfullscreen"] = True
        self.assertEqual(self.choose(False), "OFF")
        self.monitor["specialWorkspace"] = {"name": "special:test"}
        self.assertEqual(self.choose(), "BG")
        self.monitor["dpmsStatus"] = False
        self.assertEqual(self.choose(), "OFF")

    def test_unsupported_geometry(self):
        for key, value in (("scale", 1.7), ("transform", 1), ("reserved", [])):
            with self.subTest(key=key), patch.dict(self.monitor, {key: value}):
                self.assertEqual(self.choose(), "BG")

    def test_hint_protocol_and_fallback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pacing, "choose") as state:
            directory = Path(tmp)
            for value in ("D", "BG", "OFF"):
                state.return_value = value
                pacing.publish(directory)
                self.assertEqual((directory / "view").read_bytes(), value.encode())
            (directory / "smooth").touch()
            pacing.publish(directory, idle=True)
            state.assert_called_with(False)
            state.side_effect = OSError()
            pacing.publish(directory)
            self.assertEqual((directory / "view").read_bytes(), b"BG")

    def test_disconnect_clears_only_our_hint(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"XDG_RUNTIME_DIR": tmp}):
            directory = Path(tmp) / "vegas-ascii-pacing"
            directory.mkdir(mode=0o700)
            (directory / "smooth").touch()
            def end(path, _):
                (path / "view").write_text("OFF")
                raise OSError("disconnected")
            with patch.object(pacing, "listen", end), self.assertRaises(OSError):
                pacing.monitor()
            self.assertFalse((directory / "view").exists())
            self.assertTrue((directory / "smooth").exists())


if __name__ == "__main__":
    unittest.main()
