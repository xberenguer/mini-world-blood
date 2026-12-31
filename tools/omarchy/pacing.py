#!/usr/bin/env python3
"""Tell the Linux city how visible it is. Event driven. No event logs or polling loop."""
import fcntl
import json
import os
import re
import signal
from pathlib import Path
import socket
import subprocess
import sys
import tempfile


# Match the Linux host's connector selection. A lid event only affects
# integrated panels. Never assume it hides an external display.
OUTPUT = os.environ.get("MINI_WORLD_OUTPUT", "eDP-1")
OPAQUE = {c.strip() for c in os.environ.get(
    "MINI_WORLD_OPAQUE_CLASSES", "chromium,google-chrome,firefox,org.mozilla.firefox"
).split(",") if c.strip()}
LIMIT = 8 * 1024 * 1024
ERRORS = (AttributeError, KeyError, OSError, StopIteration, TypeError, ValueError)


def internal(output):
    return output.startswith(("eDP-", "LVDS-", "DSI-"))


def view(monitors, workspaces, output=OUTPUT):
    panel = next((m for m in monitors if m.get("name") == output), None)
    if panel is None:
        return "BG"
    if panel.get("dpmsStatus") is False or panel.get("disabled"):
        return "OFF"
    active = panel.get("activeWorkspace", {}).get("id")
    special = panel.get("specialWorkspace", {}).get("name", "")
    spaces = [w for w in workspaces if w.get("monitor") == output and
              ((active is not None and w.get("id") == active) or
               (special and w.get("name") == special))]
    if active is None or not any(w.get("id") == active for w in spaces):
        return "BG"
    if not special and any(w.get("hasfullscreen") for w in spaces):
        return "OFF"
    if special or any(w.get("windows") != 0 for w in spaces):
        return "BG"
    return "D"


def query(which):
    # Same local JSON request as hyprctl -j, without starting a program per event.
    sock = (Path(os.environ["XDG_RUNTIME_DIR"]) / "hypr" /
            os.environ["HYPRLAND_INSTANCE_SIGNATURE"] / ".socket.sock")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(0.45)
        conn.connect(str(sock))
        conn.sendall(("j/" + which).encode())
        with conn.makefile("rb") as reply:
            data = reply.read(LIMIT)
            if len(data) >= LIMIT:
                raise ValueError("Oversized compositor reply")
            return json.loads(data)


def fills(rectangles, left, top, right, bottom):
    """Exact rectangle union over the usable work area. A one-pixel gap counts."""
    if left >= right or top >= bottom:
        return False
    pieces = [(max(l, left), max(t, top), min(r, right), min(b, bottom))
              for l, t, r, b in rectangles if r > left and b > top and l < right and t < bottom]
    edges = sorted({left, right} | {x for l, _, r, _ in pieces for x in (l, r)})
    for a, b in zip(edges, edges[1:]):
        y = top
        for t, end in sorted((t, z) for l, t, r, z in pieces if l <= a and r >= b):
            if t > y:
                return False
            y = max(y, end)
        if y < bottom:
            return False
    return True


def covered(panel, clients, request):
    # Be conservative with transparency, terminal windows, special workspaces,
    # unfamiliar scaling, other displays and app types we have not checked.
    scale = panel.get("scale")
    if (not isinstance(scale, (float, int)) or not 0.25 <= scale <= 8 or
            panel.get("transform") != 0 or
            panel.get("specialWorkspace", {}).get("name")):
        return False
    left, top, right, bottom = panel["reserved"]
    if min(left, top, right, bottom) < 0 or max(left, top, right, bottom) > 96:
        return False
    # Window coordinates are logical. When the pixel extent does not
    # divide exactly, avoid inferring coverage from a rounded edge.
    width, height = panel["width"] / scale, panel["height"] / scale
    if not width.is_integer() or not height.is_integer():
        return False
    bounds = (panel["x"] + left, panel["y"] + top,
              panel["x"] + int(width) - right, panel["y"] + int(height) - bottom)
    boxes = []
    for w in clients:
        if (w.get("class") not in OPAQUE or
                w.get("initialClass") != w.get("class") or not w.get("visible") or
                not w.get("mapped") or w.get("hidden", True) or w.get("pinned") or
                w.get("monitor") != panel["id"] or
                w.get("workspace", {}).get("id") != panel["activeWorkspace"]["id"]):
            continue
        x, y = w["at"]
        width, height = w["size"]
        if width > 0 and height > 0:
            boxes.append(((x, y, x + width, y + height), w["address"]))
    if len(boxes) > 8 or not fills([r for r, _ in boxes], *bounds):
        return False
    for name in ("active_opacity", "inactive_opacity"):
        if request("getoption decoration:" + name).get("float") != 1:
            return False
    for _, address in boxes:
        if not re.fullmatch(r"0x[0-9a-fA-F]+", address):
            return False
        for key in ("opacity", "opacity_inactive"):
            if request(f"getprop address:{address} {key}").get(key) != 1:
                return False
    return True


