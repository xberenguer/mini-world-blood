# I-15 through the illustrated and surveyed city

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.gif?v=vegas1" alt="I-15 traffic passes between the stadium sign and Mandalay Bay." width="285"></picture></a>

Follow one pair of headlights past the signs on the illustrated section of I-15.

The same freeway crosses two NDOT stations. Four original streams start
from linked outward and return bookings. Their 960 and 720 hourly slots
per direction, multiplied by attendance, cannot reproduce freeway totals.
Keep these drivers and add one continuous general through position per
direction between them. No separately dispatched ramp, incident or return.

## Count controls

| Site | Local TRINA sample | 2025 AADT | Tagged lanes S/N | Saturday 16:00 raw S/N | Normalized S/N |
|---|---|---:|---|---|---|
| 0030067, 0.3 mi south of Spring Mountain | May 1-8, 2023 | 214000 | 5/5 | 6096/5828 | 5791/5536 |
| 0030061, 0.4 mi south of Flamingo | Apr 20-27, 2022 | 291000 | 6/7 | 8720/9083 | 8078/8415 |

Use the existing [hourly transcriptions](../src/counters.blood) and
the NDOT station export. Weight Mon-Thu, Friday and weekend profiles by
209, 52 and 104 days. Multiply by AADT times 365 divided by the two-way
raw annual sum (82230295 or 114652802). The extra lane gets the lower
of the two normalized directional volumes per tagged lane, rounded once.
Include even HOV and auxiliary lanes in the divisor. These are modeled
through shares. Actual ramp volumes, lane use, speeds and live demand
are unknown. Do not fill the difference or extrapolate onto signalized
streets with different controls.

## Registration

* Nevada OSM 2026-12-26, OpenStreetMap contributors, ODbL. The cuts
  cross SB/NB ways 27831601/27831518 and 674621856/674621871.
  Across 47 southbound and 50 northbound mainline ways the shared
  node chains are intact. A central through position remains available
  after excluding dedicated HOV, exit-only and merge-only positions.
  Some arrays disagree in length, including four motor-vehicle entries
  for five lanes on 27831601. The central entry explicitly permits travel.
  No unmatched entry supplies a lane.
* The first 3986 m use the original 37-point illustration. Register the
  through path between its existing offsets 1.8 and 5.1, retaining the
  median widening and detector crew clearance. The illustration is
  displaced from survey centres, by as much as 11.81 m at these cuts.
  The new positions are relative to the painted carriageways. Do not
  infer sub-lane survey precision or color individual lanes as measured.
* At a modeled 25 m/s the offset paths meet the station normals at
  88646/88956 and 151468/151886 ms from the north end (SB/NB).
  Both return to nominal time at each cut. Only 0030067 books a trip.
  Meet row 832 at 156800/158363 ms and x 883.753923/899.591772.
  Follow the registered carriageway axis, easing from this contact
  over 26 rows. Continue through row 1536 on the joined survey.
* Slots use absolute hours, including the repeated fall hour. At most
  1,370/h per added direction. The through release keeps at least
  2,102 ms between slots. The two other streams reserve 2,450 ms.
  Following can shorten those intervals after departure. The existing
  incident taper uses the mean retardation of the adjacent streams.
  Lane 5 still drains during overnight work. Keep full travel behind
  deck masks, including lamp and half-step taps.

## Arrival patterns

[Each driver](../src/drivers.blood) has a usual time, direction and
duration away. Linked drivers can miss a day. The middle stream pairs
opposite crossings nine hours apart if both directional counts admit
that driver. Check the [registration and week replay](VEHICLES.md)
before adding demand or making any overlap available to another road.

[Distribute spare time](../src/freewayrelease.blood) in longer waves
and shorter lane groups. Preserve a characteristic time of day and
vary the pattern within it. Never randomize by screen coordinates or
drawing order. At each instant, [follow the preceding admitted driver](../src/freewayfollow.blood)
including vehicles just outside the frame. Free cars can catch up and
pass in an adjacent stream. A driver behind a slower vehicle in the same
stream must give it room. This does not model discretionary lane changes.

At the south edge of the original illustration (y = 832), compare the
same booked trips with the earlier regular spacing. On Dec 29, 2026
at 17:00 Pacific, the southbound schedule has 2,574 crossings in an
hour. Counts in 10 s intervals range from 3 to 11, with 70 intervals
of nine or more. The spacing control has 2,567, ranging from 4 to 10,
with 23 such intervals. Trips can shift across the edges of the hour.
At 02:00 the new schedule has 825, with 211 intervals of two or fewer.
These are simulated bookings in ordinary conditions. Neither the
[Spring Mountain data](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030067.pdf)
nor the [Flamingo data](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030061.pdf)
establish an observed distribution of 10 s gaps. The three streams
still carry only part of the freeway flow.

## One camera at two times of day

Watch the two directions at the southern edge of the illustrated map.
A car can go under the bridge at the upper left. Its booking continues
under the deck and across the center of the frame. The local survey
shows the same 600 × 350 window on Tuesday, December 29, 2026. Each
replay advances 125 ms per frame for 20 seconds. Travel is modeled.

