# Mac frame delivery

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437795200,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.gif?v=vegas1" alt="The Bellagio fountain display changes in front of the hotel." width="540"></picture></a>

[Open the fountain view](https://xberenguer.github.io/mini-world-blood/#view=1798437795200,0,0) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/bellagio-view.webp?v=vegas1) · The clip shows the moving part of the frame. The upload tests below measure the Mac display path.

The Mac host presents the shared 512 × 238 glyph grid as one 2560 × 1664 image. The window retains aspect fit as its backing size and scale change. The renderer, time controls, map resolution and Linux presentation are unchanged.

## Repeatable checks

Build a release and run these commands from a local directory containing the prepared plates. Each opens and closes its own resizable window. The sustained checks leave the window at its first size and run offline with an empty bus timetable.

| Command | Scene | Measured submissions |
| --- | --- | ---: |
| `./projector --window-check` | Animation and three scripted resizes | 96 at 60 Hz |
| `./projector --steady-copy` | Central Strip using a full image copy | 600 at 60 Hz |
| `./projector --steady-window` | Same central scene using the surface pool | 600 at 60 Hz |
| `./projector --steady-trip` | Tropicana, eight seconds of travel, then KLAS | 600 at 30 Hz |

The sustained runs skip 30 warm-up submissions. The first measured simulation step is noon in Las Vegas on December 27, 2026. Trip mode needs the prepared southern map. Moving or resizing the window in a way that changes its backing dimensions or scale invalidates the sustained check. Run each sustained mode separately with its window visible.

Process CPU includes the host loop and excludes WindowServer. Upload includes packing, the transaction and the flush. A gap means consecutive completed submissions took over 1.5 nominal periods. Core Animation can still hold an image after submission. These timings cannot establish physical scanout times.

### Resizable window startup

`--city` and `--city-weather` retain their ordinary foreground windows. The scripted `--window-check` uses an accessory window behind normal windows. It ignores clicks, disables restoration for that window and fails if it gains focus. All three modes use the same first-image and resize path.

A packaged app can receive a hide notification on its first event poll. For the check alone, the window stays visible when that happens. The check still fails on a hidden or minimized **window**, activation or a changed placement. It never unhides the application. It withholds queued application-activation events from the diagnostic’s own event loop and reports their count. Both before and after polling it checks actual focus and placement. Normal windows and desktop input keep their existing dispatch. Test a signed bundle as well as the standalone command with `"Mini World.app/Contents/MacOS/Mini World" --window-check`. The menu and resources should load before the four sizes appear in the trace.

With registered margins, one [Blood task](../src/macstartup.blood) reads the local map while the main thread starts AppKit. Two immediate event polls can take tens of milliseconds even with no events. The main thread can do this work during an active read. The initial peeks stop after two calls, at the first queued event or when the worker finishes. If the read is still active, the main thread prepares the hidden window and attaches its layer. It can peek once more if preparation succeeded, the read is still active and no event was already queued. All peeks request zero wait and leave input queued. The first draw uses the joined result, including the usual fallback for missing or invalid data. Ordering still follows the first submission. Desktop and sustained runs keep sequential startup.

In four fresh processes per path on a shared Apple silicon Mac, median time through the first raster fell from 434 to 339 ms. The map and AppKit portion fell from 284 to 186 ms. Median peak memory footprint went from 358.5 to 359.2 MiB. One pair reversed by 2.6 ms amid variation in plate decoding time. The comparison alternated order, reused the same local files, left the system file cache alone and kept both paths offscreen.

All 666 paired frames matched across full, south-only, unreadable, corrupt and missing maps and a run without margins. With a single worker and with the inline task provider, another 186 frames per run matched on the full map. A simulated AppKit refusal still joined the worker. Separate releases before and after the change produced 55 byte-identical proof images. Run `blood test --release --guard -k 'Window preflight' -k 'Window check is nonactivating' -k 'An unavailable extension'` to check the launch conditions and fallback.

### Reading the window check

The startup line measures from command dispatch through the call ordering the window. It includes the time before the loop and reports the number and cost of launch peeks. The 96 intervals still begin at the loop timer. They have no warm-up exclusions.

The preflight line measures the whole parallel map and AppKit phase and the part spent waiting at the join. It also times window creation through attaching the layer and records whether the launch peeks encountered a queued event. The second submission line gives elapsed time from the same command start to the end of submission 2. It counts polls between the first two submissions and shows the wait requested for the first one, its measured cost and whether AppKit reported the application hidden after dispatch. A late first frame can leave zero requested wait. These lines are emitted after all 96 submissions.

The overlap line reports whether preparation began during an active read and whether the optional layer peek ran. Its duration is included in the total launch polls. Overlapping stages share wall time. Compare the command-to-order and command-to-second times directly.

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

On `8d04c56` a 1× check reported 1.296 s through ordering, including 23.36 ms in two launch peeks. The first submission took 37.48 ms. All 96 submissions completed with four backing sizes, RGB animation and no fallback copies. The first resize call took 2.38 ms within a 16.20 ms interval. Frame 2 was the longest gap at 20.70 ms. An earlier instrumented run had one 25.53 ms gap. These accessory checks exclude foreground activation and interactive dragging. Repeat those separately in a regular window.

Two earlier 1× foreground checks on a shared Apple silicon Mac both detected animation and all four backing sizes. Both used one scanline per copy during complete uploads. Times below are wall milliseconds.

| Frame | Interval, run 1 | Interval, run 2 | Selected operation | Run 1 | Run 2 |
| ---: | ---: | ---: | --- | ---: | ---: |
| 1 | 56.46 | 68.22 | First layer transaction | 43.68 | 47.51 |
| 2 | 62.76 | 72.16 | Event polling after show | 40.44 | 49.03 |
| 3 | 30.22 | 42.61 | Event dispatch | 18.18 | 25.25 |
| 25 | 17.72 | 19.13 | Resize to 820 × 384 | 2.56 | 4.00 |
| 49 | 16.43 | 17.91 | Resize to 430 × 550 | 2.05 | 2.25 |
| 73 | 16.15 | 17.74 | Resize to 800 × 520 | 2.15 | 2.56 |

The two runs recorded two and four intervals above 25 ms. All occurred by frame 16. The sole fallback copy took place in a 17.79 ms interval. No scripted resize crossed the gap threshold. A prolonged mouse drag and a move between displays of different scales still need separate checks.

### Comparing signed starts

Build a control and a candidate from the same release configuration. Give both the same resource hashes, bundle identity and signing policy. Keep the display, foreground app and file caches undisturbed. Run the signed executable with `--window-check` directly, once per process, saving each complete stderr log. Alternate control, candidate, candidate, control and then reverse the order for the next four. Run any unbundled comparison separately.

Require all 96 rows, four backing sizes, changing RGB and the inactive, click-through placement check on every run. Keep the first launch and report failures. Compare the paired command-to-order and command-to-second times, frame 2 interval, show, first poll request and cost, and all later gaps above 25 ms. Check the overlap line for skipped work. A shorter second interval on its own cannot establish a faster launch.

Four paired signed starts on an Apple silicon Mac compared `7b78e98` with `dd9a434` using identical map and image inputs. The candidate ordered its window and submitted its second frame earlier in all four pairs. Its extra peek ran each time. There were no fallback copies. Times below are medians in milliseconds.

| Measurement | Control | Overlapped |
| --- | ---: | ---: |
| Command to window ordering | 2,395 | 2,287 |
| Command to second submission | 2,429 | 2,320 |
| Second frame interval | 42.9 | 33.1 |
| First poll after ordering | 30.2 | 25.0 |
| 95th percentile after frame 2 | 17.8 | 18.3 |

All eight starts had one interval above 25 ms at frame 2 and none later. The sample supports a quicker start on this configuration. It shows no improvement in sustained frame pacing. The desktop background keeps its previous startup sequence.

### Desktop display checks

The desktop window checks the main display bounds on the first active tick after a second has elapsed, even when the view is quiet or fully covered. This lets the window recover if a display change leaves it off screen. Hidden and minimized windows pause the check. On return, one check covers the elapsed time. The host resizes only its own window when the bounds differ.

Previously the host used every thirtieth image submission as the trigger. A stationary scene can leave the count unchanged, either missing the check or repeating it on every tick. In a private replay of a 15-stop valley preview, 11,502 of 14,400 ticks submitted an image. Replaying this sequence at 30 Hz reduced the longest interval between checks from 755 ticks to 30. Run `blood test --release --guard -k 'Desktop display checks'` to exercise quiet time, covered windows and restart with a simulated clock.

## Ownership and correctness

[macimage.blood](../src/macimage.blood) allocates up to three private BGRA surfaces on demand. The full pool holds 48.75 MiB of pixels and 5,712 bytes of damage masks, excluding system bookkeeping. Each slot tracks 238 rows of 64 bits. Each bit spans eight glyphs, including any foreground paint or erasure.

Every changed frame must reach `mac_surface`, including when all three surfaces are busy. The [shared staging function](../src/onepic.blood) adds its damage to all slots before the host looks for a writable surface. Only the chosen slot clears its rows. A busy slot catches up in one pass when it becomes available. New surfaces and frames with missing or empty damage maps get a complete copy.

The layer's current surface is excluded from writes. The host checks [IOSurfaceIsInUse](https://developer.apple.com/documentation/iosurface/iosurfaceisinuse%28_%3A%29) before locking and again before writing. CPU access ends at unlock. The upper padding byte becomes opaque in the surface. The original display profile is serialized into [IOSurfaceColorSpace](https://developer.apple.com/documentation/iosurface/kiosurfacecolorspace) and checked before the first transfer.

When every slot is busy or the surface layout or profile is unavailable, the host sends an immutable Core Graphics copy. A failed allocation limits the pool to earlier slots for the rest of that run. Shutdown releases the host's references while other owners retain their own.

Run `blood test --release --guard -k 'Retained Mac surfaces' -k 'Upload keys' -k 'Mac upload pairs' -k 'The steady Mac windows'` without artwork. The native checks deliberately hold all slots, inspect the old copy after a source change, verify the exact size and contents of a catch-up update, cover absent row metadata and restart while an old image is retained. They simulate pressure without exhausting system memory.

## Measurements and next steps

### Pairing full scanlines

When all 64 groups in a band need updating, the Mac upload path joins it to any following full bands. The source and locked surface both have a stride of 2,560 pixels, so one copy can span two complete scanlines. A run with an odd number of lines ends in a single-line copy. Partial bands still use horizontal spans. A complete image takes 832 copies instead of 1,664, with the same bytes transferred. The temporary array grows from 10 to 20 KiB per active upload. The surface pool keeps its existing size. Clang reported 12,368 and 22,624 bytes of stack in an isolated arm64 packing test before and after the change.

A private Blood 0.0.22 release replay on a shared Apple silicon Mac used the eight-stop tour at `1a928d2` and a separate 15-stop valley preview. Each route ran twice at 30 updates per simulated second, with the same maps, Deuce timetable, simulated aircraft and simulated weather for each pair. Both upload functions processed the same input on every changed frame. They alternated which went first and reversed that order on the second pass.

The table combines both passes per route. Times are mean process CPU microseconds per simulated tick for `mac_surface`, including the pool, lock, packing and unlock. An unchanged frame with no backing change skips the upload and contributes zero. Scene drawing, readback, AppKit, Core Animation and GPU work are excluded.

| Tour | Camera | Ticks | Uploads per version | Before, µs | After, µs | Change |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Eight stops | Dwell | 19,200 | 19,200 | 336.1 | 308.9 | -8.1% |
| Eight stops | Travel | 3,840 | 3,840 | 2,500.2 | 1,892.5 | -24.3% |
| Eight stops | All | 23,040 | 23,040 | 696.8 | 572.9 | -17.8% |
| Fifteen stops | Dwell | 21,600 | 15,840 | 194.6 | 196.3 | +0.8% |
| Fifteen stops | Travel | 7,200 | 7,164 | 2,447.1 | 1,870.9 | -23.5% |
| Fifteen stops | All | 28,800 | 23,004 | 757.7 | 614.9 | -18.8% |

All 46,044 uploads per version agreed on byte counts. The other 5,796 ticks required no surface work. At 30 ticks per second the mean savings correspond to about 0.37 and 0.43 percentage points of one CPU core across the respective tours. The largest gains came during camera travel.

Separate tests alternated the two implementations on the same surface with fixed damage patterns. Each transfer included a lock and unlock. The masks below control exactly which pixels were eligible for copying.

| Damage | Transfers per version | KiB per transfer | Before, µs | After, µs | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complete frame | 160 | 16,640.0 | 1,529.0 | 931.1 | -39.1% |
| One gap every third band | 160 | 16,552.8 | 1,537.3 | 1,219.9 | -20.7% |
| Short spans in two of three bands | 480 | 682.5 | 53.1 | 53.2 | +0.2% |
| Scattered groups and isolated full bands | 480 | 4,835.3 | 946.8 | 889.2 | -6.1% |
| Complete bands near the edges | 480 | 680.0 | 41.1 | 35.9 | -12.8% |
| One or two groups every fifth band | 480 | 103.6 | 10.3 | 10.4 | +1.7% |
| Alternating groups on every band | 160 | 8,320.0 | 1,232.5 | 1,281.5 | +4.0% |

Short sparse updates changed by about 0.1 µs. The most fragmented case cost 49 µs more per transfer. Its alternating groups leave no complete bands to combine. Host load varied across trials. Compare within each row.

In a separate readback over 1,472 ticks, all 1,348 submitted frames from both versions matched the source with opaque alpha. The synthetic checks also compared untouched pixels against the prior surface contents. Check sustained CPU and presentation gaps on a visible display after changes to the survey or compositor.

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

### Linux frame timing on both GTK branches

The Linux host once required a [GDK 4.24 accessor](https://docs.gtk.org/gdk4/method.FrameTimings.get_result.html)
even to link on GTK 4.18. It now looks up that one optional symbol once per
session. Complete frames with positive, increasing
[presentation timestamps](https://docs.gtk.org/gdk4/method.FrameTimings.get_presentation_time.html)
provide the older timing sample. The log explicitly marks discard counts as
unavailable. Where GDK reports [frame results](https://docs.gtk.org/gdk4/enum.FrameResult.html),
the counter accepts only presented frames and counts discarded ones separately.

The same ARM64 binary ran in isolated headless Sway sessions on GTK 4.18.6
and 4.24.1. Both recorded 359 presentations, changed between captures, moved
time forward and back, returned to live time and restarted. These runs used a
virtual compositor under build load. Compare frame rates on real displays
before drawing performance conclusions. Guarded release tests passed 1,822 on
Linux and 1,827 on macOS, with seven and two platform skips respectively.
Five camera positions and a return to Home matched macOS byte for byte at
UTC millisecond 1798507768300. Repeat the headless check on GTK 4.16 when
that minimum version is available.
