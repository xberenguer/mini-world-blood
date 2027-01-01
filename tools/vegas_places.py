#!/usr/bin/env python3
"""Visit a place or zoom the camera on a running Live Vegas Linux desktop."""
import argparse
import json
import os
from pathlib import Path
import runpy
import stat
import tempfile
import time


# IDs are shared with the desktop menu. Positions live in Blood.
STOPS = (
    (10, "Central Strip", "Las Vegas"),
    (101, "Earth", "World"),
    (136, "Barcelona", "World"),
    (102, "Downtown Los Angeles", "Los Angeles"),
    (103, "Echo Park", "Los Angeles"),
    (104, "Angels Flight", "Los Angeles"),
    (106, "Grand Park", "Los Angeles"),
    (107, "Union Station", "Los Angeles"),
    (108, "Broadway", "Los Angeles"),
    (109, "Financial District", "Los Angeles"),
    (110, "South Park", "Los Angeles"),
    (111, "USC", "Los Angeles"),
    (112, "Exposition Park", "Los Angeles"),
    (113, "LA Basin", "Los Angeles"),
    (114, "Greater Los Angeles", "Los Angeles"),
    (115, "LAX", "Los Angeles"),
    (116, "Santa Monica", "Los Angeles"),
    (117, "Port of Los Angeles", "Los Angeles"),
    (118, "Long Beach", "Los Angeles"),
    (119, "Hollywood Hills", "Los Angeles"),
    (120, "Pasadena", "Los Angeles"),
    (121, "San Fernando Valley", "Los Angeles"),
    (122, "Mount Wilson", "Los Angeles"),
    (123, "Anaheim", "Los Angeles"),
    (124, "West of Downtown", "Los Angeles"),
    (125, "West LA interchange", "Los Angeles"),
    (126, "LA Live", "Los Angeles"),
    (127, "Los Angeles Memorial Coliseum", "Los Angeles"),
    (128, "SR 60 at Wilcox Avenue", "Los Angeles"),
    (129, "I-15 south of Jean", "I-15"),
    (130, "Primm Boulevard", "I-15"),
    (131, "Mountain Pass inspection station", "I-15"),
    (132, "Baker", "I-15"),
    (133, "Barstow", "I-15"),
    (134, "Victorville", "I-15"),
    (135, "Cajon Pass", "I-15"),
    (137, "Coyote Creek · Sierra Nevada", "Terrain"),
    (138, "Panamint Range", "Terrain"),
    (139, "Little Maria Mountains", "Terrain"),
    (105, "Last Vegas view", "Las Vegas"),
    (50, "Hemenway Harbor", "Lake Mead"),
    (48, "Callville Bay", "Lake Mead"),
    (49, "Boulder Beach", "Lake Mead"),
    (47, "Las Vegas Bay Overlook", "Lake Mead"),
    (59, "Highlands Gardens Park", "North valley"),
    (60, "Warm Springs & Racetrack", "Henderson"),
    (61, "McCullough Vista Park", "Henderson"),
    (62, "Bicentennial & Anthem Highlands", "Henderson"),
    (58, "Boulder Basin", "Lake Mead"),
    (57, "Hemenway Valley Park", "Boulder City"),
    (56, "Railroad Pass", "Henderson"),
    (55, "Las Vegas Motor Speedway", "North valley"),
    (54, "Gilcrease Orchard", "North valley"),
    (53, "Alexander & Hualapai", "West valley"),
    (52, "Cliff Shadows · 215", "West valley"),
    (41, "Calico Hills", "Red Rock"),
    (42, "Sandstone Quarry", "Red Rock"),
    (43, "High Point", "Red Rock"),
    (44, "Ice Box Canyon", "Red Rock"),
    (45, "Charleston Peak", "Spring Mountains"),
    (46, "Potosi Mountain", "Spring Mountains"),
    (51, "Jean", "South valley"),
    (14, "North Strip & The STRAT", "Las Vegas"),
    (22, "Fontainebleau & Oasis", "Las Vegas"),
    (15, "Downtown & Fremont Street", "Las Vegas"),
    (34, "Circa", "West Fremont"),
    (38, "Four Queens", "Fremont Street"),
    (40, "Golden Nugget", "Carson Tower"),
    (39, "El Cortez", "Fremont East"),
    (36, "Gold Coast", "Flamingo"),
    (37, "The Orleans", "Tropicana"),
    (11, "Tropicana & Ballpark", "Las Vegas"),
    (25, "Allegiant Stadium", "Las Vegas"),
    (24, "UNLV · Thomas & Mack", "Las Vegas"),
    (12, "Harry Reid Airport", "Las Vegas"),
    (16, "Town Square", "South valley"),
    (17, "Sunset Park", "South valley"),
    (18, "Silverton", "South valley"),
    (19, "South Point", "South valley"),
    (33, "Silverado Ranch Park", "South valley"),
    (23, "Ethel M Cactus Garden", "Henderson"),
    (31, "St John the Baptist", "El Camino"),
    (26, "North Las Vegas Airport", "West valley"),
    (27, "Springs Preserve", "West valley"),
    (28, "Lake Sahara", "West valley"),
    (32, "Spanish Trail", "West valley"),
    (29, "Las Vegas Ballpark", "Summerlin"),
    (35, "Red Rock Resort Spa", "Summerlin"),
    (30, "Desert Shores", "West valley"),
    (63, "Sloan Bend · I-15", "South valley"),
    (64, "I-15 & Las Vegas Boulevard", "South valley"),
    (65, "Apex/Garnet · I-15 & US 93", "North valley"),
)


