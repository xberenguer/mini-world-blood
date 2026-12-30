# The Friday stop on Queens Highway

At the Catalina Classic Cruises crossing in Long Beach, watch the red
Passport bus pull over, open its curbside door and leave. Come back on
Saturday and it stays on the road. One Friday passenger approaches along
the striped crossing before joining the queue.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1797624620000,4205083,-33406644,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-passport.webp"><img src="../gallery/la-passport.gif" alt="A passenger approaches the crossing and the red Passport shuttle stops at the curb on Friday."></picture></a>

Select the loop and press **Play** to see the approach in the viewer.
The door and brake lights are easiest to follow on the 9:10 pm trip.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1797657034000,4205083,-33406644,32000"><img src="../gallery/la-passport-night.webp" alt="At the same stop after dark, warm light spills through the open passenger door."></a>

## Replay with the public map

Center the LA camera at east 4205.083, north −33406.644. The whole
shuttle is visible at zoom 32. Use 9.2 for the approach. The times below
are Pacific local time in December 2026. Every pose derives from the
selected clock, so a backward seek returns to the same passengers.

| Date | Time | UTC milliseconds | What to watch |
| --- | --- | ---: | --- |
| Fri 18 | 12:10:20.4 | 1797624620400 | Crossing from the south parking area |
| Fri 18 | 12:10:34 | 1797624634000 | Dwell at stop 2514 |
| Fri 18 | 12:10:41.2 | 1797624641200 | Pulling out |
| Fri 18 | 16:40:38 | 1797640838000 | Dusk at the curb |
| Fri 18 | 21:10:34 | 1797657034000 | Cabin, brakes and door light |
| Sat 19 | 12:10:34 | 1797711034000 | Through service |
| Fri 25 | 12:10:34 | 1798229434000 | No scheduled Passport service |

The guide loop shows 130 × 72 cells over 25 seconds with the public
`--la` map. For a wider 172 × 84 view of that same trip, use the LA
gallery helper with the optional 2 m material tiles in a verified
survey directory.

```sh
"$gallery" --la-ground 1797624620000 4205083 -33406644 170 83 172 84 100 250 32000
```

## Which trips appear

