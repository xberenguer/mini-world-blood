# Renderer and host

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/return-home.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/return-home.gif?v=vegas1" alt="A short camera return ending at Home." width="612"></picture></a>

[Start south of the Strip](https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350) · Press Home to repeat this camera move. The animation is slowed down.

The simulation, lighting, clock, input and ASCII drawing are written in Blood. Linux uses Wayland and GTK. Apple silicon uses AppKit and Core Animation. Both hosts share the same rendering and control code. The macOS window defaults to offline mode. Feed transport and native event delivery live in the platform hosts.

## Los Angeles camera captures

See also [weather captures](#weather-captures) for the dated comparisons.

Extract the [verified public survey](docs/la/README.md#rebuild-the-viewer)
in a separate directory. Choose an output directory that does not exist.

```sh
tools/gallery.sh render --la "$maps" "$out"
```

Each [capture](tools/la-shots.txt) uses UTC milliseconds, City Hall
offsets in millimetres, the left column and first complete row, width
and height in cells, frame count, step in milliseconds, playback rate,
zero-based poster index and zoom in thousandths. The renderer opens
only the registered numeric files. The release gallery uses no personal
wallpapers. Compare the stills and motion before copying selected
registered captures to `docs/gallery`. Run `tools/gallery.sh check` and
`python3 -B tools/guide_check.py --coverage` before committing.

## ASCII gallery

For a new guide, lead with a finished shot from the same scene. Use
[the named crops](tools/site-shots.txt) and link to the corresponding
time and camera. A GIF needs a matching WebP for reduced motion. An
offline exercise links to its own clip, with a caption explaining what
the ordinary camera shows. The [Sphere guide](docs/SPHERE-SHOWS.md)
keeps the command arguments under each set of pictures.

Run `python3 -B tools/guide_check.py --coverage` to check guide coverage,
movie posters, clip times and camera registration. Add `--gallery DIR`
after a Pages render to check the complete filename list and dimensions.
The encoder still decodes and tests every cell of every frame.

The whole scene must resolve to printable ASCII, including the smallest moving lights. Mark new foreground details before `ascii_repaint` and verify the final output with `./projector --ascii-check`. A still or animation in this repository must meet the same rule.

Use Blood 0.0.22 and FFmpeg with the WebP encoder and GIF palette filters. Set `FFMPEG` to the absolute path of the executable if it is outside your search path. The project pages use the current illustrated release. The committed survey archive is an offline font fixture that needs no maps or private files.

```sh
tools/gallery.sh check
```

To run the full camera, clock, shadow and ASCII check on the public map, point the following command at the unmodified [browser build](docs/BROWSER.md). This mode requires Blood and the prepared surveys. It uses no artwork or media encoder.

```sh
tools/gallery.sh survey ../site
```

The script extracts the pinned survey layers into an empty directory, including the optional Summerlin layer when present. The sweep uses the same sunlight code as the public browser. For the center and both side strips it compares the cached daylight colors against fresh rows from the survey horizon. It then checks the whole rendered frame on a cold visit, a return trip, a preview clock change and a reset. The illustrated desktop command `./projector --ascii-check` also checks the registered Paris road, which only exists in the illustrated layer at those coordinates.

To refresh the survey archive, use the public survey prepared by [the web build](docs/BROWSER.md). Pass the directory containing the six compressed survey layers, including `west.bin.gz` and `summerlin.bin.gz`, and a new output directory outside the checkout.

```sh
tools/gallery.sh render ../site ../gallery-review
```

The script checks the pinned layers for the ordinary or district survey, renders in an empty directory, tests every full frame and crops only complete cells. Its shot list records the camera, clock, crop in characters, sample interval, playback rate and still frame. Use lossless RGB WebP for the stills and one undithered palette per GIF. The credit uses the same font. Allow at least 47 columns and two bottom rows for illustrated website credits. The survey gallery accepts 33 columns and one bottom row. Never resize a capture or add a graphics overlay.

The Spanish Trail year uses 122 samples at three-day intervals on the public district survey. Keep the generated `index.html` beside its survey layers so the renderer selects the matching district checksums. The capture uses no illustrated plates or private sources. The earlier five-layer map still supports the archive. The Pages clips that reach Summerlin require both matching v2 surveys.

Both commands decode the media to RGBA. Large clips stream through a single temporary file in batches of at most 120 MiB of pixels plus PAM headers. A truncated batch or extra frame fails the check. Blood checks the size, frame count, opacity, two-colour limit and all glyph masks in every frame. It also rejects blank frames and motionless animations. Review the results at native size, copy just the approved files into `docs/gallery`, then rerun the check. Add any new shot to the list so no file escapes verification.

### Full-screen README

Each linked desktop still keeps all 512 columns and all 236 complete rows of the 2560 × 1664 display. The archive discards six pixels at either vertical edge to keep whole glyphs. The [Vegas cameras](tools/readme-shots.txt) use the ordinary closest zoom. Each loop uses a rectangle from the same view. Its reduced-motion poster reproduces the screen above at the chosen instant. Only the bottom-right credit moves into the crop.

The January 1 captures use the [desktop renderer](https://github.com/xberenguer/mini-world-blood/tree/codex/desktop-runtime-20270101). The public survey uses dated OpenStreetMap, Overture, Microsoft, USDA NAIP, USGS 3DEP and Sentinel sources. The home and Mandalay views use the registered public illustration, desktop map loader and the standard 1× camera. Local media packs, saved cameras and live reports stay out of the captures. The public browser release can show an earlier survey. The standalone web cameras have separate manifests.

Run `python3 -BS tools/readme_focus.py --render` to reproduce the enlarged details from the linked frames. The [crop list](tools/readme-focus.txt) uses whole character cells. Run `python3 -BS tools/readme_frames.py` with FFmpeg on PATH to compare registered rectangles, times and poster pixels. Run `tools/gallery.sh check` for every frame and `python3 -BS tools/guide_check.py --coverage` for the guide links and reduced-motion alternatives.

### Illustrated previews

The Strip day in the watch guide uses the same crop as its poster and the hold curve from the city clock. Compare the two first frames with `cmp strip.webp strip-day.webp`. Check for 170 frames at 10 fps. The native GIF exceeds GitHub’s preview proxy limit. Publish the verified `strip-day.gif` as a versioned asset of this repository alongside the Pages copy, verify the downloaded bytes and update the [watch guide](docs/WATCH.md) and its matching poster. Keep the reduced-motion poster on Pages. The video and poster stay out of Git.

For the authorized project site, select **illustrated** and **district** on the existing [manual release](docs/BROWSER.md#illustrated-edition). It renders the [shot list](tools/site-shots.txt) with the prepared site layers, then verifies the decoded stills and GIF frames before deployment. To test the same output outside the checkout, run the following with a prepared site.

```sh
tools/gallery.sh site ../site ../previews
```

The Strip animation in the watch guide uses the same 320 × 154 cells as the night still. The first frame keeps the original camera and time. The capture then sends the one-minute tap and 250 ms hold repeat through the desktop clock, finishing one revolution in 17 seconds at 10 frames per second. The last sample lands on the clock stop. Playback restarts directly. Generate the palette in a separate pass, then check every decoded frame in batches below the verifier’s memory limit.

For a district site with either centre, keep its generated `index.html` and optional `northcast.bin.gz` with the verified maps. The site renderer checks the district layers and the companion before loading it for fresh previews. Older sites without it retain the previous lighting. A companion on an ordinary survey site fails verification. The archive `render` and `check` paths stay independent of this file.

Each motion crop has a full camera view at its poster time. Keep the rendered files on Pages. Link to the deployed files from the guides and refresh the image revision in those links when a capture changes. Keep local captures, live data, display recordings and source artwork outside Git.

### Regional close-ups

Stage a fresh [illustrated site with the optional valley](docs/BROWSER.md#stage-the-optional-region) first. The site target reads the additional [regional shot list](tools/regional-shots.txt) only when the site advertises that edition. The renderer requires both western surveys, the five verified regional layers and the exact camera. It rejects private LED packs. The release verification compares every registered filename, image size, motion poster and linked camera.

```sh
tools/gallery.sh regional ../site ../region-review
tools/gallery.sh site ../site ../gallery-full
python3 -B tools/guide_check.py --coverage --gallery ../gallery-full
```

The first command produces just the regional views for a quick inspection. The full gallery also contains the original scenes. Use a new directory for each run. At the central city and regional boundary, verify the same instant on the desktop with `--mountain-proof`. The small regional credit names the terrain providers. The full [map credits and methods](docs/TERRAIN-BUILD.md) accompany the [regional gallery](docs/VALLEYPLAN.md).

## Frame path

* `living.blood` brings together the calendar, lighting, road traffic, feeds and presentation. `run_city` is the Linux host loop. `draw_view` renders one frame. `onepic.blood` owns the immutable GTK texture. The display is 2560 × 1664 BGRx, with 512 × 238 ASCII cells. Preserve the aspect ratio on Retina displays and convert pointer coordinates into this space before hit-testing.
* `shift.blood` handles one-minute taps, holds and live reset. A host sends 1 for earlier, 2 for later and 3 for reset. The Linux shortcut queue treats a complete F6 press at live time as a 12-hour lookback. Direct host resets stay absolute. Send 4 after 250 ms of continuous contact and every 140 ms thereafter. Send 5 immediately on release, modifier release or focus loss. Use a monotonic clock in milliseconds. Advance the dial once each frame. The first press takes effect before any repeat.
* `selected_time` gives Pacific calendar events, solar exposure, parking and home windows. `motion_time` advances shorter animation cycles in the chosen direction at roughly 3.8× to 15× during a hold. Without this limit a single frame at 60 Hz can skip 90 seconds of street movement. During a hold, each vehicle keeps its original departure hour. On release the selected clock runs at 1× immediately. The renderer blends the last moving scene into the selected one over 500 ms, before ASCII projection. A new press or live reset cancels the blend. Current aircraft, transit updates and weather belong only to live time.
* `homesites.blood` locates 369 window positions on 135 residential-style façades. The routines in `houses.blood` are simulated. Hotel room assignments and returning guests use their own clocks. Vehicle reactions, lane occupancy and traffic light phases are estimates. The light shows are original local interpretations.

## Coverage

The [City 1 artwork](https://themini.world/wallpapers/#las_vegas) fits a 1479 × 832 rectangle. The center view starts at sample (99, 0) and spans 1280 × 832 samples. One sample equals two screen pixels on each axis. The 200-pixel input border allows horizontal motion from −198 to +200 pixels. The source supplies no vertical travel. Aircraft can cross the original view. The airport is on the [optional southern map](MAP.md).

`fullcoverage.blood` handles fixed-scale registration, clamping and sampling in two dimensions. Its larger tests use synthetic inputs. The optional extension in `southview.blood` fills only the samples outside City 1. Aircraft and the map share `strip_xy`. Ground coordinates, the aircraft silhouette and occlusion masks use source samples. Input and saved offsets use display pixels. The original district keeps its own roads and guests. Beyond it, [regional.blood](src/regional.blood) draws signs, arena decks, approach routes, road traffic and aircraft in that order. [farview.blood](src/farview.blood) retains camera-space groups at the airport, including clipped headlights and the displaced shadows of wide-body aircraft. The [airport](docs/AIRPORT.md) uses the same projection for its simulated gate turns and reported tracks. At x ≥ 2760 with the new map present, the frame no longer needs any City 1 samples. The renderer can skip its exposure and foreground pass while still advancing room history and transit.

On Linux, a version 1 history stores an optional `map_pan` plus a compatible central fallback. Missing map data preserves that position until the next deliberate move. A release predating the extension can read the fallback and may drop the extended coordinates on its next save.

## Checking a larger map

`register_strip` in [register.blood](src/register.blood) checks a candidate image against every original sample in the 1479 × 832 reference. Set `CitySource.x0` and `y0` to the candidate coordinates of the original **central** view’s top-left pixel. The leftmost 99 samples of the reference lie to its west. `register_packed_strip` accepts the existing validated center and packed margins and cross-checks the seam. Both ignore the unused high byte. They require exact RGB values at the original spacing. A color conversion or a different JPEG resampling filter may fail even when the geography is correct. Check the conversion before changing any camera limits.

## Window host

[macwindow.blood](src/macwindow.blood) runs the macOS event loop. [macinput.blood](src/macinput.blood) converts local arrows, live reset and mouse gestures into shared commands. Focus loss ends a hold. The host generates its own repeat cadence so the system keyboard delay does not affect scrolling. Use `--window-check` on macOS to check resizing and presentation. Run it on both standard and Retina displays when possible.

[windowcity.blood](src/windowcity.blood) provides a persistent window renderer with an offline entry point. No desktop or network call is required. Create one `window_city()` for a given set of prepared images. Replace it when loading a different map. [offline_motion](tools/offline.blood.in) exercises a complete input and drawing loop.

1. Prepare `day` and `night` as 1280 × 832 BGRx buffers. For the full Strip, supply the packed `md` and `mn` margins of the same dimensions. Compute `registered_night` once. A center-only host can use `strip_lighting` and two empty margin slices. Keep these images immutable.
2. Each refresh, collect ordered local key codes and pointer messages. Pass empty arrays when idle. Keep the window responsive during holds. Supply Unix epoch milliseconds for `real` and monotonic milliseconds for `ms`. The Blood code handles Las Vegas time, seasonal changes, motion, camera easing and lost releases. Plain `empty_rtc()` works without a timetable.
3. Call `window_frame(mut city,day,night,md,mn,rtc,real,ms,keys,pointer)`. A false result means a buffer size is invalid. On success, read `city.pixels`. A nonzero `city.damage` indicates a refresh. Repaint the last frame on a resize, even if the city has not changed.
4. Present 2560 × 1664 opaque BGRx pixels with a 10,240-byte row stride. Ignore the fourth byte. Copy pixels before asynchronous presentation. Retain the city between frames, including across resizes. The window renderer keeps state in memory. For live data, split the frame into `window_start` and `window_observations` with a nonblocking host poll in between. The same `current_clock` gate controls all sources. [Mac transport and storage](docs/OBSERVATIONS.md) are separate from shared simulation state.

Use [windowfit.blood](src/windowfit.blood) for display and input. Convert AppKit points to backing pixels relative to the top left, including the vertical axis. Draw inside `fitted_canvas(width,height)`. Map a press using `canvas_press(fit,x,y)` and skip invalid points in the bars. Save that fit for the entire gesture. Feed `message(1,x,y)` for the mapped press. Convert cumulative displacements using `canvas_drag(fit,dx,dy)`, then send `message(2,x,y)` during the drag and `message(3,x,y)` on release. Send zero displacement for a simple click. The middle passes through and camera motion stops at the source bounds.

### Pointer timing

When a native timestamp is available, send `timed_message(kind,x,y,stamp)` with the same coordinates as `message`. Pass the low 32 bits of event time in milliseconds. GTK supplies the [controller's current event time](https://docs.gtk.org/gtk4/method.EventController.get_current_event_time.html). AppKit supplies [seconds since startup](https://developer.apple.com/documentation/appkit/nsevent/timestamp). The shared camera subtracts timestamps within one press, including across a counter rollover. A zero timestamp, a backwards jump or a plain `message` uses the frame clock.

The camera previews a stationary press on every frame. The first qualifying drag or release resolves that preview at the event's own time. Below 165 ms a tap still advances one step and a drag uses the original grab point. From 165 ms onward a hold advances by its duration and a drag takes over from that position. A delayed release can still complete a short tap after the display has previewed a longer hold.

GTK can combine several movements into one refresh. On Linux, read the [motion history](https://docs.gtk.org/gdk4/method.Event.get_history.html) while the controller still holds the current event. Preserve the first movement reaching 5 pixels and, if distinct, the first reaching 10. These are the two tolerances used by the camera before and after the hold threshold. Each retained point has its own timestamp. The final displacement always follows, even if the history is absent. The callback never saves input beyond the ordinary frame queue.

Records use the GTK 4 [GdkTimeCoord layout](https://docs.gtk.org/gdk4/struct.TimeCoord.html). The Linux host reads the first 32 bytes through axis Y of each 104-byte record. It checks both axis flags and subtracts the current surface position to recover widget-relative displacement. A new GTK ABI would require verifying these offsets before enabling the path.

Run `blood test --release --guard -k Pointer` for [late and batched events](src/contacttests.blood), clock rollover, focus loss and repeated taps. The tests vary delivery times across four diagonal pointer directions and four single-axis key commands at every whole millisecond from 0 to 500. For a host check with the extended map, start centered. Tap (2450, 1590) for about 120 ms and let the glide settle at (320, 233). Drag from (2440, 1580) to (200, 108), beginning motion within 100 ms. The view should reach (2560, 1408). Then hold the left edge just above its midpoint. A 250 ms contact moves the view up and left and coasts briefly after release. The Linux camera log reports the measured duration when available. Check that duration because the compositor round trip can lengthen a synthetic press.

## Timed district activity

The calendar clock drives the [Rio bookings](src/venue.blood), [arena occupancy](src/arenagames.blood) and date-dependent closures. The motion clock governs short effects, vehicle dispatch and signal timing under a hold. On release both motion phases use the same calendar, visible ground and exposure. The previous phase fades over 500 ms. Aircraft that occupy the same stand throughout receive a single outline. Both phases mark the changed road, sign and aircraft groups for restoration. A camera change or exposure change requests a fresh projection.

## Road verification before release

Build and run `blood test --release --guard`. Then run the exact candidate
from its prepared data directory. Each command must exit successfully.

```sh
./projector --road-check
./projector --ascii-check
```

The [road verification record](docs/ROADCHECKS.md) gives the expected
results, negative controls and remaining evidence gaps. Keep the logs
with the candidate revision and data manifest. Test the installed path,
including a replay after a cold start, and keep the previous verified
release available. The first command is an offline audit. The normal
wallpaper does no week or year scans while drawing a frame.

## Offline verification

Run `python3 tools/vegas_check.py` from the checkout with Blood 0.0.22. The helper assembles a temporary package without either native window host or network bindings. It fails if a source boundary moves. [The Blood entry point](tools/offline.blood.in) runs the same fixed-time proofs as the Linux host with an empty timetable, a central view and registered side lighting. Python prepares the test data and compares the PPM hashes. The same command exercises 56 animated frames with a pan, rewind, release and live reset. The tests do not open a window or use saved history. See [the development log](PROGRESS.md) for measured counts on specific revisions.

To check the original illustration as well, prepare `strip.png` and `margins.png` using the [build instructions](README.md). With ImageMagick, join the two margins and center in this order.

```sh
magick \( margins.png -crop 99x832+0+0 +repage \) strip.png \
  \( margins.png -crop 100x832+1180+0 +repage \) \
  +append -alpha off -depth 8 RGB:strip.rgb
python3 tools/vegas_check.py --rgb strip.rgb
```

The input is 3,691,584 bytes of row-major RGB8. Keep that file private. The hashes in the checker apply to this branch and include the changed edge lighting. For an independent comparison run `./projector --show-proof` and `./projector --nye-proof` in an isolated copy with both prepared images and no `deuce.json`. Hash `proof.ppm` immediately after each command. The live window also includes returning guests and smoothed transit.

## Reproduce a camera view on Linux or macOS

Run the native projector from a private directory with the registered strip and margins, all three prepared map extensions and the matching solar survey. The first number is UTC in milliseconds. The remaining two are signed camera offsets from Home in output pixels. Positive offsets look right and down.

```sh
./projector --view-proof 1798428750000 1360 1060
./projector --view-proof 1798428750000 1361 1061
```

These two frames show the estimated halfway point of the stadium transfer on December 27, 2026 at 19:32:30 Pacific. The second camera is one pixel farther right and down. The valid x range is −1734 to 7226 and y is −3328 to 4736. With the matching [West valley layer](docs/WEST.md), x extends to −7110. With both [Summerlin surveys](docs/SUMMERLIN.md), it reaches −12486. Try `./projector --view-proof 1798428750000 -3760 -1592` for Springs Preserve or `./projector --view-proof 1798401960000 -6610 3050` for Lake Sahara. An unavailable western position fails before writing a frame. Times range from 1577836800000 through 4102444800000.

Each invocation starts a clean offline frame and uses local timetables and screen packs when present. It does not read saved camera history, use network observations, move the desktop or change its clock. A successful run verifies the ASCII output and atomically writes a 2560 × 1664 RGB8 PPM image to `view-proof.ppm`. A failed run can leave an earlier proof in place. Check the exit code and copy the result before the next capture. Keep captures containing private artwork local.

## Linux verification

Run the Blood 0.0.22 tests from a clean checkout and follow [the data notes](DATA.md) for optional inputs. Keep local media, timetables, credentials and saved history outside version control. A fresh checkout has no live state.

Use `--motion-check` to compare nine locations across eighteen boundaries, including midnight and the two-minute loop. Use `--pan-check` for camera movement, `--sweep-check` for exposure transitions and `--city-check` for steady animation. Pan and sweep require valid registered margins. Compare fixed proofs only with identical map, margins and timetable inputs. Measure presentation separately from frame generation. Verify direction changes, live reset during a hold, lost release, frame pacing, resize, application restart and exclusive ownership of saved state.

## Weather captures

Use a new directory outside this checkout. Keep all three source notices.
Set `maps` to the directory containing the 18 [LA layers](docs/la/README.md#native-reproduction),
the eight [road layers](docs/world/DRIVE.md#reproduce-a-frame), the eight
[weather and globe files](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip)
and the [regional Earth survey](https://github.com/xberenguer/mini-world-blood/releases/download/weather-trails-20261229/earth-mojave.bin).
You can also [rebuild the regional file](docs/world/EARTHMOJAVE.md) from the drive survey.
Set `site` to a staged public
Vegas survey with the weather-enabled LA page in `la/`. The Vegas capture
uses the street survey and the two verified data streams beside that page.

```sh
tools/gallery.sh render --weather "$maps" "$out/weather"
tools/gallery.sh render --vegas-weather "$site" "$out/vegas-weather"
tools/gallery.sh render --vegas-gauge "$site" "$numbers" "$out/vegas-gauge"
tools/gallery.sh render --vegas-valley "$site" "$numbers" "$out/vegas-valley"
tools/gallery.sh check
python3 -B tools/guide_check.py --coverage
```

The [weather registry](tools/weather-shots.txt) uses the LA format.
Drive rows use millimetres along the route and zero for a distance seek.
For a trip clock they use elapsed milliseconds and one. Both end in zoom
in thousandths.
Earth uses latitude and longitude in microdegrees, then altitude in metres.
[Vegas rows](tools/vegas-weather-shots.txt) use the normal pan offsets.
An optional final zero shows a timed event without borrowing weather from
another hour. For the [gauge shots](tools/vegas-gauge-shots.txt), set
`numbers` to the expanded native survey from `tools/terrain/stage.py native`
with all supplements through ground. The command reads the verified
[Flamingo Wash record](docs/FLAMINGOWASH.md) from the staged site and
only the registered numeric survey layers from `numbers`.
The [outer valley views](tools/vegas-valley-shots.txt) use the same
survey and weather pins. They require no stream gauge. The separate
gauge command still checks that the sampled wash was drawn in every frame.
Use fresh output paths. After reviewing the render, copy
only registered full-cell captures to `docs/gallery` and repeat both checks.

For the Vegas replays, run both browser paths on the same published survey.
With Playwright and Chromium available, use

```sh
node tests/vegas-observations.cjs "$site" --outer
node tests/vegas-observations.cjs "$site" --outer --frames
```

The first run checks the normal canvas path. The second uses the fallback
that transfers RGBA bytes from the worker. It compares the first frame at
each exact timestamp and camera with a native `--weather-proof` PPM.
Before updating a hash, compare the rendered scene and confirm macOS and
Linux give identical PPM bytes with the same public layers.
