-- Living Las Vegas. Minute and calendar holds, return to live time and camera home.
do
  local send = [[p=$(/usr/bin/systemctl --user show -p MainPID --value living-las-vegas.service) && [ "$p" -gt 1 ] && /usr/bin/kill --require-handler --signal ]]
  local commands = { send .. 'USR1 "$p"', send .. 'USR2 "$p"', send .. 'WINCH "$p"' }
  local runtime = os.getenv("XDG_RUNTIME_DIR")
  local path = runtime and runtime:sub(1, 1) == "/" and runtime .. "/vegas-ascii.clock"
  local seq, events, held = 0, "", nil

  -- Continue the previous sequence across a config reload, including byte zero.
  if path then
    pcall(function()
      local f = io.open(path, "rb")
      if not f then return end
      local data = f:read(34)
      f:close()
      if not data or #data < 2 or #data > 33 then return end
      for i = 2, #data do
        if data:byte(i) < 1 or data:byte(i) > 8 then return end
      end
      seq, events = data:byte(1), data:sub(2)
    end)
  end

  local function publish(code)
    if not path or not os.rename then return false end
    local next_seq = (seq + 1) % 256
    local next_events = events:sub(-31) .. string.char(code)
    local tmp = path .. ".tmp"
    local f = io.open(tmp, "wb")
    if not f then return false end
    local wrote = f:write(string.char(next_seq) .. next_events)
    local closed = f:close()
    if not wrote or not closed or not os.rename(tmp, path) then
      if os.remove then os.remove(tmp) end
      return false
    end
    seq, events = next_seq, next_events
    return true
  end
  local function emit(code)
    local ok, sent = pcall(publish, code)
    return ok and sent
  end

  local function release(key)
    if not held or (key and held.key ~= key) then return end
    local calendar = held.calendar
    held = nil
    if not calendar then emit(5) end
  end
  local function press(key, code)
    if held and held.key == key then return end
    held = nil
    if not emit(code) then
      hl.exec_cmd(commands[code])
      return
    end
    if code == 3 then return end
    local token = { key = key }
    held = token
    local function refresh()
      if held ~= token then return end
      if not emit(4) then release(key); return end
      hl.timer(refresh, { type = "oneshot", timeout = 140 })
    end
    hl.timer(refresh, { type = "oneshot", timeout = 250 })
    hl.timer(function()
      if held == token then release(key) end
    end, { type = "oneshot", timeout = 18000 })
  end

  -- Releasing either modifier also stops a hold, even if the other key
  -- was released in a different order. Unrelated shortcuts pass through.
  local function watch_release(key, modifier)
    -- The panel registers the bare brightness keys later. Keep this
    -- observer on the modified chord so that rebind cannot remove it.
    local chord = modifier and key or ("SUPER + " .. key)
    hl.bind(chord, function()
      if modifier then release() else release(key) end
    end, { release = true, transparent = true, ignore_mods = true, non_consuming = true })
  end
  local function bind(key, label, code)
    local action = function() press(key, code) end
    o.bind_commands[action] = commands[code]
    o.rebind("SUPER + " .. key, label, action, { repeating = false })
    if code ~= 3 then watch_release(key, false) end
  end
  bind("XF86MonBrightnessDown", "Las Vegas one minute earlier", 1)
  bind("XF86MonBrightnessUp", "Las Vegas one minute later", 2)
  bind("F1", "Las Vegas one minute earlier (function key)", 1)
  bind("F2", "Las Vegas one minute later (function key)", 2)
  bind("XF86DoNotDisturb", "Las Vegas live time", 3)
  bind("F6", "Las Vegas live time (function key)", 3)
  -- Return to the Strip without sending a time-control release.
  local function camera_home()
    if held and held.calendar then release() end
    emit(6)
  end
  o.bind("SUPER + F3", "Las Vegas Strip and Sphere (function key)", camera_home, { repeating = false })
  o.bind("SUPER + XF86LaunchA", "Las Vegas Strip and Sphere", camera_home, { repeating = false })
  -- Two weeks on contact, then discrete calendar steps. Use one-shot
  -- timers so a slow frame cannot deliver a backlog after key-up.
  -- Sharing the minute keys' token cancels either kind of hold on
  -- a direction change, a live reset, a modifier release or a reload.
  local function fortnight(key, label, code)
    o.bind("SUPER + " .. key, label, function()
      if held and held.key == key then return end
      held = nil
      if not emit(code) then return end
      local token = { key = key, calendar = true }
      held = token
      local count = 0
      local function advance()
        if held ~= token then return end
        if not emit(code) then held = nil; return end
        count = count + 1
        local interval = math.max(180, 350 - 25 * count)
        hl.timer(advance, { type = "oneshot", timeout = interval })
      end
      hl.timer(advance, { type = "oneshot", timeout = 420 })
      hl.timer(function()
        if held == token then release(key) end
      end, { type = "oneshot", timeout = 18000 })
    end, { repeating = false })
    watch_release(key, false)
  end
  fortnight("XF86AudioLowerVolume", "Las Vegas two weeks earlier", 7)
  fortnight("XF86AudioRaiseVolume", "Las Vegas two weeks later", 8)
  fortnight("F11", "Las Vegas two weeks earlier (function key)", 7)
  fortnight("F12", "Las Vegas two weeks later (function key)", 8)
  watch_release("Super_L", true)
  watch_release("Super_R", true)
  if hl.on then hl.on("config.unload", function() release() end) end
end