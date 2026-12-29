# Measuring the city

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/return-home.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/return-home.gif?v=vegas1" alt="The foreground and the changing Strip pass through a moving camera." width="570"></picture></a>

[Open the camera used here](https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350) · The clip plays in slow motion. The measurements below use the running application.

Use Blood 0.0.22 in release mode and identical local inputs for both hosts. Close other copies where possible and let compilation finish before timing. Keep the 512 × 238 character grid and the full 2560 × 1664 display raster. A smooth screen also depends on scheduling, uploads and the display server.

For fixed-size AppKit tests of the same scene with and without the private surface pool, see [Mac frame delivery](UPLOAD.md). The measurements include separate draw and upload CPU times, transfer volume and submission gaps.

See [Projecting a moving camera](TRAVEL.md) for the four-lane projection measurements across the earlier 15 stops and 3,600 travel frames. The [current valley tour](../MAP.md#what-moves) adds three stops.

## Character coverage

Run `./projector --ascii-check` on a prepared city with the airport guideways, north and valley maps. This checks 65 completed frames across 13 views. It reads each cell back from the presentation buffer, rejects a third color and matches the remaining pattern against [the printable font](../src/font.blood). One-color cells are spaces. Both cropped outer rows are included.

[Foreground drawing](../src/asciifinish.blood) uses the same grid as the terrain. The camera and vehicles can still move in fractions of a cell. Fine samples such as a train window or a light on a wing influence the ink and glyph, then disappear into that cell. The resolver visits only the foreground cells marked for repaint. The full-frame verifier runs only in checks.

## Foreground glyph selection

The [foreground resolver](../src/asciifinish.blood) uses a 32 KiB table in each projection cache. A 35-bit mask identifies the samples on one side of the colour split. Each entry stores the entire mask, the winning printable font index and which field gets the ink. On a collision the resolver checks the font again and replaces that entry. The first and last rows use their own 30-pixel scores. The table stores no colours or positions.

Foreground damage can include whole rectangles around the fountains, even where the original letters remain intact. For two-colour cells each field's mean is its original colour. Swapping the two fields reverses each correlation but leaves the squared scores and their ties unchanged. A matching glyph can stay in place. Other cells use the winning shape and the colours of the current frame.

Run `blood test --release --guard -k ASCII` for [mask collisions, reversed fields, colour changes and cropped rows](../src/asciifinishtests.blood). Run `--frame-check` for the timed foreground pass against a cold redraw and `--ascii-check` to inspect every cell in 65 final frames.

### Paired release replay

A private headless Blood 0.0.22 replay compared `beebc01` and `0d8be70` on a shared Apple silicon Mac. Each pair alternated which renderer went first. Times are mean process CPU milliseconds per frame from input and clocks through the final 2560 × 1664 raster. They exclude startup, comparisons, uploads, display scheduling and WindowServer. Both renderers loaded the same three map files and local Deuce timetable.

Each fixed or panning case ran three times with clear offline conditions and three times with simulated 2/8 cloud, a 7-knot west wind and 15 synthetic tracks. Each run discarded ten warm-ups and measured 120 frames, giving 720 measured pairs per view. The default start was noon Pacific on Sunday, December 27, 2026, as the first fountain show began. The last three Strip cases used the twilight, traffic and fountain times from `--frame-check` on December 26.

| View | Simulated Hz | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Strip centre | 60 | 1.878 | 1.472 | −21.6% |
| East at +200 | 60 | 2.007 | 1.616 | −19.5% |
| West at −198 | 60 | 2.063 | 1.672 | −19.0% |
| Pan by 13 pixels with wraparound | 60 | 4.906 | 4.511 | −8.1% |
| Twilight | 60 | 3.438 | 3.038 | −11.6% |
| Traffic | 60 | 2.105 | 2.079 | −1.3% |
| Fountains | 60 | 3.040 | 2.648 | −12.9% |
| STRAT | 60 | 0.716 | 0.520 | −27.5% |
| Sunset Park | 30 | 0.344 | 0.279 | −18.9% |
| Town Square | 30 | 0.640 | 0.632 | −1.3% |
| Silverton | 30 | 0.341 | 0.344 | +0.9% |
| East valley (7226, 1664) | 30 | 0.026 | 0.025 | −2.1% |
| South valley (2200, 3000) | 30 | 0.373 | 0.366 | −1.9% |
| KLAS | 30 | 1.088 | 0.949 | −12.8% |
| Fremont Street | 30 | 0.488 | 0.368 | −24.5% |

The entire 18-stop route ran once at 30 updates per simulated second, starting at the same noon with the simulated weather and tracks. Each stop lasted 24 seconds and each move took eight seconds.

| Route phase | Frames | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Stopped | 12,960 | 1.122 | 0.990 | −11.7% |
| Moving | 4,320 | 4.803 | 4.686 | −2.4% |
| Whole tour | 17,280 | 2.042 | 1.914 | −6.3% |

All 28,980 pairs including warm-ups matched final pixels, keys, damage, retained map crops, road reservations, bus positions and guest outings. The two in-memory ledgers also encoded identically at 120-frame intervals and the end of each run. A further 1,440 pairs matched during clock holds, release and live reset. No save files or live feeds were opened.

The nine focused ASCII tests passed under the release guard, AddressSanitizer and UndefinedBehaviorSanitizer. Separate macOS release builds matched both fixed RGB proofs byte for byte and passed the 65-frame ASCII survey, seven frame checks and 14 tour checks. These checks passed again after merging the sun and camera updates, comparing `bb7e710` against `aa61fca`. The modified renderer also compiled to Linux ARM64 and x86-64 objects.

The merged release passed 28 guarded ASCII, Home and pointer cases. Its separate offline tour check recorded seven of 1,680 measured frames over 16.67 ms, all during northward travel, with a worst elapsed time of 56.154 ms. The baseline recorded none. Other builds ran concurrently and these two standalone runs had different host loads. These elapsed times exclude the display.

In this foreground replay, the 60 Hz pan exceeded the 4.17 ms budget for 25% of one core, even before display. The next comparison isolates glyph projection during travel.

## Projecting pairs of glyphs during travel

A moving camera can resample all 15,232 groups of eight cells. In [inkgroups.blood](../src/inkgroups.blood), each row of 20 samples supplies four vectors from columns 0–3, 5–8, 10–13 and 15–18. The projector transposes them and gathers columns 4, 9, 14 and 19 to give each lane a five-column span. Two neighboring glyphs share the middle column.

The color calculation keeps the same area weights. For contrast, the projector averages each byte separately, rounds down at both steps and applies the integer weights 19, 183, 54 and 0 to BGRx. Blood can use a four-byte dot product on ARM64 and widening arithmetic on other targets. Comparing the original side sums preserves the directional tie rules. Sparse and full updates use the same code and keep the existing damage and key formats.

Run `blood test --release --guard -k 'Grouped ink' -k 'Packed' -k 'Ink table'` for unaligned spans, every pair of byte values, all 16,777,216 RGB luminances, contrast ties, both crops, dense and sparse output and the independent padded pixel walk.

### Paired release measurements

A private Blood 0.0.22 comparison on a shared Apple silicon Mac replayed `2f58723` and `bf52703` in one process. The order alternated every frame. Times below are mean process CPU per frame in milliseconds. They exclude uploads, display and pacing.

The isolated projection replay rotated eight local day and night views. Each case ran three times with six warm-ups and 80 measured frames. All 1,290 pairs including warm-ups matched every pixel, key, change count and damage bit. A stationary camera normally skips unchanged groups.

| Case | Measured frames | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Full projection of changing views | 240 | 2.695 | 2.336 | −13.3% |
| 27 active groups per row | 240 | 1.507 | 1.372 | −9.0% |
| 3 active groups per row | 240 | 0.345 | 0.334 | −3.4% |
| 3 groups per row with foreground edits | 240 | 0.228 | 0.213 | −6.2% |
| Forced full scan of a held source | 240 | 1.190 | 0.817 | −31.3% |

The full-scene replay used the three map files, local Deuce timetable, clear and simulated weather, and synthetic tracks from the [foreground replay](#paired-release-replay). The center and panning cases advanced at 60 Hz. Horizontal steps wrapped within the inclusive range −198 to 200. The 1- and 71-pixel steps each visited every position once per weather case. The 13-pixel case ran three times per weather case for 120 measured updates each. District checks ran at 30 Hz for six runs of 120 updates and three longer airport runs of 420, per weather case. All these measurements excluded ten warm-ups per run.

The continuous 18-stop route ran once at 30 Hz from noon Pacific on December 27, 2026. Each segment allocated 24 seconds to the stop and eight to travel.

| Case | Measured frames | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Center at noon | 720 | 1.486 | 1.465 | −1.4% |
| Pan by 1 pixel | 798 | 4.464 | 4.051 | −9.2% |
| Pan by 13 pixels | 720 | 4.437 | 4.027 | −9.3% |
| Pan by 71 pixels | 798 | 5.024 | 4.557 | −9.3% |
| Silverton hold | 1,440 | 0.376 | 0.385 | +2.3% |
| Airport hold | 1,440 | 0.974 | 0.993 | +1.9% |
| Longer airport hold | 2,520 | 0.972 | 0.996 | +2.5% |
| Tour stop intervals | 12,960 | 0.902 | 0.897 | −0.6% |
| Tour travel intervals | 4,320 | 4.551 | 4.135 | −9.1% |
| Whole tour | 17,280 | 1.814 | 1.706 | −6.0% |

Every travel leg used less CPU, with savings of 7.0–11.3%. Seven of the 18 legs still averaged over the 4.17 ms budget for 25% of one core at 60 Hz before presentation. Town Square to Tropicana reached 5.77 ms. Check upload cost and sustained cadence on each target host.

The small district differences changed sign in two additional comparisons under load. Reversing renderer placement reduced the longer airport and Silverton costs by 7.5% and 5.3%. A third build used the same scene functions for both cities and swapped renderers every two frames at the raster step. It measured reductions of 2.3% and 1.7%. Treat those hold results as inconclusive. The 13-pixel pan used 7.7% and 8.0% less CPU in these controls, and all 12,200 additional pairs matched.

All 48,128 primary full-scene pairs including warm-ups matched final pixels, keys, damage, terrain crops, road bookings, guest outings, bus positions and foreground cache contents. Both in-memory ledgers encoded identically every 120 frames and at the end of each case. These checks included jumps at the survey boundaries and 1,440 frames of clock holds, release and live reset. The harness used no saved state or network access.

The guarded release passed 38 focused tests. A 36-test subset passed under both AddressSanitizer and UndefinedBehaviorSanitizer. Independent macOS release builds without a timetable produced 89 byte-identical RGB proofs across the valley, activity, north, south, event, New Year and show cases. Both passed the 65-frame ASCII survey and the frame and tour checks.

In separate elapsed-time checks, seven of 840 measured frames exceeded 16.67 ms on the new projection during `--frame-check`, with a worst time of 33.811 ms. None of its 1,680 measured frames exceeded that interval during `--tour-check`. The baseline recorded zero and seven respectively. These standalone checks ran under different host loads.

Cross-compiling the renderer produced Linux ARM64 and x86-64 objects. The ARM64 build used the native dot product and the x86-64 build widened the bytes before multiplication. Linux runtime measurements remain separate.

## CPU work

Run the checks in the prepared image directory. Both diagnostics use fixed Pacific instants, an empty timetable, no network and no history writer. They warm up for 30 frames per case and measure 120 more. Each step advances the clock at 60 Hz regardless of how quickly the machine renders.

Both checks use the live renderer’s [guest booking cache](OUTINGS.md). The final reference for `--frame-check` reconstructs every outing from scratch. Earlier versions also reconstructed every outing inside the timed foreground pass.

- `--frame-check` splits the Strip scene into lighting and roads, viewport, glyph projection, foreground and copying damaged patches. It reports microseconds per stage at center, west, east, in motion, at twilight, in traffic and at the fountains. The patch copy exercises the layout used by GTK. Both hosts do this same memory copy without a real upload. Each final frame must match a fresh scene with uncached traffic.
- `--tour-check` requires [the extended map](../MAP.md). It runs the actual offline `window_frame` path including room history in memory, camera sampling, aircraft and foreground restoration. The moving case travels from the southern resorts to the airport in 150 steps. Each case reports elapsed time in microseconds, the 95th percentile, maximum, frames exceeding 16.67 ms and frames with damage. The check clears the projection and exposure caches and compares the final raster with a full redraw.
- With both map caches installed, `--tour-check` also covers six northern cases. [The north checks](NORTH.md) include scalar comparisons and cold redraws across a local show hour.
- `--south-check` verifies terrain samples before aircraft and writes fixed RGB frames including a [gate turn](AIRPORT.md). Tests also compare late reports, changing observation modes, clipped wings, moving shadows and the return to the original Strip against full redraws.

## Eight-stop desktop tour

When the camera moves under steady light, [the sampler](../src/southview.blood) shifts overlapping survey pixels within the existing 1281 × 833 buffer. It copies from bottom to top when moving north and from top to bottom when moving south. It still redraws the visible Strip, its margins and moving overlays. A change of light forces fresh exposure. The [aircraft painter](../src/airportdetail.blood) skips the transparent corners outside a swept jet's 1.55-unit antialiased rim. It records each touched glyph once per scanline.

A private Blood 0.0.22 release replay on a shared Apple silicon Mac compared both renderers, alternating which ran first on every frame. The camera followed all eight 40-second holds and eight 8-second moves at 30 updates per second, starting at noon in Las Vegas on December 27, 2026. Inputs included both local maps, a Deuce timetable, simulated cloud cover of 2/8, a 7-knot west wind and 15 synthetic aircraft tracks with fixes every five seconds. The replay used no network.

| View | Frames | Before, ms CPU | After, ms CPU | Change |
| --- | ---: | ---: | ---: | ---: |
| MGM / Tropicana | 2,400 | 5.628 | 5.612 | -0.3% |
| KLAS | 1,200 | 5.237 | 4.135 | -21.1% |
| Strip center | 2,400 | 3.952 | 3.940 | -0.3% |
| STRAT | 2,400 | 0.783 | 0.786 | +0.4% |
| Fremont | 1,200 | 1.277 | 1.281 | +0.3% |
| MGM ↔ KLAS | 480 | 16.163 | 11.883 | -26.5% |
| MGM ↔ center | 480 | 14.078 | 12.415 | -11.8% |
| Center ↔ STRAT | 480 | 12.714 | 10.371 | -18.4% |
| STRAT ↔ Fremont | 480 | 12.520 | 8.385 | -33.0% |
| Travel | 1,920 | 13.869 | 10.763 | -22.4% |
| All holds | 9,600 | 3.405 | 3.262 | -4.2% |
| Whole tour | 11,520 | 5.149 | 4.512 | -12.4% |

All 11,520 frames matched on source views, crops including half-step neighbours, the final 2560 × 1664 pixels, keys, damage, active and outgoing traffic reservations, coach state and reported aircraft counts. The table shows mean process CPU for the scene. It excludes input processing, presentation, display-server work and scheduling. In separate builds, the same tour including offscreen IOSurface copies used 16.40% and 15.25% of one core respectively. Both made 11,520 offscreen submissions and copied the same number of bytes. One update exceeded 33.3 ms of CPU before the change and two after it, including startup in each run. These figures exclude AppKit and WindowServer.

Separate release checks matched all 24 RGB output files byte for byte. Another 768 paired frames covered rain, rapid cloud changes, night, New Year’s Eve and map joins. The crop alone matched over 3,216 frames, including unused neighbours and jumps. For 1,920 travel updates at fixed intermediate light the sampler fell from 4.416 to 1.507 ms per frame. Changing the exposure on every update gave 4.382 and 4.413 ms. The aircraft pass matched pixels, keys and damage bits for 24,576 combinations of model, size, position, heading and opacity.

A paired test of rapid cloud changes gave different times even with two copies of the same renderer. For that case, separate release binaries ran 192 frames each in both orders. The means of 19.846 ms before and 19.459 ms after were close and both exceeded the 60 Hz budget.

Run `blood test --release --guard` and the offline checks above with the same local files. Look for the swept-aircraft rim, moving survey row and signed northern crop cases. All 14 `--tour-check` redraws matched, though some moving frames exceeded 16.67 ms. Measure glyph projection during travel and road traffic at MGM next, then check pacing on both desktops.

## Glyph projection during travel

[The renderer](../src/screen.blood) groups eight cells into twenty source columns. For every active group it takes four bounded row slices once. Each column uses the same channel sums for area-weighted color and for the contrast samples that select the glyph. The middle column still rounds twice. Packed luminance uses the original integer coefficients for blue, red and green. The character grid, tone thresholds, masks, damage layout and frame dimensions stay unchanged.

These private Blood 0.0.22 release comparisons ran on a **shared Apple silicon development host**. Each frame alternated which implementation went first. Timings are mean process CPU in milliseconds. The first check measured `project_rows` separately. The changing inputs rotated through eight day and night views from `a4f96b5`. These included the center, Tropicana, an intermediate camera position, the airport and northern landmarks. Each of three runs discarded six warm-ups and measured 80 frames per case. All 1,290 paired frames including warm-ups matched every pixel, key, change count and damage bit.

| Projection case | Before | After | Change |
| --- | ---: | ---: | ---: |
| All groups, changing source | 5.400 | 4.260 | −21.1% |
| 27 of 64 groups per row, changing source | 2.604 | 2.140 | −17.8% |
| 3 of 64 groups per row, changing source | 0.421 | 0.360 | −14.5% |
| 3 of 64 groups per row, foreground invalidations | 0.371 | 0.306 | −17.7% |
| Forced full scan of an unchanged source | 3.512 | 2.277 | −35.1% |

A second offline comparison timed `window_observations` against `524daa4`, including the shared simulation, lighting and foreground. Each run covered 35 cases with 12 warm-ups per case. The travel legs measured 240 frames over eight simulated seconds at 30 Hz. The stationary cases shown here used 100 measured frames each. The two runs saw different host loads. Change compares the sums of both run means.

| Full renderer | Before 1 | After 1 | Before 2 | After 2 | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tropicana to airport | 13.030 | 11.303 | 11.425 | 9.928 | −13.2% |
| Airport to Tropicana | 13.080 | 11.542 | 10.485 | 9.205 | −12.0% |
| Strat to Downtown | 9.339 | 7.423 | 9.736 | 7.831 | −20.0% |
| Downtown to Strat | 7.704 | 6.120 | 10.001 | 8.084 | −19.8% |
| Tropicana, noon | 5.477 | 5.303 | 2.930 | 2.862 | −2.9% |
| Center, noon | 3.572 | 3.640 | 2.242 | 2.182 | +0.1% |
| Center, New Year's Eve | 4.379 | 4.191 | 3.152 | 3.011 | −4.4% |
| Airport hold | 3.102 | 3.008 | 2.925 | 2.867 | −2.5% |

Across 9,200 paired frames both cities matched on final pixels, source views, keys, damage, captured terrain, reservations, coach state and reported aircraft counts. Inputs included simulated storm conditions and aircraft, a timetable fixture and offline clocks. The unchanged-source projection check forces work a stationary camera normally skips. Travel still exceeds the 60 Hz CPU budget in these samples. Measure display submission and sustained cadence separately on both hosts before estimating whole-process load.

Run `blood test --release --guard -k 'Packed'` to check every RGB luminance, strict contrast ties, both edge crops and an independent 5 × 7 pixel walk over a padded 1479-column source. `--frame-check` reports the isolated glyph stage and `--tour-check` compares the complete final raster with a cold redraw. The same local artwork and map caches produced 37 byte-identical RGB files across `--show-proof`, `--nye-proof`, `--event-check`, `--south-check` and `--north-check`.

On `a4f96b5` with this change, 556 guarded macOS tests passed and two Linux-only tests were skipped. The portable suite passed 535 tests and both reference patterns. Cross-compiling the isolated renderer produced x86-64 and ARM64 Linux objects. Linux execution and presentation require a separate host check.

## Ink lookup during camera movement

A full frame can change all 121,856 glyphs. [The shared rasterizer](../src/screen.blood) prepares one pair of foreground and background adjustments for each ink count from 0 to 34 and each effective peak channel from 155 to 255. Every peak below 155 allows the same maximum boost. A second table holds each printable shape and its offset into the first table. Sparse projection uses the same integer formulas directly.

The temporary arrays occupy 8,086 bytes per full projection and add no persistent state. In an isolated arm64 build, Clang reported 4,352 bytes of stack for the test entry point plus the raster function before this change and 12,576 after. Across four standalone `--tour-check` runs per build, the median peak resident set was 308.70 MiB before and 308.64 MiB after. The corresponding median peak memory footprints were 291.19 and 291.14 MiB. These process-wide maxima include the maps and runtime.

### Measurements

Private Blood 0.0.22 release replays on a shared Apple silicon development Mac alternated which renderer went first on each frame. These are mean process CPU times. They exclude GPU work, uploads, scheduling and presentation.

The first comparison used eight offline views and four runs per case. It checked the pixels, changed count, glyph keys and damage after every update, including six warm-ups per run.

| View | Updates | Before, ms CPU | After, ms CPU | Change |
| --- | ---: | ---: | ---: | ---: |
| Moving view | 320 | 6.534 | 5.423 | -17.0% |
| Sparse moving groups | 320 | 0.735 | 0.738 | +0.4% |
| Forced full redraw of repeated view | 320 | 3.415 | 3.441 | +0.8% |
| Sparse foreground | 320 | 0.570 | 0.566 | -0.6% |
| Mixed groups | 320 | 3.092 | 3.090 | -0.1% |

The [eight-stop tour](#eight-stop-desktop-tour) used the same maps, timetable and synthetic aircraft and weather as the [northern reservation comparison](NORTHROADS.md#shared-reservations). It ran at 30 updates per simulated second for 384 seconds.

| View | Updates | Before, ms CPU | After, ms CPU | Change |
| --- | ---: | ---: | ---: | ---: |
| MGM ↔ KLAS | 480 | 12.524 | 10.621 | -15.2% |
| MGM ↔ center | 480 | 13.074 | 11.084 | -15.2% |
| Center ↔ STRAT | 480 | 11.503 | 9.660 | -16.0% |
| STRAT ↔ Fremont | 480 | 9.601 | 7.727 | -19.5% |
| Dwell | 9,600 | 3.104 | 3.053 | -1.6% |
| Travel | 1,920 | 11.675 | 9.773 | -16.3% |
| Entire tour | 11,520 | 4.532 | 4.173 | -7.9% |

Four longer 24-second moves used the same map and camera easing. They joined Fremont, KLAS and the southwest and northeast corners. The times included dusk and midnight at New Year. Across 2,880 updates, mean process CPU changed from 11.242 to 9.279 ms. These direct crossings are a stress test outside the normal tour.

In a further 2,880 scene pairs with terrain capture, the mean changed from 12.484 to 10.609 ms for irregular camera and clock jumps, 13.522 to 11.614 ms alternating Fremont and MGM on every frame and 5.979 to 5.928 ms during a storm at the Plaza.

### Verification

Run `blood test --release --guard -k 'Ink table'` for [all printable shapes, every peak channel and alternating full and sparse rasters on a padded plate](../src/inktabletests.blood). A private exhaustive check matched both colors across all 16,777,216 RGB values and all 35 supported ink counts, 587,202,560 pairs in total.

All 17,280 scene pairs matched final pixels, projection keys, damage, map samples, traffic reservations, coach state and reported aircraft counts. Independent builds matched 43 RGB proofs. The guarded release suite passed 742 tests with two Linux-only skips. The portable suite passed 718. The isolated renderer also compiled to Linux arm64 and x86-64 objects. Check runtime behavior on Linux separately.

An initial standalone run during other builds had 57 of 1,680 measured frames over 16.67 ms, with a worst time of 125.2 ms. Four subsequent runs per build, with each version going first twice, recorded 110 of 6,720 measured frames over 16.67 ms before and 10 after. The worst frame on the revised renderer ranged from 8.6 to 104.6 ms across these runs. Host load varied. Use the paired process CPU measurements to compare the renderers. Check display cadence and memory on the target hosts and repeat the paired tour as the survey grows.

### Extended valley comparison

The first survey extending the map east and south used a 15-stop desktop tour. Each stop lasted 24 seconds and each move took 8 seconds, giving 14,400 frames over 480 seconds at 30 updates per second. Both renderers followed the same route using the same bus timetable, simulated aircraft and simulated weather. Compare the mean process CPU times within each row because the survey and host load changed between runs.

| View | Updates | Before, ms CPU | After, ms CPU | Change |
| --- | ---: | ---: | ---: | ---: |
| KLAS ↔ Sunset Park | 480 | 10.345 | 8.881 | -14.2% |
| KLAS → Town Square → MGM | 480 | 10.830 | 9.419 | -13.0% |
| Town Square ↔ Silverton | 480 | 8.972 | 7.559 | -15.7% |
| Silverton ↔ South Point | 480 | 8.715 | 7.254 | -16.8% |
| Other travel | 1,680 | 10.403 | 9.011 | -13.4% |
| Dwell | 10,800 | 2.093 | 2.088 | -0.3% |
| Travel | 3,600 | 10.036 | 8.620 | -14.1% |
| Entire tour | 14,400 | 4.079 | 3.721 | -8.8% |

A separate stress run followed four 24-second moves through the expanded east and south limits, reaching the southwest and northeast corners. Mean CPU changed from 9.538 to 8.049 ms. Across these two additional runs all 17,280 pairs matched final pixels, keys, damage, map samples and traffic state.

With the additional terrain loaded, four `--valley-check` runs per release build measured median peak resident sets of 386.23 and 386.08 MiB, respectively. Peak memory footprint medians were 368.99 and 368.83 MiB. These differences were within run-to-run variation.

Each valley run checked 120 views against independent ground samples. Both builds passed 117 northern redraw comparisons and produced 36 matching RGB proofs across `--north-check`, `--south-check` and `--valley-check`, including all 12 for the extension. Repeat the tour with new ground details, active streets and venue overlays before estimating their cost.

## Presentation

On macOS, run `--window-check` twice to include process startup and restart. Each run requires animation and four backing sizes over 96 submissions. It reports time spent drawing and uploading, process CPU per update, gaps over 1.5 target intervals and the worst submission gap. Core Animation can present later. An invisible or covered desktop suspends rendering. The desktop uses 30 updates per second and the ordinary window targets 60.

On Linux, compare the same scenes with the layer visible. Check click, drag, time hold, release, live reset and restoration in a private history directory. Use an independent presentation trace before claiming sustained 60 Hz. Headless VM timings can reveal regressions but do not characterize the target panel.

## Mixed northern views

[Plate clipping](../src/plateclip.blood) restores only the visible Strip and its half-step neighbours. At y = −1663 the north survey still needs row zero. At −1664 it uses only the new map. Cars retain dispatch, braking and queue order. When the view ends above row 400, both Bellagio passes skip spray unless a stronger northward gust could carry it there.

At Sahara (−261, −833) an ordinary restore copies 478,400 of 1,064,960 samples. That avoids 4.48 MiB per frame counting source reads and destination writes. Actual memory traffic depends on the cache.

The Blood 0.0.22 baseline combined `7b0663f` and `5a83e26`. Across 1,920 noon travel frames it averaged 11.125 ms of CPU per frame, including 6.965 ms on full glyph projection, 1.619 ms on crop, overlap and sampling, and 0.030 ms on north traffic. The extra reservation batch ran once.

Two release processes compared the baseline and `7407676` on a **shared Apple silicon development host**. They alternated 12-frame batches and reversed the order for run two. Each run measured 4,080 frames across 24 cases, discarding 12 warm-ups per case. Each eight-second leg contributed 240 frames and each hold 120. Values are mean process CPU in milliseconds, excluding handoff and presentation. Changes compare the two-run means.

| View | Before 1 | After 1 | Before 2 | After 2 | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Center to Strat, noon | 10.160 | 9.691 | 10.412 | 9.760 | −5.4% |
| Strat to center, noon | 9.539 | 9.038 | 9.878 | 9.429 | −4.9% |
| Center to Strat, dusk | 13.672 | 12.478 | 14.465 | 13.361 | −8.2% |
| Sahara, 12:10 p.m. | 4.707 | 4.078 | 5.281 | 4.750 | −11.6% |
| Sahara, 10 p.m. | 6.287 | 5.247 | 6.809 | 5.433 | −18.4% |
| Last mixed row, y = −1663 | 3.821 | 1.578 | 4.152 | 1.826 | −57.3% |
| West, x = −1157 and y = −779 | 4.940 | 3.587 | 5.138 | 3.987 | −24.8% |
| Above Bellagio during its midnight show | 6.433 | 4.848 | 7.328 | 5.688 | −23.4% |
| Center, noon | 3.225 | 3.330 | 3.344 | 3.667 | +6.5% |
| Tropicana, noon | 4.564 | 4.725 | 4.858 | 5.127 | +4.6% |
| Airport, noon | 2.600 | 2.606 | 2.766 | 2.870 | +2.0% |
| Center to Tropicana, noon | 11.695 | 11.868 | 11.402 | 11.275 | +0.2% |

On longer center and Tropicana holds (960 frames each, twice), the changes narrowed to −0.2% and +0.3%. Two 360-frame Sahara holds per case saved 10.6% at noon, 14.5% between shows and 18.6% at night. Busy views still exceed the 4.17 ms CPU budget. In a separate `--tour-check` under load, 86 of 120 airport-bound frames and three of 120 northbound frames exceeded 16.67 ms elapsed.

Across 7,372 paired frames in 46 cases, every final pixel matched, along with source views, crops, keys, damage masks, reservations, coaches and aircraft counts. The replay covered arbitrary jumps, both signed seams, storm conditions, synthetic aircraft and a timetable fixture. The full backing plate matched on return. A rehearsal on `8701e23` with the same glyph change matched 1,748 more paired frames, including the new assistance and road work layers.

The guarded macOS suite passed 600 applicable tests and skipped two Linux-only cases. The portable suite passed 579 tests, a 56-frame simulation and both reference images. All 37 fixed RGB files matched byte for byte and `--north-check` passed 81 full redraw comparisons. Linux application code compiled to ARM64 and x86-64 objects. Runtime and presentation checks require a Linux host.

Four offline starts spent 338–401 ms of CPU preparing local assets, including 130–150 ms registering night lighting and 141–184 ms loading and checking maps. The first frame added 19–23 ms. Both hosts prepare these sources before presentation. Next measure whether background preparation improves startup and restart while preserving size and checksum checks.

To repeat the clipping and wind checks, run `blood test --release --guard -k 'plate clipping'` and `blood test --release --guard -k 'Northern views'`. Compare `--show-proof`, `--nye-proof`, `--event-check`, `--north-check` and `--south-check` under separate release directories with identical local inputs.

## Budget

[Issue 6](https://github.com/xberenguer/mini-world-blood/issues/6) sets a target of 25% of one core, then 20%. At 60 frames per second that allows roughly 4.17 ms and 3.33 ms of **process CPU** per frame respectively, including presentation work. Elapsed renderer time and actual CPU time measure different things. See [progress](../PROGRESS.md) for tested revisions and open checks.

## December 27 comparison

These are individual release runs of `--tour-check` at `6d36a0d` on Apple silicon and an ARM64 Linux VM on the same host, in milliseconds. Both retained every final pixel on a forced redraw. All 960 measured frames on each system finished under 16.67 ms in this run. The timing excludes display work.

| View | Mac mean | Mac p95 | Linux mean | Linux p95 |
| --- | ---: | ---: | ---: | ---: |
| Center | 2.427 | 4.797 | 1.868 | 2.106 |
| Tropicana | 2.631 | 3.290 | 2.199 | 2.646 |
| Airport | 0.752 | 0.789 | 0.756 | 0.891 |
| Southeast corner | 0.406 | 0.469 | 0.387 | 0.441 |
| East join | 3.023 | 3.895 | 2.604 | 3.077 |
| Moving to the airport | 7.713 | 9.340 | 7.542 | 8.487 |
| Airport dusk | 1.237 | 4.696 | 1.244 | 4.922 |
| Center at dusk | 3.650 | 5.776 | 3.681 | 5.434 |

An earlier Mac run before the merged sparse repaint, packed half steps and projection changes averaged 4.580 ms at the airport and 14.598 ms while moving. Nineteen moving frames exceeded 16.67 ms. The revisions include changes from both branches. These are indicative comparisons. Load can vary between runs.

In two 96-update AppKit window runs, mean drawing took 2.39 and 2.44 ms. Mean uploads took 5.06 and 4.50 ms. CPU time was 8.65 and 8.06 ms per update, above budget. Both had two gaps over 25 ms. The worst gaps were 65.9 and 67.7 ms. The startup and resize workload differs from steady viewing. Measure steady presentation, resource lifetime and upload costs next.

## Linux picture uploads

The Linux path in [onepic.blood](../src/onepic.blood) keeps at most three native pixel blocks, allocated on demand. Each holds 16.25 MiB of pixels. [GLib bytes](https://docs.gtk.org/glib/ctor.Bytes.new_with_free_func.html) own a reference until the last reader lets go. The uploader copies only rows of changed 40-pixel groups. The pending groups accumulate independently for each block. With all three busy the renderer falls back to a full copy. The frame dimensions, cadence and GTK damage region stay the same.

A paired ARM64 run with the same Strip data and timetable compared this change alone against `25de1b5`. Six runs of `--city-check` per build used a single efficiency core. Each run drew all 180 changing frames, averaging 4,499 changed cells. The table shows the median of the run means.

| Linux path | Bytes copied per frame | Time per frame |
| --- | ---: | ---: |
| Full immutable copy | 17,039,360 | 5.002 ms |
| Reusable blocks | 1,486,276 | 4.104 ms |

In a separate isolated Wayland test with local data only, two nine-second samples per build averaged 30.2% and 26.9% of one core respectively. The four runs reported 359 presentations each with zero discards. Short samples vary with load and CPU scheduling. A diagnostic build downloaded all 1,200 frames on the eight-scene tour from GDK and compared every RGB pixel with the renderer, including camera travel, while holding older pictures for 33 frames at a time. All matched.

## Parked aircraft on the desktop tour

See [Aircraft shadow cost](SHADOWS.md) for the 15-stop replay and the separate checks for shadows arriving ahead of an aircraft.

A profile of the eight-stop tour with the Terminal 1 tram layer found that aircraft bodies and shadows together took about 2 ms per held KLAS frame. The sun moved between almost every daytime update. [Stand drawing](../src/standstamp.blood) now retains the body colour and both blend weights for each covered pixel. It still computes every shadow and reads the actual underlying pixel after the moving ground and service layers. Changes of airframe, livery, location, heading, opacity or daylight require a new outline. Moving cameras, reports, pushbacks that change position, motion releases and full buffers use the complete renderer.

The first held stand allocates 128 slots of 256 paint records, 384 KiB of records plus keys and counts. Filling a slot forces a full redraw on its next use. This storage belongs to the projection cache. It never records or writes a background image.

A private Blood 0.0.22 release comparison on a shared Apple silicon Mac replayed the same 384-second tour with the tram layer, both map caches, the timetable, synthetic aircraft and a fixed initial local noon on December 27, 2026. Each pair alternated execution order. Times are mean process CPU per frame for shared scene rendering, excluding input, display and pacing.

| Camera | Updates | Before | After |
| --- | ---: | ---: | ---: |
| KLAS | 1,200 | 2.581 ms | 2.103 ms |
| MGM and Tropicana | 2,400 | 4.283 ms | 4.272 ms |
| Center | 2,400 | 3.545 ms | 3.546 ms |
| STRAT | 2,400 | 0.593 ms | 0.593 ms |
| Fremont | 1,200 | 1.348 ms | 1.348 ms |
| All holds | 9,600 | 2.596 ms | 2.534 ms |
| All moves | 1,920 | 9.449 ms | 9.401 ms |
| Entire tour | 11,520 | 3.739 ms | 3.679 ms |

The KLAS hold used 18.5% less CPU. Its share of the tour limits the overall saving to about 1.6%. Differences outside KLAS were small. Another 1,800 paired KLAS frames covered noon, sunset, a storm and night, with and without synthetic tracks. The measured saving ranged from 5.6% during stormy sunset to 26.8% at night without reports. Absolute times vary with concurrent work on this host.

All 13,320 pairs matched the final pixels, keys, damage, map samples, vehicle reservations, coach state and reported aircraft counts. Separate release binaries matched all 24 RGB proofs. Run `blood test --release --guard -k 'Held KLAS'` for changing pavement, clipped wings, a release, a covered gate, order changes and deliberate slot overflow. Check live presentation separately. The next shared bottleneck to measure is repeated south road reservation work at MGM and KLAS.

## Southern stops and travel

At the Tropicana stop (1360, 1060) only the lower-right 600 × 302 samples of the original 1280 × 832 plate are visible, plus 100 columns of the east wing. A noon profile of `2137a20` with the road changes in `639ae7c` averaged 4.52 ms of process CPU on a return to that stop. After 30 warm-up frames it measured 240 steps at a simulated 30 Hz with no timetable. Restoring the plate took 0.33 ms, its service layers 1.13 ms, the survey crop 0.39 ms and the southern layers 1.58 ms. The glyph renderer compared source strips in 0.33 ms and resampled 741 of 15,232 glyph groups in 0.31 ms. It already reuses most glyphs, so this change leaves those comparisons intact.

- [Plate clipping](../src/plateclip.blood) restores the visible rectangle including both neighbours of a half step. It skips the Wynn roof, Rio towers and Sphere when each is fully hidden. Cars beyond a nine-sample margin skip painting on the original plate. Dispatch, reservations, history, traffic lights, coach positions and independent wing paint continue. Hidden scratch pixels may be stale until the next view restores them. The original center and cameras outside the southern bounds use their existing paths.
- [Roof lettering](../src/stadiumlettering.blood) retains 742 nonempty world-space samples. The renderer still blends each visible stroke at the current exposure and marks its glyph dirty. In an isolated 2,000-call run after 10 warm-ups, lettering fell from 188 to 13 µs per call.
- [Luxor and Allegiant](../src/landmarks.blood) retain the clipped glass and shell only at identical camera coordinates and sunlight. The stadium also checks its event state. Transparent edges still sample the current background and the beacon still uses elapsed time. The three arrays together held up to 70,176 bytes of sample data per renderer, excluding vector and allocator overhead.

### Paired CPU measurements

These offline release checks ran on a **shared Apple silicon development host**. A private instrumented build ran two independent cities with `ab537ab` plus `639ae7c`, adding the three changes above only to the second path. Each frame alternated which city went first. Local dates run from December 2026 to May 2027. The table gives mean process CPU in milliseconds around `window_observations`, including scene, projection and foreground. Each run discarded 12 warm-ups and measured 100 frames per case, or 240 over eight seconds for each moving leg. The simulated step was 1/30 second. Change compares the sums of both run means. Wall time, display submission, polling and input handling are outside this measurement.

| Scene | Before 1 | After 1 | Before 2 | After 2 | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tropicana, Dec 27 noon | 6.643 | 4.146 | 6.718 | 4.398 | −36.1% |
| Tropicana, Dec 28 quiet | 5.741 | 3.342 | 6.157 | 3.494 | −42.5% |
| Tropicana, Jan 2 arrivals | 7.347 | 4.752 | 7.887 | 5.037 | −35.7% |
| Tropicana, Dec 27 kickoff | 7.758 | 4.439 | 7.135 | 4.014 | −43.2% |
| Tropicana, May 21 concert | 10.088 | 6.956 | 9.466 | 6.328 | −32.1% |
| Tropicana, half step at dusk | 11.499 | 8.664 | 11.939 | 8.967 | −24.8% |
| Tropicana, storm with aircraft | 8.957 | 6.424 | 8.662 | 6.163 | −28.6% |
| Tropicana to airport | 13.823 | 12.522 | 13.808 | 12.583 | −9.1% |
| Airport to Tropicana | 13.978 | 12.766 | 13.993 | 12.728 | −8.9% |
| Airport hold | 2.626 | 2.660 | 2.819 | 2.842 | +1.0% |
| Center, noon | 3.349 | 3.357 | 3.431 | 3.443 | +0.3% |
| Center, New Year's Eve | 3.996 | 3.909 | 3.796 | 3.830 | −0.7% |

The airport and central controls varied by about 1% or less. Heavy mixed views and travel still exceed the 60 Hz CPU target before presentation. Profile moving projection and the remaining visible road work next. Repeat the native presentation measurements on a quiet machine before estimating whole-process load.

Both runs matched across 23 cases and 5,712 paired frames including warm-ups. The checks compared every final pixel, the source view, projection keys, dirty regions, terrain when enabled, active and outgoing reservations, coach state and reported aircraft counts. Cases included clipped lettering, crossing x=2760 in both directions, irregular camera and clock jumps, synthetic aircraft, a timetable fixture, rain and time controls. Returning to the Strip also checked the complete backing plate.

Use `blood test --release --guard` to repeat the synthetic checks, or filter with `-k 'South plate'`, `-k 'Cached stadium'`, `-k 'Cached landmark'` and `-k 'Airport holds'`. With the same local inputs, run `--frame-check` and `--tour-check`. The tour now also discards the two panels and roof lettering before each final cold redraw. Compare the output of `--show-proof`, `--nye-proof`, `--event-check` and `--south-check` between release builds in separate directories. The paired check matched all 26 RGB files byte for byte.

A separate comparison on `a4f96b5` included northern and western map coverage, the Harrah’s entrance and the evening coupe. It matched another 1,488 paired frames across 30 cases. These included both sides of y=−1664 and x=−198, the eight-stop tour sampled every 960 ms, and frequent jumps between Downtown, Tropicana and the center. With both maps installed, all 14 `--tour-check` cases and the 36 views and 36 full redraw comparisons in `--north-check` passed.

The final integration at `524daa4` uses the north preview flag and the new traffic batches from `1bfb330`. A separate 4,096-frame paired run compared both sets of reservations, vehicle state, source samples, final RGB, projection keys and damage, including jumps across the boundary at Sahara. Every pair matched. With a 960 ms sample interval on the 384-second tour, mean process CPU time per frame fell from 5.970 to 5.168 ms. Tropicana at noon fell from 7.441 to 4.889 ms. Sahara itself varied from 5.136 to 5.149 ms by day and 6.838 to 6.925 ms at night. The development Mac was also running other builds. These figures exclude the display server.

The macOS and Linux release suites passed 567 and 564 cases. The portable suite passed 546, both 56-frame simulations and four reference images. The native builds matched all 37 fixed scenes and both terrain caches.

## Shared GL textures

[texring.blood](../src/texring.blood) keeps three RGB textures and three pixel unpack buffers. Each buffer remembers its last complete image. The renderer copies every changed or erased band since the last time that slot was used. A single upload transfers the complete image from the buffer. The [GDK builder](https://docs.gtk.org/gdk4/method.GLTextureBuilder.build.html) receives a [sync object](https://docs.gtk.org/gdk4/method.GLTextureBuilder.set_sync.html) for that upload. A slot stays busy until the reader releases it.

The Linux executable links libGL. It tries desktop GL 3.2 and can switch to memory textures on startup or mid-frame. A busy third slot or an upload failure starts the memory path with a full copy. The macOS presentation code is separate.

Run `./projector --texture-check` on Linux with a GDK display. This opens no window. It compares 1,200 images against the CPU pixels, holds three snapshots, forces a transition to memory and checks all four images. Exit status 2 means the GL test could not run. The log distinguishes an unavailable display from a verified memory fallback.

Four alternating pairs of nine-second measurements at 2560 × 1664 on an isolated ARM64 Wayland output averaged 19.86% of one CPU core with memory textures and 13.81% with GL. Each sample used the same offline Strip view after a one-second warmup. The compositor ran near 62 Hz. The measurement covers the wallpaper process. GPU energy, driver activity in other processes and the cost of other scenes can differ. Separate screen captures at the Strip, KLAS and Downtown matched all 4,259,840 pixels on both paths.

## Strip vehicles

In a 30 Hz Strip traffic profile, the road pass took a median 0.61 ms of a 1.39 ms frame. Temporarily omitting the main road vehicles and their lamps for diagnosis reduced that pass to 0.09 ms. The [shared renderer](../src/cars.blood) now clips each destination row before working on its pixels. Even a freight vehicle covers at most 15 columns. Projection, squared distance and lamp arithmetic inside that row use proven bounds. Destination slices, address calculations and the conversion of road coordinates remain checked. Both renderers below drew the entire scene.

Run `blood test --release --guard -k 'Fleet rows' -k 'Full sprites'` for the independent [sprite comparisons](../src/fleetfasttests.blood). The tests combine all 256 subpixel positions with eight vehicle types and 12 headings for 24,576 comparisons. They also cover both bridge levels, the two side strips, upper-byte pixels, extreme signed inputs and partial rows. Nine focused tests passed under both AddressSanitizer and UndefinedBehaviorSanitizer.

An offline Blood 0.0.22 release replay on Apple silicon compared `f2305fe` with `21d2dfb`, alternating which renderer ran first on every frame. Both used the same Strip and margin images, three survey maps, solar relief and Deuce timetable. Each view ran three times in clear weather and three times with simulated 2/8 cloud, a 7-knot west wind and 15 synthetic tracks. The middle trial reversed the weather order. Each run discarded ten warm-up frames and measured 120, for 720 pairs per view and rate.

Times are mean process CPU milliseconds from input to the complete 2560 × 1664 raster. The replay excludes startup, comparisons, uploads, display scheduling and WindowServer. The rates set the simulated clock interval. Times of day are Pacific in December 2026.

| View | 30 Hz, before → after | Change | 60 Hz, before → after | Change |
| --- | ---: | ---: | ---: | ---: |
| Strip, Dec 27 noon | 1.346 → 1.248 | −7.3% | 1.223 → 1.134 | −7.3% |
| Noon at −198 | 1.485 → 1.380 | −7.1% | 1.392 → 1.287 | −7.5% |
| Noon at +200 | 1.431 → 1.337 | −6.6% | 1.385 → 1.278 | −7.7% |
| Noon, advancing 13 pixels with wraparound | 3.841 → 3.732 | −2.8% | 3.695 → 3.588 | −2.9% |
| Twilight, Dec 26 16:33 | 2.887 → 2.767 | −4.1% | 2.584 → 2.468 | −4.5% |
| Traffic, Dec 26 21:09:30 | 1.455 → 1.363 | −6.3% | 1.468 → 1.379 | −6.1% |
| Fountains, Dec 26 23:46:22 | 2.145 → 2.048 | −4.5% | 2.128 → 2.034 | −4.4% |
| Night, Dec 27 20:01 | 2.473 → 2.356 | −4.7% | 2.368 → 2.262 | −4.4% |
| Mean of all eight views | 2.133 → 2.029 | −4.9% | 2.030 → 1.929 | −5.0% |

All 12,480 pairs, including warm-ups, matched final pixels, source buffers, glyph keys, damage, reservations, bus positions and guest outings. An additional 4,180 pairs matched in a replay that added New Year, a rainstorm and clock changes including a return to live time. The two in-memory guest ledgers also matched at 15-frame intervals and at the end of each run.

The three trials saved 4.8–5.0% of mean frame CPU time at 30 Hz and 4.8–5.2% at 60 Hz. For the 60 Hz pan, the 95th percentile fell from 4.182 ms to 4.008 ms, close to the 4.17 ms budget for a quarter of one CPU core. The next measurement should include uploads and presentation on each desktop and record actual frame intervals.

### Survey registration work

West Hall bounds the first possible roof intersection before casting in
3 m steps. The site mask first checks the largest character rectangle.
If that 10 × 14 patch has no holes, every alignment is safe. Borders and
interior gaps still use individual checks. Run
`blood test --release --guard -k 'West Hall' -k 'Valley site' -k 'South Point'`
to exercise all 101,728 West Hall rays and compare site permissions with
a direct scan of every glyph on solid, perforated and clipped samples.

A local Blood 0.0.22 release probe on Apple silicon alternated each old
and new builder in one process. After four warm-up pairs, median thread
CPU across 24 pairs fell from 9.171 to 7.625 ms for West Hall relief and
13.544 to 8.241 ms for the South Point model, a site mask consumer.
Every pair agreed on checksums over West Hall day, night and detail
samples plus South Point palette colors, coverage, cell masks, relief
and accent powers. These figures isolate one-time geometry work when
registering a survey. Browser startup and frame rates were outside the
timed sections.

## Regional camera motion

On a [prepared full map](BROWSER.md#stage-the-optional-region), run
`./projector --ridge-motion-check` on Linux or macOS. This headless
diagnostic never touches the live camera. It traverses 17 paths at a
fixed simulated 60 Hz with 30 warm-up frames and 120 measured frames
each. Each path ends with a printable-ASCII check and a pixel comparison
against a redraw with the terrain, house paint and glyph keys invalidated.

A visible miss means a newly visible tile needed drawing as the camera
reached it. Time spent preparing a future tile counts toward the frame
time. A static view can still have weather or time changes.

The same 2,550 frames on the 43,200-building survey matched pixel
signatures with and without preparation. In each of two runs, the eleven
continuous paths had 164 visible misses before the change and zero after
warm-up with it. The deliberate 957-pixel jumps still needed 69. Timing
varied with the host load. These are counts of frames taking longer than
16.67 ms out of 1,320 moving frames on one Mac.

| Test order | Original | With preparation |
| --- | ---: | ---: |
| Original first | 69 | 36 |
| Preparation first | 13 | 3 |

The timing covers `window_frame` only. The compositor, presentation and
per-frame comparison are outside the interval. The 95th percentile went
from 16.95 to 14.10 ms in the first pair and from 6.95 to 8.08 ms in the
second. Keep both orders when measuring future changes.