[Long Beach Transit](https://ridelbt.com/passport/) publishes an
[as-is static bus schedule](https://ridelbt.com/gtfs-feed/).
The [feed](https://rapid.nationalrtap.org/GTFSFileManagement/UserUploadFiles/14866/google_transit.zip)
retrieved December 30, 2026 had SHA-256
`7d68406f14ea2a3a143aab3900cd521ff75e557d45273560d1e39a4a103e768d`.
The public URL can change. No feed, rider identity or live vehicle
location is bundled or requested by the renderer.

* Route 37 has 32 outbound starts on each of 71 dates between August 23,
  2026 and February 6, 2027. The five calendar variants include Saturday
  service on January 18. December 25 and January 1 are absent. Outside
  this window the shuttle is omitted.
* The [marathon diversion](https://ridelbt.com/detour-alert-long-beach-5k-and-marathon-2026/)
  removes 18 Queen Mary starts before 16:00 on October 11. The October 10
  notice concerns Shoreline Village. The [Dreamstate diversion](https://ridelbt.com/detour-alert-dreamstate-festival-2026/)
  removes all 64 Queen Mary starts on November 20 and 21.
* Of the remaining 2,190 starts, all 672 Friday trips visit 2514 between
  4099 and 1838. The remaining 768 Saturday-pattern and 750 Sunday trips
  skip it. Through times use the published shape distances, 0.170 of
  0.326 miles to the next stop. Shape 370057 in the opposite direction
  does not touch this segment. The scheduled branch models no return on
  this one-way road.
* The Friday stop has an interpolated arrival and identical departure.
  A seven-second dwell centered there, vehicle assignments, passengers,
  braking, acceleration and blinkers are illustrative. The model derives
  cruise speeds from segment time and distance. GTFS supplies no posted
  limit or exact lane. Cancellations beyond the checked alerts and
  actual loads are unknown.

## Measured footprint and limits

The public 2026 TIGER/Line road layer LRS1 (`fbb8594e`) contributes
link 123277, the only link intersecting this short stretch. It appears
zero times in the 4,954 assignments of LRT1 (`aab1e4c3`). The local
fallback checks that link and steps aside if a second street graph
is installed. The existing route finder and regional demand are unchanged.

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, December 30, 2026 at 01:50:36 UTC, provide the
[one-way road](https://www.openstreetmap.org/way/180623155),
[outbound Passport alignment](https://www.openstreetmap.org/relation/8447556),
[stop](https://www.openstreetmap.org/node/6356005074),
[marked crossing](https://www.openstreetmap.org/node/4373272510) and
three parking accesses (ways 440538022, 723966906 and 757198267).
The public stop and operator agree within 1.25 m at 2514. At the
[4099 pin](https://www.openstreetmap.org/node/6356005384) they differ
by 87.66 m. The 232 m movement window ends before the toll plaza
and excludes the disputed terminal turn, driveways and all other streets.
A box enclosing the moving body remains over 74 m from the shared
San Pedro Bay water polygons and 106 m from LBT's terminal stop.
The surface treatment remains over 65 m from mapped water.

[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tiles 3311823 NW and 3311815 SW, May 6, 2024, and
[USGS 3DEP CA Los Angeles B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
returns from October 3, 2023 establish the paved width, 3.4 m crossing,
island openings, tree clusters and thin vertical supports. The sign and
individual stripes are approximate. The supports lack verified fixtures.
No fixed lamps, stop lines, turn permissions, signals or lane count are
inferred. The boarding location is tucked in toward the curb from the
GTFS shape. Nearest-ground checks against the median of seven surrounding
class-2 returns kept the 12.26 m body and roof clear of 992 above-grade
candidate points with a 20 cm horizontal margin at 10 cm steps. This
only tests the sampled geometry. It cannot certify current clearance.

The red electric bus with dark glass and a warm lower stripe is a
representative design based on [FTA report 0163, table 2-1 and figure 2-1](https://www.transit.dot.gov/sites/fta.dot.gov/files/2020-04/FTA-Report-No.-0163.pdf#page=17)
and [NREL's 40.2 ft bus, table 1 and figure 2](https://docs.nlr.gov/docs/fy20osti/75582.pdf).
Body width, height, illumination and roof equipment are estimates.
The painter uses projected surfaces and the shared printable character
pass. It ships no source photo, signage artwork or local media.

## Verification on December 30, 2026

`blood test --release --guard -k Passport` checks the entire service
window, holiday gaps, daylight saving change, direction and clearance
at all speed bands, passenger spacing, wet and dry scenes, depth,
graph ownership, repeated clock seeks and the final ASCII grid.
The isolated source branch passed 3,332 guarded release tests on
macOS. Three Linux-only tests were skipped. The public visual checks
below use the two shared LA scene calls in a separate test build.

On the public map with 2 m material, the 100-frame daytime sequence
passed all 1,444,800 cells. First-frame crops of Pier E, Long Beach,
Catalina, AquaBus berth and Queensway duo were byte-identical to the
baseline. Separate controls on the liner, cruise terminal, Catalina
pier, toll plaza and both 0.205× district views also matched.

The following comparisons use Rec. 709 weighted RGB in the same
860 × 588 crop on revision `34e6342e` before and after the scene.
Each pair gives mean and standard deviation on a 0–255 scale.

| Zoom | Day | Dusk | Night |
| ---: | --- | --- | --- |
| 32 | 117.64 ± 44.44 → 110.68 ± 45.94 | 50.06 ± 19.67 → 58.28 ± 19.49 | 27.29 ± 13.84 → 30.60 ± 11.61 |
| 9.2 | 125.15 ± 44.40 → 123.97 ± 44.91 | 48.08 ± 15.99 → 51.39 ± 17.00 | 24.27 ± 11.68 → 25.55 ± 11.36 |
| 1.8 | 116.82 ± 44.11 → 116.77 ± 44.11 | 49.72 ± 21.69 → 49.94 ± 21.75 | 24.52 ± 18.08 → 24.60 ± 18.07 |

At 32× the red bus raises the daytime share of pixels with a channel
spread above 92 from zero to 2.41%. It falls to 0.19% at 9.2×.
The small night increase at the stop comes from the cabin, lamps
and nearby lit pavement. No extra light is applied at distance.

Two alternating runs each at noon, dusk and night timed the shared
renderer on macOS. Median milliseconds before → after were 102.83 →
103.47 for first paint, 82.90 → 83.03 for zooming in, 86.58 → 87.10
for quick reversals and 0.99 → 1.09 for a held camera. Every frame
passed the character check. These measurements include full scene
rendering and exclude display presentation. Changing zoom still
exceeds the 16.7 ms frame target in both builds.
