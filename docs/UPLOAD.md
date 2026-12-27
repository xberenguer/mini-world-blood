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
