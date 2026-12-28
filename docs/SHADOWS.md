# Aircraft shadow cost

In a first profile at `be104f0`, the 15-stop tour averaged 1.53 ms of renderer CPU across 10,800 stationary frames. KLAS averaged 1.80 and 1.90 ms at its two stops. A closer sample attributed 0.79 of 2.23 ms there to aircraft shadows.

[The shadow pass](../src/airshadow.blood) tests adjacent pixels together on swept-wing jets. Empty pairs skip the silhouette. Each pixel keeps double-precision geometry, independent opacity and the original terrain and damage rules. Light aircraft and helicopters retain their scalar pass. Each frame still uses the current sun. No new buffers persist. Clang `-O2` estimated a 608-byte standalone arm64 stack frame, up from 336.

## Offline measurements

A release replay on a shared Apple silicon Mac alternated render order each frame. Both scenes used the same maps, timetable and noon Pacific start on December 27, 2026. Synthetic reports refreshed every five seconds. Process CPU covers clock and input handling through final pixels, excluding startup, comparisons and display work.

| Case | Scalar, ms/frame | Two lanes, ms/frame | CPU change |
| --- | ---: | ---: | ---: |
| KLAS without reports | 2.332 | 1.880 | -19.4% |
| KLAS with 15 reports | 2.825 | 2.343 | -17.1% |
| Tour at KLAS | 2.947 | 2.481 | -15.8% |
| All 10,800 stationary frames | 1.928 | 1.858 | -3.6% |
| All 3,600 travel frames | 7.414 | 7.343 | -0.9% |
| Complete tour | 3.299 | 3.229 | -2.1% |

Each standalone KLAS row shows the run with the median percentage change among three 420-frame runs after ten warm-up frames. Host load varied. Low sun or darkness leaves little work to save. The continuous 30 Hz tour included all 24-second stops and 8-second moves. Two further passes with travel omitted used 3.3% and 3.7% less CPU.

## Verification

Run `blood test --release --guard -k 'KLAS solar'` to [compare both profiles](../src/airshadowtests.blood) and check a shadow entering the Valley ahead of the aircraft. Keep the formulas in sync when an airframe changes.

Both renderers matched on pixels, retained source views, keys, damage, clocks and bus state. Checks covered 14,400 tour frames, 8,028 weather and aircraft samples including warm-up, and 1,440 frames during clock adjustments. Extra checks covered 46,080 casts, 100 visible detached shadows and 55 matching release proofs. The shadow code compiled to Linux arm64 and x86-64 objects. Repeat the timing on Linux and after gate changes.

## Selected solar direction

The [clock](../src/time.blood) evaluates the Sun at the selected UTC instant, including fractional seconds. Dawn and sunset still use Pacific noon for the local day. Twelve reference points from the [US Naval Observatory](https://aa.usno.navy.mil/data/celnav) cover 08, 12 and 16 Pacific on March 20, June 21, September 22 and December 21, 2026, at 36.1142° N and 115.1728° W. The maximum direction error is under 0.0072°. Separate checks cover both midnights and both daylight saving transitions.

The airport test uses a January 2026 dusk and April 2027 dawn when the simulated taxi crosses civil twilight. The departure keeps its original runway.
