# Idle cameras and I-15 redraws

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=vegas1" alt="I-15 and the roads around the stadium from a fixed camera." width="695"></a>

[Hold the I-15 camera](https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408) · Leave this view still to separate changes in traffic from camera movement.

[macOS](../src/macwindow.blood) and [Linux](../src/living.blood) already skip ordinary display updates when no cells are marked dirty. The shared renderer still checks the clock, weather, flights and coaches each tick so an aircraft or a light change can appear in a previously empty view.

- Outside the [south street](../src/southroad.blood) bounds, the renderer skips building routes, calendars and queues. The tests check all four extreme camera origins for each of the 14 directions, including each road’s eight-sample margin. Recheck the bounds whenever a street changes.
- [I-15](../src/i15.blood) continues past those streets. Each 16-sample scratch row records a bit per changed sample, including the high byte. On an open stretch the renderer intersects those bits with the surveyed deck. At a half step all adjacent samples must be exposed. Bridges retain per-pixel shading. The [tile tests](../src/i15tile.blood) exhaust all 65,536 difference masks and compare deck bits with the scalar probe on both route formats.

## What actually moved

A private offline replay compared each 2560 × 1664 raster with its immediate predecessor, after ten warm-up frames. The clock began at Las Vegas noon on December 27, 2026 unless noted. A controlled feed refreshed 15 synthetic tracks every five seconds, with an extra track over the camera for the overflight cases. No network requests were made.

| Scenario at 30 Hz | Samples | Changed at Sunset Park | Changed in northeast corner |
| --- | ---: | ---: | ---: |
| Model aircraft, no tracking | 720 | 524 | 0 |
| Waiting for first report | 720 | 0 | 0 |
| Controlled reports, no local flight | 720 | 0 | 0 |
| Aircraft crossing the camera | 240 | 240 | 240 |
| Waiting until a first report at 5 s | 720 | 580 | 580 |
| One report, then silence | 480 | 367 | 367 |
| Dropout, then reports resume at 18 s | 1050 | 646 | 646 |
| Twilight on December 26 at 16:33 | 150 | 83 | 22 |
| Cloud and rain transition | 150 | 84 | 84 |

Across 17,010 samples including the east edge, night, New Year and 60 Hz, all 6,610 changed rasters had damage. Six extra updates cleared expired aircraft. A fixed geographic sleep interval could delay these responses. Real traffic and report timing will vary.

## CPU cost

The offline comparison used `7232737` with and without these changes on a shared development Mac. Two independent window states ran in one release process, alternating order on each sample. Timing covered `window_start` through `window_observations`, including projection. It excluded network polling, file loading, test readbacks and display delivery. Each column gives the median of three runs after ten warm-up frames. Savings were calculated within each pair before taking the median.

| Noon view with controlled reports | Ticks per run | Before (µs) | After (µs) | Paired savings |
| --- | ---: | ---: | ---: | ---: |
| Sunset Park | 720 | 43.9 | 26.6 | 39.3% |
| Northeast corner | 720 | 36.4 | 19.5 | 46.6% |
| East edge | 720 | 44.3 | 26.7 | 40.1% |
| Town Square | 240 | 1670.7 | 1586.7 | 5.1% |
| Silverton | 240 | 846.3 | 717.8 | 15.2% |
| South Point | 240 | 626.3 | 516.8 | 16.1% |

Sunset Park with model aircraft took 114.0 → 95.0 µs. The quiet 17.3 µs saving at 30 Hz is about 0.05% of one CPU core. KLAS varied from 1.4% faster to 0.9% slower. Host load affected absolute timings.

One complete 480-second [valley tour](../src/macmenu.blood) used the same controlled reports at 30 Hz from the first frame. The two versions matched on all 14,400 frames and marked 13,676 for delivery. The 10,800 samples in the stop slots used 24.078 → 23.588 seconds of process CPU. The 3,600 transition samples used 33.155 → 33.017 seconds. Transitions accounted for 58% of baseline CPU. The whole run used 57.233 → 56.605 seconds, a 1.1% saving in shared rendering. The small transition difference alone is inconclusive.

## Recheck

Run `blood test --release --guard`. Use `-k 'South road'` or `-k 'I-15'` for focused runs. Compare `--valley-check`, `--tour-check` and `--frame-check` in separate release builds with identical maps and timetable.

The guarded suite passed 696 tests on macOS and skipped two Linux-only presentation tests. Both release builds passed 120 independent ground comparisons and 121 cold redraws on each map version. All 24 valley proofs matched byte for byte.

The paired replays matched 35,328 full frames, including the 14,400-frame tour above, 14,828 additional v2 frames and 6,100 v1 frames. Cases included map edges, jumps, expired reports, weather, New Year and 60 Hz sampling. Checks covered source views, projected pixels, presentation keys, dirty rows, clocks, reported aircraft counts and coach positions.

Next measure moving-view projection separately from display upload on each host. Preserve old and new marks, sky transitions and fresh clock observations in any further optimization.
