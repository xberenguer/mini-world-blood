# Return to the Strip

**Super + F3** springs back to the original Strip and Sphere view in about half a second nearby or just under a second from across the valley. The zoom stays fixed. Grab the border mid-flight to take control again. On an Apple keyboard, Super is the Command key. The selected time keeps running. A held edge stops, and releasing the mouse leaves the camera at home.

## Moving around

Tap the exposed 200-pixel border to move by one step. Hold for continuous travel and release to coast briefly. A tap and a hold start the same way, and both carry the current speed through release. Repeated taps add destinations without raising the speed limit. A diagonal hold slows as it reaches a map boundary and keeps sliding on the remaining axis. Drag from the border for direct placement.

A sustained hold accelerates to 1,280 pixels per second on the 2,560-pixel canvas. A short tap uses a gentler glide. Releases ease to a stop. The Linux camera uses the display frame clock.

## Optional top bar shading on Linux

When using a transparent desktop bar, put a local `status-bar.json` in the wallpaper working directory. The following example lowers the wallpaper brightness by 30% across the top 56 pixels of the selected output. It leaves the desktop icons, controls and the rest of the city alone.

```json
{"output":"eDP-1","height":56,"dim":30}
```

Use your own connector name, a height from 1 to 200 and a dim percentage from 1 to 100. The setting is read once on launch. A missing or invalid file or a different output leaves the full image visible.

## Omarchy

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
