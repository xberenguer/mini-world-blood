"""Linux picker feed checks. Synthetic numbers and disposable directories only."""
import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import vegas_places as places


def packet(tick=810000, replay=0, planes=(3, 4200), weather=(3, 780000), sky=(4, 120000, 56)):
    return b"VFS1 " + b" ".join(str(x).encode() for x in (tick, replay, *planes, *weather, *sky))


class Display(unittest.TestCase):
    def test_current_and_replay(self):
        self.assertEqual(places.feed_rows(packet() + b"\n", 810000), (
            ("ADS-B · live", "4 s old"), ("METAR · live", "13 min old"),
            ("GOES · live · 56% nearby", "2 min old")))
        replay = packet(replay=1, planes=(5, -1), weather=(6, 90000), sky=(4, 210000, 100))
        self.assertEqual(places.feed_rows(replay, 810000), (
            ("Airport model · replay", ""), ("Stations + radar · replay estimate", "1 min old"),
            ("GOES · replay · 100% nearby", "3 min old")))
        self.assertEqual(places.feed_rows(replay, 815000), places.feed_rows(replay, 810000))
        self.assertEqual(places.feed_rows(packet(), 815000)[0][1], "9 s old")

    def test_aircraft_outage_does_not_turn_other_sources_into_models(self):
        out = places.feed_rows(packet(planes=(4, 84000), weather=(1, -1), sky=(0, -1, -1)), 810000)
        self.assertEqual(out, (("MODELED · ADS-B outage", "Report 1 min old"),
                               ("Waiting", ""), ("Unavailable", "")))
        for code, label in enumerate(("Unavailable", "ADS-B · waiting", "ADS-B · stale",
                                      "ADS-B · live", "MODELED · ADS-B outage", "Airport model")):
            self.assertEqual(places.feed_rows(packet(planes=(code, -1)), 810000)[0], (label, ""))
        for code in (1, 2, 3, 4):
            self.assertIsNone(places.feed_rows(packet(replay=1, planes=(code, -1)), 810000))

    def test_clear_unknown_and_estimated_cover(self):
        for code, cover, label in ((3, 6, "METAR · live · 6/8"), (3, 0, "METAR · live · 0/8"),
                                   (4, -1, "GOES · live"), (4, 0, "GOES · live · 0% nearby"),
                                   (5, 99, "GFS · estimate · 99%"),
                                   (6, 53, "GOES + GFS · estimate · 53%"),
                                   (7, 100, "GOES · estimate · 100%")):
            self.assertEqual(places.feed_rows(packet(sky=(code, -1, cover)), 810000)[2], (label, ""))
        archive = packet(replay=1, planes=(5, -1), sky=(5, 0, 99))
        self.assertEqual(places.feed_rows(archive, 814900)[2], ("GFS · replay estimate · 99%", "<1 s old"))
        self.assertEqual(places.feed_rows(packet(weather=(7, -1)), 810000)[1], ("Modeled", ""))
        self.assertEqual(places.feed_rows(packet(weather=(4, 3600000)), 810000)[1],
                         ("Stations · estimate", "1 h old"))

    def test_each_source_expires_independently(self):
        for index, key, code, limit in (
                (0, "planes", 3, 19600), (1, "weather", 3, 5400000), (1, "weather", 4, 5400000),
                (1, "weather", 5, 600000), (1, "weather", 6, 600000), (2, "sky", 3, 5400000),
                (2, "sky", 4, 1200000), (2, "sky", 5, 3599999), (2, "sky", 6, 1200000),
                (2, "sky", 7, 1200000)):
            raw = packet(**{key: (code, limit, 7) if index == 2 else (code, limit)})
            before = places.feed_rows(raw, 810000)
            after = places.feed_rows(raw, 810001)
            self.assertNotIn("stale", before[index][0])
            self.assertIn("stale", after[index][0])
            self.assertNotIn("7", after[index][0])
            self.assertEqual(before[:index] + before[index+1:], after[:index] + after[index+1:])

    def test_only_closed_summaries_for_all_source_combinations(self):
        for replay in (0, 1):
            for a in range(6):
                for w in range(8):
                    for c in range(8):
                        raw = packet(replay=replay, planes=(a, -1), weather=(w, -1), sky=(c, -1, -1))
                        rows = places.feed_rows(raw, 810000)
                        if replay and a not in (0, 5):
                            self.assertIsNone(rows)
                            continue
                        self.assertEqual(len(rows), 3)
                        for text, when in rows:
                            self.assertFalse(when)
                            self.assertNotIn("810000", text)
                            if replay:
                                self.assertNotIn("live", text)
                            self.assertLessEqual(len(text), 34)

    def test_strict_wire_format(self):
        raw = packet()
        for bad in (b"", b"VFS2" + raw[4:], raw[:-3], raw + b"\n\n", raw + b" 1", raw + b"\0",
                    raw.replace(b" ", b"  "), raw.replace(b" ", b"\t"), raw.replace(b"56", b"<b>"),
                    raw.replace(b"56", b"+1"), raw.replace(b"56", b"01"), b"\xff" * 97,
                    packet(tick=0), packet(tick=810001), packet(tick=804999), packet(replay=2),
                    packet(planes=(-1, -1)), packet(planes=(6, 0)), packet(planes=(5, 1)),
                    packet(planes=(2, 2147483648)), packet(weather=(8, 0)), packet(weather=(7, 0)),
                    packet(weather=(3, -2)), packet(sky=(0, 0, -1)), packet(sky=(1, -1, 0)),
                    packet(sky=(2, 42, 0)), packet(sky=(3, 42, 9)), packet(sky=(4, 0, 101)),
                    packet(sky=(4, -1, -2)), packet(sky=(8, 1, 0))):
            with self.subTest(bad=bad):
                self.assertIsNone(places.feed_rows(bad, 810000))


