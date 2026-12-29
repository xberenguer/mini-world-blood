# I-215 and the Airport Connector

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798596000000,3555,1945"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/airport-fork.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/airport-fork.gif?v=vegas1" alt="Red taillights divide between the I-215 mainline and the airport ramp on the right." width="760"></picture></a>

[Follow the Exit 10 fork](https://xberenguer.github.io/mini-world-blood/#view=1798596000000,3555,1945) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/airport-fork-view.webp?v=vegas1) · Dec 29, 2026 · 6:00 PM

Look just right of center in the full view. Follow the red lights toward the upper right. Some peel away along the ramp while others stay on the freeway. [Compare the morning commute](https://xberenguer.github.io/mini-world-blood/#view=1798556400000,3555,1945).

At Town Square, follow the Bruce Woodbury Beltway under [I-15](VALLEYROADS.md). An eastbound driver can signal right and take Exit 10 toward Harry Reid International Airport. A returning driver signals left and accelerates into a gap in westbound traffic. The [RED LINE](TERMINAL.md) keeps its own service times and lane.

[Follow eastbound cars slowing before the airport exit](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707149458300,3772,2140,wx)
at 08:10 PST on February 5, 2024. Watch the brake lights as traffic
moves toward the upper right. [Compare the next Monday](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707754258300,3772,2140,wx).

[Watch westbound cars bunch up as they leave the Gilespie Street underpass](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707153494900,3757,2132,wx)
at 09:18 PST on February 5, 2024. Follow the cars moving toward the lower
left. [Compare the same minute one week later](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707758294900,3757,2132,wx).

## Where the cars run

The [survey](../src/beltmap.blood) follows 24 directed mainline ways and 20 ramp or connector ways from the December 26, 2026 [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), 21:21 UTC. Geometry and road tags are derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).

- CC 215 and I-215 run 3.855 km east and 3.828 km west between South Valley View Boulevard and the airport flyover. Two illustrated streams represent each carriageway.
- The eastbound exit follows the 2.106 km loop and approach to the Sunset Road portal. The return covers 1.349 km of the southbound connector and westbound ramp. The simulation omits the tunnel under the airport, the I-15 connecting ramps and other beltway exits.
- The [curves](../src/beltcurve.blood) interpolate 101 control points in the existing local projection. Each ramp starts on the outside lane at the same position and tangent. The return path runs backwards along its survey. Projected lengths, lane offsets and speed profiles are approximate.

The [renderer](../src/beltway.blood) checks the joined v2 survey and eight small patches of day colour across both maps. It leaves an earlier or mismatched map alone and adds no cache bytes. The [bridge edges](../src/beltcover.blood) enclose the upper roads and rail spur at each crossing. They include neighbouring terrain samples used at half steps. The same edge clips paint, signals and lamps, including at the portal.

## How many cars

The [NDOT TRINA station layer](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) supplies 2025 annual average daily traffic (vehicles per day). The [report glossary](https://gis.dot.nv.gov/TrafficInformation/TRINA%20Helpfile/TRINA%202.0%20Report%20Glossary.pdf#page=2) describes the hourly counts. The links in the table open the corresponding short-term reports.

| Station | Location and direction | 2025 average | October 2023 sample |
| --- | --- | ---: | --- |
| [0030129](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030129.pdf) | I-215 between Exits 10 and 11, both directions combined | 266,000 | Oct 17–23, 153 hours |
| [0030126](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030126.pdf) | Exit 10 eastbound off-ramp, one way | 42,500 | Oct 16–23, 168 hours |
| [0030308](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030308.pdf) | Exit 10 westbound on-ramp, one way | 43,000 | Oct 16–23, 168 hours |

All 489 reported hourly totals matched the sums of the corresponding directional counts. The [demand table](../src/beltdemand.blood) uses the median of available Monday through Thursday counts for each local hour. Friday, Saturday and Sunday each keep their own profiles. The calculation omits missing hours and weights the four groups by 4, 1, 1 and 1 days. A common scale factor brings the two freeway directions together to their annual average. Each ramp has its own factor. Monday through Thursday, the busiest hour starts at 07:00 westbound and 16:00 eastbound. The sampled October week supplies no seasonal, holiday or real-time adjustments.

For legibility, show about one vehicle in six. Allocate 60% of each direction to the outside stream and 40% to the inside. Each stream offers 1,152 slots per hour. Divide the illustrated volume by that capacity and round the probability to parts per thousand. The ramp volume reserves part of the outside stream. Ramp and mainline observations do not identify the same vehicles. Continuing the ramp trajectories as far as Sunset is a modelling choice. The counts cannot tell us how many people visit a terminal.

The [movement model](../src/beltmotion.blood) assigns an entire trip to one slot at the fork, with at least 2.476 seconds between reservations. A held clock and its release replay each slot at its own motion time. Hourly counts interpolate between half-hour marks in UTC order to follow both Pacific clock changes. Travel speeds are simulated using the tagged 65 mph beltway and 45 mph ramp limits as references. Cars ease through the loop and slow near the 35 mph approach. Each trip keeps its profile, paint and timing variation through a split or merge. No live locations, observations or network access are required.

## One rainy Monday between Gilespie Street and Las Vegas Boulevard

| February 5, 2024 · 9:18 a.m. | February 12 · same clock |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707153494900,3757,2132,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-highway.webp"><img src="gallery/weather-vegas-highway.gif" alt="The westbound stream bunches on the diagonal freeway toward the bottom left" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707758294900,3757,2132,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-highway-dry.webp"><img src="gallery/weather-vegas-highway-dry.gif" alt="More room between westbound cars one week later" width="100%"></picture></a> |

[Storm still](gallery/weather-vegas-highway.webp) · [Dry still](gallery/weather-vegas-highway-dry.webp) · Follow the westbound cars down and left. The detector measured aggregate flow. Individual cars and the exact timing within the quarter are simulated.

[RTC FAST and NDOT](https://bugatti.nvfast.org/About.aspx) recorded slower
westbound traffic during the 09:15 quarter on February 5. The
[airport observations](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS&data=wxcodes,vsby,p01i&sts=2024-01-08T12:00Z&ets=2024-03-04T21:00Z&tz=Etc%2FUTC&format=onlycomma&latlon=yes&missing=M&trace=T&report_type=3,4)
about 910 m away show rain and mist at 08:56 and 09:56 PST. Traffic and
rain coincided. These records establish neither a cause nor a lane closure.

* In [Freeway Flow Sensors](https://bugatti.nvfast.org/Detectors.aspx)
  select Las Vegas, 215 WB, detector `25_2_97`, Volume Time Series Plot and
  View Table. Enter February 5, 2024 for both dates, include Monday and
  start the table at 08:00. Use the 09:15 rows for lanes 3, 4 and 5.
  Each had positive speed, 15 polls and no failures, as required by the
  [polling check](https://bugatti.nvfast.org/Help/Help_Detectors.htm).
  Repeat for January 8 and 29, February 12 and 26, and March 4.
  These five Mondays within four weeks had dry airport reports from
  05:00 through 11:59 and excluded [federal holidays](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/).
  The day after the [Super Bowl](https://www.nfl.com/news/super-bowl-lviii-event-info-overview)
  is only one comparison.
* Estimate density from the sum of each lane's volume divided by its
  speed, using equal intervals. Dividing total volume by that sum gives
  a representative speed. Westbound speed was 34 mph against 54–68 mph
  on the five dry Mondays. On February 5, density was 1.40–3.53 times
  as high and mean lane occupancy exceeded all five dry values.
  Eastbound detector `26_1_97`
  showed a smaller difference, 57 mph against 68–69 mph. The 09:00
  westbound density comparisons disagree. By 09:30 westbound speed was
  back near 59 mph. Only the 09:15 quarter affects the westbound replay.
* As at [Russell Road](RUSSELLFLOW.md), the public table omits the time
  zone and whether a label starts or ends an interval. Use the label as
  its Pacific start, UTC milliseconds `[1707153300000, 1707154200000)`.
  The clock controls the effect even with weather off. The public FAST
  table credits © Nevada Department of Transportation. The viewer stores
  one rounded model coefficient and no detector records.

The pin projects to metre 1,537 of the westbound survey, about 13 m
from that centerline and 37 m from eastbound. [The model](../src/beltfast.blood)
uses the smallest estimated density increase, cutting spacing by 28.5%
within 95 nominal metres of the pin. It eases in and out over 90 seconds.
Braking, the affected length and recovery are modeled. Cars briefly run
faster on either side to preserve their scheduled slots. The adjustment
ends by 555 m from the pin, clear of the airport merge and Las Vegas
Boulevard. The ordinary vehicle supply stays fixed, so the model cannot
also match the detector's absolute speeds and passing counts.

## Eastbound counts and speeds before the airport exit

| Feb 5 · 8:10 a.m. | Feb 12 · 8:10 a.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707149458300,3772,2140,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-east.webp"><img src="gallery/weather-vegas-east.gif" alt="Cars approach the airport exit on the eastbound Beltway in the storm replay" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707754258300,3772,2140,wx"><img src="gallery/weather-vegas-east-clear.webp" alt="The following Monday at the same eastbound detector" width="100%"></a> |

The [eastbound detector](https://bugatti.nvfast.org/Detectors.aspx)
has a fuller record. At 08:00 on February 5, fewer vehicles passed
and their representative speed fell below every dry Monday above.
Mean occupancy was higher than on any of those dates. At 08:15 speeds
recovered even as the number passing continued to fall.

Repeat the FAST check above with 215 EB, `26_1_97`, starting at 07:00.
All five channels had positive speeds, 15 polls and zero failures in
each quarter below. Sum their volumes, divide by six and round once.
Use the same volume-weighted harmonic speed calculation as above.
The figures describe all five channels together.

| February 5 PST | Target at 1 in 6 | Modeled crossings | Ordinary model | Target speed | Modeled speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 07:45–08:00 | 291 | 291 | 344 | 52.1 mph | 52.1 mph |
| 08:00–08:15 | 258 | 258 | 350 | 42.6 mph | 42.6 mph |
| 08:15–08:30 | 241 | 241 | 355 | 57.0 mph | 57.0 mph |

The eastbound detector projects to metre 2,294 of the illustrated
carriageway, about 456 m before the split. The pin lies about 16 m from
the 2024 mainline and 14 m from a single-lane ramp. The FAST direction
and five channels support using the five-lane eastbound mainline,
[OSM way 123105700](https://www.openstreetmap.org/way/123105700).
The westbound table reported
only channels 3–5 beside [five mapped lanes](https://www.openstreetmap.org/way/663986484).
That is why the westbound replay uses a relative density change.
Repeat the lane check in [Overpass](https://overpass-api.de/api/interpreter)
with `[out:json][date:"2024-02-05T17:15:00Z"];way(id:123105700,14287052,663986484);out geom;`
under the map attribution above.

The [eastbound model](../src/belteast.blood) runs once in UTC milliseconds
`[1707147900000, 1707150600000)`. The following are modeling choices.

* Preserve all 327 airport turns and use the ordinary 40:60 split
  between streams. Reduce only through departures. The decision uses
  each existing driver's fixed appointment at the fork, allowing 110 s
  before and 50 s after for a full journey inside the replay. A change
  in the camera time can never remove a car halfway through its trip.
* Fit the two admission thresholds to the three scaled totals using the
  ordinary draw per ticket. Evaluate the quarter about 17 s before
  each appointment. Blend across each boundary over three minutes and
  ease the reductions in and out over 80 s inside the travel limits.
* Fit the speed reductions to the harmonic speeds at the sensor, easing
  in and out over 90 s and blending across the same two boundaries.
  Drivers briefly gain time on the approach and brake before the
  sensor. They return to their own schedules by metre 2,494, ahead of
  the ordinary ramp maneuver. The observations do not identify individual
  vehicles, airport destinations or how far the slowdown extended.

The [tests](../src/belteasttests.blood) locate each simulated crossing
to a millisecond and measure the distance traveled over 100 ms around
it. A separate 10 Hz sweep through the 45 minutes found a smallest
same-lane center gap of 34.1 m and a peak acceleration magnitude of
2.4 m/s². The five dry comparisons retained their original frames.
On one Mac, two 720-frame runs for each of the fixed and moving views
averaged 0.25–0.82 ms per frame for the full beltway traffic layer.
To repeat the wet view, use `./projector --weather-proof 1707149458300 3772 2140`.

## Airport traffic before the northbound merge

<a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707149566900,4474,1456,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-connector.webp"><img src="gallery/weather-vegas-connector.gif" alt="Brake lights on the airport connector as cars close the gap ahead of the merge"></picture></a>

[Watch five cars approach the merge](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707149569500,4474,1456,wx)
at 08:12:49 PST on February 5, 2024. Follow the diagonal toward the upper
left between the airport flyover and Pilot Road. Compare [08:22:30 as speeds
recover](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707150150000,4474,1456,wx)
and [the same spot a week later](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707754369500,4474,1456,wx).

Use the same [RTC FAST table](https://bugatti.nvfast.org/Detectors.aspx),
07:00 start, polling checks and quarter-hour convention as above. Choose
Airport Connector `496_1_266`. Both lanes had positive readings, 15 polls
and zero failures. Speeds below are volume-weighted harmonic means at the
detector. The display shows about one vehicle in six.

| February 5 PST | Vehicles in both lanes | At 1 in 6 | Simulated crossings | Measured mph | Simulated mph |
| --- | ---: | ---: | ---: | ---: | ---: |
| 07:45–08:00 | 659 | 110 | 110 | 17.6 | 18.5 |
| 08:00–08:15 | 621 | 104 | 100 | 14.7 | 14.9 |
| 08:15–08:30 | 567 | 95 | 113 | 24.8 | 26.7 |

The two lane speeds in the middle quarter were 13 and 17 mph. Mean
occupancy reached 39.5%. By 08:30 both lanes reported 52 mph. In the
08:00 quarter the parallel one-lane ramp `495_1_266` reported 71 mph,
the opposing branch `494_1_266` averaged 43.6 mph and the three lanes
downstream at `500_1_265` averaged 53.4 mph. Only the two-lane approach
receives this adjustment.

[The storm archive](VEGASWEATHER.md) puts the detector in column 346,
row 39. At [08:10:58](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707149458300,4474,1456,wx)
and 08:22:30 the [earlier](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-161000.grib2.gz)
and [later](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-162200.grib2.gz)
NOAA radar readings gave 1.2 and 2.7 mm/h. Both GOES-West masks gave
100% cloud. The February 12 scans gave zero for both and the 08:00 speed
was 44.5 mph. Across all five dry comparison Mondays that speed ranged
from 19.1 to 55.4 mph. On January 29 traffic even slowed to 17.4 mph
at 08:15. The evidence supports a dated slowdown without establishing its
cause or any lane closure.

### How the turn is timed

Project 36.0660421, −115.1481370 using the local `strip_xy` registration.
The pin falls about 0.7 m from two-lane [way 233930909](https://www.openstreetmap.org/way/233930909)
and 6.7 m from parallel way 256668277. They merge into way 101682112
roughly 50 m later. Repeat in [Overpass](https://overpass-api.de/api/interpreter)
using `[out:json][date:"2024-02-05T16:10:00Z"];way(id:233930909,256668277,101682112);out geom;`.
The simplified curve in the viewer passes about 6 m from the detector at
metre 1,482 of Exit 10. The OSM and NDOT credits above apply.

The [model](../src/connectorflow.blood) keeps every reservation at the fork.
The fixed exit choices explain much of the difference in counts, especially
the 18 extra illustrated cars in the last quarter. Trips also cross the two
detectors at different times. Each driver's appointment selects a smooth
blend of the three speeds about 96 seconds later. Cars brake over 100 m,
keep that speed for 84 m and accelerate over 126 m. A small red lamp
brightens as each car brakes. The slowdown adds up to 14.5 seconds to the
trip to the portal. Those distances, the transition times and each driver's
delay are estimates. Easing into and out of the observed window raises the
simulated mean speeds slightly. The same clock runs with weather off.

Run `blood test --engine native --release --guard -k 'Airport Connector'`
and `./projector --weather-proof 1707149569500 4474 1456`. The
[checks](../src/connectorflowtests.blood) sample every ramp reservation at
10 Hz through braking and recovery. The smallest gap exceeded 16.7 m
between centers. Within the 150 m before the merge the example frame has
five cars in place of two at the ordinary pace. This is one simulated
instant within the quarter. All five comparison dates kept their original
traffic.

## Checks and next steps

<details>
<summary>Replays, lane checks and rendering cost</summary>

For [the February checks](../src/beltfasttests.blood), run
`blood test --engine native --release --guard -k 'Beltway FAST'` and
`./projector --weather-proof 1707153494900 3757 2132` with the
[weather archive](VEGASWEATHER.md). Use `--view-proof` for ordinary sky.
A 10 Hz check across the quarter retained all 322 modeled crossings.
For the middle twelve minutes the number of car observations within
65 m of the pin increased by a factor of 1.40. The smallest sampled
same-lane center gap was 32.5 m. Two 720-frame runs with the camera
still and moving took 0.11–0.20 ms per frame for the active beltway
layer on one Mac. The five dry dates kept their original pixels.

Run `blood test --release --guard -k 'Beltway'` without local maps. With a registered [valley survey](VALLEYROADS.md#prepare-and-check), use `./projector --valley-check` to compare the three Town Square frames. For a closer look, use camera (3555, 1945) at Unix milliseconds `1798556400000` for the weekday morning peak and `1798610400000` for late evening.

Local Apple silicon checks with Blood 0.0.22 sampled each path every 0.125 m at all four camera alignments. All 548,377 visible centre positions touched the corresponding carriageway. Among 115,651 distinct lane and sample pairs, no paint footprint reached a surveyed upper crossing or a roof. The largest deviation from the chosen offset of the mapped line was 0.50 source sample. A sweep at 20 ms intervals of both outer streams and their ramp choices found a minimum separation of 15.7 m between neighbouring reservations.

Of 36 fixed images compared with the previous build, only Town Square changed. All 23,851 changed pixels were in cells touched by the measured footprint. The 12 v1 valley images were byte-identical. Both cache versions passed 120 independent terrain comparisons and 121 forced redraws. In a weekday morning replay of 2,016 frames after warm-up, mean CPU time for this layer was 136 µs at Town Square and 184 µs at camera (3560, 2050). Host load affects timings.

The I-15 ramps need their own directional observations and reservations on the existing I-15 streams. Recheck the road and bridge samples before enabling this layer on a changed survey.

</details>
