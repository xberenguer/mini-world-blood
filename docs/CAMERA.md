# Return to the Strip

Returning home restores the original Strip and Sphere view in one frame. The selected time keeps running. A held edge stops, and releasing the mouse leaves the camera at home.

## macOS

The desktop layer passes clicks through to Finder. Open **LV** in the menu bar to drive that camera.

| Action | Desktop | Focused window |
| --- | --- | --- |
| Move left or right | Move map → Left or Right | Tap or hold A or D, or use a side edge |
| Move up or down | Move map → Up or Down | Tap or hold W or S, or use the top or bottom edge |
| Center on the Strip | Central Strip | H or Home |
| Stop the tour here | Move map → Hold this view | The window starts in manual mode |
| Restart the tour | Tour the map | Available in desktop mode |
| Return to live time | Return to current time | L |

A direction uses the same camera step as an edge tap. On the extended map this is 320 display pixels across or 224 down, with a stop at the center when crossing either axis. A direction at the map limit stays there. The opposite direction always moves back. Choose a named district to jump farther. Without the southern map, only the side margins are available. Without registered margins, the view stays centered.

The window uses the physical W, A, S, D and H positions on a US keyboard. The arrow keys control time. Switching windows cancels a held key. No global shortcut, accessibility permission or wallpaper setting is required.

## Omarchy

The optional **Super + F3** binding below uses Command as Super on an Apple keyboard running Omarchy.

Check `omarchy menu keybindings --print` for conflicts before adding bindings to `~/.config/hypr/bindings.lua`. Some Apple keyboards send `XF86LaunchA` for the top-row key. Use only the chords that are free on your machine.

If your clock controls already have an `emit` function that writes [the shared input queue](../src/shift.blood), add these lines in its scope. Accept event bytes 1 through 6 when restoring the queue after a reload. Home is a one-shot action and never sends a clock release.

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
      if data:byte(i) < 1 or data:byte(i) > 6 then return end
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
