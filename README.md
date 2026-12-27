# Mini World Blood

An ASCII live wallpaper written in [Blood](https://blood-lang.org/). The first city is Las Vegas.

The central Strip runs on Las Vegas time. Daylight follows the sun. Cars queue at signals, brake lights brighten as they slow, and people walk between hotels. The Sphere, Rio and Bellagio fountains have their own animations. Traffic and shows are simulated.

This is an independent project. The base illustration is [Mini World](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, with map data © Google. The artwork is downloaded separately.

## Build

Tested on ARM64 Linux with Blood 0.0.22, LLVM, Clang and LLD. The native dependencies are GTK 4.16 or newer, gtk4-layer-shell, GdkPixbuf, GLib, Cairo, GStreamer with gstapp, libcurl and json-c. See [package.blood](package.blood).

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

Open `proof.ppm` to check a frame without starting a wallpaper. The live view needs Wayland layer shell and targets `eDP-1` at 2560 × 1664, a grid of 512 × 238 characters.

Run `./projector --city` offline or `./projector --city-weather` for [optional live data](DATA.md). Click or drag within 200 pixels of an exposed edge to pan. The current map has room to move horizontally.

Once the city clock is ready, it accepts `SIGUSR1` for one minute earlier, `SIGUSR2` for one minute later and `SIGWINCH` for live time. No global shortcuts are installed. The Blood input code also supports presses, renewals and releases from a host. A hold travels through the past 24 hours in either direction. Release keeps the selected instant and advances at 1×. Moving details settle over half a second. A new press takes effect immediately.

## Shared renderer check

With Python 3 and Blood 0.0.22 on your path, run `python3 tools/vegas_check.py` from the repository root. It runs the shared tests, exercises 56 animated frames and checks two fixed scenes on a generated pattern. This runs offline without artwork, a display or the Linux host libraries.

## Development status

The current host uses Wayland on Linux. The [macOS window](https://github.com/xberenguer/mini-world-blood/issues/1) is open development work. See [the development notes](DEVELOPMENT.md) for rendering, platform boundaries, data and tests.

## Source

[main.blood](src/main.blood) selects the output mode. [living.blood](src/living.blood) advances the scene and [onepic.blood](src/onepic.blood) updates the display. The clock, roads and landmarks are specific to Las Vegas. [Data and checks](DATA.md) covers the timetable, feeds and offline diagnostics.
