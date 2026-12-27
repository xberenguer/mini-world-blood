# Renderer and host

The shared simulation, lighting, movement, clock and ASCII drawing are in Blood. The current desktop host targets ARM64 Linux with Wayland. Keep platform-specific display, input, image decoding and file access separate from the simulation. Start the [macOS port](https://github.com/xberenguer/mini-world-blood/issues/1) with a resizable window. A window can run the same city without changing desktop settings.

## Frame path

* `living.blood` brings together the calendar, lighting, road traffic, feeds and presentation. `run_city` is the Linux host loop. `draw_view` renders one frame. `onepic.blood` owns the immutable GTK texture. The display is 2560 × 1664 BGRx, with 512 × 238 ASCII cells. Preserve the aspect ratio on Retina displays and convert pointer coordinates into this space before hit-testing.
* `shift.blood` handles one-minute taps, holds and live reset. A host sends 1 for earlier, 2 for later and 3 for reset. Send 4 after 250 ms of continuous contact and every 140 ms thereafter. Send 5 immediately on release, modifier release or focus loss. Use a monotonic clock in milliseconds. Advance the dial once each frame. The first press takes effect before any repeat.
* `selected_time` gives Pacific calendar events, solar exposure, the traffic demand hour, parking and home windows. `motion_time` advances shorter animation cycles in the chosen direction at roughly 3.8× to 15× during a hold. Without this limit a single frame at 60 Hz can skip 90 seconds of street movement. Release resolves the scene at the exact selected time. Current aircraft, transit updates and weather belong only to live time.
* `homesites.blood` locates 369 window positions on 135 residential-style façades. The routines in `houses.blood` are simulated. Hotel room assignments and returning guests use their own clocks. Vehicle reactions, lane occupancy and traffic light phases are estimates. The light shows are original local interpretations.

## Coverage

The [City 1 artwork](https://themini.world/wallpapers/#las_vegas) fits a 1479 × 832 rectangle. The center view starts at sample (99, 0) and spans 1280 × 832 samples. One sample equals two screen pixels on each axis. The 200-pixel input border allows horizontal motion from −198 to +200 pixels. The source supplies no vertical travel. The airport is outside this crop. Aircraft can still cross the visible area.

`fullcoverage.blood` handles fixed-scale registration, clamping and sampling in two dimensions. Its larger tests use synthetic inputs. The next map step is to match a continuous, authorized larger plate against the original center, then extend the moving layers, exposure, masks, foreground, camera controls and saved bounds. Test both seams and all four corners at odd and even offsets. Preserve the original crop and avoid stretching or duplicating neighborhoods.

## Checking a larger map

`register_strip` in [register.blood](src/register.blood) checks a candidate image against every original sample in the 1479 × 832 reference. Set `CitySource.x0` and `y0` to the candidate coordinates of the original **central** view’s top-left pixel. The leftmost 99 samples of the reference lie to its west. `register_packed_strip` accepts the existing validated center and packed margins and cross-checks the seam. Both ignore the unused high byte. They require exact RGB values at the original spacing. A color conversion or a different JPEG resampling filter may fail even when the geography is correct. Check the conversion before changing any camera limits.

## Window host

Use Unix epoch milliseconds for Vegas time and a separate monotonic millisecond clock for controls. Clear `dial.notify`, deliver `dial_key` events in order, then call `dial_tick` once per refresh. Ignore operating system key repeats. A press expires after 500 ms without a first renewal. Subsequent renewals have a 350 ms timeout. Clear `CoachView.last` on a time change or during a hold. Use `gesture_event` with an absolute top-left press, then cumulative drag displacement at updates and release. Feed `tick_pan` the monotonic clock.

The renderer writes opaque BGRx with a 10,240-byte row stride. The fourth byte is padding. Treating it as alpha can make the image invisible. Keep the pixels and previous cell keys between frames. Use the display’s physical backing dimensions to fit the image and exclude letterbox bars from pointer events.

## Offline verification

Run `python3 tools/vegas_check.py` from the checkout with Blood 0.0.22. The helper assembles a temporary package without the Linux host or feed bindings. It fails if a source boundary moves. [The Blood entry point](tools/offline.blood.in) runs the same fixed-time proofs as the Linux host with an empty timetable, a central view and registered side lighting. Python prepares the test data and compares the PPM hashes. These tests do not open a window or use saved history.

To check the original illustration as well, prepare `strip.png` and `margins.png` using the [build instructions](README.md). With ImageMagick, join the two margins and center in this order.

```sh
magick \( margins.png -crop 99x832+0+0 +repage \) strip.png \
  \( margins.png -crop 100x832+1180+0 +repage \) \
  +append -alpha off -depth 8 RGB:strip.rgb
python3 tools/vegas_check.py --rgb strip.rgb
```

The input is 3,691,584 bytes of row-major RGB8. Keep that file private. The hashes in the checker apply to this branch and include the changed edge lighting. For an independent comparison run `./projector --show-proof` and `./projector --nye-proof` in an isolated copy with both prepared images and no `deuce.json`. Hash `proof.ppm` immediately after each command. The live window also includes returning guests and smoothed transit.

## Linux verification

The Linux reference passed 274 tests with Blood 0.0.22. Run the tests from a clean checkout and follow [the data notes](DATA.md) for optional inputs. Keep local media, timetables, credentials and saved history outside version control. A fresh checkout has no live state.

Use `--motion-check` to compare nine locations across eighteen boundaries, including midnight and the two-minute loop. Use `--pan-check` for camera movement, `--sweep-check` for exposure transitions and `--city-check` for steady animation. Pan and sweep require valid registered margins. Compare fixed proofs only with identical map, margins and timetable inputs. Measure presentation separately from frame generation. Verify direction changes, live reset during a hold, lost release, frame pacing, resize, application restart and exclusive ownership of saved state.
