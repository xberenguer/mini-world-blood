# Measuring the city

Use Blood 0.0.22 in release mode and identical local inputs for both hosts. Close other copies where possible and let compilation finish before timing. Keep the 512 × 238 character grid and the full 2560 × 1664 display raster. A smooth screen also depends on scheduling, uploads and the display server.

For fixed-size AppKit tests of the same scene with and without the private surface pool, see [Mac frame delivery](UPLOAD.md). The measurements include separate draw and upload CPU times, transfer volume and submission gaps.

## CPU work

Run the checks in the prepared image directory. Both diagnostics use fixed Pacific instants, an empty timetable, no network and no history writer. They warm up for 30 frames per case and measure 120 more. Each step advances the clock at 60 Hz regardless of how quickly the machine renders.

- `--frame-check` splits the Strip scene into lighting and roads, viewport, glyph projection, foreground and copying damaged patches. It reports microseconds per stage at center, west, east, in motion, at twilight, in traffic and at the fountains. The patch copy exercises the layout used by GTK. Both hosts do this same memory copy without a real upload. Each final frame must match a fresh scene with uncached traffic.
- `--tour-check` requires [the extended map](../MAP.md). It runs the actual offline `window_frame` path including room history in memory, camera sampling, aircraft and foreground restoration. The moving case travels from the southern resorts to the airport in 150 steps. Each case reports elapsed time in microseconds, the 95th percentile, maximum, frames exceeding 16.67 ms and frames with damage. The check clears the projection and exposure caches and compares the final raster with a full redraw.
- With both map caches installed, `--tour-check` also covers six northern cases. [The north checks](NORTH.md) include scalar comparisons and cold redraws across a local show hour.
- `--south-check` verifies terrain samples before aircraft and writes fixed RGB frames including a [gate turn](AIRPORT.md). Tests also compare late reports, changing observation modes, clipped wings, moving shadows and the return to the original Strip against full redraws.

## Presentation

On macOS, run `--window-check` twice to include process startup and restart. Each run requires animation and four backing sizes over 96 submissions. It reports time spent drawing and uploading, process CPU per update, gaps over 1.5 target intervals and the worst submission gap. Core Animation can present later. An invisible or covered desktop suspends rendering. The desktop uses 30 updates per second and the ordinary window targets 60.

On Linux, compare the same scenes with the layer visible. Check click, drag, time hold, release, live reset and restoration in a private history directory. Use an independent presentation trace before claiming sustained 60 Hz. Headless VM timings can reveal regressions but do not characterize the target panel.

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
