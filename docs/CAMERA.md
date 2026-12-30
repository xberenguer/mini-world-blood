# Return to the Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/return-home.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/return-home.gif?v=vegas1" alt="The camera moves back toward the Strip, coasts a little past Home and settles." width="570"></picture></a>

[Start south of Home](https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350) · This slowed replay uses the Home key. Your camera only moves when you ask it to.

Returning home moves and zooms together to the original Strip and Sphere view. The camera eases into motion and stops without bouncing. A nearby trip takes about a third of a second, and a trip from the full valley takes just under a second. Grab the wallpaper mid-flight to take control again. The selected time keeps running. A held edge stops, and releasing the mouse leaves the camera at home.

## macOS

The desktop layer passes clicks through to Finder. Open **LV** in the menu bar to drive that camera.

| Action | Desktop | Focused window |
| --- | --- | --- |
| Move left or right | Move map → Left or Right | Tap or hold A or D |
| Move up or down | Move map → Up or Down | Tap or hold W or S |
| Center on the Strip | Central Strip | H or Home |
| Zoom out, restore 1× or zoom in | Explore the world → Zoom out or Zoom in while exploring | Command with minus, 0 or plus |
| Stop the tour here | Move map → Hold this view | The window starts in manual mode |
| Restart the tour | Tour the map | Available in desktop mode |
| Return to live time | Return to current time | L |

Menu and keyboard commands move along one axis. On the extended map a step moves 320 display pixels across or 224 vertically, with a stop at the center when crossing either axis. A direction at the map limit stays there. The opposite direction always moves back. Choose a named district to jump farther. Without the southern map, only the side margins are available. Without registered margins, the view stays centered.

The focused map uses the physical W, A, S, D and H positions on a US keyboard. For plus, press Command + Shift + equals. Each zoom press sends one request. Holding a key does not repeat it. The arrow keys control time. Switching windows cancels a held key. No global shortcut, accessibility permission or wallpaper setting is required.

### Beyond Las Vegas on macOS

From **LV → Explore the world**, choose Earth, Los Angeles, Los Angeles
Airport, Los Angeles Harbor or Barcelona. Use **Move map** for direction.
**Inspect closer · LA or Barcelona** takes a zoom step and enables closer
inspection for that visit. The normal limit is 1×. Survey interiors can
reach 32×. This changes no global shortcut or saved setting.

