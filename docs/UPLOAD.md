# Mac frame delivery

The Mac host presents the shared 512 × 238 glyph grid as one 2560 × 1664 image. The window retains aspect fit as its backing size and scale change. The renderer, time controls, map resolution and Linux presentation are unchanged.

## Repeatable checks

Build a release and run these commands from a local directory containing the prepared plates. Each command opens and closes its own normal window. The sustained checks leave the window at its first size and run offline with an empty bus timetable.

| Command | Scene | Measured submissions |
| --- | --- | ---: |
| `./projector --window-check` | Animation and three scripted resizes | 96 at 60 Hz |
| `./projector --steady-copy` | Central Strip using a full image copy | 600 at 60 Hz |
| `./projector --steady-window` | Same central scene using the surface pool | 600 at 60 Hz |
| `./projector --steady-trip` | Tropicana, eight seconds of travel, then KLAS | 600 at 30 Hz |

The sustained runs skip 30 warm-up submissions. The first measured simulation step is noon in Las Vegas on December 27, 2026. Trip mode needs the prepared southern map. Moving or resizing the window in a way that changes its backing dimensions or scale invalidates the sustained check. Run each mode separately with the window visible.

Process CPU includes the host loop and excludes WindowServer. Upload includes packing, the transaction and the flush. A gap means consecutive completed submissions took over 1.5 nominal periods. Core Animation can still hold an image after submission. These timings cannot establish physical scanout times.

### Reading the window check

`--window-check` buffers one row per submission and writes all 96 rows to stderr after measuring the run. Each `Window frame` row starts with its frame number and elapsed interval in microseconds. Row 1 starts at the loop timer and ends with the first submission. Only intervals from row 2 onward count toward the worst gap. Row 2 includes the initial window show. Rows 25, 49 and 73 include the three scripted resize calls, which follow submissions 24, 48 and 72.

| Columns | Wall time included |
| --- | --- |
| `show`, `resize` | Time inside the initial AppKit show or the preceding size request |
| `poll`, `dispatch` | Waiting for events or a deadline, then handling events and checking the window, accumulated across early wakes |
| `draw` | Scene, raster and backing checks, including any draw with no submission |
| `proof` | Snapshot of the first raster before submission, then RGB comparisons until the first visible change |
| `pack`, `transaction` | Preparing the surface or fallback image, then handing it to the layer and flushing the transaction |
| `other` | Remaining interval time, including loop bookkeeping and autorelease pool drains |

The final two columns count transferred KiB and fallback copies in that interval. Each duration is rounded down independently to whole microseconds. The summary excludes the test's pixel comparison from both draw and upload. Check the rows around a long gap before attributing it to resizing. The timing table runs only in this diagnostic mode.

Two 1× window checks on a shared Apple silicon Mac both detected animation and all four backing sizes. Both used one scanline per copy during complete uploads. Times below are wall milliseconds.

| Frame | Interval, run 1 | Interval, run 2 | Selected operation | Run 1 | Run 2 |
| ---: | ---: | ---: | --- | ---: | ---: |
| 1 | 56.46 | 68.22 | First layer transaction | 43.68 | 47.51 |
| 2 | 62.76 | 72.16 | Event polling after show | 40.44 | 49.03 |
| 3 | 30.22 | 42.61 | Event dispatch | 18.18 | 25.25 |
| 25 | 17.72 | 19.13 | Resize to 820 × 384 | 2.56 | 4.00 |
| 49 | 16.43 | 17.91 | Resize to 430 × 550 | 2.05 | 2.25 |
| 73 | 16.15 | 17.74 | Resize to 800 × 520 | 2.15 | 2.56 |

The two runs recorded two and four intervals above 25 ms. All occurred by frame 16. The sole fallback copy took place in a 17.79 ms interval. No scripted resize crossed the gap threshold. A prolonged mouse drag and a move between displays of different scales still need separate checks.

### Desktop display checks

The desktop window checks the main display bounds on the first active tick after a second has elapsed, even when the view is quiet or fully covered. This lets the window recover if a display change leaves it off screen. Hidden and minimized windows pause the check. On return, one check covers the elapsed time. The host resizes only its own window when the bounds differ.

Previously the host used every thirtieth image submission as the trigger. A stationary scene can leave the count unchanged, either missing the check or repeating it on every tick. In a private replay of a 15-stop valley preview, 11,502 of 14,400 ticks submitted an image. Replaying this sequence at 30 Hz reduced the longest interval between checks from 755 ticks to 30. Run `blood test --release --guard -k 'Desktop display checks'` to exercise quiet time, covered windows and restart with a simulated clock.

