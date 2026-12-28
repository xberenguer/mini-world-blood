# The Flamingo bus on East Tropicana

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797291930500,1620,470"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bridge202.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bridge202.gif?v=75324cd" alt="Two buses leave opposite lights at Koval and pass each other on East Tropicana." width="720"></picture></a>

[Watch two Route 202 coaches meet](https://xberenguer.github.io/mini-world-blood/#view=1797291930500,1620,470) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/bridge202-view.webp?v=75324cd) · Dec 14, 2026 · 3:45:30.5 PM

At **15:45:30 PST on December 14, 2026**, look both ways at Koval Lane
near OYO. Two Route 202 coaches wait across the intersection from one
another. They move off together, stop on opposite sides of Koval and
continue in different directions. The eastbound coach picks up a rider.

<details>
<summary>Camera and crop for the crossing</summary>

Use display pan **(1620, 470)** on the public survey. At 2560 × 1664,
the two coaches start near (1267, 856) and (1290, 814). A crop of
150 × 105 at (1210, 783) keeps whole ASCII cells around the crossing.
Start at 1797291930500 and advance 400 ms per frame for 50 frames.
A second 100 × 77 crop at (1315, 755) shows the eastbound pickup.

</details>

| Unix milliseconds | Simulated detail |
| ---: | --- |
| 1797291930500 | Both brake lights on, doors closed |
| 1797291935000 | First movement after the shared signal turns green |
| 1797291948000 | Coaches passing in opposite directions |
| 1797291975726 | Westbound doors open beyond Koval |
| 1797291988145 | A rider approaches the open eastbound door |
| 1797292060000 | Eastbound beyond the stop, approaching Paradise |
| 1797242736000 | Earlier example in darkness at the eastbound stop |

[Watch the eastbound pickup](https://xberenguer.github.io/mini-world-blood/#view=1797291988145,1620,470) or [see the stop after dark](https://xberenguer.github.io/mini-world-blood/#view=1797242736000,1620,470).

## What RTC published

[RTC's 2026 Formula 1 transit bulletin](https://www.rtcsnv.com/f1transitupdates/)
describes the Flamingo bridge removal detour for the week of December 14
through Friday, December 18. Both directions use Las Vegas Boulevard and
Tropicana Avenue. Eastbound continues by University Center, Harmon and
Paradise. Westbound reaches Tropicana from Paradise. Only the shared
Tropicana stretch is drawn here. The work at Flamingo and Koval is
farther north. It does not close this intersection.

RTC's [static GTFS](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/)
edition `August 2026_20261103` includes the temporary route in its calendar
and stop times. The [download](https://developer.rtcsnv.com/transitData/google_transit.zip)
is replaced as schedules change. This edition has SHA-256
`1448e595969c5a9ed834e0df434f9fd4f1e2b542edc15deec3f81d7b286afc5f`.

* Apply calendar exceptions before selecting the 202 trips. Service 2003 on
  Sunday, December 13 and service 2001 on December 14–18 have identical
  times here. Shapes 15172–15174 run east and 15177 runs west. Regular
  patterns resume with Saturday service.
* Group consecutive trips by equal spacing and equal intervals between
  the retained stops. The [clock](../src/rtc202bridge.blood) keeps 21 eastbound
  and 24 westbound bands. Each service day has 82 eastbound and 80 westbound
  trips, with 404 local stop estimates. No feed is needed at runtime.
* Show only the five local dates in the bulletin, from December 14 at 00:00
  until December 19 at 00:00 PST. This includes Sunday's overnight trips
  and omits Friday trips after local midnight. There is no extra cutoff
  taken from a road reopening time. These are schedule dates, with no
  claim about the exact hour of an observed diversion.
* All five retained calls have equal arrival and departure seconds with
  [timepoint 0](https://gtfs.org/documentation/schedule/reference/#stop_timestxt).
  These are estimates. The simulation uses those seconds as target
  departures. Gate delays carry forward to later stops.

## Where to look

Distances are metres along the existing [directional road axes](../src/southroadmap.blood).
Project each RTC platform onto the corresponding axis, then place the
coach centre four metres behind the front door.

| Direction | RTC stop on Tropicana | Coach centre in metres |
| --- | --- | ---: |
| East | Before Duke Ellington | 516, timing only |
| East | After Koval | 942 |
| West | After Paradise | 2771 |
| West | Before Koval | 3346 |
| West | After Koval | 4005 |

The Duke Ellington platform falls inside the protected centre. The
eastbound image fades in beyond 580 m and leaves by 1800 m before
the Paradise turn pockets. Westbound covers 2691–4074 m.

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the
[Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
at timestamp 1798320081. The mapped [eastbound](https://www.openstreetmap.org/way/190828093)
and [westbound](https://www.openstreetmap.org/way/1020774914) roadways each
carry four or more lanes here. The simulated coach follows a line
5.8 m right of its axis, 2.85 m outside the nearer displayed traffic
group. This approximation makes no assumption of a reserved bus lane.
Cars and buses share the same signal clock. They do not share individual
queue positions or model lane changes.

The six-second stops, boarding, vehicles and signals are simulated.
The [same motion solver as Route 201](RTC201.md) limits acceleration to
1.2 m/s². If a crossing would extend past the modelled green, the coach
brakes 18 m short of the gate with doors shut, then leaves after the next
green. The signal and motion use the detail clock during a time hold.
The selected calendar date always gates the detour. The [drawing pass](../src/rtc202bridgepaint.blood)
requires the matching survey and sunlight mask. It shares the existing
coach lights, ground clipping, shadows and release transition.

## Checks

<details>
<summary>Detour, motion and survey checks</summary>

The [guarded tests](../src/rtc202bridgetests.blood) compare all retained
stop estimates against independent schedule totals and weighted sums.
They check both ends of the date window, overnight carry, speed and
signal clearance on every profile, opposite travel, a one-pixel pan,
a rewind and the rider's position relative to the doors.

On a local macOS release build the public six-sheet survey passed 321
ASCII frames and 39,115,776 cells. In a separate comparison against the
same scene without this overlay, both ordinary and district maps passed
174 frames each across six camera offsets. Each run had 132 active frames
and 42 unchanged controls. Every one of the 222 visible coach appearances
changed 2–8 glyph cells. Pixels outside the tested coach and rider
neighbourhoods matched the baseline. An independent 0.1 m sweep of the
2.6 m wide track envelope found road coverage and unobstructed ground at
710,370 samples on each survey.

</details>
