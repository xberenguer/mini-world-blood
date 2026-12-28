# Restoring a still camera

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/vegas.webp?v=vegas1" alt="A stationary view of the Strip and the Sphere after dark." width="690"></a>

[Open this camera](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0) · Move to a landmark, let the camera settle and compare the view after a restart.

A 1280 × 832 sample view has 64 groups of 20 samples per row. One bit per group marks the samples to restore after the previous drawing pass. The [base restore](../src/aligned.blood) and [settled camera](../src/settled.blood) visit each set bit once. A whole group copies as one checked slice. A half step still reads the neighbour and compares the blended result. At the east stop the hidden 100 samples are restored separately, leaving 59 visible groups from the central plate.

The [district restore](../src/farview.blood) and [full survey](../src/southview.blood) use the same sampling code for 20 and 1280 samples. It selects whole, horizontal, vertical or diagonal sampling once per span. Diagonal samples round twice horizontally before rounding vertically. The crop still includes its extra right and bottom samples. No extra frame buffers or persistent state are needed.

## Release profile

A private offline Blood 0.0.22 replay alternated baseline and candidate order on every frame. Both loaded the same maps and local RTC timetable. Each camera started at noon Pacific on December 27, 2026, once dry and once with a light breeze, two oktas of cloud and 15 synthetic aircraft. The shared Apple silicon Mac also ran other builds. Times are mean process CPU milliseconds from clock and input handling through the final pixels. Display submission, comparison and startup were outside the timer.

Each patch ran independently against `503d434`. Three runs used 10 warm-up frames per condition, then 140 frames at a simulated 60 Hz for central views or 180 at 30 Hz for districts. Absolute times vary with machine load. Representative paired results follow.

| Camera | Frames | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Centre | 840 | 3.545 | 3.369 | −4.9% |
| East, x = 200 | 840 | 4.179 | 4.005 | −4.2% |
| West, x = −197 | 840 | 4.511 | 4.337 | −3.9% |
| West, x = −198 | 840 | 4.292 | 4.120 | −4.0% |
| Sunset Park | 1,080 | 0.433 | 0.420 | −3.1% |
| Town Square | 1,080 | 1.641 | 1.526 | −7.0% |
| Silverton | 1,080 | 0.673 | 0.653 | −3.0% |
| KLAS | 1,080 | 2.247 | 2.121 | −5.6% |
| Fremont | 1,080 | 1.050 | 0.977 | −7.0% |


## Exact checks

The 60 Hz comparison matched 8,180 frames including warm-up. Two horizontal sweeps covered every offset from −198 to +200, first in order and then in jumps of 71 pixels with wraparound. Sweeps took essentially the same time. Fixed cameras included ±1 and the two half-step wing positions. Another 1,440 frames matched while pausing, seeking, releasing and returning to real time.

The combined replay covered all 18 stops on the 576-second route at 30 Hz. All 17,280 frames matched on the final 2560 × 1664 raster, all 512 × 238 projection keys, complete damage and tile masks, source views, clock and join state, bus positions, ticket caches and guest outings. The readbacks happen outside the timer and can influence cache behaviour. Run order alternated throughout. Host load and process priority varied during the run.

| Route phase | Frames | Before, ms | After, ms | Change |
| --- | ---: | ---: | ---: | ---: |
| Stopped | 12,960 | 2.226 | 2.144 | −3.68% |
| Moving | 4,320 | 8.319 | 8.333 | +0.17% |
| Complete route | 17,280 | 3.749 | 3.691 | −1.55% |

At `1520876` the central change alone passed 857 guarded macOS release tests, with two Linux-only skips. Four focused cases passed both ASan and UBSan. The combined source at `929c3a0` subsequently passed 50 selected guarded checks, 918 macOS release tests, 913 on ARM64 Linux and 883 portable tests. Cross-host comparisons matched all 58 activity views and 588 forced redraws. Headless Sway input and four AppKit launches passed. Submission intervals varied during startup and concurrent work. These checks do not measure physical presentation.

Run `blood test --release --guard` for the [row mask](../src/alignedtests.blood), [span bounds](../src/settled.blood) and [independent crop](../src/southsamplingtests.blood) checks. With the prepared offline maps, run `--frame-check` and `--tour-check` for local timing and projection checks. Recheck sustained frame intervals, upload cost and Linux display behaviour on each host separately.