[**5:32:40 p.m. Pacific**](https://xberenguer.github.io/mini-world-blood/#view=1798594360000,504,832)

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798594360000,504,832"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/i15-rush.webp"><img src="gallery/i15-rush.gif" alt="Groups of cars pass each other on I-15 at the evening peak." width="600"></picture></a>

[**2:44:08 a.m. Pacific**](https://xberenguer.github.io/mini-world-blood/#view=1798541048000,504,832)

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798541048000,504,832"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/i15-late.webp"><img src="gallery/i15-late.gif" alt="A small group of vehicles clears the same I-15 crossing followed by a lull." width="600"></picture></a>

The [arrival check](../tools/check_i15_counts.py) compares the same
bookings under two dispatch rules. Here are southbound results at
the map join, measured in 360 ten-second windows per hour.

| Pacific start | Timing | Crossings | Empty windows | Windows with 9 or more |
| --- | --- | ---: | ---: | ---: |
| 2 a.m. | Earlier | 828 | 8 | 0 |
| 2 a.m. | Groups | 825 | 30 | 0 |
| 5 p.m. | Earlier | 2,567 | 0 | 23 |
| 5 p.m. | Groups | 2,574 | 0 | 70 |

A change of a few passages can reflect cars crossing an hour boundary.
Use the full hourly and daily counts below to assess volume separately.
Short gaps here are a simulation result. The hourly counts alone cannot
recover individual headways.

## Replay

Run the focused Blood tests matching `I-15 middle`, `I-15 through`,
`Valley I-15` and `Wide I-15`. For the screenline probe start at
1797724800000 ms, Saturday Dec 19, 2026, 16:00 PST, field 128, pan
(0,0). Sample both ends of each half-second through 17:00. Count a
unique ID and booking crossing each ground normal in the appropriate
direction. Require a body pixel on both adjacent samples.

The following is the historical comparison when the middle stream was
introduced, before the current driver schedules.

| Site | Old SB/NB | With through stream SB/NB | Total | Normalized two-way |
|---|---|---|---:|---:|
| 0030067 | 1366/1438 | 2524/2545 | 5069 | 11327 |
| 0030061 | 1368/1437 | 2528/2545 | 5073 | 16493 |

The same added tickets reach the next cut 62.822 or 62.930 seconds
later. Hour boundaries therefore need not agree. In the earlier full 2026 booking
check the mean increased from 51942 to 93714 per day. Both site
totals remain higher, including every directional booking hour. This
is partial recovery. The counters do not identify origins, destinations or
ramp shares. The city-side fallback without a registered southern route
retains its own old tracks.

## What a traffic counter sees

Run `python3 /path/to/tools/check_i15_counts.py ./projector` in the
prepared desktop map directory to repeat both comparisons. For raw
10-second rows use `--i15-flow --windows 1798592400000 1798538400000`.
The collector checks contiguity and unique timestamps, looks for
short arrival groups at the peak and quiet windows overnight, and
reports each direction without rescaling it to the observed total.

Run `./projector --i15-lines 1760979600000 166` from prepared data and
capture standard error. This is an independent offline count of the
six scheduled streams on an unobstructed freeway. Each ticket contributes
once per crossed line. Compare directions and UTC hour beginnings, with
Pacific dates for survey lookup. Never sum successive cuts as distinct
cars. The replay leaves work, incidents, special events, optical cover
and weather out. It is a test of baseline demand, even where a measured
period had road work.

Use the regular and middle clocks, the lane normal and the leader's
effect on motion near hour changes. For each direction match the
simulated center of the vehicle crossing the normal through the station,
including 0030067 and 0030061. A passage exactly on an hour belongs
to the later bin. The clocks of six drivers at the same counter can
differ substantially from their original booking hours.

NDOT hourly reports for [north of Spring Mountain, 0030074](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030074.pdf)
and [south of Russell, 0031021](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031021.pdf)
share 166 hours from 2025-10-20 10:00 through Oct 27 07:00 PDT.
Use only the six complete days Oct 21–26 for the table below. Count
all mainline traffic at each station separately. The two intermediate
controls above have other survey dates.

| Approach | NDOT passages | Modeled passages | Modeled share |
| --- | ---: | ---: | ---: |
| North of Spring Mountain NB | 923,148 | 272,482 | 29.52% |
| North of Spring Mountain SB | 950,351 | 288,683 | 30.38% |
| South of Russell NB | 651,885 | 272,500 | 41.80% |
| South of Russell SB | 557,736 | 288,647 | 51.75% |

Across all 166 hours the corresponding two-way comparisons are
645,530 / 2,135,890 and 645,504 / 1,388,400. The large difference
between observed totals exposes missing movements. Three continuous
streams per direction cannot represent the changing cross section or
local entries and exits. Avoid one multiplier for the whole freeway.
Check ramp movements at their own station and time before assigning
a trip or substituting a connected route for an existing vehicle.
