# Sun and building shadows

The survey supports an optional fourth file. In a fresh working directory, put the [same OpenStreetMap extract](../MAP.md) at `nevada-latest.osm.pbf` and run `./projector --sun-prepare`. Use the new `south.bin`, `north.bin`, `valley.bin` and `sun.bin` together. The preparation step refuses to replace conflicting maps. Existing three-file installations retain their baked exposures until the companion is installed. A damaged or mismatched companion is ignored.

The [map builder](../src/solarbake.blood) records the tallest caster and four visible ground bits per two-by-two tile. It also records the unshaded daylight value of each ground sample darkened during the old bake. On load the renderer restores only exact matches. The night exposure, walls, roofs and original central illustration use separate lighting rules. Heights follow survey tags and the existing estimates for unmapped heights. [South Point](pointshade.md) also casts local shadows across the stepped roofs.

The [horizon pass](../src/solarfield.blood) uses the sun direction at the middle of each ten-second interval. The clock, solar intensity and cloud cover determine contrast. At night no direct shadow remains. Parallel rays start far enough outside the camera to include upstream buildings. Each ray keeps the farthest projected shadow tip. Its index is tied to the survey so panning cannot change the samples along a ray.

Check the three [hotel views](pointshade.md) and compare fixed and moving cameras using `--south-check`, `--north-check`, `--valley-check` and `--ascii-check`. Compare the geometric sun direction against the [US Naval Observatory](https://aa.usno.navy.mil/data/celnav) at 36.1142° N, 115.1728° W on March 20, June 21, September 22 and December 21, 2026, at 8 AM, noon and 4 PM Pacific. The 12 direction differences averaged 0.0045° and stayed under 0.007°. These are checks of the solar model. Local building heights, the grid, low-angle limits and projected distances still introduce visual approximation.

## Keeping casts out of the night exposure

A [temporary mask](../src/mapcast.blood) stores four bits per terrain half-sample during preparation. Two bits describe the regular cast and two describe the Fremont canopy or STRAT. The foreground test projects both the original material and its sunlit appearance. The night detector sees the original material, so an edge of a daytime shadow cannot become a line of windows. Nighttime lamps, shore reflections and interior lighting still use their own passes. After the detector runs, a sparse list installs the daylight colors. This adds no per-frame work.

With the December 26 Nevada extract all 28,016,640 daylight values, road metadata, horizon tiles and 595,785 ground corrections matched the preceding bake at `db9a017`. The canopy and mast require separate compositing on partially covered samples. The change affected 1,045,023 southern, 2,848,389 northern and 2,401,007 outer night values including the lamp halo. Affected sites retain checks for the complete earlier and new color pairs. Rebuild the three survey files even when running without the companion. Simply adding a new sun file to old exposures cannot change an old night bake.

Run `blood test --release --guard -k 'Day casts' -k 'Solar field' -k 'Survey water'` for synthetic checks. A tower on a test street changes the daylight pavement without affecting either the lamp buffer or the final night samples. The original central illustration, painted details and permanent building recesses have separate shading. This change concerns casts from the survey height field.

## Registered central surfaces

The survey cannot be projected wholesale onto the separately painted center. It would place ground shadows on taller facades. Four local treatments run before final printable projection.

- [Caesars](../src/solarplate.blood) rechecks the asphalt colors and corresponding exposed ground bits in the solar map. A ray aimed toward the sun finds the strongest obstruction. A signed correction to the restored daylight recovers texture in the previous fixed shade. The identity of the caster painted in the original is uncertain.
- [Paris](../src/solarparis.blood) verifies the low roof and pavement independently. Each has a small mask. The tower and hotel projections share one maximum coverage, retaining the existing eaves and foreground.
- [Bordeaux](../src/bordeauxshadow.blood) projects the front wing onto the recessed masonry piers. The wall remains distinct from the lower roof.
- [Night paving](../src/pavementnight.blood) estimates nearby pavement brightness within a small registered patch after bloom. This reduces the daytime shadow carried into the night exposure. It leaves the exterior lamps and source artwork unchanged.

These corrections are local estimates. Compare a clear morning, solar noon, afternoon, overcast, night and a half-step pan. Some fixed shading remains elsewhere on the original artwork.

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