## Ownership and correctness

[macimage.blood](../src/macimage.blood) allocates up to three private BGRA surfaces on demand. The full pool holds 48.75 MiB of pixels and 5,712 bytes of damage masks, excluding system bookkeeping. Each slot tracks 238 rows of 64 bits. Each bit spans eight glyphs, including any foreground paint or erasure.

Every changed frame must reach `mac_surface`, including when all three surfaces are busy. The [shared staging function](../src/onepic.blood) adds its damage to all slots before the host looks for a writable surface. Only the chosen slot clears its rows. A busy slot catches up in one pass when it becomes available. New surfaces and frames with missing or empty damage maps get a complete copy.

The layer's current surface is excluded from writes. The host checks [IOSurfaceIsInUse](https://developer.apple.com/documentation/iosurface/iosurfaceisinuse%28_%3A%29) before locking and again before writing. CPU access ends at unlock. The upper padding byte becomes opaque in the surface. The original display profile is serialized into [IOSurfaceColorSpace](https://developer.apple.com/documentation/iosurface/kiosurfacecolorspace) and checked before the first transfer.

When every slot is busy or the surface layout or profile is unavailable, the host sends an immutable Core Graphics copy. A failed allocation limits the pool to earlier slots for the rest of that run. Shutdown releases the host's references while other owners retain their own.

Run `blood test --release --guard -k 'Retained Mac surfaces' -k 'Upload keys' -k 'The steady Mac windows'` without artwork. The native checks deliberately hold all slots, inspect the old copy after a source change, verify the exact size and contents of a catch-up update, cover absent row metadata and restart while an old image is retained. They simulate pressure without exhausting system memory.

## Measurements and next steps

### Shared damage masks

The previous pool compared 121,856 glyph keys per upload and retained 2,924,544 bytes of keys. The new pool uses the changed groups already produced by projection and foreground painting. A group that changes and then reverts between uses of a slot can now be copied again. The largest increase in average transfer size in these tests was 4.2 KiB at Tropicana.

Two separate Apple silicon release builds compared the upload functions at `24141f5` and `f6bb18b`. A local offline replay alternated builds after every 12 updates, reversed the starting order for the second pass and simulated 30 Hz with an empty timetable. Each pass covered 12 scenes and 2,040 measured updates, with 12 warm-ups per scene. The table shows process CPU in µs per call to `mac_surface` on a shared development machine. It excludes rendering, AppKit and readback. Both passes saw a reduction in every scene.

| Selected scene | Updates per pass | Old, pass 1 | New, pass 1 | Old, pass 2 | New, pass 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Center | 120 | 672 | 473 | 647 | 467 |
| Tropicana | 120 | 760 | 526 | 660 | 442 |
| Airport | 120 | 325 | 186 | 364 | 183 |
| Fremont | 120 | 267 | 69 | 205 | 52 |
| Tropicana to airport | 240 | 3284 | 2994 | 1961 | 1824 |
| North Strip to Fremont | 240 | 2920 | 2643 | 2081 | 1933 |
| Center to Tropicana at sunset | 240 | 3104 | 2893 | 2054 | 1891 |

Separate readbacks checked every byte of both surfaces against the renderer with opaque alpha. All 2,496 frames across 24 cases matched on the original map and again with Downtown traffic, including the New Year event. A further 1,120 updates exercised 70 pool restarts and 70 forced copy fallbacks. All 1,050 returned surfaces matched, including the first update after each fallback.

### Paired AppKit runs

A second comparison kept the scene at `3e42f9a` and varied only the host upload path. We ran each sustained mode with the compositor active, first old then new and then new before old. Each trial used 600 measured submissions at 1280 × 832, 1×. These are process CPU times in µs per update. Upload includes packing and the transaction. Total includes rendering and the rest of the process.

| Mode | Pass | Old upload | New upload | Old total | New total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Center, 60 Hz | 1 | 873 | 452 | 4075 | 3081 |
| Center, 60 Hz | 2 | 652 | 642 | 3240 | 3814 |
| Southern trip, 30 Hz | 1 | 1304 | 1037 | 7107 | 6230 |
| Southern trip, 30 Hz | 2 | 1523 | 964 | 7449 | 5790 |

