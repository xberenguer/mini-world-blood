# Projecting a moving camera

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/return-home.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/return-home.gif?v=vegas1" alt="The Strip moves past the camera before it settles on Home." width="570"></picture></a>

[Recreate the return](https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350) · Use Home from this starting view. The slower playback makes the settling motion visible.

On the 15-stop tour with the combined city from #50 and the Town Square park layer, before adding four-pair projection, glyph projection averaged 4.76 of 7.42 ms per moving frame. Preparing the district image took 0.69 ms and camera resampling 0.50 ms. This profile covered all 3,600 travel frames on a shared Apple silicon Mac.

[Four Blood SIMD lanes](../src/inkgroups.blood) process four adjacent cell pairs together. Each pair shares a source column. Dense and sparse updates retain the same rounding, contrast ties, palette and damage masks. No new buffers persist between frames. Clang `-O2` on isolated arm64 release IR reported a 688-byte static stack frame for `raster_rows`, up from 448.

## Replay

For standard stage timings use `--frame-check` and `--tour-check`. This separate offline release replay started at noon Pacific on December 27, 2026 with prepared maps, a local timetable, dry weather and 15 synthetic aircraft refreshed every five seconds. We alternated which renderer ran first on each frame at a simulated 30 Hz. Mean process CPU covers clock and input handling through final pixels, excluding startup, comparisons and display work.

| Camera | Frames | Scalar, ms/frame | Grouped, ms/frame | CPU change |
| --- | ---: | ---: | ---: | ---: |
| Travel only, run 1 | 3,600 | 6.873 | 5.898 | -14.2% |
| Travel only, run 2 | 3,600 | 6.561 | 5.698 | -13.2% |
| Travel only, run 3 | 3,600 | 8.050 | 7.129 | -11.4% |
| Travel only, run 4 | 3,600 | 9.136 | 8.226 | -10.0% |
| Full tour, moving | 3,600 | 9.147 | 8.214 | -10.2% |
| Full tour, stopped | 10,800 | 2.288 | 2.214 | -3.2% |
| Full tour, combined | 14,400 | 4.003 | 3.714 | -7.2% |

Travel runs warmed up for five frames before each 8-second leg. The median paired CPU saving was 12.3% during travel. The full tour included all 24-second holds. Per-frame readbacks in the full pass can affect cache behaviour. Host load varied.

## Verification

Run `blood test --release --guard` to [check contrast ties](../src/quickareatests.blood), cropped cells, every 24-bit colour and both area divisors.

Both renderers agreed on all 512 × 238 cell keys, complete 2560 × 1664 rasters, source views, damage, clock and bus state at every tour frame. We also matched 1,440 frames while adjusting the clock and 8,028 samples covering stale tracks, dusk, night, storms, New Year and 60 Hz, including warm-up. Independent release builds produced 55 byte-identical images.

The projector compiled to Linux arm64 and x86-64 objects. Check Linux runtime and display pacing separately. Reprofile cropping and resampling when the tour expands.