# These explicit choices also set the clock. Only the running projector
# can acknowledge one, after checking the local release and required maps.
REPLAYS = (
    (201, "Replay rain here", "Feb 5, 2024"),
    (202, "Replay clear here", "Feb 12, 2024"),
    (203, "Replay Bellagio wind hold", "Dec 31, 2021"),
    (204, "Replay Flamingo Wash low", "Feb 3, 2024"),
    (205, "Replay Flamingo Wash peak", "Feb 5, 2024"),
    (206, "Replay Airport dust", "Feb 21, 2023"),
    (207, "Replay Airport visibility improves", "Feb 22, 2023"),
    (208, "Replay Airport ramp queue", "Feb 5, 2024"),
    (209, "Replay Aviators rainout", "Sep 1, 2023"),
    (210, "Replay Aviators change sides", "Sep 2, 2023"),
    (211, "Replay Between games", "Sep 2, 2023"),
    (212, "Replay First Friday postponed", "Sep 1, 2023"),
    (213, "Replay Art Square food trucks", "Sep 8, 2023"),
    (214, "Replay Alexander Road closure", "Sep 2, 2023"),
    (215, "Replay Kyle Canyon water pickup", "Sep 7, 2023"),
    (216, "Replay Kyle Canyon departure", "Sep 9, 2023"),
)

# The airport replay runs from its local simulation, even offline. Keep
# its ID outside both the weather markers and ordinary camera stops.
LAX_TAKEOFF = (1004, "Replay LAX takeoff · 24L", "Los Angeles")
CHOICES = STOPS + REPLAYS + (LAX_TAKEOFF,)

SEARCH_ALIASES = {
    LAX_TAKEOFF[0]: "runway departure take off",
    15: "gold spike goldspike",
    34: "downtown casino plaza golden gate california hotel",
    35: "redrock casino",
    36: "goldcoast casino",
    37: "new orleans casino",
    38: "downtown fourqueens 4queens casino",
    39: "downtown elcortez casino",
    40: "downtown goldennugget casino",
    63: "i15 interstate 15",
    64: "i15 interstate 15 las vegas blvd",
    65: "i15 interstate 15 us93 us-93 apex garnet",
    137: "coyote pass",
    138: "death valley",
    139: "palen pass area",
    **{k: "i15 interstate 15" for k, _, region in STOPS if region == "I-15"},
}


# Keep the other matches in the list. Use the same first choice on Enter
# and with --go, even for names shared by a city, a resort and a region.
SHORT_NAMES = {"downtown": 15, "fremont": 15, "fremont street": 15, "red rock": 35}


