# Mini World Blood

An animated ASCII city written in [Blood](https://blood-lang.org/). The first city is Las Vegas.

The central Strip runs on Las Vegas time. Daylight follows the sun. Cars queue at signals, brake lights brighten as they slow, and people walk between hotels. The Sphere, Rio and Bellagio fountains have their own animations. Dated events at the [Rio](docs/VENUE.md) and [T-Mobile Arena](docs/ARENA.md) draw guests to parking lots, cabs and walks. On the extended map, [traffic](docs/SOUTHROADS.md) builds before the start and clears after the crowd leaves. [Four signs](docs/MARQUEES.md) rotate original displays. Traffic, attendance and visual effects are simulated. See [what the data represents](DATA.md#what-is-real).

This is an independent project. The base illustration is [Mini World](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, with map data © Google. The artwork is downloaded separately.

## Build

Use Blood 0.0.22. Both targets use the same simulation, clock, projection and ASCII renderer. See [package.blood](package.blood) for the native links.

- On Apple silicon, install the Xcode Command Line Tools. Blood calls AppKit, Core Graphics, Image I/O and Core Animation directly.
- On ARM64 Linux, install LLVM, Clang, LLD, GTK 4.16 or newer, gtk4-layer-shell, GdkPixbuf, GLib, Cairo, libGL, GStreamer with gstapp and libcurl.

```sh
blood test --release
blood build --release -o projector
./projector --time
```

## Las Vegas

Save the original [Las Vegas City 1 desktop wallpaper](https://themini.world/wallpapers/#las_vegas) at 7680 × 4320 as `strip-8k.jpg` in the project directory. Use it under the creator’s terms.

```sh
./projector --prepare
./projector --pan-prepare
./projector --city-proof
```

Open `proof.ppm` to check a frame without starting a window or desktop layer. Keep the source image, prepared PNGs, optional timetable and output files local.

For the southern resorts, Allegiant Stadium and airport, follow [the optional map instructions](MAP.md). The extra coverage is drawn locally from OpenStreetMap data. Both platforms can pan in two dimensions when it is present. The [Luxor beam and stadium lights](docs/LANDMARKS.md) follow sunset and dated fixtures. On game days, [lots and pickup areas](docs/STADIUMLOTS.md) fill and empty around Allegiant. The [airport model](docs/AIRPORT.md) follows aircraft through landing, taxi, parking and takeoff.

Run `./projector --city-weather` on either platform to add [live observations](DATA.md#live-inputs) to the city. Flight data from [adsb.fi](https://adsb.fi/) is for personal, noncommercial use. In the airport view, **cyan tails** identify reported aircraft. **Amber tails** identify simulated aircraft. Parked aircraft and service carts follow a model even when reports are on. A nearby report takes priority. Only the offline city and time previews use the simulated runway traffic.

For the STRAT, Arts District and Downtown, follow [the optional north map instructions](docs/NORTH.md). Use the same public Nevada extract. The camera can then cross the original view in any direction, from the airport to Fremont Street. Both hosts share the [walks and gathering times](docs/NORTHWALK.md).

The [optional valley extension](docs/VALLEY.md) adds Town Square, Sunset Park, Silverton and South Point. With the north and south maps installed, run `./projector --valley-prepare` in the same directory. This uses the public Nevada extract already on disk. It leaves the two existing maps and original artwork alone.

### macOS

Run `./projector --city` or just `./projector` for a resizable, offline window. The full 2560 × 1664 raster fits inside the window at its original aspect ratio. Tap near an edge to move one step, hold to keep moving or drag to position the view. Vertical travel requires the optional map. Tap ← or → for one minute earlier or later. Hold either arrow to scroll through the last 24 hours. Press **L** for live time or **Esc**, **⌘W** or **⌘Q** to quit. Restarting restores the current clock and centered view.

`./projector --desktop` opens a click-through window behind the desktop icons. With the extended map, `--desktop-tour` moves between districts offline. Use `--desktop-live` for the same tour with observations. The **LV** menu changes district, moves time by an hour, resets to now or switches the live feeds on and off. It shows feed status and source credits. Choose **LV → Quit Mini World** in the menu bar to remove it. The app never changes the wallpaper, installs a login item or saves settings. The window targets 60 updates per second and desktop mode targets 30. Both suspend drawing while hidden or fully covered.

On the south map choose [**Tropicana & Ballpark**](docs/BALLPARK.md), [**Allegiant Stadium**](docs/FIELD.md) or [**UNLV · Thomas & Mack**](docs/MACK.md) in the **LV** menu. The north and valley maps give the camera more room to center each building.

With the north map, choose **LV → North Strip & The STRAT**, **Downtown & Fremont Street** or [**Fontainebleau & Oasis**](docs/OASIS.md). The valley extension adds **Town Square**, **Sunset Park**, **Silverton**, **South Point** and [**Ethel M Cactus Garden**](docs/GARDEN.md). **Tour the map** resumes the loop. Each stop lasts 40 seconds on the north map or 24 seconds in the expanded valley. Travel takes eight seconds.

### Linux

Run `./projector --city` offline or `./projector --city-weather` for [optional live data](DATA.md). The wallpaper needs Wayland layer shell and defaults to `eDP-1` at 2560 × 1664. Set `MINI_WORLD_OUTPUT` to another connector name if needed. Within 200 pixels of an exposed edge, tap to move one step, hold to keep moving or drag to position the view. Corners move diagonally when the map extends in both directions.

Once the clock is ready, it accepts `SIGUSR1` for one minute earlier, `SIGUSR2` for one minute later and `SIGWINCH` for live time. No global shortcuts are installed.

Both platforms run at real speed. A held key accelerates through the previous 24 hours. Release to keep the selected time running at 1×. Moving details settle over half a second. A new press or live reset takes effect immediately.

## Verification

Run `python3 tools/vegas_check.py` with Blood on your path to test the shared renderer offline. It exercises 56 moving frames and two fixed scenes without a display or artwork.

- On either system, run `./projector --show-proof` and `./projector --nye-proof` separately. Each overwrites `proof.ppm`. Compare it before the next run. For a direct comparison, use identical `strip.png` and `margins.png` on both systems and omit `deuce.json`. Native JPEG decoding and resampling can produce different input pixels.
- On macOS, run `./projector --window-check` twice to exercise startup, animation, three resizes and clean exit. Each run requires 96 updates, changing frame pixels and at least four distinct backing sizes.
- With the extended map, run `./projector --event-check` for a Rio arrival, after-midnight lounge departure, pregame rush, postgame exit and quiet evening. Inspect the five local `event-*.ppm` files and six `stadium-*.ppm` frames covering game day, a concert and a quiet evening.
- Run `./projector --frame-check` to compare the Strip at fixed times. With the extended map, `./projector --tour-check` also measures moving and stationary views, then checks each final frame against a full redraw. See [timing notes](docs/PERFORMANCE.md).
- With the north extension, `./projector --north-check` verifies the map, redraws the show and exports eleven local views. The tour check then covers 14 scenes.
- With all three maps, run `./projector --valley-check` for 120 ground comparisons, 121 full redraws and twelve pictures of the eastern and southern valley.
- Use `./projector --valley-events` on the [registered v2 survey](docs/VALLEY.md#follow-a-journey) to check 34 dated views, including summer swimming, winter skating and garden lights. Follow a [KLAS landing](docs/AIRPORT.md), [Route 117 at South Point](docs/RTC117.md) or a [simulated freeway clearance](docs/INCIDENTS.md).
- With both extensions, run `./projector --newyear-check` to inspect six [fixed New Year views](docs/NEWYEAR.md#inspect-the-scene-offline) at any time. The `newyear-*.ppm` files stay local.
- See [data and checks](DATA.md) for offline diagnostics and the optional Deuce timetable.

## Source

[main.blood](src/main.blood) selects the output mode. [living.blood](src/living.blood) advances the scene and [macwindow.blood](src/macwindow.blood) or [onepic.blood](src/onepic.blood) presents the output. The clock, roads and landmarks are specific to Las Vegas. See [development notes](DEVELOPMENT.md) for the frame loop, camera and input. See [progress and next checks](PROGRESS.md).
