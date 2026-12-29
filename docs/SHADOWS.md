# Sun and building shadows

[Light on glass and water](REFLECTIONS.md) covers reflected sunlight, night lights and fountain spray.

[Compare winter and summer](WATCH.md#follow-the-sun) · [Open the map](https://xberenguer.github.io/mini-world-blood/) · [Seasonal plants](GARDENS.md)

| Allegiant Stadium | Ethel Pearson Park |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium.gif?v=two-expressions-1" alt="Stadium shade crosses the surrounding pavement" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/sun-grove.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-grove.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-grove.gif?v=two-expressions-1" alt="Tree shadows stretch on both sides of solar noon" width="100%"></picture></a> |

[Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira · Map data © Google and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

The survey supports an optional fourth file. In a fresh working directory, put the [same OpenStreetMap extract](../MAP.md) at `nevada-latest.osm.pbf` and run `./projector --sun-prepare`. Use the new `south.bin`, `north.bin`, `valley.bin` and `sun.bin` together. The preparation step refuses to replace conflicting maps. Existing three-file installations retain their baked exposures until the companion is installed. A damaged or mismatched companion is ignored.

The [map builder](../src/solarbake.blood) records the tallest caster and four visible ground bits per two-by-two tile. It also records the unshaded daylight value of each ground sample darkened during the old bake. On load the renderer restores only exact matches. The central illustration uses the same horizon on a narrower set of surfaces. Walls, roofs and the night exposure have their own lighting rules. Heights follow survey tags and the existing estimates for unmapped heights. [South Point](pointshade.md) also casts local shadows across the stepped roofs.

The [horizon pass](../src/solarfield.blood) uses the sun direction at the middle of each ten-second interval. The clock, solar intensity and cloud cover determine contrast. At night no direct shadow remains. Parallel rays start far enough outside the camera to include upstream buildings. Each ray keeps the farthest projected shadow tip. Its index is tied to the survey so panning cannot change the samples along a ray.

Check the three [hotel views](pointshade.md) and compare fixed and moving cameras using `--south-check`, `--north-check`, `--valley-check` and `--ascii-check`. With the matching solar layer installed, the ASCII check counts genuinely darkened ground in the illustration and both side strips. It compares a cold frame against the same clock after panning, advancing, rewinding and returning from night.

## Keeping casts out of the night exposure

A [temporary mask](../src/mapcast.blood) stores four bits per terrain half-sample during preparation. Two bits describe the regular cast and two describe the Fremont canopy or STRAT. The foreground test projects both the original material and its sunlit appearance. The night detector sees the original material, so an edge of a daytime shadow cannot become a line of windows. Nighttime lamps, shore reflections and interior lighting still use their own passes. After the detector runs, a sparse list installs the daylight colors. This adds no per-frame work.

With the December 26 Nevada extract all 28,016,640 daylight values, road metadata, horizon tiles and 595,785 ground corrections matched the preceding bake at `db9a017`. The canopy and mast require separate compositing on partially covered samples. The change affected 1,045,023 southern, 2,848,389 northern and 2,401,007 outer night values including the lamp halo. Affected sites retain checks for the complete earlier and new color pairs. Rebuild the three survey files even when running without the companion. Simply adding a new sun file to old exposures cannot change an old night bake.

Run `blood test --release --guard -k 'Day casts' -k 'Solar field' -k 'Survey water'` for synthetic checks. A tower on a test street changes the daylight pavement without affecting either the lamp buffer or the final night samples. Use the tests matching `Illustration` to check active casts on the painted surface and lamps in both packed sides at dusk.

## Silverado Ranch Park

The [original planting brush](../src/streetscape.blood) darkens a copy
of each crown three half-samples to the left. This precedes the SUN1
building correction. On the December 26, 2026 valley survey, sample
(4025, 2578) has day color `#6c643b`. Replaying the same park grain
without that offset gives `#9e935b`.

The [park pass](../src/ranchshade.blood) checks the paired files and
the corrected 130 by 125 window at (3990, 2565). It requires exact
day color, open ground and a matching source crown for every removed
tap. An offline comparison found 1,133 matches, including 411 bare
ground samples. The park walk still reads the unchanged map. The
stronger of building and leaf coverage shades daylight once before
the lamp blend. The original planting is inferred. The effective
height of 3 / 0.55 m uses the modeled crown radius. Individual tree
heights and species are unmeasured.

Run `blood test --release --guard -k 'Silverado shade'` and compare
`--view-proof` at pan `6900 4400`. Expected display positions are
before the 5 by 7 character fit. Check a full-cell crop at
`1080 727 260 245`, pan to `6901 4401`, then return and rewind.

| Pacific time in 2026 | UTC milliseconds | Expected cue |
| --- | ---: | --- |
| June 21, 8 AM | 1782054000000 | Shade near (1150, 762) |
| June 21, noon | 1782068400000 | Short shade near (1150, 756) |
| June 21, 4 PM | 1782082800000 | Shade near (1158, 754), old left mark clear |
| Dec 21, noon | 1797883200000 | Longer shade near (1150, 754) |
| Dec 21, 5 PM and 10 PM | 1797901200000, 1797919200000 | No solar cast, lamps intact |

Unmatched ground, older maps, other planting and the source night
exposure remain unchanged. Recheck the window after any survey update.

## Regional ground south of the city

On a [regional tile](../src/valleyridge.blood) cache miss, project
[lot shadows](../src/valleylots.blood) into the existing depth mask.
The [basin pass](../src/valleybasin.blood) converts its 2 by 2 coverage
to direct-light strength, compares the lot weight at each native sample
and tones the finished ground once. Existing roofs and water still
exclude lot paint. Streetlight pools and raised surfaces follow. Both
VLT1 editions share this path. At night the lot search skips solar rays.

Compare `--mountain-proof 1797868800000 6900 5700` with the preceding
build using the December 26 BSN1 survey, regional streets, the
1,139,714-span lot edition and clear sky. Inspect crop `1060 797 130 98`
near display (1112, 838). Native (4006, 3269) is (166, 197) in section
(89, 54), BSN1 word `0x111313`. The winter cast from VLT1 span 1023161
starts at (167, 197), height 3. These are calculated RGB values in the
clean tile before foreground activity and the 5 by 7 character fit.

| Pacific time in 2026 | UTC milliseconds | Basin / lot | Before | After |
| --- | ---: | ---: | --- | --- |
| Dec 21, 8 AM | 1797868800000 | 84 / 80 | `#4d413e` | `#745f55` |
| June 21, 8 AM | 1782054000000 | 100 / 74 | `#4f4342` | `#72615a` |
| June 21, noon | 1782068400000 | 0 / 0 | `#c7a891` | `#c7a891` |
| June 21, 4 PM | 1782082800000 | 70 / 0 | `#897569` | `#897569` |
| Dec 21, 10 PM | 1797919200000 | 0 / 0 | `#090a11` | `#090a11` |

Run `blood test --release --guard -k 'Regional shade' -k 'Outer roofs'`.
Pan one half-step to `6901 5701`, return and rewind. Compare fresh
tiles, cached frames and a minute rollover on both builds. In (89, 54)
the shorter surface search inspects 66 span records. It replaces a
separate scan of 65,536 material samples. A depth stencil refresh can
still scan the mask. No extra full-tile shadow pass runs.

## Registered central surfaces

### What moves at Home

Try [winter morning](https://xberenguer.github.io/mini-world-blood/#view=1798390800000,0,0), [winter afternoon](https://xberenguer.github.io/mini-world-blood/#view=1798408800000,0,0) and [June noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,0,0) at the same zoom. Follow an edge of shadow on the light pavement. The colors of the roads can stay much the same for hours while that edge travels.

The [illustrated ground pass](../src/stripsun.blood) checks several landmarks before accepting the artwork. A sample must be open ground in the survey and match neighboring pavement, planted ground or water in the original day image. Windows and bright roofs, painted lettering and local lighting masks are left alone. Water and plants take less shade than pavement.

The camera and both side strips share a world-anchored horizon. The cache follows the solar interval, direct light strength, camera coverage and sky exposure. Moving cars and lights go on top. Even at dusk, the shadow changes only the daylight part of each pixel. The night lighting stays intact. Seasonal changes on [planted ground](GARDENS.md) are applied once after the daylight cast, including on the two side strips.

### Local corrections

Several sites have enough detail for individual masks. A small interior patch of [sand](../src/stripsun.blood) uses measured color differences on the same ground to restore part of the daylight where the survey ray clears.

- [Caesars](../src/solarplate.blood) rechecks the asphalt colors and corresponding exposed ground bits in the solar map. A ray aimed toward the sun finds the strongest obstruction. A signed correction to the restored daylight recovers texture in the previous fixed shade. The identity of the caster painted in the original is uncertain.
- [Paris](../src/solarparis.blood) verifies the low roof and pavement independently. Each has a small mask. The tower and hotel projections share one maximum coverage, retaining the existing eaves and foreground.
- [Bordeaux](../src/bordeauxshadow.blood) projects the front wing onto the recessed masonry piers. The wall remains distinct from the lower roof.
- [East-side paving](../src/pavementnight.blood) restores part of a painted shadow on a small patch where the horizon shows open sky. A separate nighttime correction uses the surrounding pavement after bloom. Both preserve lamps and the dark contact edge by the building.

The painting and the survey differ in perspective and detail. Fixed shading remains on some walls, recesses and ground whose surface is uncertain. Missing heights, trees smaller than a cell and low-angle reach limits also affect cast length. Sun direction can be checked more precisely than any individual building silhouette.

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

The [clock](../src/time.blood) evaluates the Sun at the selected UTC instant, including fractional seconds. Dawn and sunset still use Pacific noon for the local day. The [US Naval Observatory](https://aa.usno.navy.mil/data/celnav) provides independent solar altitude and azimuth at 36.1142° N, 115.1728° W. The 36 checks in 2026 cover 8 AM, noon and 4 PM Pacific on the 15th of each month except March 20, June 21, September 22 and December 21. The mean direction error was 0.005° and the maximum was below 0.01° at those instants. Repeating the comparison at the midpoint of each ten-second rendering interval gave a maximum below 0.026°. For a [June example](https://aa.usno.navy.mil/api/celnav?date=2026-06-21&time=19:00:00&coords=36.1142,-115.1728), use 19:00 UTC to get local noon during daylight saving time.

At local noon on level ground a vertical 10 m post would cast approximately 2.8 m on June 21 and 17.2 m on December 21. The shortest shadow of each day comes at solar transit, which can differ from noon on the clock. The [annual regression tests](../src/solarannualtests.blood) use 48 calculated 2027 reference times, including transit, and exercise ground offsets, aircraft, twilight, midnight and the spring and autumn clock changes.

The airport test uses a January 2026 dusk and April 2027 dawn when the simulated taxi crosses civil twilight. The departure keeps its original runway.

## The gold tower and nearby low roofs

The [published building height](https://enclos.com/project/trump-international-hotel-tower/)
of 189.6 m places the upper shaft at height code 104. The old footprint
had code 123 over the whole site. The [revised silhouette](../src/towershape.blood)
uses the July 2022 [USGS Clark County point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
to separate the shaft from the lower roofs. A center sample enters the
shaft within a half width of 41.8, 40.3, 29.7 or 20.2 m at distances up
to 6.2, 15, 16.7 or 18.1 m from the long axis. This estimate keeps 72
tall tiles among 215. Lower heights use the 90th percentile of the lower
returns above estimated grade, with two neighboring samples at gaps.
Thin railings and mixed edges have less precision. A mismatch in the
source tiles or the open ground bits leaves the survey unchanged.

The [registered surfaces](../src/stripcasts.blood) and [material checks](../src/castbalance.blood)
use the original daytime plate once. A confirmed cast on asphalt or a
low roof is lifted toward adjacent exposed paint at the same height.
The estimate preserves texture. Supported pale caps also receive new
casts. A ray to the sun starts at each roof's elevation, so a rooftop
cannot shade itself or inherit the ground's shadow. The direct term
goes to zero after sunset. Night lights keep their own exposure.
Ambiguous walls, trees, recesses, glazing and mismatched artwork stay
out of the paint repair. The output is an estimate of unshaded material.
The original layered artwork is unavailable.

Check morning, noon, afternoon, twilight and darkness at both solstices.
Inspect west of the tower at (327,182), (346,185) and (356,185), then
repeat with a held camera, a changed field and a cold replay. The fixed
purple band should disappear. A moving cast may cross the same surface
once. Compare [pedestrian bridges and freeway spans](PORTALSUN.md) on
both sides of each deck. Check the ground while the sun is disabled and
retain the original color of parapet faces and openings.