def exact_match(row, text):
    query = " ".join(text.casefold().split())
    return row[1].casefold() == query or SHORT_NAMES.get(query) == row[0]


def matches(text):
    words = text.casefold().split()
    results = [row for row in CHOICES
            if all(w in (" ".join(row[1:]).casefold() + " " + SEARCH_ALIASES.get(row[0], ""))
                   for w in words)]
    # Keep the original town shortcut first when a highway stop also matches.
    return sorted(results, key=lambda row: not exact_match(row, text))


def publish(code):
    """Send one short-lived, owner-only choice through the camera mailbox."""
    root = Path(os.environ.get("XDG_RUNTIME_DIR", ""))
    if not root.is_absolute():
        raise OSError("Open Vegas Places in your desktop session.")
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise OSError("This session needs a private runtime directory.")
    if code not in {row[0] for row in CHOICES}:
        raise ValueError("Unknown camera")
    target = root / "vegas-ascii.place"
    with tempfile.TemporaryDirectory(dir=root, prefix=".vegas-place-") as work:
        outgoing = Path(work) / "request"
        with outgoing.open("x") as f:
            os.fchmod(f.fileno(), 0o600)
            json.dump({"place": code, "monotonic_ms": time.monotonic_ns() // 1_000_000}, f)
            inode = os.fstat(f.fileno()).st_ino
        try:
            os.link(outgoing, target)
        except FileExistsError:
            old = target.lstat()
            if not stat.S_ISREG(old.st_mode) or old.st_uid != os.getuid():
                raise OSError("The camera request file is unavailable.") from None
            if time.time() - old.st_mtime < 3:
                raise OSError("Another jump is in progress.") from None
            if old.st_size > 96 or not target.read_bytes().startswith(b'{"place": '):
                raise OSError("The camera request file is in use.") from None
            os.replace(outgoing, target)
    return target, inode, time.monotonic() + 3.1


def accepted(request):
    path, inode, deadline = request
    try:
        current = path.lstat()
    except FileNotFoundError:
        return True
    if current.st_ino != inode:
        raise OSError("A newer camera selection replaced this one.")
    if time.monotonic() < deadline:
        return False
    path.unlink(missing_ok=True)
    raise TimeoutError("Open the updated wallpaper with the required map files.")


def confirmed(request, code):
    """A timeout can also mean the projector was stopped or holding a gesture."""
    try:
        return accepted(request)
    except TimeoutError:
        name, region = next((name, region) for number, name, region in CHOICES
                            if number == code)
        if region == "Los Angeles":
            files = ("earth.bin and the Los Angeles maps. For the wider region, including LAX, "
                     "check la-basin.bin and la-regional-roads.bin")
        elif region == "I-15":
            files = "earth.bin, the LA survey, corridor.bin and the matching I-15 maps"
        elif region == "Terrain":
            raise TimeoutError(f"{name} was not confirmed. Check earth.bin and mojave.bin. "
                               "Restart the updated wallpaper and retry. Finer terrain layers are optional.") from None
        elif code == 136:
            files = "earth.bin and barcelona.bin"
        elif code == 101:
            files = "earth.bin"
        elif code >= 201:
            files = "the map and the weather archive for that date"
        else:
            raise
        raise TimeoutError(f"{name} was not confirmed. Check {files}. "
                           "Restart the updated wallpaper with the regional maps and retry.") from None


def zoom_controls(Gtk, Gdk, window, keys, bar, box, report):
    # Load the adjacent helper once, including under python3 -I. Each
    # click then appends directly, without a child process or a new window.
    helper = Path(__file__).resolve().with_name("vegas_zoom.py")
    try:
        send = runpy.run_path(str(helper))["publish"]
    except FileNotFoundError:
        # A picker copied on its own can still handle named destinations.
        bar.set_visible(False)
        return
    labels = {"-": "Zoom Out", "0": "Reset to 1×", "+": "Zoom In"}

    def zoom(button, action):
        if not bar.is_sensitive():
            return
        if button:
            button.grab_focus()
        try:
            send(os.environ.get("XDG_RUNTIME_DIR", ""), action)
        except (OSError, ValueError):
            report("Could not queue zoom. Check the desktop session and try again.", True)
            return
        report(f"{labels[action]} requested  ·  − / 0 / + to zoom  ·  Esc to close")

    for action, text in (("-", "−"), ("0", "1×"), ("+", "+")):
        button = Gtk.Button(label=text)
        button.add_css_class("zoom")
        button.set_tooltip_text(f"{labels[action]} ({action})")
        button.update_property([Gtk.AccessibleProperty.LABEL], [labels[action]])
        button.connect("clicked", zoom, action)
        bar.append(button)

    pressed = set()
    actions = {Gdk.KEY_minus: "-", Gdk.KEY_0: "0", Gdk.KEY_plus: "+"}

    def press(_, value, code, modifiers):
        # The search entry contains its own text widget. Accept key events
        # only inside the controls or results, including their descendants.
        focus = window.get_focus()
        if not window.is_active() or not bar.is_sensitive() or not focus or not (
                focus == box or focus.is_ancestor(box) or focus.is_ancestor(bar)):
            return False
        if code in pressed:
            return True
        action = actions.get(value)
        mods = modifiers & Gtk.accelerator_get_default_mod_mask()
        # On US keyboards Shift is needed to type the plus character.
        if not action or (mods and not (action == "+" and mods == Gdk.ModifierType.SHIFT_MASK)):
            return False
        pressed.add(code)
        zoom(None, action)
        return True

    keys.connect("key-pressed", press)
    keys.connect("key-released", lambda _, value, code, mods: pressed.discard(code))
    window.connect("notify::is-active", lambda *_: pressed.clear())


# VFS1 is one private snapshot for the displayed view. Native resolves
# source and eligibility. No provider text, identifiers or paths cross over.
FEED_NAME = "vegas-ascii.feeds"
FEED_BYTES = 96
FEED_TTL = 5000
# Match AIR_REPORT_END and AIR_POOL_MS in flights.blood.
_AIR_EXPIRES = 19600
_AIR_POOL = _AIR_EXPIRES + 800 + 2000

# Codes 0..2 are shared. Each subsequent entry is a closed label, maximum
# age in ms (inclusive) and whether the field is a spatial/model estimate.
_PENDING = (("Unavailable", None, False), ("Waiting", None, False), ("Stale", None, False))
_PLANES = _PENDING + (("ADS-B", _AIR_EXPIRES, False), ("MODELED · ADS-B outage", None, False),
                      ("Airport model", None, False))
_WEATHER = _PENDING + (("METAR", 5400000, False), ("Stations", 5400000, True),
                       ("MRMS radar", 600000, True), ("Stations + radar", 600000, True),
                       ("Modeled", None, False))
_SKY = _PENDING + (("METAR", 5400000, False), ("GOES", 1200000, False),
                   ("GFS", 3599999, True), ("GOES + GFS", 1200000, True),
                   ("GOES", 1200000, True))


def _age(ms):
    if ms < 0:
        return ""
    for unit, size in (("d", 86400000), ("h", 3600000), ("min", 60000), ("s", 1000)):
        if ms >= size:
            return f"{ms // size} {unit}"
    return "<1 s"


class _OutageRows(tuple):
    """Manual, single-check permission from a recent native Linux heartbeat."""


def feed_rows(raw, now_ms, *, file_age_ms=0):
    """VFS1 stays generic. VFS2 appends provider and a one-check gate."""
    if len(raw) > FEED_BYTES:
        return None
    tag, *fields = raw.removesuffix(b"\n").split(b" ")
    expected = {b"VFS1": 9, b"VFS2": 11}.get(tag)
    if len(fields) != expected or any(
            f != b"-1" and (not f.isdigit() or (len(f) > 1 and f.startswith(b"0")))
            for f in fields):
        return None
    tick, replay, air, aa, weather, wa, sky, sa, cover, *origin = map(int, fields)
    # The native host confirms a failed refresh with a still-usable
    # primary packet. Give this VFS2-only state the same hard expiry.
    held = tag == b"VFS2" and air == 6
    if held:
        air = 3
    if origin and (origin not in ([1, 0], [1, 1]) or replay or not 1 <= air <= 4
                   or (origin[1] and air != 4) or (air == 3 and aa < 0)):
        return None
    # A native outage cannot precede the end of the regional pool.
    # Check the age at publication, before any time spent in the picker.
    if origin and air == 4 and 0 <= aa < _AIR_POOL:
        return None
    if not 0 < tick <= now_ms or tick > 2**63 - 1 or replay not in (0, 1):
        return None
    elapsed = max(now_ms - tick, file_age_ms)
    if elapsed > FEED_TTL:
        return None
    if replay and air not in (0, 5):
        return None
    # Unknown cover survives as unknown. Only a valid zero may show clear.
    maximum = -1 if sky < 3 else 8 if sky == 3 else 100
    if not -1 <= cover <= maximum:
        return None
    rows = []
    for table, code, age in ((_PLANES, air, aa), (_WEATHER, weather, wa), (_SKY, sky, sa)):
        if not 0 <= code < len(table) or not -1 <= age <= 2147483647:
            return None
        if (code < 2 or (table is _PLANES and code == 5) or
                (table is _WEATHER and code == 7)) and age != -1:
            return None
        # Never advance an archive sample against the host wall clock.
        if age >= 0 and not replay:
            age += elapsed
        name, limit, estimate = table[code]
        if limit is not None and age > limit:
            name += " · stale replay" if replay else " · stale"
        elif limit is not None:
            if estimate:
                name += " · replay estimate" if replay else " · estimate"
            else:
                name += " · replay" if replay else " · live"
            if table is _SKY and cover >= 0:
                unit = "/8" if sky == 3 else "% nearby" if sky == 4 else "%"
                name += f" · {cover}{unit}"
        elif replay and code:
            name += " · replay"
        if table is _PLANES and code in (1, 2):
            name = "ADS-B · " + name.lower()
        if table is _PLANES and origin:
            if code == 4:
                name = "MODELED · adsb.fi outage"
            elif code == 3 and age <= limit:
                name = "adsb.fi · held report" if held else "adsb.fi · live reports"
            else:
                name = name.replace("ADS-B", "adsb.fi")
        when = _age(age)
        if when and table is _PLANES and code == 4:
            when = f"Report {when} old"
        elif when:
            when += " old"
        rows.append((name, when))
    if origin == [1, 1] and elapsed <= 2000:
        return _OutageRows(rows)
    return tuple(rows)


def read_feeds():
    """Read once from the same private directory as zoom, without consuming a command."""
    root = os.environ.get("XDG_RUNTIME_DIR", "").rstrip("/")
    if not root.startswith("/"):
        return None
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    try:
        directory = os.open(root, flags | os.O_DIRECTORY)
        try:
            parent = os.fstat(directory)
            if parent.st_uid != os.getuid() or parent.st_mode & 0o077:
                return None
            fd = os.open(FEED_NAME, flags, dir_fd=directory)
            try:
                info = os.fstat(fd)
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
                        info.st_uid != os.getuid() or info.st_mode & 0o077 or
                        not 0 < info.st_size <= FEED_BYTES):
                    return None
                raw = os.read(fd, FEED_BYTES + 1)
            finally:
                os.close(fd)
        finally:
            os.close(directory)
        # CLOCK_MONOTONIC stops during suspend. Also reject old inodes on wake.
        # A short suspend can expire a report before the mailbox expires.
        # Use the longer interval. File time can never extend a permission.
        wall_ns = time.time_ns() - info.st_mtime_ns
        if len(raw) == info.st_size and 0 <= wall_ns <= FEED_TTL * 1000000:
            return feed_rows(raw, time.monotonic_ns() // 1000000,
                             file_age_ms=(wall_ns + 999999) // 1000000)
    except OSError:
        pass
    return None


def _air_label(result, now):
    if result is not None:
        text, until, stamp = result
        if stamp and 0 <= now - stamp <= _AIR_EXPIRES:
            return f"adsb.lol · {text} · packet {_age(now - stamp)} old", False
        if until > now:
            seconds = (until - now + 999) // 1000
            left = f"{seconds} s" if seconds <= 600 else f"{(seconds + 59) // 60} min"
            return f"adsb.lol · {text if not stamp else 'Check again'} · {left} left", False
        if not until:
            return "adsb.lol · Check unavailable", False
    return "Check adsb.lol once · Las Vegas · 14 NM", True


def _air_action(Gtk, GLib, group):
    """Created lazily for an opted-in release. Refresh itself never sends a request."""
    import threading
    helper = Path(__file__).resolve().with_name("vegas_air.py")
    if not helper.is_file():
        return None
    button = Gtk.Button()
    button.add_css_class("air-check")
    button.set_tooltip_text("Ask adsb.lol for a count of likely civil positions under ODbL 1.0. "
                           "Sends your IP and a fixed Vegas circle. Planes stay modeled.")
    group.attach(button, 0, 3, 3, 1)
    active = threading.Event()
    result = None
    pending = False

    def refresh(show):
        nonlocal active, result
        if not show:
            if active.is_set():
                active.clear()  # Revocation is final even if the picker reopens.
                active = threading.Event()
            # Recovery and replay revoke counts. A known retry deadline
            # still belongs to this picker if the outage later resumes.
            result = ("Budget paused", result[1], 0) if result and result[1] else None
            button.set_visible(False)
            return
        active.set()
        now = time.time_ns() // 1000000
        if result and result[2] and not 0 <= now - result[2] <= _AIR_EXPIRES:
            result = ("Check again", result[1], 0)
        text, ready = _air_label(result, now)
        button.set_label("Checking adsb.lol…" if pending else text)
        button.set_sensitive(ready and not pending)
        button.set_visible(True)

    def complete(token, value):
        nonlocal pending, result
        pending = False
        if token.is_set():
            result = value
            refresh(isinstance(read_feeds(), _OutageRows))
        elif value[1]:
            # A revoked request can still have spent a slot.
            result = ("Budget paused", value[1], 0)
        return False

    def work(token):
        def allowed():
            return token.is_set() and isinstance(read_feeds(), _OutageRows)
        try:
            value = runpy.run_path(str(helper))["snapshot"](allowed)
        except Exception:
            value = ("Check unavailable", 0, 0)
        GLib.idle_add(complete, token, value)

    def click(*_):
        nonlocal pending
        if (pending or not active.is_set() or not _air_label(result, time.time_ns() // 1000000)[1]
                or not isinstance(read_feeds(), _OutageRows)):
            return
        pending = True
        refresh(True)
        try:
            threading.Thread(target=work, args=(active,), daemon=True).start()
        except RuntimeError:
            complete(active, ("Check unavailable", 0, 0))

    button.connect("clicked", click)
    return refresh


def feed_group(Gtk, GLib, window, body):
    """Passive feed labels plus a separate manual action during confirmed outages."""
    group = Gtk.Grid(column_spacing=10, row_spacing=2, visible=False)
    group.add_css_class("feeds")
    body.append(group)
    cells = []
    for row, title in enumerate(("Planes", "Weather", "Sky cover")):
        key = Gtk.Label(label=title, xalign=0)
        detail = Gtk.Label(xalign=0, hexpand=True)
        age = Gtk.Label(xalign=1)
        detail.add_css_class("reading")
        if row == 0:
            detail.set_tooltip_text("Age is for the last report. Held means a refresh failed "
                                    "while that report was still usable. MODELED uses the airport schedule.")
        for col, label in enumerate((key, detail, age)):
            group.attach(label, col, row, 1, 1)
        cells.append((detail, age))

    timer = None
    previous = None
    action = None

    def refresh():
        nonlocal previous, action
        rows = read_feeds()
        show = isinstance(rows, _OutageRows)
        if show and action is None:
            action = _air_action(Gtk, GLib, group)
        if action is not None:
            action(show)
        if rows is None:
            if previous is None:
                return True  # Older projectors keep the original picker.
            rows = (("Unavailable", ""),) * 3
        if rows != previous:
            for pair, values in zip(cells, rows):
                for label, text in zip(pair, values):
                    if label.get_label() != text:
                        label.set_label(text)
            if previous is None:
                group.set_visible(True)
            previous = rows
        return True

    def start(*_):
        nonlocal timer
        if timer is None:
            refresh()
            timer = GLib.timeout_add_seconds(1, refresh)

    def stop(*_):
        nonlocal timer
        if action is not None:
            action(False)
        if timer is not None:
            GLib.source_remove(timer)
            timer = None

    window.connect("map", start)
    window.connect("unmap", stop)


def picker():
    import gi
    gi.require_version("Gdk", "4.0")
    gi.require_version("Gtk", "4.0")
    from gi.repository import Gdk, Gio, GLib, Gtk

    def launch(app):
        if app.get_active_window():
            app.get_active_window().present()
            return
        window = Gtk.ApplicationWindow(application=app, title="Vegas Places")
        window.set_default_size(470, 521)
        window.set_resizable(False)
        window.add_css_class("vegas")
        style = Gtk.CssProvider()
        style.load_from_data(b"""
        window.vegas, .vegas headerbar { background: #171b21; color: #f4f6fa; }
        .vegas headerbar { box-shadow: none; border: none; padding: 4px 9px; }
        .vegas headerbar windowcontrols button { color: #bbcad7; }
        .vegas .heading { font-size: 17px; font-weight: 650; }
        .vegas .tint { color: #8acaff; }
        .vegas .muted { color: #9baec0; font-size: 13px; }
        .vegas .query { background: #242b35; color: #fff; border: 1px solid #364556;
                        border-radius: 9px; min-height: 36px; padding: 0 8px; }
        .vegas .query:focus-within { outline: none; border-color: #74b9ec; }
        .vegas .zoom { background: #242b35; color: #8acaff; border: none;
                       border-radius: 8px; min-width: 32px; padding: 0 3px; font-size: 16px; }
        .vegas .zoom:hover { background: #303e4f; }
        .vegas .zoom:active { background: #264563; color: #fff; }
        .vegas list { background: transparent; }
        .vegas list row { min-height: 40px; padding: 1px 11px; border-radius: 8px;
                          background: transparent; color: #eef4fa; }
        .vegas list row:hover { background: #262f3a; }
        .vegas list row:selected { background: #264563; color: #fff; }
        .vegas list row:selected .muted { color: #c1e1fc; }
        .vegas .feeds { border-top: 1px solid #303b46; padding: 6px 2px 0;
                        color: #9baec0; font-size: 12px; }
        .vegas .feeds .reading { color: #d8e4ee; }
        .vegas .air-check { background: #242b35; color: #8acaff; padding: 3px 6px;
                            border-radius: 6px; font-size: 12px; }
        .vegas .status { font-size: 12px; color: #a6b7c8; margin: 9px 2px; }
        .vegas .status.error { color: #ffd4ab; }
        """)
        Gtk.StyleContext.add_provider_for_display(window.get_display(), style,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        title = Gtk.Box(spacing=8)
        mark = Gtk.Image.new_from_icon_name("find-location-symbolic")
        mark.add_css_class("tint")
        title.append(mark)
        heading = Gtk.Label(label="Vegas Places")
        heading.add_css_class("heading")
        title.append(heading)
        bar = Gtk.HeaderBar()
        bar.set_title_widget(title)
        window.set_titlebar(bar)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        body.set_margin_start(15)
        body.set_margin_end(15)
        body.set_margin_top(2)
        window.set_child(body)
        toolbar = Gtk.Box(spacing=7)
        body.append(toolbar)
        search = Gtk.SearchEntry(placeholder_text="Search the Strip, Lake Mead, terrain, replays…",
                                 hexpand=True)
        search.add_css_class("query")
        toolbar.append(search)
        zoom_bar = Gtk.Box(spacing=4)
        toolbar.append(zoom_bar)
        scroll = Gtk.ScrolledWindow(vexpand=True)
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        scroll.set_child(box)
        body.append(scroll)
        feed_group(Gtk, GLib, window, body)
        status = Gtk.Label(xalign=0)
        status.add_css_class("status")
        status.set_wrap(True)
        body.append(status)
        pending = None

        def report(message, error=False):
            status.set_label(message)
            if error:
                status.add_css_class("error")
            else:
                status.remove_css_class("error")

        def filter_rows(*_):
            while first := box.get_row_at_index(0):
                box.remove(first)
            rows = matches(search.get_text())
            for code, name, region in rows:
                row = Gtk.ListBoxRow()
                row.code = code
                content = Gtk.Box(spacing=9)
                content.append(Gtk.Label(label=name, xalign=0, hexpand=True))
                zone = Gtk.Label(label=region, xalign=1)
                zone.add_css_class("muted")
                content.append(zone)
                row.set_child(content)
                box.append(row)
            if rows:
                box.select_row(box.get_row_at_index(0))
                scroll.get_vadjustment().set_value(0)
                count = "1 place" if len(rows) == 1 else f"{len(rows)} places"
                hint = "  ·  Tab to zoom" if zoom_bar.get_visible() else ""
                report(f"{count}  ·  ↑ ↓ to choose  ·  Enter to visit{hint}  ·  Esc to close")
            else:
                report("No matches. Try a place or an area like Lake Mead.")

        def confirm(code):
            nonlocal pending
            try:
                if not confirmed(pending, code):
                    return True
                window.close()
            except OSError as e:
                pending = None
                body.set_sensitive(True)
                search.grab_focus()
                report(str(e), True)
            return False

        def visit(_, row):
            nonlocal pending
            if not row or pending:
                return
            try:
                pending = publish(row.code)
            except OSError as e:
                report(str(e), True)
                return
            if row.code == LAX_TAKEOFF[0]:
                report("Opening the simulated 24L departure…")
            else:
                report("Opening weather replay…" if row.code >= 201 else "Moving the camera…")
            body.set_sensitive(False)
            GLib.timeout_add(40, confirm, row.code)

        def key(_, value, code, modifiers):
            if value == Gdk.KEY_Escape:
                window.close()
                return True
            if value not in (Gdk.KEY_Down, Gdk.KEY_Up):
                return False
            current = box.get_selected_row()
            if current:
                step = 1 if value == Gdk.KEY_Down else -1
                row = box.get_row_at_index(max(0, current.get_index() + step))
                if row:
                    box.select_row(row)
                    ok, bounds = row.compute_bounds(box)
                    if ok:
                        y = bounds.get_y()
                        scroll.get_vadjustment().clamp_page(y, y + bounds.get_height())
            return True

        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        zoom_controls(Gtk, Gdk, window, keys, zoom_bar, box, report)
        keys.connect("key-pressed", key)
        window.add_controller(keys)
        box.connect("row-activated", visit)
        search.connect("notify::text", filter_rows)
        search.connect("activate", lambda *_: visit(box, box.get_selected_row()))
        filter_rows()
        window.present()
        search.grab_focus()

    app = Gtk.Application(application_id="org.miniworld.VegasPlaces",
                          flags=Gio.ApplicationFlags.NON_UNIQUE)
    app.connect("activate", launch)
    return app.run([])


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog='Try --go Sierra, --go Panamint or --go "Little Maria". '
               'Terrain views use earth.bin and mojave.bin and keep your current clock.')
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="print available destination names")
    action.add_argument("--go", metavar="NAME", help="visit a named place without opening the picker")
    args = parser.parse_args()
    if args.list:
        for _, name, region in CHOICES:
            print(f"{name} · {region}")
        return 0
    if args.go is None:
        return picker()
    rows = matches(args.go)
    exact = [r for r in rows if exact_match(r, args.go)]
    if len(exact or rows) != 1:
        parser.error("Choose one destination from --list.")
    code, name, _ = (exact or rows)[0]
    try:
        request = publish(code)
        while not confirmed(request, code):
            time.sleep(.04)
    except OSError as e:
        parser.error(str(e))
    print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
