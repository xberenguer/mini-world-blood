# Airport terminal roads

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

## Compatibility and checks

Run [south preparation](../MAP.md) in a separate working directory with the Nevada extract. No additional download or timetable file is required by the bake. The v1 cache uses 84,120 spare high bytes of its daylight exposure, starting at sample 11,264. Its checksum covers this block and all earlier metadata. Each coordinate has 1/32-sample precision. A zero word hides an obscured metre. Existing readers discard these high bytes. Earlier caches, missing data and mismatched timestamps leave the transit layer off. A detached or invalid route is disabled independently.

A headless Apple silicon release build with Blood 0.0.22 passed `blood test --release -k Terminal` and both `--south-check` and `--north-check` on newly baked and previous maps. The two terminal areas changed 2,076 day pixels and 5,608 night pixels in the source. The previous I-15 and gate metadata remained byte-for-byte identical. The old and new maps retained all 57 surveyed aircraft stands. Twenty of the 24 fixed proofs matched byte for byte, with changes limited to KLAS. Future road splits and service changes require rechecking the corridor and route identifiers before enabling a replacement sequence.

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
| 1798482213000 | 10:23:33 | A southbound RED LINE coach boarding at the same curb |
| 1798488359000 | 12:05:59 | A northbound articulated coach bent around the stop |
| 1798524000000 | 22:00:00 | Headlights, brake lights and amber door lighting |

The Apple silicon release suite passed 631 tests on the feature branch. A private integration with main through `3e42f9a` passed 645 tests, with two Linux-only cases skipped in each run. The x86-64 Linux IR build emitted 103 shards. The native replay matched 320 forced redraws, 80 restarts and 60 time-shift release frames including 24 blended frames. The clipping checks compare 64 crops at all four edges and verify the damage regions. A 5,000-frame sample at the terminal camera averaged about 25 µs for the added timetable, positioning and detail work combined. Timings depend on host load.

## Three left branches

[Wayne Newton Boulevard toward Zero Level](https://www.openstreetmap.org/way/179220511) and the [section approaching Arrivals Return](https://www.openstreetmap.org/way/649514771) have left-turn lane markings in the survey. The 108 enters the model in the inside lane after its Paradise stop and follows the [left ramp](https://www.openstreetmap.org/way/179220481). The southbound RED LINE [joins on the left](https://www.openstreetmap.org/way/1429108611) and stays there until the [Arrivals Return branch](https://www.openstreetmap.org/way/14324538). The lane offset tapers to follow the diverging centre lines over 15, 13 and 8 m respectively. This is a bake-time change. The general traffic’s geometry, speed, signal phases and vehicle selection are unchanged. Rebuild `south.bin` to pick up these offsets if using an earlier terminal survey.

A headless model check sampled the three weekly service patterns on December 26–28, 2026. For 126 arrivals of the 108 and both left branches of 286 RED LINE trips, the check replayed 77,304 instants at 100 ms spacing. It compared each visible metre of a coach with the 4.8 m centre segment of nearby model cars. Among 37,798 comparisons, the previous paths came within 2.3 m on 3,266 occasions. The revised paths had no such overlap and a minimum separation of 3.06 m. This is a geometric proxy for the rendered models. It excludes road users outside the simulation and shadows or headlamp glows.

For direct comparisons use camera (3312, 645) at Unix milliseconds `1798533181268` for the 108 exit, `1798510603862` for the RED LINE merge and `1798421406083` for the RED LINE exit.

The correction changed only the local route metadata. Both map exposures, the other surveys and all 24 fixed proof images were identical. The [lane tests](../src/terminalmaptests.blood) also check the direction and smoothness of the three tapers using synthetic ramps. Future survey updates should recheck these short merges and the passenger paths at the curb.
