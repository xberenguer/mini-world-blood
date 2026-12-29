#!/usr/bin/env python3
"""Jump to a named camera on a running Live Vegas Linux desktop."""
import argparse
import json
import os
from pathlib import Path
import stat
import tempfile
import time


# IDs are shared with the desktop menu. Positions live in Blood.
STOPS = (
    (10, "Central Strip", "Las Vegas"),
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
                65: "i15 interstate 15 us93 us-93 apex garnet"}


def matches(text):
    words = text.casefold().split()
    return [row for row in STOPS + REPLAYS
            if all(w in (" ".join(row[1:]).casefold() + " " + ROAD_ALIASES.get(row[0], ""))
                   for w in words)]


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
        search = Gtk.SearchEntry(placeholder_text="Search the Strip, Lake Mead, replays…")
        search.add_css_class("query")
        body.append(search)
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
                report(f"{count}    ·    ↑ ↓ to choose    ·    Enter to visit    ·    Esc to close")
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
