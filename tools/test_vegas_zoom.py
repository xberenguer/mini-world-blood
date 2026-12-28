"""Offline zoom input tests. Only the disposable fixture receives requests."""
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import vegas_places as places
import vegas_zoom as zoom


class ZoomInput(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.queue = self.root / zoom.NAME
        self.lock = self.root / (zoom.NAME + ".lock")
        env = patch.dict(os.environ, XDG_RUNTIME_DIR=scratch.name, TMPDIR=scratch.name)
        env.start()
        self.addCleanup(env.stop)

    def actions(self):
        raw = self.queue.read_bytes()
        self.assertEqual(raw[:4], b"ZK2\0")
        words = [v for v, in struct.iter_unpack("<Q", raw[4:])]
        stamps = [v >> 2 for v in words]
        self.assertEqual(stamps, sorted(set(stamps)))
        return "".join("0+-"[v & 3] for v in words)

    def test_wire_format_and_expiry(self):
        raw = zoom.packet(zoom.packet(zoom.packet(None, "-", 10), "+", 11), "0", 12)
        # Same bytes as the first reader test in src/zoomkeys.blood.
        self.assertEqual(raw, b"ZK2\0" + struct.pack("<QQQ", 42, 45, 48))
        fresh = zoom.packet(raw, "-", 3_000_000_011)
        self.assertEqual(fresh, b"ZK2\0" + struct.pack("<QQ", 48, 12_000_000_046))
        for bad in (b"", raw[:-1], b"ZK1\0"+raw[4:], raw+raw[4:], raw+b"\0"*zoom.MAX_BYTES,
                    raw+struct.pack("<Q", 55), raw+struct.pack("<Q", 404)):
            with self.assertRaises(ValueError):
                zoom.packet(bad, "+", 100)
        for key, stamp in (("=", 13), ("-", 12), ("0", 0)):
            with self.assertRaises(ValueError):
                zoom.packet(raw, key, stamp)

    def test_fast_taps_and_explicit_overflow(self):
        signs = "-0++-+" * 43
        with patch.object(zoom.time, "monotonic_ns", side_effect=range(1, len(signs)+1)):
            for key in signs:
                zoom.publish(str(self.root), key)
        self.assertEqual(self.actions(), signs)
        self.assertEqual(self.queue.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.lock.stat().st_mode & 0o777, 0o600)
        full = b"ZK2\0" + b"".join(struct.pack("<Q", i << 2) for i in range(1, 4097))
        self.queue.write_bytes(full)
        with patch.object(zoom.time, "monotonic_ns", return_value=4097), self.assertRaises(OSError):
            zoom.publish(str(self.root), "+")
        self.assertEqual(self.queue.read_bytes(), full)
        self.assertEqual(len(zoom.packet(full, "0", 3_000_000_001)), zoom.MAX_BYTES)

    def test_cli_and_camera_mailboxes_are_separate(self):
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"\x11\x04")
        place, inode, _ = places.publish(19)
        before = place.read_bytes()
        command = [sys.executable, "-ISB", zoom.__file__]
        for key in "+-0":
            subprocess.run([*command, key], check=True)
        self.assertEqual(self.actions(), "+-0")
        bad = subprocess.run([*command, "="], capture_output=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(self.actions(), "+-0")
        self.assertEqual(clock.read_bytes(), b"\x11\x04")
        self.assertEqual((place.stat().st_ino, place.read_bytes()), (inode, before))

    def test_unsafe_inputs_and_failed_rename_leave_previous_queue_intact(self):
        other = self.root / "other"
        other.write_bytes(b"unchanged")
        for path in (self.queue, self.lock):
            path.unlink(missing_ok=True)
            path.symlink_to(other)
            with self.assertRaises(OSError):
                zoom.publish(str(self.root), "+")
            self.assertTrue(path.is_symlink())
            path.unlink()
        self.assertEqual(other.read_bytes(), b"unchanged")
        zoom.publish(str(self.root), "+")
        original = self.queue.read_bytes()
        with patch.object(zoom.os, "replace", side_effect=OSError), self.assertRaises(OSError):
            zoom.publish(str(self.root), "-")
        self.assertEqual(set(self.root.iterdir()), {other, self.queue, self.lock})
        self.assertEqual(self.queue.read_bytes(), original)
        (self.root / "copy").hardlink_to(self.queue)
        with self.assertRaises(OSError):
            zoom.publish(str(self.root), "-")
        (self.root / "copy").unlink()
        self.queue.write_bytes(b"unknown")
        with self.assertRaises(ValueError):
            zoom.publish(str(self.root), "0")
        self.assertEqual(self.queue.read_bytes(), b"unknown")
        self.root.chmod(0o755)
        with self.assertRaises(OSError):
            zoom.publish(str(self.root), "0")

    def test_unpaired_picker_keeps_destination_controls(self):
        keys, bar = Mock(), Mock()
        with patch.object(places.runpy, "run_path", side_effect=FileNotFoundError):
            places.zoom_controls(None, None, None, keys, bar, None, None)
        bar.set_visible.assert_called_once_with(False)
        keys.connect.assert_not_called()

    def test_picker_controls_focus_modifiers_reset_and_repeat(self):
        # Invoke the real callbacks with mock widgets, never open GTK.
        window, keys, bar, box, report = (Mock() for _ in range(5))
        buttons = []
        bar.append.side_effect = buttons.append
        bar.is_sensitive.return_value = window.is_active.return_value = True
        gtk = SimpleNamespace(Button=Mock, AccessibleProperty=SimpleNamespace(LABEL=4),
                              accelerator_get_default_mod_mask=lambda: 0xfd)
        gdk = SimpleNamespace(KEY_minus=45, KEY_0=48, KEY_plus=43,
                              ModifierType=SimpleNamespace(SHIFT_MASK=1))
        places.zoom_controls(gtk, gdk, window, keys, bar, box, report)
        self.assertEqual([b.label for b in buttons], ["−", "1×", "+"])
        for button in buttons:
            signal, click, action = button.connect.call_args.args
            self.assertEqual(signal, "clicked")
            click(button, action)
            button.grab_focus.assert_called_once()
        self.assertEqual(self.actions(), "-0+")
        callbacks = dict(call.args for call in keys.connect.call_args_list)
        press, release = callbacks["key-pressed"], callbacks["key-released"]
        focus = window.get_focus.return_value
        focus.is_ancestor.return_value = False  # search text
        for key in (43, 45, 48):
            self.assertFalse(press(keys, key, key, 0))
        focus.is_ancestor.side_effect = lambda parent: parent is bar
        for key, mods in ((61, 0), (48, 1), (45, 1), (43, 4), (45, 8), (48, 64)):
            self.assertFalse(press(keys, key, key, mods))
        for key, mods in ((43, 1), (48, 0), (45, 0), (43, 0)):
            self.assertTrue(press(keys, key, key, mods))
            self.assertTrue(press(keys, key, key, mods))  # repeat
            release(keys, key, key, mods)
        focus.is_ancestor.side_effect = lambda parent: parent is box
        self.assertTrue(press(keys, 48, 48, 0))
        window.is_active.return_value = False
        window.connect.call_args.args[1]()  # focus loss clears the held key
        self.assertFalse(press(keys, 48, 48, 0))
        window.is_active.return_value = True
        self.assertTrue(press(keys, 48, 48, 0))
        bar.is_sensitive.return_value = False  # pending destination
        self.assertFalse(press(keys, 45, 45, 0))
        self.assertEqual(self.actions(), "-0++0-+00")
        window.close.assert_not_called()


if __name__ == "__main__":
    unittest.main()
