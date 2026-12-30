"""Isolated CLI and camera mailbox checks. No system or GTK session needed."""
import io
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import vegas_places as places


def atlas_ids():
    src = Path(places.__file__).resolve().parents[1] / "src" / "atlaslive.blood"
    return set(map(int, re.findall(r"^const PLACE_\w+:i64=(\d+)", src.read_text(), re.M)))


class Destinations(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name)
        env = patch.dict(os.environ, XDG_RUNTIME_DIR=home.name)
        env.start()
        self.addCleanup(env.stop)

    def test_every_stop_has_a_unique_cli_target(self):
        names = [name.strip().casefold() for _, name, _ in places.STOPS]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual([r[0] for r in places.matches("Jean")], [51, 129])
        self.assertEqual([r[0] for r in places.matches("south of Jean")], [129])

    def test_shared_regional_ids(self):
        source = Path(places.__file__).resolve().parents[1] / "src" / "valleypan.blood"
        shared = {int(k) for k in re.findall(r"^\s*(\d+)=>ridge_pan\(", source.read_text(), re.M)}
        self.assertEqual({row[0] for row in places.STOPS if 41 <= row[0] < 101}, shared)

    def test_atlas_destinations(self):
        registered = atlas_ids()
        self.assertTrue(set(range(101, 140)) <= registered)
        self.assertEqual({row[0] for row in places.STOPS if row[0] >= 101}, registered)
        for query, code in (("LA Basin", 113), ("LAX", 115), ("Mount Wilson", 122)):
            self.assertEqual([r[0] for r in places.matches(query) if r[1] == query], [code])

    def test_terrain_stops_are_camera_only(self):
        src = Path(places.__file__).resolve().parents[1] / "src"
        atlas = (src / "atlaslive.blood").read_text()
        menu = (src / "macatlas.blood").read_text()
        terrain = [(137, "Coyote Creek · Sierra Nevada", "Terrain"),
                   (138, "Panamint Range", "Terrain"),
                   (139, "Little Maria Mountains", "Terrain")]
        self.assertEqual(places.matches("terrain"), terrain)
        ids = [row[0] for row in places.STOPS]
        self.assertEqual(ids[ids.index(135):ids.index(105) + 1], [135, 137, 138, 139, 105])
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"clock")

        def consume(request):
            packet = json.loads(request[0].read_bytes())
            self.assertEqual(set(packet), {"place", "monotonic_ms"})
            self.assertEqual(packet["place"], code)
            request[0].unlink()
            return True

        aliases = (("Sierra", "Coyote Creek", "Coyote Pass"),
                   ("Panamint", "Death Valley"), ("Little Maria", "Palen Pass", "Palen Pass area"))
        for row, names in zip(terrain, aliases):
            code, label, _ = row
            symbols = re.findall(rf"^const (PLACE_\w+):i64={code}$", atlas, re.M)
            self.assertEqual(len(symbols), 1)
            self.assertIn(f'c"{label}",MAC_ATLAS_MENU+{symbols[0]})', menu)
            for query in (label, *names):
                with self.subTest(query=query), patch.object(sys, "argv", ["picker", "--go", query]), \
                        patch.object(places, "accepted", side_effect=consume) as reader, \
                        patch.object(sys, "stdout", new_callable=io.StringIO) as output:
                    self.assertEqual(places.matches(query), [row])
                    self.assertEqual(places.main(), 0)
                    reader.assert_called_once()
                    self.assertEqual(output.getvalue().strip(), label)
                    self.assertEqual(list(self.root.iterdir()), [clock])
                    self.assertEqual(clock.read_bytes(), b"clock")

    def test_explicit_replays_share_mac_ids_without_overwriting_clock(self):
        menu = (Path(places.__file__).resolve().parents[1] / "src" / "macmenu.blood").read_text()
        self.assertEqual([row[0] for row in places.matches("replay")], [*range(201, 217), 1004])
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"clock")
        for number, name, _ in places.REPLAYS:
            self.assertEqual([row[0] for row in places.matches(name)], [number])
            self.assertRegex(menu, rf'mac_action\(dates,q,c"[^"]+",{number}\)')
            target, _, _ = places.publish(number)
            self.assertEqual(json.loads(target.read_text())["place"], number)
            self.assertEqual(clock.read_bytes(), b"clock")
            target.unlink()

    def test_lax_takeoff_is_explicit_and_separate_from_the_clock_and_weather(self):
        root = Path(places.__file__).resolve().parents[1] / "src"
        code, label, _ = places.LAX_TAKEOFF
        self.assertIn(f"const LAX_REPLAY_PLACE:i64={code}", (root / "laxreplay.blood").read_text())
        self.assertIn(f'c"{label}"', (root / "macatlas.blood").read_text())
        self.assertEqual([row[0] for row in places.matches("LAX")], [115, code])
        for query in ("24L", "LAX departure", "take off lax", label):
            self.assertEqual(places.matches(query), [places.LAX_TAKEOFF])
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"clock")

        def consume(request):
            self.assertEqual(json.loads(request[0].read_text())["place"], number)
            request[0].unlink()
            return True

        for query, number in (("LAX", 115), ("24L", code), (label, code)):
            with patch.object(sys, "argv", ["picker", "--go", query]), \
                    patch.object(places, "accepted", side_effect=consume), \
                    patch.object(sys, "stdout", new_callable=io.StringIO) as output:
                self.assertEqual(places.main(), 0)
                self.assertEqual(output.getvalue().strip(), "LAX" if number == 115 else label)
            self.assertEqual(list(self.root.iterdir()), [clock])
            self.assertEqual(clock.read_bytes(), b"clock")

    def test_local_replays_keep_the_browser_clock_and_camera(self):
        root = Path(places.__file__).resolve().parents[1]
        menus = (root / "src" / "vegassky.blood").read_text()
        web = (root / "web" / "view.js").read_text()
        # The first two markers retain the native camera. All fixed
        # destinations must keep their millisecond offsets across hosts.
        for code, name, _ in places.REPLAYS:
            if code <= 205:
                continue
            marker = re.search(
                rf"{code}=>VegasReplay\{{at:(\d+),place:true,(?:outer:true,)?x: ?(-?\d+),y: ?(-?\d+)\}}",
                menus)
            self.assertIsNotNone(marker, name)
            self.assertIn("#view=" + ",".join(marker.groups()) + ",wx", web, name)

    def test_ids_and_filter(self):
        ids = set(range(10, 13)) | set(range(14, 20)) | set(range(22, 41)) | set(range(41, 66)) | atlas_ids()
        self.assertEqual({row[0] for row in places.STOPS}, ids)
        self.assertEqual(len(places.STOPS), len(ids))
        self.assertEqual([r[0] for r in places.matches("MEAD lake")], [50, 48, 49, 47, 58])
        self.assertEqual([r[0] for r in places.matches("Hemenway")], [50, 57])
        self.assertEqual([r[0] for r in places.matches("speedway")], [55])
        self.assertEqual([r[0] for r in places.matches("215")], [52])
        self.assertEqual(places.matches("calico rock")[0][0], 41)
        for name, key in (("Highlands Gardens", 59), ("Racetrack", 60), ("Vista Park", 61), ("Anthem Highlands", 62)):
            self.assertEqual([r[0] for r in places.matches(name)], [key])
        self.assertFalse(places.matches("unknown"))
        with self.assertRaises(ValueError):
            places.publish(20)

    def test_resort_selectors(self):
        root = Path(places.__file__).resolve().parents[1]
        mac = (root / "src/macmenu.blood").read_text()
        js = (root / "web/view.js").read_text()
        for code, name, area, layer, previous in (
            (34, "Circa", "West Fremont", 2, 15),
            (38, "Four Queens", "Fremont Street", 2, 34),
            (40, "Golden Nugget", "Carson Tower", 2, 38),
            (39, "El Cortez", "Fremont East", 2, 40),
            (36, "Gold Coast", "Flamingo", 2, 39),
            (37, "The Orleans", "Tropicana", 3, 36),
            (35, "Red Rock Resort Spa", "Summerlin", 5, 29),
        ):
            label = f"{name} - {area}"
            self.assertEqual(places.matches(f"{area} {name}"), [(code, name, area)])
            self.assertEqual(places.matches(name)[0][0], code)
            ids = [row[0] for row in places.STOPS]
            self.assertEqual(ids[ids.index(previous) + 1], code)
            self.assertEqual(mac.count(f'c"{label}",{code})'), 1)
            self.assertEqual(js.count(f"[{code}, '{label}', {layer}]"), 1)
        self.assertEqual([r[0] for r in places.matches("red rock")], [35, 41, 42, 43, 44])

    def test_small_fremont_landmarks_find_the_nearest_existing_view(self):
        for name, key in (("California Hotel", 34), ("Gold Spike", 15), ("GoldSpike", 15)):
            self.assertEqual(places.matches(name)[0][0], key)
        self.assertEqual(places.matches("gold coast")[0][0], 36)
        self.assertEqual(places.matches("golden gate")[0][0], 34)

    def test_resort_shortcuts(self):
        for query, key in (("Circa downtown", 34), ("RedRock", 35), ("red rock casino", 35),
                           ("goldcoast", 36), ("new orleans", 37), ("4 queens", 38),
                           ("fourqueens", 38), ("ElCortez", 39), ("goldennugget", 40)):
            self.assertEqual([row[0] for row in places.matches(query)], [key])
        self.assertEqual([row[0] for row in places.matches("downtown casino")], [34, 38, 40, 39])

    def test_short_resort_names_keep_longer_destinations(self):
        for query, key in (("downtown", 15), ("Fremont", 15), ("Fremont Street", 15),
                           ("Red   ROCK", 35), ("Downtown Los Angeles", 102)):
            results = places.matches(query)
            self.assertEqual(results[0][0], key)
            self.assertEqual([r[0] for r in results if places.exact_match(r, query)], [key])
        for query, key in (("plaza", 34), ("golden gate", 34), ("ice box", 44)):
            self.assertEqual([r[0] for r in places.matches(query)], [key])

    def test_silverado_ranch_park(self):
        park = (33, "Silverado Ranch Park", "South valley")
        for query in ("Silverado", "ranch park", "PARK south silverado"):
            self.assertEqual(places.matches(query), [park])
        self.assertEqual(places.matches("Silverton"), [(18, "Silverton", "South valley")])
        self.assertEqual(places.matches("South Point"), [(19, "South Point", "South valley")])
        request, inode, _ = places.publish(park[0])
        self.assertEqual(json.loads(request.read_text())["place"], 33)
        self.assertEqual(list(self.root.iterdir()), [request])
        # Without the required city maps the reader leaves the request untouched.
        with self.assertRaisesRegex(OSError, "required map files"):
            places.accepted((request, inode, time.monotonic() - 1))
        self.assertFalse(request.exists())

    def test_release_picker_lists_the_park_and_dispatches_its_own_id(self):
        # Releases install the picker outside the source tree. List without GTK
        # or a desktop session, using the launcher's isolated interpreter mode.
        picker = self.root / "vegas_places.py"
        picker.write_bytes(Path(places.__file__).read_bytes())
        listing = subprocess.check_output([sys.executable, "-IB", picker, "--list"],
                                          cwd=self.root, env={}, text=True, timeout=5)
        self.assertEqual(listing.splitlines(), [f"{name} · {area}" for _, name, area in places.CHOICES])
        self.assertEqual(listing.splitlines().count("Silverado Ranch Park · South valley"), 1)

        # Simulate consumption in the private test directory only.
        def consume(request):
            path = request[0]
            self.assertEqual(path, self.root / "vegas-ascii.place")
            self.assertEqual(json.loads(path.read_text())["place"], 33)
            path.unlink()
            return True

        with patch.object(sys, "argv", [str(picker), "--go", "Silverado"]), \
                patch.object(places, "accepted", side_effect=consume) as reader, \
                patch.object(sys, "stdout", new_callable=io.StringIO) as output:
            self.assertEqual(places.main(), 0)
            reader.assert_called_once()
            self.assertEqual(output.getvalue(), "Silverado Ranch Park\n")
        self.assertEqual(list(self.root.iterdir()), [picker])

    def test_park_is_a_shared_valley_destination(self):
        root = Path(places.__file__).resolve().parents[1]
        blood = (root / "src/places.blood").read_text()
        mac = (root / "src/macmenu.blood").read_text()
        js = (root / "web/view.js").read_text()
        self.assertIn("33=>valley_pan(6840,4402)", blood)
        self.assertEqual(mac.count('mac_action(menu,q,c"Silverado Ranch Park",33)'), 1)
        self.assertIn("[33, 'Silverado Ranch Park', 3]", js)
        self.assertEqual(js.count("Silverado Ranch Park"), 1)

    def test_road_stop_search(self):
        for query, code in (("Sloan", 63), ("bend I15", 63), ("Las Vegas Boulevard", 64),
                            ("BLVD I-15", 64), ("Apex", 65), ("Garnet", 65), ("US93", 65),
                            ("US-93 interstate 15", 65)):
            self.assertEqual([r[0] for r in places.matches(query)], [code])
        for query in ("I-15", "i15", "interstate 15"):
            self.assertEqual([r[0] for r in places.matches(query)], [*range(129, 136), 63, 64, 65])
        self.assertEqual(places.matches("")[0][0], 10)

    def test_road_stop_hosts_and_regional_links(self):
        root = Path(places.__file__).resolve().parents[1]
        html = (root / "web/index.html").read_text()
        js = (root / "web/view.js").read_text()
        mac = (root / "src/macmenu.blood").read_text()
        pan = (root / "src/valleypan.blood").read_text()
        self.assertIn('src="./view.js"', html)
        self.assertIn('<select id="place"', html)
        self.assertIn('<dialog id="region"', html)
        self.assertIn("if (region && maxLayer >= 6) addRegionStops()", js)
        group = js.split("function addRegionStops()", 1)[1].split("place.append(group)", 1)[0]
        self.assertIn("destinations.push([code, name, 6])", group)
        self.assertIn("navigate(chosen[0], chosen[2])", js)
        self.assertIn("if (layer >= required) send(5, code)", js)
        self.assertIn("['ArrowRight', 101]", js)
        pattern = re.search(r"const pattern = region \? /([^/]+)/", js).group(1)
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"\x11\x04")
        for code, label, x, y in (
            (63, "Sloan Bend · I-15", 11244, 11580),
            (64, "I-15 & Las Vegas Boulevard", 11837, 14084),
            (65, "Apex/Garnet · I-15 & US 93", -1283, -21156),
        ):
            with self.subTest(code=code):
                self.assertEqual([name for i, name, _ in places.STOPS if i == code], [label])
                self.assertIn(f'mac_action(places,q,c"{label}",{code})', mac)
                self.assertIn(f"{code}=>ridge_pan({x},{y})", pan)
                self.assertEqual(group.count(f"[{code}, '{label}']"), 1)
                self.assertEqual(len(re.findall(rf"\[{code},\s*'", js)), 1)
                request = places.publish(code)
                self.assertEqual(json.loads(request[0].read_text())["place"], code)
                self.assertEqual(clock.read_bytes(), b"\x11\x04")
                request[0].unlink()
                link = f"#view=1798479000000,{x},{y}"
                self.assertEqual(re.fullmatch(pattern, link).groups(), ("1798479000000", str(x), str(y)))

    def test_single_command_is_private_and_does_not_touch_the_clock(self):
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"\x11\x04")
        request = places.publish(50)
        file, inode, deadline = request
        self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        self.assertLessEqual(file.stat().st_size, 96)
        self.assertEqual(json.loads(file.read_text())["place"], 50)
        self.assertFalse(places.accepted(request))
        with self.assertRaises(OSError):
            places.publish(19)
        self.assertEqual(file.stat().st_ino, inode)
        file.unlink()
        self.assertTrue(places.accepted(request))
        self.assertEqual(clock.read_bytes(), b"\x11\x04")
        self.assertEqual(list(self.root.iterdir()), [clock])

    def test_lax_keeps_the_legacy_packet_and_reports_unconfirmed_selection(self):
        clock = self.root / "vegas-ascii.clock"
        clock.write_bytes(b"clock")
        request = places.publish(115)
        path, inode, _ = request
        packet = json.loads(path.read_bytes())
        self.assertEqual(set(packet), {"place", "monotonic_ms"})
        self.assertEqual(packet["place"], 115)
        self.assertFalse(places.confirmed(request, 115))
        with self.assertRaisesRegex(TimeoutError, r"LAX .*earth\.bin.*la-basin\.bin.*la-regional-roads\.bin"):
            places.confirmed((path, inode, time.monotonic() - 1), 115)
        self.assertEqual(list(self.root.iterdir()), [clock])
        self.assertEqual(clock.read_bytes(), b"clock")

        # An earlier reader still acknowledges by removing this exact request.
        retry = places.publish(115)
        retry[0].unlink()
        self.assertTrue(places.confirmed(retry, 115))
        self.assertEqual(list(self.root.iterdir()), [clock])

    def test_unconfirmed_cli_jump_never_prints_success(self):
        for query, hint in (("LAX", "la-basin.bin"), ("24L", "la-regional-roads.bin"),
                            ("Earth", "earth.bin"),
                            ("Sierra", "earth.bin and mojave.bin"),
                            ("Panamint", "earth.bin and mojave.bin"),
                            ("Palen Pass", "earth.bin and mojave.bin"),
                            ("Barcelona", "barcelona.bin"), ("Cajon Pass", "corridor.bin"),
                            ("Replay Airport dust", "weather archive")):
            with self.subTest(query=query), patch.object(sys, "argv", ["picker", "--go", query]), \
                    patch.object(places.time, "monotonic", side_effect=[100, 104]), \
                    patch.object(sys, "stdout", new_callable=io.StringIO) as out, \
                    patch.object(sys, "stderr", new_callable=io.StringIO) as err:
                with self.assertRaises(SystemExit) as failure:
                    places.main()
                self.assertNotEqual(failure.exception.code, 0)
                self.assertEqual(out.getvalue(), "")
                self.assertIn(hint, err.getvalue())
                self.assertIn("Restart", err.getvalue())
                self.assertFalse(list(self.root.iterdir()))

    def test_stale_or_replaced_request(self):
        old = places.publish(49)
        os.utime(old[0], (time.time()-10, time.time()-10))
        current = places.publish(48)
        with self.assertRaises(OSError):
            places.accepted(old)
        self.assertTrue(current[0].exists())
        with self.assertRaises(OSError):
            places.accepted((current[0], current[1], time.monotonic()-1))
        self.assertFalse(current[0].exists())

    def test_refuse_symlinks_and_shared_directories(self):
        target = self.root / "vegas-ascii.place"
        target.symlink_to(self.root / "other")
        with self.assertRaises(OSError):
            places.publish(51)
        self.assertTrue(target.is_symlink())
        self.root.chmod(0o755)
        with self.assertRaises(OSError):
            places.publish(10)


if __name__ == "__main__":
    unittest.main()
