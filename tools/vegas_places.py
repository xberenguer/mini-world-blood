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

ROAD_ALIASES = {63: "i15 interstate 15", 64: "i15 interstate 15 las vegas blvd",
                65: "i15 interstate 15 us93 us-93 apex garnet",
                **{k: "i15 interstate 15" for k, _, region in STOPS if region == "I-15"}}


def matches(text):
    words = text.casefold().split()
    results = [row for row in STOPS + REPLAYS
            if all(w in (" ".join(row[1:]).casefold() + " " + ROAD_ALIASES.get(row[0], ""))
                   for w in words)]
    # Keep the original town shortcut first when a highway stop also matches.
    return sorted(results, key=lambda row: row[1].casefold() != text.strip().casefold())


def publish(code):
    """Send one short-lived, owner-only choice through the camera mailbox."""
    root = Path(os.environ.get("XDG_RUNTIME_DIR", ""))
    if not root.is_absolute():
        raise OSError("Open Vegas Places in your desktop session.")
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise OSError("This session needs a private runtime directory.")
    if code not in {row[0] for row in STOPS + REPLAYS}:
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
    raise OSError("Open the updated wallpaper with the required map files.")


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
        search = Gtk.SearchEntry(placeholder_text="Search the Strip, Lake Mead, Red Rock, replays…",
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

        def confirm():
            nonlocal pending
            try:
                if not accepted(pending):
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
            report("Opening weather replay…" if row.code >= 201 else "Moving the camera…")
            body.set_sensitive(False)
            GLib.timeout_add(40, confirm)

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
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="print available destination names")
    action.add_argument("--go", metavar="NAME", help="visit a named place without opening the picker")
    args = parser.parse_args()
    if args.list:
        for _, name, region in STOPS + REPLAYS:
            print(f"{name} · {region}")
        return 0
    if args.go is None:
        return picker()
    rows = matches(args.go)
    exact = [r for r in rows if r[1].casefold() == args.go.strip().casefold()]
    if len(exact or rows) != 1:
        parser.error("Choose one destination from --list.")
    code, name, _ = (exact or rows)[0]
    try:
        request = publish(code)
        while not accepted(request):
            time.sleep(.04)
    except OSError as e:
        parser.error(str(e))
    print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