def choose(idle, request=query, output=OUTPUT):
    monitors = request("monitors")
    result = view(monitors, request("workspaces"), output)
    if result == "BG" and idle:
        try:
            panel = next(m for m in monitors if m.get("name") == output)
            if covered(panel, request("clients"), request):
                return "OFF"
        except ERRORS:
            pass  # Incomplete compositor data keeps the partially visible rate.
    return result


def lid():
    if not internal(OUTPUT):
        return None
    from gi.repository import GLib, Gio
    try:
        return Gio.DBusProxy.new_for_bus_sync(
            Gio.BusType.SYSTEM, Gio.DBusProxyFlags.DO_NOT_AUTO_START, None,
            "org.freedesktop.UPower", "/org/freedesktop/UPower",
            "org.freedesktop.UPower", None)
    except GLib.Error:
        return None


def lid_closed(proxy):
    state = proxy.get_cached_property("LidIsClosed") if proxy else None
    return bool(state and state.unpack())


def publish(directory, proxy=None, idle=False):
    if (directory / "smooth").exists():
        idle = False
    try:
        value = "OFF" if lid_closed(proxy) else choose(idle)
    except ERRORS:
        value = "BG"
    path = directory / "view"
    if path.is_file() and not path.is_symlink() and path.stat().st_size == len(value):
        return
    # The renderer checks the length of a completed file on tmpfs. No
    # client name, title, address or other session data is written here.
    with tempfile.NamedTemporaryFile(mode="w", dir=directory, delete=False) as tmp:
        tmp.write(value)
    os.replace(tmp.name, path)


