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

## Ownership and correctness

[macimage.blood](../src/macimage.blood) allocates up to three private BGRA surfaces on demand. The full pool holds about 51.5 MiB of pixels and glyph keys, excluding system bookkeeping. Each slot remembers the character and RGB of each cell it last received. Zero means a foreground mark can cover the cell. Two consecutive zeroes still force a repaint. A delayed slot therefore catches up from its own last image, even after other slots have skipped frames or the camera has moved.

The layer's current surface is excluded from writes. The host checks [IOSurfaceIsInUse](https://developer.apple.com/documentation/iosurface/iosurfaceisinuse%28_%3A%29) before locking and again before writing. CPU access ends at unlock. The upper padding byte becomes opaque in the surface. The original display profile is serialized into [IOSurfaceColorSpace](https://developer.apple.com/documentation/iosurface/kiosurfacecolorspace) and checked before the first transfer.

When every slot is busy or the surface layout or profile is unavailable, the host sends an immutable Core Graphics copy. A failed allocation limits the pool to earlier slots for the rest of that run. Shutdown releases the host's references while other owners retain their own.

Run `blood test --release --guard -k 'Retained Mac surfaces' -k 'Upload keys' -k 'The steady Mac windows'` without artwork. The native checks deliberately hold all slots, inspect the old copy after a source change, reuse a slot after skipped frames and restart while an old image is retained. They simulate pressure without exhausting system memory.

## Measurements and next steps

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
