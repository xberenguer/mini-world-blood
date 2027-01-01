# Traffic around Fremont Street

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682478000,-1540,-3212"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/main-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/main-green.gif?v=vegas1" alt="Brake lights line up beside the west end of the Fremont Street canopy before cars cross the intersection." width="700"></picture></a>

[Watch the lights on Main](https://xberenguer.github.io/mini-world-blood/#view=1798682478000,-1540,-3212) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/main-green-view.webp?v=vegas1) · Dec 30, 2026 · 6:01:18 PM

Look just left of center in the full view. The light on Main Street changes six seconds into the replay. [Compare the New Year’s Eve hold](https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212) at the same intersection.

Look along Main Street west of the canopy, at Casino Center below it and on Fourth Street to the east. The existing [Sahara traffic](NORTHTRAFFIC.md) keeps its reservations. The added vehicles use the shared Blood renderer on both hosts.

<details>
<summary>Preparing the downtown map locally</summary>

Use a new private directory to [prepare the northern map](NORTH.md#prepare-locally). A v1 `north.bin` still loads, including the original people and boulevard traffic. The new roads require v2. The application never replaces a different map in place. Keep both maps, artwork, the Nevada extract and proof images outside the checkout.

</details>

## What the counters measure

The [Nevada DOT station service](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) publishes 2025 annual average daily traffic in `AADT_2025`. Each value is for the whole road at one counter. Linked short-term hourly tables provide the shape of a week and the directional split. Their observation dates come from the report headings, including the 2025 documents served under a 2023 path.

| Station and location | Local sample dates | North for the week | South for the week | 2025 daily average |
| --- | --- | ---: | ---: | ---: |
| [0030297, Main 190 feet north of Clark](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030297.pdf) | Feb 21–28, 2023 | 44,870 | 56,202 | 14,000 |
| [0030627, Fourth 100 feet north of Fremont](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030627.pdf) | Feb 5–12, 2025 | 63,359 after filling two gaps | One way | 8,750 |
| [0030625, Casino Center 100 feet south of Fremont](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030625.pdf) | Feb 5–12, 2025 | 19,447 | 39,074 | 7,850 |

The [hourly inputs](../src/northcounts.blood) run Sunday to Saturday. Combine partial days at the beginning and end of each report. The Fourth Street Wednesday 14:00 and 15:00 bins were missing. The simulation uses the mean of Tuesday and Thursday at each hour, 543 and 530. Rescale each hourly direction by seven times the road's daily average divided by its weekly total. Divide the result between the illustrated lanes. Centre observations at half past each hour and interpolate using the departure time, even when the Pacific clock repeats or omits an hour.

The counters do not identify drivers, measure every block or give a live traffic feed. Individual vehicles, entries, travel speeds, passenger counts and lane choices are synthetic. A through stream shares one counter's demand along its whole length. This is a limitation near side streets, turn pockets and diversions.

## Geometry and movement

The [five directed paths](../src/northroadmap.blood) use the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Stations are metres along the path. East and north positions are decimetres from the same origin as the southern survey. Offset pairs by 1.75 m each way on the ground before the oblique map projection.

| Direction | Metres | Streams | Signals | Model speed, m/s |
| --- | ---: | ---: | ---: | ---: |
| Main north | 4,516 | 2 | 17 | 11.1 |
| Main south | 2,701 | 2 | 10 | 10.9 |
| Fourth north | 2,299 | 2 | 10 | 10.8 |
| Casino Center north | 2,070 | 1 | 13 | 9.8 |
| Casino Center south | 1,696 | 1 | 11 | 9.9 |

The signal positions follow mapped intersections. Green starts, a 96-second cycle, 47 seconds of green and four of amber are illustrative. A driver who cannot enter before amber waits for the next green. The [queue calculation](../src/northroadflow.blood) reserves downstream space, keeps the first 32 m of short blocks clear for crossings and reuses the southern stop, brake and launch rules. It reconstructs from the selected motion clock, so a jump or rewind needs no saved cars.

During preparation, check the exposed centres of all lanes and access curves against the current ground classes at one-metre intervals. An incompatible survey retains v1 behaviour. A separate quarter-metre check on the reference extract found all visible centres on pavement. Minimum line separation was 3.13 m on parallel lanes and 3.72 m in opposing directions. An occlusion mask checks four subpixels per map sample and includes the special roof shapes. Headlights, tail lamps and signal lights also respect that mask. Bridge intervals separately suppress the traffic below them.

## December 31, 2026 to January 1, 2027

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/plaza.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/plaza.gif?v=75324cd" alt="Fireworks rise over the Plaza while through traffic waits outside the viewing block on Main Street." width="760"></picture></a>

[See the Plaza show during the hold](https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/plaza-view.webp?v=75324cd) · Jan 1, 2027 · 12:00:56.6 AM

The [city notice](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/43379b1) and [closure map](https://content.govdelivery.com/attachments/fancy_images/NVLASVEGAS/2026/11/14774039/7266980/fsenye_crop.png) apply from 17:00 through the 04:00 reopening, Pacific time. Casino Center closes from Carson to Ogden. Fourth closes at Fremont. The short closure on Main affects the east lane. The model shows amber markers and turns at open approaches. Turns and the brief clearing fades are illustrative. The ten curves had 1,807 exposed quarter-metre samples on pavement and 433 concealed behind buildings.

The [Plaza](https://www.plazahotelcasino.com/entertainment/new-years-eve/) also identifies a viewing area on Main Street closed to vehicles during its midnight show. It does not publish separate traffic-control times. In the simulation, remaining through traffic waits at Carson and Ogden from 23:57 so the block can clear before midnight. It resumes on green after the scheduled eight-minute show at 00:08. That extra hold and the car routes are estimates. The scene has no police control feed or event cancellation feed.

## Checks

<details>
<summary>Closure and replay checks</summary>

Run `blood test --release --guard -k 'Downtown'`, then `./projector --north-check` with both local maps. Inspect the three `north-fremont-*.ppm` files. The new comparisons cover both ends of the closure and the Plaza hold at even and odd camera offsets.

A private replay counted crossings every two seconds from January 3 to January 10, 2027, starting at midnight Pacific. The counter distances were 2,174.3 and 2,338.9 m on Main, 1,979.4 m on Fourth and 1,332.4 and 363.2 m on Casino Center. It recorded 214,185 crossings across 2,419,208 stream samples, compared with 214,200 expected from the three published daily averages. The same averages set the probabilities, so this checks implementation and sampling. It does not independently validate actual January traffic. Across 36,148,624 vehicle transitions there were no reversals, unexpected mid-route arrivals or departures, or steps beyond the modeled free speed.

A separate 125 ms replay stressed the three affected Main through lanes with observed demand, 40%, 89% and full dispatch. Across 5,396,087 consecutive vehicle transitions, the minimum following distance exceeded 10.68 m. No vehicle entered on red or occupied the viewing block during the modeled fireworks. The separate east lane continued to turn away from the closure.

</details>

## Shared reservations

The eight Downtown lanes occupy vacant third-lane positions in the [shared reservation array](SOUTHROADS.md#reservation-reuse), from East Tropicana through KLAS. Northern plans use negative identifiers while dispatch keeps the original positive seeds. A new lane taking one of these positions triggers reconstruction whenever the identifier changes. Earlier maps without street coverage skip the northern reservation work.

The [queue](../src/northroadflow.blood) still applies the 96-second signals, 16-car storage bound and exact following distance at each frame. Its retained tickets expire at the same admission, horizon and braking boundaries as southern traffic. A [Plaza hold](../src/northdiversion.blood) depends separately on the selected date. All affected lanes rebuild throughout its look-ahead and clearance window, even when a held clock moves independently. The outgoing side of a release always uses full reconstruction.

Run `blood test --release --guard -k 'North bookings'` for [checks of the boundary millisecond, full loads, Plaza timing and slot reuse](../src/northbooktests.blood). A private Blood 0.0.22 release replay on a shared Apple silicon development Mac alternated the prior and revised paths. It matched 2,776,593 northern vehicle samples in 144,000 lane evaluations and 20,252,092 southern vehicle samples in 410,400 evaluations. Every visible ticket, position, paint and brake level matched, as did the southern reservation records.

Across all eight lanes, average process CPU per 60 Hz update changed from 145 to 8 µs at noon, 221 to 10 µs at rush hour, 117 to 38 µs during the Plaza hold and 325 to 16 µs under maximum ordinary dispatch. The largest plan had 261 of its 384 positions in use. When clock changes forced reconstruction, the southern lane set changed from 774 to 667 µs. These times exclude painting.

For street rendering alone, 2,880 paired frames with and without access to the cache matched painted counts, full 1280 × 832 arrays and marked groups. With storage enabled the mean per-frame cost fell from 0.333 to 0.234 ms. The checks included both diversion boundaries, the Plaza, rewinds and changing views.

The [384-second desktop tour](PERFORMANCE.md#eight-stop-desktop-tour) used both surveyed maps, a Deuce timetable and synthetic aircraft and weather. The table includes shared scene work at 30 updates per second. It excludes display, uploads and scheduling.

| Camera | Updates | Before, ms CPU | After, ms CPU | Change |
| --- | ---: | ---: | ---: | ---: |
| Fremont | 1,200 | 1.453 | 1.293 | -11.0% |
| STRAT | 2,400 | 1.119 | 0.992 | -11.3% |
| Southern stops | 3,600 | 4.918 | 4.939 | +0.4% |
| Center | 2,400 | 3.835 | 3.834 | 0.0% |
| Travel | 1,920 | 10.056 | 9.991 | -0.6% |
| Complete tour | 11,520 | 4.396 | 4.349 | -1.1% |

Another 2,880 frames included terrain capture, time changes and both maps. Mean process CPU changed from 14.372 to 14.160 ms when alternating between Fremont and MGM every frame, 10.816 to 10.662 ms every two frames and 7.185 to 7.175 ms every five. At the Plaza during a storm, the mean rose from 4.752 to 4.822 ms. Rapid date and camera jumps increased the cost from 11.858 to 11.984 ms.

All 14,400 scene pairs matched final pixels, projection keys, damage, map samples, active and outgoing traffic reservations, coach state and reported plane counts. Separate release builds matched 24 RGB proofs. The guarded suite passed 730 cases with two Linux-only skips, and the portable suite passed 706.

The first standalone `--tour-check` had 6 of 1,680 measured frames over 16.67 ms, with a worst time of 83.6 ms. In a sequential repeat, one frame exceeded 16.67 ms before the change and four exceeded it after. The worst elapsed times were 26.0 and 23.8 ms. These are elapsed times on a shared host. Check presentation cadence on each host and measure travel again with the next terrain expansion.
