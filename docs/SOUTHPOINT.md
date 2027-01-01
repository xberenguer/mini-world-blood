# South Point

[Watch the breakfast arrival and departure](DAYLIFE.md#breakfast-at-south-point)
at camera `6429 4735`. At UTC ms `1798470694000` the car enters the
north aisle. Its driver and companion share bay 2, walk to the doors and
leave the vehicle in the stall until they return. The departure clip
starts at `1798473630000`. The visit is simulated using the restaurant's
published hours.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798425312360,6400,4736"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/showroom.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/showroom.gif?v=75324cd" alt="A car turns off the driveway into a parking space by the illuminated South Point showroom." width="680"></picture></a>

[Watch a car park](https://xberenguer.github.io/mini-world-blood/#view=1798425312360,6400,4736) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/showroom-view.webp?v=75324cd) · Dec 27, 2026 · 6:35 PM

The hotel wings meet just left of center. Watch the marked car turn into the north lot. [See two basketball crowds overlap](https://xberenguer.github.io/mini-world-blood/#view=1798494120000,6428,4736) or [catch the car backing out](https://xberenguer.github.io/mini-world-blood/#view=1798494700000,6428,4736).

[Airport shuttle](#east-valet-and-the-airport-shuttle) · [Hotel after dark](#geometry-and-light) · [Event dates](#dated-visits) · [Parking and pedestrians](#getting-to-the-doors)

## East valet and the airport shuttle

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798427703120,6428,4736"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/valet-shuttle.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/valet-shuttle.gif?v=75324cd" alt="The white and blue airport shuttle leaves the covered entrance and follows the curve to the right." width="720"></picture></a>

[Follow the shuttle](https://xberenguer.github.io/mini-world-blood/#view=1798427703120,6428,4736) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/valet-shuttle-view.webp?v=75324cd) · Dec 27, 2026 · 7:15 PM

Watch for the white and blue shuttle under the canopy. It follows the bend away from the hotel before it reaches the [Route 117 bus lane](RTC117.md). [Start 90 seconds earlier](https://xberenguer.github.io/mini-world-blood/#view=1798427610000,6428,4736) to see it arrive and wait.

<details>
<summary>Shuttle timetable and modeled movements</summary>

The [hotel timetable](https://southpointcasino.com/hotel/airport-shuttle) lists thirteen daily departures from the east valet. The simulation uses the hotel departure column from December 27, 2026 through January 10, 2027. The next departure after 7:15 PM is 8:45 PM. The timetable does not confirm whether any particular trip ran.

The approach takes an estimated 34 seconds and uses two ordinary car slots. Rewinding keeps the same booking. The model suppresses those two cars, holds the shuttle until departure and keeps airport pickups separate from the public bus.

</details>

## Geometry and light

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798456851400,6400,4736"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/quiet-rooms.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/quiet-rooms.gif?v=75324cd" alt="Warm windows change on individual floors of the three South Point hotel wings." width="720"></picture></a>

[Watch the hotel windows](https://xberenguer.github.io/mini-world-blood/#view=1798456851400,6400,4736) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/quiet-rooms-view.webp?v=75324cd) · Dec 28, 2026 · 3:20 AM

Pick a floor and follow the windows. Look west of the arena for the [freeway sign](pointdisplay.md) and above the crown for the [flag](pointflag.md). Compare the [hotel lighting](pointlights.md) with the [June shadow over the pool](pointshade.md).

<details>
<summary>Building outlines, dimensions and sightlines</summary>

The [plan](../src/southpointplan.blood) uses metres from 36.0117° N,
115.1761° W, rotated 2.15° toward the local grid. The
[hotel](https://www.openstreetmap.org/way/747285316), [tower part](https://www.openstreetmap.org/way/747285317),
[casino](https://www.openstreetmap.org/way/472813789), [event halls](https://www.openstreetmap.org/way/472813790)
and [garage](https://www.openstreetmap.org/way/747285323) have separate
outlines. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the
December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html).

* The tower part lists 11 levels, while [the resort](https://southpointcasino.com/press-releases/signs-point-to-south-strip-for-booming-business-south-point-hotel-casino-opens-830-new-guestrooms)
  describes a 25-story final tower. The [roofs](../src/southpointroofs.blood)
  use measured elevations. [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  supplied about 5.28 million returns within 303 m of the centre from
  the [2022 Clark County survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf).
  Returns date to July 26–27 UTC. A local ground plane fitted to
  553,761 class 2 points after clipping at 30 cm had 0.17 m RMS residual.
  Roof samples exclude noise classes 7 and 18.
* The wings rise about 73–74 m, with a central step at 81 m and a crown
  around 88–89 m. The west hall roofs measure about 17 m and 22 m.
  The garage deck sits near 23.5 m, the casino around 21–23 m and the
  valet canopy around 12–16 m. Heights are relative to the local plane.
* [USDA NAIP, May 16, 2024](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_se_11_060_20240516)
  informed the roof joints, stall spacing and free-form pool outline.
  The [pool](https://southpointcasino.com/hotel/pool) was listed closed
  for the season on December 27, 2026. The courtyard has quiet water
  and no bathers. A [2009 night photograph](https://commons.wikimedia.org/wiki/File:South_Point_Hotel_-_panoramio.jpg)
  informed the warm lighting. Surface colors, window patterns, fixtures
  and rate of room turnover are procedural approximations.

</details>

## Dated visits

The [calendar](../src/southpointevents.blood) follows Las Vegas civil
time. These examples are Pacific standard time, UTC−8. Timestamps are
Unix milliseconds. All vehicles and people are simulated.

| Local time | Timestamp | What to look for |
| --- | ---: | --- |
| [Dec 27, 2026 at 11:42](https://xberenguer.github.io/mini-world-blood/#view=1798400520000,6428,4736) | 1798400520000 | Ordinary resort traffic |
| [Dec 27 at 18:35](https://xberenguer.github.io/mini-world-blood/#view=1798425300000,6428,4736) | 1798425300000 | Arrival for the evening showroom |
| [Dec 28 at 11:35](https://xberenguer.github.io/mini-world-blood/#view=1798486500000,6428,4736) | 1798486500000 | A car enters the north lot, parks and a pair walks in |
| [Dec 28 at 13:42](https://xberenguer.github.io/mini-world-blood/#view=1798494120000,6428,4736) | 1798494120000 | Two basketball audiences overlap |
| [Dec 28 at 13:51:40](https://xberenguer.github.io/mini-world-blood/#view=1798494700000,6428,4736) | 1798494700000 | The first car backs out and leaves north |
| [Dec 29 at 22:10](https://xberenguer.github.io/mini-world-blood/#view=1798611000000,6428,4736) | 1798611000000 | The last basketball crowd leaves |
| [Jan 12, 2027 at 07:00](https://xberenguer.github.io/mini-world-blood/#view=1799766000000,6428,4736) | 1799766000000 | Main arena doors open |
| [Jan 12 at 18:35](https://xberenguer.github.io/mini-world-blood/#view=1799807700000,6428,4736) | 1799807700000 | Showroom arrivals overlap equestrian departures |
| [Jan 17 at 08:00](https://xberenguer.github.io/mini-world-blood/#view=1800201600000,6428,4736) | 1800201600000 | No morning circuit |

<details>
<summary>Game schedules, venue capacities and arrival estimates</summary>

* The [main arena](https://southpointarena.com/arena) holds 4,600 people
  around a 250 × 125 ft floor. [Sport Tours International](https://www.sporttours.net/mw-d3-basketball)
  lists 13 D3 Hoops Classic games. December 28 has four tips from noon,
  December 29 six from 10:00 and December 30 three from 14:00, all two
  hours apart. [South Point](https://new.southpointarena.com/events/hoops-classic)
  lists the end of each block at 20:30, 22:00 and 20:00 respectively.
  Each game creates a separate arrival wave peaking 18 minutes before
  tipoff. Earlier exits peak 105 minutes after tipoff. Final exits peak
  ten minutes after the published block. These lags are estimates.
* The [Silver Dollar Circuit](https://new.southpointarena.com/events/silver-dollar-circuit)
  runs January 12–16, 2027. The venue lists Tuesday doors at 07:00
  and hours of 08:00–19:00 for the main arena. The [organizer](https://www.anequineproduction.com/silver-dollar-circuit)
  and [2027 showbill](https://www.anequineproduction.com/s/2027-Silver-Dollar-Circuit-127.pdf)
  give 08:00 starts all five days, a Saturday driving warmup at 07:30
  and activity in the [Priefert rings](https://southpointarena.com/priefert-pavilion)
  at 10:00 on Tuesday, Wednesday and Friday and 09:00 on Thursday.
  Later finish times depend on the class order. The model spreads
  those departures around 17:00 over a five-hour interval.
* The [400-seat showroom](https://southpointcasino.com/entertainment/showroom/)
  contributes a smaller 19:00 audience on December 26–27, 2026 and
  January 8–10, 12–17, 19–24, 26–27 and 29–30, 2027. The
  [ticket listing](https://www.ticketmaster.com/the-swinging-bronx-wanderers-christmas-las-vegas-nevada-12-27-2026/event/17006528059151F7)
  confirms December 27 at 19:00. The model allows 90 minutes per show.
  None of these dates repeat automatically.

</details>

## Special doors and late arrivals

For the December 31 matinee and evening programs, see [New Year's Eve](#new-years-eve-2026). [Mecum](https://www.mecum.com/auctions/lv-motorcycles-2027/) gates open at 8 AM from February 3 through 6. The [arena ticket](https://www.ticketmaster.com/tuff-hedeman-bull-riding-las-vegas-nevada-03-13-2027/event/17006590D2F1D3A7) gives March 13 doors and a 7 PM start. The arrival peak is estimated. No fixed auction or arena release is assumed.

The [showroom](https://southpointcasino.com/entertainment/showroom) and [individual tickets](https://www.ticketmaster.com/south-point-showroom-at-south-point-tickets-las-vegas/venue/189411) add selected 7 PM dates through April 1. Separate 10 PM starts have an approach only. The busier of two overlapping arrival waves sets the peak. March 17 and 18 remain open questions because published times disagree.

### Waiting for Route 117 before the showroom doors

On Tuesday, March 16, 2027, look just above the hotel drive at pan
`6400 4736`. Follow the blue-grey car into the north row. Two people
walk from the car, stop near (1287, 759) as the blue coach turns and
cross behind it toward the hotel. The same car stays through the later
arrival peak. These are local replay targets pending frame review.

| Pacific daylight time | Replay (Unix ms, pan x, pan y) | Look for |
| --- | --- | --- |
| 17:56:22 | `1805244982000 6400 4736` | Before the car enters |
| 17:56:46 | `1805245006000 6400 4736` | Turning into the row near (1284, 744) |
| 17:57:31.900 | `1805245051900 6400 4736` | Pair waiting, coach across their path |
| 17:58:00 | `1805245080000 6400 4736` | Pair at the second crossing, coach at the stop |
| 17:58:38 | `1805245118000 6400 4736` | Walk over, car parked |
| 20:42:10 | `1805254930000 6400 4736` | Backing out at the estimated departure |
| 20:42:40 | `1805254960000 6400 4736` | Car clear of the aisle |
| March 17 at 17:57:31.900 | `1805331451900 6400 4736` | Same weekday coach, no showroom pair |

The December 28, 2026 review recorded ForJoury at 19:00 PDT on March 16
in both the [resort calendar](https://southpointcasino.com/entertainment/showroom)
and the [individual listing](https://www.ticketmaster.com/forjoury-tribute-to-foreigner-journey-las-vegas-nevada-03-16-2027/event/1700658AA21FF8BD).
The latter gives 18:00 doors. The [March 17](https://www.ticketmaster.com/forjoury-tribute-to-foreigner-journey-las-vegas-nevada-03-17-2027/event/1700658AA221F8C1)
and [March 18](https://www.ticketmaster.com/forjoury-tribute-to-foreigner-journey-las-vegas-nevada-03-18-2027/event/1700658AA223F8C3)
tickets give 19:07 doors and 20:07 starts against the resort's 19:00
start. Both dates stay out pending agreement. No annual repeat.

[RTC's weekday schedule](RTC117.md#schedule) independently places Route
117 at the hotel at 17:58. Neither schedule confirms an actual trip,
attendance or any connection between the operator and the event. The
[parking model](../src/southpointdrive.blood) allows 217 seconds before
doors for one existing showroom visit. The stall, pair, 18:35 general
arrival peak, 20:42 departure and all movement are estimates. The
[walk](../src/southpointwalk.blood) uses the first marked crossing
on the north approach described below. A conflicting coach shifts
nine seconds of walking time to a stop there, including braking and
starting again. With no registered bus route they walk straight through.
The indoor performance and attendance remain outside the scene.

### Walking to the showroom in March 2027

[Watch the turn](https://xberenguer.github.io/mini-world-blood/#view=1805849806000,6400,4736) at 5:56:46 PM on March 23.
Follow the pair from the north row to the first crossing.
[They wait](https://xberenguer.github.io/mini-world-blood/#view=1805849851900,6400,4736) for the 5:58 PM [Route 117](RTC117.md)
coach, then [walk on](https://xberenguer.github.io/mini-world-blood/#view=1805849880000,6400,4736). At the
[same time on Saturday](https://xberenguer.github.io/mini-world-blood/#view=1806195451900,6400,4736) there is no conflicting
coach. On [Monday, March 29](https://xberenguer.github.io/mini-world-blood/#view=1806368251900,6400,4736) the bus runs without this pair.

#### Other March 2027 showroom arrivals

The [South Point Showroom calendar](https://southpointcasino.com/entertainment/showroom/)
and the individual tickets below agree on the room and 19:00 start
(checked December 28, 2026 in Las Vegas). Each ticket also lists 18:00
doors. The first two runs use PST, the others PDT.

| Showroom listing | March tickets by local date |
| --- | --- |
| The Bronx Wanderers | [5](https://www.ticketmaster.com/the-bronx-wanderers-las-vegas-nevada-03-05-2027/event/17006589B03E19F4), [6](https://www.ticketmaster.com/the-bronx-wanderers-las-vegas-nevada-03-06-2027/event/17006589B0411A04), [7](https://www.ticketmaster.com/the-bronx-wanderers-las-vegas-nevada-03-07-2027/event/17006589B0431A17) |
| Herman's Hermits starring Peter Noone | [9](https://www.ticketmaster.com/hermans-hermits-starring-peter-noone-las-vegas-nevada-03-09-2027/event/1700658A9F18F076), [10](https://www.ticketmaster.com/hermans-hermits-starring-peter-noone-las-vegas-nevada-03-10-2027/event/1700658A9F19F07E), [11](https://www.ticketmaster.com/hermans-hermits-starring-peter-noone-las-vegas-nevada-03-11-2027/event/1700658A9F1CF085) |
| The Fourmers | [23](https://www.ticketmaster.com/the-fourmers-reuniting-vegas-jersey-boys-las-vegas-nevada-03-23-2027/event/1700658AA4C4FDBF), [24](https://www.ticketmaster.com/the-fourmers-reuniting-vegas-jersey-boys-las-vegas-nevada-03-24-2027/event/1700658AA4C7FDCB), [25](https://www.ticketmaster.com/the-fourmers-reuniting-vegas-jersey-boys-las-vegas-nevada-03-25-2027/event/1700658AA4C9FDCE) |
| Neil Diamond Legacy Concert | [26](https://www.ticketmaster.com/neil-diamond-legacy-concert-las-vegas-nevada-03-26-2027/event/1700658AA94A1375), [27](https://www.ticketmaster.com/neil-diamond-legacy-concert-las-vegas-nevada-03-27-2027/event/1700658AA94D139A), [28](https://www.ticketmaster.com/neil-diamond-legacy-concert-las-vegas-nevada-03-28-2027/event/1700658AA95013A8) |
| The Righteous Brothers | [30](https://www.ticketmaster.com/the-righteous-brothers-hall-of-fame-las-vegas-nevada-03-30-2027/event/1700658AAD651D23), [31](https://www.ticketmaster.com/the-righteous-brothers-hall-of-fame-las-vegas-nevada-03-31-2027/event/1700658AAD671D28) |

These dates reuse the March 16 car and walk. The 17:56:23 approach is
an estimate. There is no extra car at 18:35. On March 6, 7, 27 and 28
the [weekend timetable](RTC117.md#schedule) has no 17:58 call, so the
pair keeps walking. The arena and late sets keep their own approaches.
No arrival is attributed to bingo, bowling, classes or race transport.

| Local replay | Unix ms, pan x, pan y | Expected motion |
| --- | --- | --- |
| Mar 9, 17:57:31.900 PST | `1804643851900 6400 4736` | Weekday wait before the clock change |
| Mar 23, 17:56:22 PDT | `1805849782000 6400 4736` | Aisle clear of this car |
| Mar 23, 17:56:46 PDT | `1805849806000 6400 4736` | Turning into the row |
| Mar 23, 17:57:31.900 PDT | `1805849851900 6400 4736` | Same wait two local weeks later |
| Mar 23, 17:58:38 PDT | `1805849918000 6400 4736` | Car parked, walk complete |
| Mar 27, 17:57:31.900 PDT | `1806195451900 6400 4736` | Crossing without the bus pause |
| Mar 29, 17:57:31.900 PDT | `1806368251900 6400 4736` | Weekday service, no showroom car |

This door timing ends March 31. April 1 keeps the previous arrival.
Recheck each dated ticket and the room calendar before release. Hold
any changed or disputed night. The March 17 and 18 conflict above
remains unresolved.

For review, run `blood test --release --guard -k 'South Point March'`,
`blood test --release --guard -k 'South Point ForJoury'`
and the full South Point and Route 117 groups. The
[guards](../src/pointdoorstests.blood) cover the date, approach, bus
clearance, registration fallback, clipping, camera steps and ASCII
rewind. The prepared valley's `--ascii-check` adds four camera stops.
Compare fresh, held and returning frames, including pan `6401 4735`.
For a whole-cell motion crop on a regional test map, use
`--mountain-sequence 1805245044000 6400 4736 201 100 1250 734 120 91`.
Check the frame at index 79 against the corresponding still. No
additional clock, feed or per-frame collection is needed.

## New Year's Eve 2026

The [published resort schedule](https://southpointcasino.com/nye) lists doors at 8 PM in the Grand Ballroom, 9 PM in the Exhibit Hall and 9:30 PM in the Showroom. On January 1 the Grand Ballroom's last set ends at 12:15 AM and its program ends at 12:30 AM. The Exhibit Hall and Showroom sets end at 1 AM and 12:15 AM respectively. The busiest overlapping arrival sets the traffic peak. The model applies bounded entrance and departure weights to existing visitor routes, including the calendar change. The number and precise timing of walkers, drivers and passengers are estimates.

### New Year's at Noon

The [December 31 listing](https://southpointcasino.com/nye), checked
December 28, 2026, gives noon doors and a 13:00 to 14:30 performance.
Look in the north row of the east lot at pan `6400 4736`. A blue-grey
car turns in and a pair walks to the hotel. They cross back before the
car reverses. The [visit](../src/southpointdrive.blood) is simulated.
Its arrival and departure fall ten seconds either side of the existing
12:35 and 14:38 traffic peaks to leave space between walking groups.
It adds no demand, evening ticket or annual repeat.

| Dec 31, 2026 PST | Replay (Unix ms, pan x, pan y) | Look for |
| --- | --- | --- |
| 12:34:49 | `1798749289000 6400 4736` | Before the approach |
| 12:35:13 | `1798749313000 6400 4736` | Turning into the row |
| 12:36:20 | `1798749380000 6400 4736` | Pair on the crossing |
| 13:00:00 | `1798750800000 6400 4736` | Parked near (1283,746) |
| 14:37:06 | `1798756626000 6400 4736` | Pair returning to the row |
| 14:38:19 | `1798756699000 6400 4736` | Backing out |
| 14:38:50 | `1798756730000 6400 4736` | Clear of this car |

Run `blood test --release --guard -k 'South Point noon'` for the
[date, crossing and ASCII checks](../src/pointnoontests.blood).
These local targets still need a prepared valley replay before release.

### One car stays past midnight

[Follow one car](https://xberenguer.github.io/mini-world-blood/#view=1798775423000,6400,4736) into the north row at 7:50 PM.
[Two walkers](https://xberenguer.github.io/mini-world-blood/#view=1798775526000,6400,4736) cross the drive, then the hotel
[hides them](https://xberenguer.github.io/mini-world-blood/#view=1798775533000,6400,4736). Compare the stall just
[before midnight](https://xberenguer.github.io/mini-world-blood/#view=1798790399000,6400,4736) and
[at midnight](https://xberenguer.github.io/mini-world-blood/#view=1798790400000,6400,4736).
The pair [returns](https://xberenguer.github.io/mini-world-blood/#view=1798792710500,6400,4736) before the car
[backs out](https://xberenguer.github.io/mini-world-blood/#view=1798792809000,6400,4736) and [clears the aisle](https://xberenguer.github.io/mini-world-blood/#view=1798792840000,6400,4736).

At pan `6400 4736`, follow a red-brown car into the second of the three
modeled spaces on the north aisle. The pair walks toward the hotel. On
January 1 they cross the same lanes in reverse, return to the car and
back out. The [resort schedule](https://southpointcasino.com/nye)
anchors this visit to the Grand Ballroom's 8 PM doors on December 31,
2026 and 12:30 AM finish on January 1, 2027. These are scheduled times.
The car, stall and people are simulated. No actual trip is known.

| Pacific standard time | Replay (Unix ms, pan x, pan y) | Look for |
| --- | --- | --- |
| Dec 31 19:49:59 | `1798775399000 6400 4736` | Empty stall |
| Dec 31 19:50:23 | `1798775423000 6400 4736` | Turning into the row near (1291,744) |
| Dec 31 19:51:30 | `1798775490000 6400 4736` | Pair on the first crossing near (1292,762) |
| Dec 31 19:52:06 | `1798775526000 6400 4736` | On the open approach near (1283,781) |
| Dec 31 19:52:13 | `1798775533000 6400 4736` | The building hides the pair |
| Dec 31 23:59:59 | `1798790399000 6400 4736` | Parked near (1294,743) |
| Jan 1 00:00:00 | `1798790400000 6400 4736` | Same car, same stall |
| Jan 1 00:38:24 | `1798792704000 6400 4736` | Pair still behind the hotel |
| Jan 1 00:38:30.5 | `1798792710500 6400 4736` | Back in view on the marked walk |
| Jan 1 00:39:06 | `1798792746000 6400 4736` | Crossing back toward the row |
| Jan 1 00:40:09 | `1798792809000 6400 4736` | Car backing out near (1293,747) |
| Jan 1 00:40:29 | `1798792829000 6400 4736` | Heading north near (1273,734) |
| Jan 1 00:40:40 | `1798792840000 6400 4736` | Aisle clear of this car |

The [parking visit](../src/southpointdrive.blood) uses the existing
[estimated peaks](../src/southpointevents.blood) ten minutes before
doors and ten minutes after the finish. It adds no demand or service.
Using the second stall keeps the pair clear of another returning group.
They clear the marked crossings before the [19:53 holiday coach](RTC117.md#schedule)
turns across them. Both sides of midnight refer to one visit on the
selected clock. No annual repeat or saved parking state is needed.

Use the [South Point ballroom tests](../src/pointballroomtests.blood)
for both dates, clearance, camera edges, damage and printable ASCII.
For a whole-cell return sequence on the prepared valley, use
`--mountain-sequence 1798792690000 6400 4736 151 1000 1250 713 65 84`.
Compare frame 14 with the 00:38:24 still, then rewind through midnight.

## Getting to the doors

[Open the South Point camera](https://xberenguer.github.io/mini-world-blood/#view=1798486500000,6428,4736). On the [extended map](VALLEY.md), choose **South Point** or move to (6428, 4736). In a 2560 × 1664 frame the hotel wings meet near (1180, 815). The halls are to the left, with the garage above them. Follow the first marked car from (1230, 725) to (1259, 749).

<details>
<summary>Parking, walking routes and weather</summary>

The operator describes [free parking](https://southpointcasino.com/hotel/casino-parking)
on seven garage levels and in outdoor lots, plus front-door valet.
The [property map](https://southpointcasino.com/wp-content/uploads/sites/1/2022/05/22-XXXXSjmd-Property-Map-Executive-Hosts-Update-1.pdf)
shows the Las Vegas Boulevard and valet entrances and the internal
arena connection. The [drive](../src/southpointdrive.blood) uses the
one-way approach on ways 1030290736, 775419092, 1030290737, 775419093
and 775419094. The car brakes, pauses for 18 seconds under the roof and
pulls away. The [crossing](https://www.openstreetmap.org/way/1364318178)
and ways 1364318181–85 guide [parties](../src/southpointwalk.blood)
between the door and [north](https://www.openstreetmap.org/way/1274236394)
and [south](https://www.openstreetmap.org/way/1274235875) parking.

Three sample stalls on [aisle 775419073](https://www.openstreetmap.org/way/775419073)
follow individual visits on the selected clock, so a jump during a game
finds the correct car already parked. The other visible [stalls](../src/southpointtraffic.blood)
fill and drain gradually. Continuous walkers and valet drivers use the
city motion clock and blend on release. Groups use separate crossing
intervals around the driveway. Wet weather discourages exposed parking
and raises curbside demand. Visitor counts, space choices, weather
responses and dwell times are estimates. No live attendance or vehicle
records enter the renderer. The [Route 117 coach](RTC117.md) calls
on the hotel drive and shares these crossings.

</details>

## Registration and checks

<details>
<summary>Coordinate checks, render comparisons and further work</summary>

The [builder](../src/southpointbuild.blood) reads seven small day
patches after the valley file passes its ordinary size and checksum
checks. A missing or unrecognized survey keeps its normal appearance.
The [shared cell guard](VALLEYSITES.md) clips ground shading to complete
characters inside the projected structures and courtyard. The native
[foreground](../src/southpoint.blood) clips each moving tap against
roofs and walls and records damage once per touched façade character.
Neither valley format changes. All data, imagery and rendered frames
remain local.

Run `blood test --release -k "South Point"` and, with local inputs,
`./projector --valley-check`. See [calendar and motion tests](../src/southpointtests.blood)
and [renderer checks](../src/southpointrenderchecks.blood).

Local macOS results with Blood 0.0.22 and the December 26 survey follow.

* 701 native tests passed with two Linux-only skips. The portable check
  passed 679 tests, both 56-frame window simulations and all four
  original show and New Year references.
* The original v1, revised v1 and v2 surveys each passed 120 independent
  terrain comparisons and 121 full redraws. Before-and-after differences
  were identical across all three maps at all 140 alignments of the
  2 × 2 source samples with the 5 × 7 character grid.
* Only three of 53 standard captures changed. The noon, sunset and night
  South Point pictures changed 46,599, 46,587 and 46,511 pixels respectively.
  Every change in these pictures and the 420 alignment pairs lay inside
  a projected structure, the courtyard, the mapped surface lots or within
  four metres of the walking and valet lines, including projected height
  and antialiasing. Light batching preserved all 29 comparison crops.
* Warm frames matched full redraws for 1,247 frames across 29 cameras
  and 882 additional frames during acceleration, reversal and release.
  On one Apple silicon Mac the isolated site took about 17 ms to prepare.
  Median times over five runs of 250 calls were 0.216 ms at noon,
  0.229 ms at night, 0.224 ms during a parking arrival and 0.232 ms
  during a motion blend. These exclude window presentation and upload.

Next steps include verifying later showroom listings, checking subsequent
pool reopening notices and extending the bus route along the boulevard.

</details>

[Parking, worker shifts and overnight café trips](RESORTPARKING.md) include replay times and the limits of the published counts.