All eight runs kept one backing size with zero fallback copies and zero gaps by the rule above. Trip upload CPU fell by 20% and 37% in the two passes. In the second center run, upload CPU changed little and drawing the same scene took longer. The machine was shared. A sustained workload on an otherwise idle Mac and verification on a physical Retina display would clarify how much of the change reaches the full application.

### Initial comparison

An initial Apple silicon comparison with Blood 0.0.22 and a 1280 × 832 backing used the scene at `6d36a0d`. Each row measured 600 submissions after 30 warm-ups. These prototype runs advanced the scene clock with elapsed time. The commands above now use a fixed simulation step for repeated comparisons.

| Scene | Process CPU, one core | Upload CPU per update | Gaps | Longest interval |
| --- | ---: | ---: | ---: | ---: |
| Center, copied | 44.3% | 4.402 ms | 0 | 20.24 ms |
| Center, pooled | 24.3% | 0.657 ms | 0 | 18.35 ms |
| Southern trip, pooled | 20.2% | 1.295 ms | 0 | 44.15 ms |

An offline comparison checked 288 frames across both stops, travel, sunset and the return to the center. Every RGB sample matched the immutable reference at 1280 × 832 and 2560 × 1664 with the same interpolation and display profile, including 72 forced copies. Repeating with 36 pool starts also matched. Ten detached layer captures matched through resizing and restoration with explicit high-quality interpolation. The second scale was simulated. Physical Retina testing and a new comparison after adding southern traffic remain useful.

### With the December traffic and underpass update

Blood 0.0.22, Apple silicon, 1280 × 832 at 1×. The renderer was based on `e3ef13f`. Each row used a fixed simulation step, 30 warm-ups and 600 measured submissions in the order listed. All five runs held one backing size and used zero fallback copies. The two pooled center runs transferred 830 and 845 KiB per frame compared to 16,640 KiB in copy mode. Other work was running on the test machine. CPU and wall time vary.

| Scene | Rate | Process CPU per update | One core | Upload CPU per update | Longest interval | Gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Center, pooled | 60 Hz | 4.124 ms | 24.7% | 0.619 ms | 19.397 ms | 0 |
| Center, copied | 60 Hz | 8.447 ms | 50.7% | 5.108 ms | 20.145 ms | 0 |
| Southern trip, pooled | 30 Hz | 8.836 ms | 26.5% | 1.575 ms | 43.458 ms | 0 |
| Center, copied | 60 Hz | 6.947 ms | 41.7% | 4.026 ms | 19.839 ms | 0 |
| Center, pooled | 60 Hz | 3.754 ms | 22.5% | 0.897 ms | 19.370 ms | 0 |

Both center runs met the first 25% target. Neither reached 20%. The trip used the desktop rate and includes full camera movement. Two separate 96-update window checks each covered four backing sizes with five and one submission gaps over 25 ms respectively. The longest intervals were 62.1 and 55.2 ms.

### Shared renderer

`--frame-check` timed 120 frames in each scene. The columns below are elapsed microseconds per frame. The patch-copy benchmark is a separate stage in this diagnostic. The preceding table measures the actual AppKit upload. Rounding and bookkeeping affect totals.

| Mac view | Scene | Camera | Glyphs | Foreground | Patch copy | Total | Debian total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Center | 1519 | 0 | 526 | 176 | 386 | 2609 | 3064 |
| West | 1404 | 388 | 490 | 170 | 358 | 2812 | 3476 |
| East | 1436 | 491 | 492 | 168 | 374 | 2962 | 3553 |
| Moving | 1665 | 415 | 5106 | 189 | 1289 | 8665 | 9364 |
| Twilight | 2078 | 0 | 736 | 340 | 561 | 3717 | 4234 |
| Traffic | 1851 | 0 | 616 | 105 | 498 | 3072 | 3341 |
| Fountains | 3024 | 0 | 760 | 386 | 579 | 4750 | 4389 |

Both hosts matched the eight forced redraws in `--tour-check`. The Mac moving segment averaged 12.071 ms with 16.312 ms p95 and six frames over 16.67 ms. The ARM64 Debian VM averaged 8.887 ms with 10.460 ms p95 and none over 16.67 ms. A separate GDK sample in headless Sway confirmed 359 presentations in 6.437 seconds, 13 gaps over 25 ms and no discards. It exercised pointer input, the single-writer lock, a clock hold, a live reset and camera restoration after restart. This host comparison uses the same prepared data and 20 matching offline frames, including five event frames.

Next, profile full-camera movement and traffic on a busy evening. Check physical Retina presentation, external displays and the live network workload separately.
