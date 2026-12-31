# Adaptive wallpaper on Hyprland

Run these commands at the root of a prepared Linux installation. The launcher starts one listener and replaces itself with the renderer, preserving its PID for clock and camera shortcuts. No system settings or login files change.

```sh
./tools/omarchy/build-activity.sh
python3 tools/omarchy/pacing.py --city
```

The listener uses Python 3.10 or newer, PyGObject and the [Hyprland event socket](https://wiki.hypr.land/ipc/). The optional first command builds a small [Wayland idle notification](https://wayland.app/protocols/ext-idle-notify-v1) client. It needs a C compiler, pkg-config, Wayland client development headers, wayland-scanner and wayland-protocols with ext-idle-notify-v1 version 2. The client reads idle and resume notifications only. Without it, the listener skips the extra window coverage check.

Use `--city-weather` to retain optional live feeds. Set `MINI_WORLD_OUTPUT` to select another connector. For instance, run `MINI_WORLD_OUTPUT=DP-2 python3 tools/omarchy/pacing.py --city`. The default matches the renderer's built-in panel selection. Closing a laptop lid does not hide an external output.

| Desktop state | Hint | Idle target |
| --- | --- | --- |
| Exposed workspace | D | 30 Hz |
| Partly covered or uncertain | BG | 12 Hz |
| Output off, fullscreen workspace or covered work area | OFF | 2 Hz |
| Missing listener | No hint | 15 Hz |

Camera input and time controls take precedence on the current display tick. The renderer keeps drawing for 1.2 seconds at the display cadence after interaction. The simulation clock and ASCII grid are unchanged.

After 850 ms without input, the helper can check the combined visible rectangles of up to eight recognized opaque windows. A gap of one logical pixel keeps the 12 Hz target. It checks compositor opacity and excludes pinned windows, unfamiliar classes, special workspaces, rotated displays and uncertain scale conversions. If a theme makes an application translucent, narrow the list with `MINI_WORLD_OPAQUE_CLASSES=chromium,firefox` or set it to an empty string to disable this check. Defaults are `chromium,google-chrome,firefox,org.mozilla.firefox`. Application transparency inside a surface cannot always be inferred.

Use `python3 tools/omarchy/pacing.py --check` or `--check-idle` to print the current or idle hint without writing it. The listener stores only the hint in the private runtime directory. It removes the hint on ordinary shutdown or compositor disconnect. Only one listener and output are supported per user session. An existing service can run `--listen` separately with `MINI_WORLD_PACING=adaptive` set on the renderer. Use the launcher or the separate service, once per session.

To return to full rate, launch the renderer directly with `MINI_WORLD_PACING=full ./projector --city`. To run the synthetic checks without a compositor, use `python3 tools/omarchy/test_pacing.py`.