class PrivateSnapshot(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, XDG_RUNTIME_DIR=temp.name)
        env.start()
        self.addCleanup(env.stop)
        self.path = self.root / "vegas-ascii.feeds"
        self.raw = packet(tick=time.monotonic_ns() // 1000000)

    def test_read_only_and_fresh_across_suspend(self):
        self.assertIsNone(places.read_feeds())
        for ext in ("place", "zoom", "clock"):
            (self.root / ("vegas-ascii." + ext)).write_bytes(b"untouched")
        self.path.write_bytes(self.raw)
        self.path.chmod(0o600)
        before = {p: (p.stat().st_ino, p.read_bytes()) for p in self.root.iterdir()}
        self.assertEqual(places.read_feeds()[0][0], "ADS-B · live")
        self.assertEqual(before, {p: (p.stat().st_ino, p.read_bytes()) for p in self.root.iterdir()})
        for delta in (-20, 20):
            wall = time.time() + delta
            os.utime(self.path, (wall, wall))
            self.assertIsNone(places.read_feeds())

    def test_no_links_pipes_shared_files_or_shared_directories(self):
        other = self.root / "original"
        other.write_bytes(self.raw)
        other.chmod(0o600)
        self.path.symlink_to(other)
        self.assertIsNone(places.read_feeds())
        self.path.unlink()
        self.path.hardlink_to(other)
        self.assertIsNone(places.read_feeds())
        self.path.unlink()
        os.mkfifo(self.path, 0o600)
        self.assertIsNone(places.read_feeds())
        self.path.unlink()
        other.rename(self.path)
        self.path.chmod(0o644)
        self.assertIsNone(places.read_feeds())
        self.path.chmod(0o600)
        with patch.object(places.os, "getuid", return_value=os.getuid() + 1):
            self.assertIsNone(places.read_feeds())
        self.path.write_bytes(b"0" * 97)
        with patch.object(places.os, "read", side_effect=AssertionError):
            self.assertIsNone(places.read_feeds())
        self.path.write_bytes(self.raw)
        self.root.chmod(0o755)
        self.assertIsNone(places.read_feeds())
        self.root.chmod(0o700)
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        for root in ("", "relative", str(alias), str(alias) + "/"):
            with patch.dict(os.environ, XDG_RUNTIME_DIR=root):
                self.assertIsNone(places.read_feeds())


class Footer(unittest.TestCase):
    def test_refresh_lifecycle_without_gtk(self):
        labels = []
        def make_label(**kwargs):
            item = Mock()
            item.text = kwargs.get("label", "")
            item.get_label.side_effect = lambda: item.text
            item.set_label.side_effect = lambda text: setattr(item, "text", text)
            labels.append(item)
            return item

        group, window, body, glib = (Mock() for _ in range(4))
        gtk = SimpleNamespace(Grid=Mock(return_value=group), Label=make_label)
        glib.timeout_add_seconds.return_value = 10
        fresh = places.feed_rows(packet(), 810000)
        with patch.object(places, "read_feeds", side_effect=[None, fresh, fresh, None, fresh]) as read:
            places.feed_group(gtk, glib, window, body)
            read.assert_not_called()
            callbacks = dict(c.args for c in window.connect.call_args_list)
            callbacks["map"]()
            callbacks["map"]()
            glib.timeout_add_seconds.assert_called_once()
            group.set_visible.assert_not_called()
            update = glib.timeout_add_seconds.call_args.args[1]
            self.assertTrue(update())
            self.assertEqual([x.text for x in labels[1::3]], [row[0] for row in fresh])
            self.assertTrue(update())
            labels[1].set_label.assert_called_once()
            self.assertTrue(update())
            self.assertEqual([x.text for x in labels[1::3]], ["Unavailable"] * 3)
            self.assertEqual([x.text for x in labels[2::3]], [""] * 3)
            callbacks["unmap"]()
            callbacks["unmap"]()
            glib.source_remove.assert_called_once_with(10)
            callbacks["map"]()
            self.assertEqual(labels[1].text, "ADS-B · live")
            self.assertEqual(glib.timeout_add_seconds.call_count, 2)
            callbacks["unmap"]()


if __name__ == "__main__":
    unittest.main()