def listen(directory, parent_fd=None):
    from gi.repository import GLib

    base = Path(os.environ["XDG_RUNTIME_DIR"])
    instance = os.environ["HYPRLAND_INSTANCE_SIGNATURE"]
    events = {b"workspace", b"workspacev2", b"fullscreen", b"moveworkspace",
              b"moveworkspacev2", b"movewindow", b"movewindowv2", b"monitoradded",
              b"monitorremoved", b"openwindow", b"closewindow", b"activespecial",
              b"activespecialv2", b"configreloaded", b"dpms", b"togglegroup",
              b"changefloatingmode", b"minimize", b"focusedmon", b"focusedmonv2",
              b"activewindowv2", b"pin", b"movewindowintogroup"}
    loop = GLib.MainLoop()
    power = lid()
    pending = b""
    idle = False
    soon = settle = 0

    def update():
        try:
            publish(directory, power, idle)
        except OSError:
            loop.quit()
        return False

    def refresh():
        nonlocal soon
        soon = 0
        return update()

    def settled():
        nonlocal settle
        settle = 0
        return update()

    def schedule(*_):
        nonlocal soon, settle
        # React immediately, then check once after Omarchy has arranged windows.
        if not soon:
            soon = GLib.timeout_add(12, refresh)
        if settle:
            GLib.source_remove(settle)
        settle = GLib.timeout_add(260, settled)

    def activity(fd, flags):
        nonlocal idle
        try:
            data = os.read(fd, 4096)
        except OSError:
            data = b""
        idle = data[-1:] == b"I" and not flags & (GLib.IO_HUP | GLib.IO_ERR)
        update()
        if not data or flags & (GLib.IO_HUP | GLib.IO_ERR):
            return False
        return True

    def start_activity():
        # Wayland exposes idle and resumed events. No keyboard/pointer listeners.
        try:
            proc = subprocess.Popen([Path(__file__).resolve().with_name("vegas-ascii-activity")],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, bufsize=0)
        except OSError:
            return None
        GLib.io_add_watch(proc.stdout.fileno(), GLib.PRIORITY_DEFAULT,
                          GLib.IO_IN | GLib.IO_HUP | GLib.IO_ERR, activity)
        return proc

    def received(conn, flags):
        nonlocal pending
        if flags & (GLib.IO_ERR | GLib.IO_HUP):
            loop.quit()
            return False
        try:
            batch = conn.recv(65536)
        except OSError:
            batch = b""
        if not batch:
            loop.quit()
            return False
        lines = (pending + batch).split(b"\n")
        pending = lines.pop()
        if len(pending) > 65536:
            return stop()
        if any(line.partition(b">>")[0] in events for line in lines):
            schedule()
        return True

    def stop(*_):
        loop.quit()
        return False

    try:
        from gi.repository import GLibUnix
        add_signal = GLibUnix.signal_add
    except ImportError:
        add_signal = GLib.unix_signal_add
    add_signal(GLib.PRIORITY_DEFAULT, signal.SIGTERM, stop)
    add_signal(GLib.PRIORITY_DEFAULT, signal.SIGINT, stop)
    if parent_fd is not None:
        GLib.io_add_watch(parent_fd, GLib.PRIORITY_DEFAULT,
                          GLib.IO_IN | GLib.IO_HUP | GLib.IO_ERR, stop)
    with socket.socket(socket.AF_UNIX) as conn:
        conn.connect(str(base / "hypr" / instance / ".socket2.sock"))
        if power is not None:
            def changed(proxy, props, invalid):
                if "LidIsClosed" in props.unpack() or "LidIsClosed" in invalid:
                    schedule()
            power.connect("g-properties-changed", changed)
        GLib.io_add_watch(conn, GLib.PRIORITY_DEFAULT, GLib.IO_IN | GLib.IO_HUP | GLib.IO_ERR, received)
        publish(directory, power)
        child = start_activity()
        try:
            loop.run()
        finally:
            if child is not None:
                child.stdout.close()
                if child.poll() is None:
                    child.terminate()
                child.wait(timeout=2)


def monitor(parent_fd=None):
    directory = Path(os.environ["XDG_RUNTIME_DIR"]) / "vegas-ascii-pacing"
    directory.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        st = os.fstat(fd)
        if st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise PermissionError("Pacing directory must be private")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            listen(directory, parent_fd)
        finally:
            (directory / "view").unlink(missing_ok=True)
    finally:
        os.close(fd)


def run(mode):
    # The same PID becomes the renderer, so clock shortcuts and signals
    # still go straight to the city. A pidfd ties the listener to its life.
    if os.getenv("HYPRLAND_INSTANCE_SIGNATURE") and os.getenv("XDG_RUNTIME_DIR"):
        try:
            fd = os.pidfd_open(os.getpid())
            try:
                subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--listen", str(fd)],
                                 pass_fds=(fd,), stdin=subprocess.DEVNULL, start_new_session=True)
            finally:
                os.close(fd)
        except (OSError, AttributeError):
            print("Visibility helper unavailable. Using adaptive fallback.", file=sys.stderr)
    os.environ["MINI_WORLD_PACING"] = "adaptive"
    os.execv("./projector", ["./projector", mode])


def main(args):
    if args in (["--check"], ["--check-idle"]):
        print("OFF" if lid_closed(lid()) else choose(args == ["--check-idle"]))
    elif args == ["--listen"]:
        monitor()
    elif len(args) == 2 and args[0] == "--listen":
        monitor(int(args[1]))
    elif args in (["--city"], ["--city-weather"]):
        run(args[0])
    else:
        raise SystemExit("Usage: pacing.py --city | --city-weather | --listen | --check | --check-idle")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ImportError, KeyError, OSError, ValueError) as exc:
        sys.exit(f"Wallpaper pacing unavailable ({exc})")