For a daylight example, choose **Replay LAX takeoff · 24L**. Watch the
aircraft pull away from its shadow. **Last Las Vegas view** takes you
back to your parked camera and the previous clock. If a survey is missing
the app keeps the last view. The [replay and installation guide](world/DESKTOP.md#watch-a-takeoff)
shows the matching Omarchy action and actual desktop frames.

For the [mountain views](world/ATLASTERRAIN.md#mountain-detail-at-desktop-zoom),
open the same menu and choose **Coyote Creek · Sierra Nevada**,
**Panamint Range** or **Little Maria Mountains**. Each opens at 1×
using your clock. Try daylight to see the folds in the slopes.

### Resuming a desktop view on macOS

Both desktop launch modes start on the central Strip and wait for your input. The tour is opt-in. A launcher replacing a running app can pass the previous position with `./projector --desktop-live --at 6072 365`. Those coordinates open Sunset Park on a prepared valley map. The offline `--desktop` accepts the same option.

Only launches with `--at X Y` print a line such as `Held view 6072 365` to standard output at startup and when a manually selected view settles. X and Y are signed pixel offsets from the central view. The app clamps them to the loaded map and discards any previous camera motion. A launcher may reuse the last complete line when updating. Neither the renderer nor the menu writes a preference or a camera file.

## Jumping to a place on Linux

On the full desktop map, open **Vegas Places**, type part of a name and press Enter. You can also select a row with the mouse. Try **Hemenway Harbor**, **Callville Bay**, **Calico Hills** or **Las Vegas Motor Speedway**. Search for **Hemenway** to pick the floating docks or the park in Boulder City. The clock stays where you set it. Command + F3 brings you back to the Strip.

Search for **Silverado** to jump to **Silverado Ranch Park** in the South valley at pan `(6840, 4402)`. **South Point** remains a separate stop. With the valley map, choose the park from **LV** on macOS or **Destinations** on the web.

Use **−**, **1×** and **+** beside the search box to zoom out, return to normal magnification or zoom in. The picker stays open. Press **Tab** from search to reach the controls. With a control or a result focused, type **−**, **0** or **+**. While editing a search, the same keys enter text as usual.

To open the same picker from a checkout, run `python3 tools/vegas_places.py`. It uses GTK 4 with PyGObject. The command-line options only need Python 3.

```sh
python3 tools/vegas_places.py --list
python3 tools/vegas_places.py --go "Callville Bay"
```

The Linux picker needs the complete Summerlin map. That covers Silverado Ranch Park. For regional stops such as Hemenway Harbor, add the [regional files](VALLEYWORK.md). Requests expire after three seconds. The picker sends named locations and zoom requests through separate private files in `XDG_RUNTIME_DIR`. It leaves desktop display scale, shortcuts and the clock queue alone.

For **LAX**, type `LAX` and press Enter or run `python3 tools/vegas_places.py --go LAX`. Start the updated wallpaper with the regional Vegas maps, `earth.bin` and the [Los Angeles survey](la/BASIN.md). The airport needs the matching `la-basin.bin` and `la-regional-roads.bin` pair. Downtown can open with just the central LA survey.

For a simulated departure, choose **Replay LAX takeoff · 24L** or run
`python3 tools/vegas_places.py --go 24L`. The camera stays fixed at 1.60×.
An A321neo rolls for six seconds before lifting off at 10:01:12.044 AM
Pacific on December 29, 2026. Watch the shadow separate to the left.
The aircraft leaves the frame about 22 seconds after liftoff. The clock
keeps running and the camera stays put until you move it.

This replay works offline with the same LAX maps. Select **LAX** to
restore your prior clock and the regular 0.435× airport view, or choose
**Last Vegas view** to return to your previous position. A manual clock
change takes precedence. The normal 1× limit returns when you leave the
replay unless you enabled city inspection for this session.

For the [mountain views](world/ATLASTERRAIN.md#use-the-survey-offline),
type `terrain` in Vegas Places or choose a single view with
`python3 tools/vegas_places.py --go Panamint`. The other search terms
are `Sierra` and `"Little Maria"`. These stops need `earth.bin` and
`mojave.bin` alongside your regional Vegas maps. They work offline.

If a destination is unavailable, the wallpaper keeps the current view and clock. The picker stays open with guidance after the request expires. The command line exits with an error. Release any held gesture, check the maps in the wallpaper’s working directory and restart it after adding files. Update both the projector and picker together. The same request format still works with older releases, but an older projector can acknowledge a request before checking coverage.

Keep [vegas_zoom.py](../tools/vegas_zoom.py) beside [vegas_places.py](../tools/vegas_places.py). A launcher can send a single tap with `/usr/bin/python3 -ISB tools/vegas_zoom.py +`, substituting `-` or `0` for zoom out or reset. Neither file installs a shortcut. The active wallpaper reads zoom requests by default. To disable the reader, start the projector with `MINI_WORLD_ZOOM_KEYS=0`.

## Returning to a saved view on Linux

On a regional installation, release the pointer and leave the view still for about two seconds. The next start resumes there, even at Lake Mead. Returning to the Strip and letting it settle replaces that saved view.

With fewer map layers the camera opens at the nearest available edge. A routine history update keeps the original coordinates for the next full launch. Moving to a different place on the smaller map replaces them. Older releases can still read the shorter camera path.

## Moving around

On the Linux wallpaper, click and drag from any exposed point. A click in the center stays still until you drag. Spreading two fingers on the trackpad zooms toward the pointer. The original **1×** view is the closest standard wallpaper scale. Pinching zooms out, up to the whole map when the regional survey is installed. At the boundaries the camera stops where the imagery runs out. Only gestures over the wallpaper are handled. Windows in front keep their normal input and no keyboard focus is requested.

To inspect a runway or a building in a surveyed part of Los Angeles or Barcelona, start the Linux wallpaper with `MINI_WORLD_CITY_INSPECTION=1`. [City inspection](world/DESKTOP.md#inspecting-los-angeles-and-barcelona) lets you zoom in manually up to 32×. Reset still returns to 1×.

Each half of the 200-pixel border still points to its nearest corner. Press there to step diagonally or hold to keep traveling. A drag takes over in any direction. The focused macOS window retains its own edge controls.

| Press in the border | Left half | Right half |
| --- | --- | --- |
| Top half | ↖ Up left | ↗ Up right |
| Bottom half | ↙ Down left | ↘ Down right |

On the 2560 × 1664 canvas the right half starts at x = 1280 and the lower half starts at y = 832. Taps and holds follow the two street directions in the projected map. On Linux at ordinary scale a tap moves 128 pixels across and about 86 or 93 pixels vertically. Zooming changes the ground distance of a drag or a tap. Where the map extends through the center, a diagonal tap crosses it at full length. At an outer limit only the available distance remains. The original south-only extension still stops at the center on a return tap. The initial press fixes the direction, even if the pointer drifts over a dividing line. Hold for continuous travel and release to coast briefly. A tap and a hold start the same way, and both carry the current speed through release. Repeated taps add destinations without raising the speed limit. A diagonal hold slows as it reaches a map boundary and keeps sliding on the remaining axis. Drag from the border for direct placement.

A sustained hold accelerates to 1,280 pixels per second on the 2,560-pixel canvas. A short tap uses a gentler glide. Releases ease to a stop. The Linux camera uses the display frame clock.

## Optional top bar shading on Linux

When using a transparent desktop bar, put a local `status-bar.json` in the wallpaper working directory. The following example lowers the wallpaper brightness by 50% across the top 56 pixels of the selected output. It leaves the desktop icons, controls and the rest of the city alone.

```json
{"output":"eDP-1","height":56,"dim":50}
```

Use your own connector name, a height from 1 to 200 and a dim percentage from 1 to 100. The setting is read once on launch. A missing or invalid file or a different output leaves the full image visible.

## Omarchy

**Command + F11** goes back 14 Las Vegas calendar days. **Command + F12**
goes forward 14. A tap makes one jump. Hold for 0.42 seconds to keep
stepping in the same direction. Steps accelerate to one every 0.18 seconds.
Release the key or Command to stop. A continuous hold stops after 18 seconds.
Pinch to zoom. The preview keeps ticking until
reset or an ordinary restart. The operating system clock stays unchanged.

A jump preserves local hours, minutes and seconds. A skipped spring hour
moves forward to the first valid hour with the same minutes. A repeated
autumn hour uses the source UTC offset where possible. Minute taps and
holds can cross midnight in this mode. Jumps that would leave the range
from Jan 1, 2020 Pacific to Jan 1, 2100 UTC are ignored. The calendar
shows simulated weather and activity where observations are unavailable.

The [Omarchy shortcut block](../tools/omarchy/vegas.lua) contains all the
bindings, including the minute controls on Command + F1 and Command + F2.
It uses the Omarchy Lua helpers in the user bindings file. Replace the old
Vegas block as a unit, after checking for conflicts. Use a single writer
for the shared queue. The examples below are for camera-only setups.

Linux hosts using the ordered time queue should send code 7 for earlier
and 8 for later. Accept event bytes 1 through 8 when resuming the queue.
Disable system repeat on the modified F keys and their volume aliases.
A single timer controls calendar repeats and stops on key release.
On an Apple top row these aliases are XF86AudioLowerVolume and
XF86AudioRaiseVolume. Leave unmodified volume keys alone.

On an Apple keyboard with the Live Vegas shortcuts, **Command + F6** returns any time adjustment to live. From live, the same press shows exactly 12 elapsed hours earlier. Press again to return to the current instant. The alternate time keeps advancing. Near a daylight saving change, the local clock labels can differ by 11 or 13 hours. Live aircraft, weather and arrival updates stay out of the preview. Camera position and system time stay unchanged.

The existing shortcut file uses one event with code 3 for both F6 and XF86DoNotDisturb. Keep key repeat off. Each press in an intact input sequence is applied in order. If the shortcut queue overflows, the last retained F6 restores live before subsequent inputs. SIGWINCH and the Mac menu’s Return to current time command always restore live.

The optional **Super + F3** binding below uses Command as Super on an Apple keyboard running Omarchy.

Check `omarchy menu keybindings --print` for conflicts before adding bindings to `~/.config/hypr/bindings.lua`. Some Apple keyboards send `XF86LaunchA` for the top-row key. Use only the chords that are free on your machine.

If your clock controls already have an `emit` function that writes [the shared input queue](../src/shift.blood), add these lines in its scope. Accept event bytes 1 through 8 when restoring the queue after a reload. Home is a one-shot action and never sends a clock release.

```lua
-- Return to the Strip without sending a time-control release.
local function camera_home() emit(6) end
o.bind("SUPER + F3", "Las Vegas Strip and Sphere (function key)", camera_home, { repeating = false })
o.bind("SUPER + XF86LaunchA", "Las Vegas Strip and Sphere", camera_home, { repeating = false })
```

### Camera shortcut alone

If the host has no input writer, put this helper immediately **above** the bindings in the same Lua scope. Use one writer per session. The renderer watches for an atomic replacement and ignores old requests on startup.

```lua
local function emit(code)
  local dir = os.getenv("XDG_RUNTIME_DIR")
  if not dir or dir:sub(1, 1) ~= "/" then return end
  local path = dir .. "/vegas-ascii.clock"
  local seq, events = 0, ""
  local f = io.open(path, "rb")
  if f then
    local data = f:read(34)
    f:close()
    if not data or #data < 2 or #data > 33 then return end
    for i = 2, #data do
      if data:byte(i) < 1 or data:byte(i) > 8 then return end
    end
    seq, events = data:byte(1), data:sub(2)
  end
  local tmp = path .. ".home.tmp"
  local out = io.open(tmp, "wb")
  if not out then return end
  local ok = out:write(string.char((seq + 1) % 256) .. events:sub(-31) .. string.char(code))
  local closed = out:close()
  if not ok or not closed or not os.rename(tmp, path) then os.remove(tmp) end
end
```

Reload Hyprland and check `hyprctl configerrors`. Move away from the center and try the shortcut. The wallpaper logs `Camera home to 0,0`. Its next camera save records the original framing. The shortcut leaves time controls and other screens alone.
