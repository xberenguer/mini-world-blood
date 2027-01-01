# Airport terminal roads

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798456067400,3200,672"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/red-curb.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/red-curb.gif?v=75324cd" alt="A red articulated bus follows the curved road beside Terminal 1 in the small hours." width="760"></picture></a>

[Find the RED LINE at Level Zero](https://xberenguer.github.io/mini-world-blood/#view=1798456067400,3200,672) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/red-curb-view.webp?v=75324cd) · Dec 28, 2026 · 3:07:47.4 AM

Watch the small red coach beside the terminal. On the same morning, [a blue 108 boards at 10:21 AM](https://xberenguer.github.io/mini-world-blood/#view=1798482080000,3312,645) and [a RED LINE coach takes its place](https://xberenguer.github.io/mini-world-blood/#view=1798482213000,3312,645). These replays use the timetable.

The optional South Strip bake traces public transit access to Terminal 1 at Harry Reid International Airport. It covers the [RTC RED LINE](https://rtcws.rtcsnv.com/routepdf/redline.pdf) between South Strip Transit Terminal (SSTT) and Maryland Parkway near Tropicana, plus [Route 108](https://rtcws.rtcsnv.com/routepdf/108.pdf) from Paradise Road and toward University Center Drive. The two services share the Level Zero stop. These are public roads outside the aircraft movement area.

## Survey and credit

The four road sequences are derived from the December 26, 2026 21:21 UTC [Nevada extract from Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [The local way references](../src/terminalroute.blood) include five busways and fifteen previously omitted secondary links. Examples include the [Terminal 1 approach](https://www.openstreetmap.org/way/237459266), [Level Zero curb](https://www.openstreetmap.org/way/1430375995), [SSTT entrance](https://www.openstreetmap.org/way/1395343530) and [platform road](https://www.openstreetmap.org/way/133768637).

The [RTC schedule](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs) used to select the corridors is release `August 2026_20261103`, from August 23, 2026 through August 21, 2027. The [public ZIP](https://developer.rtcsnv.com/transitData/google_transit.zip) changes periodically. The SHA-256 of the surveyed release is `1448e595969c5a9ed834e0df434f9fd4f1e2b542edc15deec3f81d7b286afc5f`. [RTC’s service change](https://www.rtcsnv.com/service-change/) replaced the former 109 with the RED LINE.

For each pair of stops the survey followed connected OSM edges in travel order, penalizing disagreement with the RTC shape and its heading. The bake rechecks each join, direction, route length and Level Zero position against the local extract. It interpolates over the source vertices in metres. The default modelled lane offset varies with the tagged lane count and tapers for 12 m on either side of a change. Three left branches use the measured transfer distances below. The two portal roofs and the tunnel under the runways are excluded in both directions. Every other metre must coincide with a visible drivable surface on the appropriate deck. The same foreground heights used by the map hide the route behind buildings.

| RTC shape | Direction and endpoint stops | Model length | Visible metre samples |
| --- | --- | ---: | ---: |
| 15085 | 108 from 1785 to 2716 | 1,632 m | 1,560 |
| 15086 | 108 from 2062 to 1785 | 1,391 m | 1,187 |
| 15087 | RED LINE from 6043 to 1774 | 9,446 m | 7,801 |
| 15088 | RED LINE from 1775 to 6031 | 8,553 m | 7,132 |

These are stored counts. With the matching South district (SDT1) installed, the [T1 garage check](../src/terminalrelief.blood) hides ten more metre samples on each of 15086–15088 before the coach body, lamps and reflections fade at the edges. All three routes cross the same four projected cells. Recheck those cells when the garage or approach changes. The original route bytes, tunnel masks, passenger walks and Wayne Newton bridge traffic stay unchanged.

## Compatibility and checks

<details>
<summary>Map versions, survey generation and checks</summary>

Run [south preparation](../MAP.md) in a separate working directory with the Nevada extract. No additional download or timetable file is required by the bake. The v1 cache uses 84,120 spare high bytes of its daylight exposure, starting at sample 11,264. Its checksum covers this block and all earlier metadata. Each coordinate has 1/32-sample precision. A zero word hides an obscured metre. Existing readers discard these high bytes. Earlier caches, missing data and mismatched timestamps leave the transit layer off. A detached or invalid route is disabled independently.

A headless Apple silicon release build with Blood 0.0.22 passed `blood test --release -k Terminal` and both `--south-check` and `--north-check` on newly baked and previous maps. The two terminal areas changed 2,076 day pixels and 5,608 night pixels in the source. The previous I-15 and gate metadata remained byte-for-byte identical. The old and new maps retained all 57 surveyed aircraft stands. Twenty of the 24 fixed proofs matched byte for byte, with changes limited to KLAS. Future road splits and service changes require rechecking the corridor and route identifiers before enabling a replacement sequence.

</details>

## Service and movement

RTC’s three weekly patterns have 283 weekday, 275 Saturday and 269 Sunday calls at stop 1785. Eleven dated exceptions select the Saturday or Sunday pattern. Outside the surveyed feed dates the weekly pattern repeats illustratively. The [service day definition](https://gtfs.org/documentation/schedule/reference/#field-types) measures time from twelve hours before local noon. Times through 27:08 belong to the preceding service day. During a clock change both service days can contribute vehicles. The simulation separates coincident departures on the same route.

The [calendar](../src/terminalcalendar.blood) groups calls by headway and eleven sets of inter-stop times. An aggregate check of the feed’s vehicle blocks confirmed that all 126 inbound 108 trips in the three patterns pair with the next outbound trip two to four minutes later. The first outbound trip of each day begins parked. Through RED LINE trips share one visible Level Zero curb. This is a visual approximation of boarding capacity. Their modelled dwell is 22 seconds. A bus leaves at least 23 seconds before another boards. If the curb is busy a bus brakes into the visible approach 192 m upstream and waits. The schedule supplies timing references, with individual lane choices, tapers, stopping times and delays simulated locally.

A separate headless replay checked every second of five 24-hour windows across a weekday, a Saturday, a Sunday and both Pacific clock changes. There were 336,998 same-lane comparisons, a minimum separation of 68.5 m between vehicle centres and no lost or reversing vehicles. The maximum simulated queue wait was 154 seconds and peak centreline speed was 18.73 m/s. The repeatable release tests cover all 827 timetable calls, the three daily patterns and 30-second spacing checks in the same five windows.

## Vehicle detail and viewing times

[RTC’s FY 2026 fleet report, page 25](https://www.rtcsnv.com/about/wp-content/uploads/sites/3/2026/11/FY2026-Audited-Component-unit-Financial-Statements.pdf#page=25) identifies 15 articulated 60-foot hydrogen buses for the Maryland Parkway service. Its fixed-route fleet includes 40-foot CNG coaches. The scene uses the first dimensions for the red articulated vehicles and the latter as a representative size for the blue 108 vehicles. The 108 equipment assignment, colours, door locations, window lights and passenger movements are illustrative.

Each cabin takes its own bearing through a curve. The exposed part of a vehicle can continue past a roof edge while the rest is hidden. A few figures approach the front door and leave by the rear on the right-hand side of the Level Zero curb. The RTC stop location lies about 5.4 m from the road centreline. The surveyed foreground leaves the short walks clear of the terminal and parking deck. The figures fade at the edge of the waiting area. No live vehicle positions or passenger observations are used.

On the offline camera at (3312, 645), use December 28, 2026 in Las Vegas.

| Unix milliseconds | Local time | What to look for |
| ---: | --- | --- |
| 1798482080000 | 10:21:20 | A blue 108 coach at the curb and a red coach waiting west of the covered approach |
| 1798482167743 | 10:22:47.743 | The rear of the red coach is still outside the garage |
| 1798482169000 | 10:22:49 | With SDT1 the tail and its glow should be fully behind the roof |
| 1798482195559 | 10:23:15.559 | The front cabin has emerged by the curb while the rear is still covered |
| 1798482213000 | 10:23:33 | A southbound RED LINE coach boarding at the same curb |
| 1798488359000 | 12:05:59 | A northbound articulated coach bent around the stop |
| 1798524000000 | 22:00:00 | Headlights, brake lights and amber door lighting |

The Apple silicon release suite passed 631 tests on the feature branch. A private integration with main through `3e42f9a` passed 645 tests, with two Linux-only cases skipped in each run. The x86-64 Linux IR build emitted 103 shards. The native replay matched 320 forced redraws, 80 restarts and 60 time-shift release frames including 24 blended frames. The clipping checks compare 64 crops at all four edges and verify the damage regions. A 5,000-frame sample at the terminal camera averaged about 25 µs for the added timetable, positioning and detail work combined. Timings depend on host load.

## Three left branches

[Wayne Newton Boulevard toward Zero Level](https://www.openstreetmap.org/way/179220511) and the [section approaching Arrivals Return](https://www.openstreetmap.org/way/649514771) have left-turn lane markings in the survey. The 108 enters the model in the inside lane after its Paradise stop and follows the [left ramp](https://www.openstreetmap.org/way/179220481). The southbound RED LINE [joins on the left](https://www.openstreetmap.org/way/1429108611) and stays there until the [Arrivals Return branch](https://www.openstreetmap.org/way/14324538). The lane offset tapers to follow the diverging centre lines over 15, 13 and 8 m respectively. This is a bake-time change. The general traffic’s geometry, speed, signal phases and vehicle selection are unchanged. Rebuild `south.bin` to pick up these offsets if using an earlier terminal survey.

A headless model check sampled the three weekly service patterns on December 26–28, 2026. For 126 arrivals of the 108 and both left branches of 286 RED LINE trips, the check replayed 77,304 instants at 100 ms spacing. It compared each visible metre of a coach with the 4.8 m centre segment of nearby model cars. Among 37,798 comparisons, the previous paths came within 2.3 m on 3,266 occasions. The revised paths had no such overlap and a minimum separation of 3.06 m. This is a geometric proxy for the rendered models. It excludes road users outside the simulation and shadows or headlamp glows.

For direct comparisons use camera (3312, 645) at Unix milliseconds `1798533181268` for the 108 exit, `1798510603862` for the RED LINE merge and `1798421406083` for the RED LINE exit.

The correction changed only the local route metadata. Both map exposures, the other surveys and all 24 fixed proof images were identical. The [lane tests](../src/terminalmaptests.blood) also check the direction and smoothness of the three tapers using synthetic ramps. Future survey updates should recheck these short merges and the passenger paths at the curb.

## Live timing at Terminal 1

In live mode the [existing RTC reader](OBSERVATIONS.md) shares one [RTC Southern Nevada](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) [GTFS Realtime trip update](https://gtfs.org/documentation/realtime/reference/) response between the Deuce and the airport. Both hosts use the [same decoder](../src/terminalfeed.blood). This adds no requests and requires no new files. The terminal schedule is built in. A map with the terminal road survey is required to see the coaches.

The macOS menu and the headless checks report separate Deuce and T1 totals. A **T1 forecast** counts a matched arrival, departure or through call scheduled within 20 minutes either side of now. One physical 108 coach can have both an arrival and a departure forecast. Some calls are outside the picture. All coach positions between stops are simulated. No GPS fixes or counts of real vehicles or passengers are inferred.

Two public snapshots on December 27, 2026 at 18:33:57 and 18:34:36 UTC contained 997 and 994 entities. Each had 49 fresh updates for these services. Ten T1 calls were scheduled in each 40-minute window. Eight had matching descriptors and five included a direct Level Zero event, covering all four movements. The second sample had matching direction and scheduled start fields on all 49 updates. These are aggregate spot checks. Coverage changes throughout the day.

| Service | Public route ID | Direction ID | Stop sequence at 1785 | Timing used |
| --- | ---: | ---: | ---: | --- |
| 108 departing | 4759 | 0 | 1 | Departure |
| 108 arriving | 4759 | 1 | 21 | Arrival |
| RED LINE north | 4760 | 0 | 4 | Midpoint |
| RED LINE south | 4760 | 1 | 24 | Midpoint |

The [start-minute table](../src/terminalorigin.blood) uses the schedule release above. Route, direction, service date and start minute uniquely identify each of the 827 weekly pattern calls, including after midnight. The decoder requires an ordinary scheduled trip, the exact stop ID and sequence, and an absolute event time within five minutes of schedule. With just one through event, the other end uses the modelled 22-second dwell. The latest fresh trip clock wins. A repeated stop or conflicting copies with the same timestamp suppress the correction. Missed, skipped, canceled, stale and unmatched calls fall back to the timetable. A cancellation therefore does not remove the simulated service.

The forecast fixes timing for the whole modelled trip. The [dispatcher](../src/terminalclock.blood) pairs the two legs of each 108 before applying either correction. A late arrival can yield its turn to a through coach. The curb clearance and minimum boarding time still apply. Vehicles on the same approach with different running profiles have at least 105 seconds between approaches and 160 seconds between departures. This accommodates the fastest follower on the slowest profile.

Each new publication builds one queue with an extra ten minutes of scheduled calls on either side. The renderer keeps that queue fixed until the next update. [Transitions](../src/terminalblend.blood) blend the changed visits over 1.2 seconds while unchanged coaches stay opaque. The earlier of the feed and oldest contributing trip clock limits the whole queue to 90 seconds, including its fade back to schedule. This also retires the delays of vehicles queued behind an expired forecast. The simulation discards previous schedules after the transition. Only local timing and visit data survive the decoder in memory. Terminal forecasts retain no trip or vehicle IDs.

The first preview frame, accelerated holds and their release use scheduled service. A live reset can restore only forecasts still within their lifetime. The weekly simulation continues outside the published date range. A future timetable change requires checking route, direction and stop sequences again, regenerating the start-minute offsets and rechecking the per-day totals and keys before extending the live date range.

### Prediction checks

<details>
<summary>Offline fixtures and live timing comparisons</summary>

Run `blood test --release -k 'Terminal predictions'` offline. The [fixtures](../src/terminalfeedtests.blood) generate their own wire messages. They exercise missing and conflicting predictions, shared Deuce updates, expiry, delayed turns, calendar boundaries and full-frame comparisons during acceleration and live reset. At camera (3312, 645) and Unix milliseconds `1798482080000`, the delayed-turn example moves the 108 arrival three minutes later and its departure two minutes later. The RED LINE then serves the curb first.

On Apple silicon with Blood 0.0.22, the release suite passed 675 tests with two Linux-only skips. Linux x86-64 IR emission succeeded. The same local map passed `--south-check`, `--north-check` and 117 redraw comparisons. All 24 fixed images matched the preceding release. In a separate headless probe with invented predictions, 186 warm redraws and 24 map reloads matched every pixel across corrections, expiry, half-sample camera offsets and clipping.

The five service-day windows above were also replayed at one-second intervals with 30 hypothetical correction patterns per window, including opposing five-minute shifts. In 12,338,468 comparisons on shared lanes the smallest centre separation was 62.25 m. No reversing or discontinuous coach motion was observed in the fixed-pattern runs. The original dispatcher and this one produced identical visits in 93,717 uncorrected comparisons.

| Headless measurement | Baseline median / p95 | With terminal predictions |
| --- | ---: | ---: |
| Decode 997 synthetic entities, 236,627 bytes, five direct calls | 0.320 / 0.332 ms | 0.458 / 0.479 ms |
| KLAS frame with a delayed 108 | 2.068 / 2.990 ms | 2.093 / 2.974 ms |
| KLAS frame midway through a correction | 1.923 / 2.615 ms | 1.935 / 2.613 ms |
| KLAS frame after expiry | 1.899 / 2.245 ms | 1.893 / 2.238 ms |

Each row used 600 alternating pairs after warmup. The decoder baseline handled only the Deuce with an empty local table. The frame baseline used the same binary and map with scheduled service. These timings exclude network transfers and desktop presentation.

</details>
