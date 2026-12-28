# South Point

Choose **South Point** on the [extended map](VALLEY.md) or pan to
(6428, 4736). In a 2560 × 1664 frame the three hotel wings meet near
(1180, 815). The event halls lie to the left, with the garage above
them. Look right of the casino for arriving parties, the two surface
lots and the driveway. Follow the first marked car from about
(1230, 725) to (1259, 749) as it turns into the row.

Look west of the arena for the [freeway sign](pointdisplay.md) and above the crown for the [flag](pointflag.md). The [hotel lighting](pointlights.md) follows the piers after dark. In June the [morning shadow](pointshade.md) falls over the pool and retreats toward the building by noon.

## Dated visits

The [calendar](../src/southpointevents.blood) follows Las Vegas civil
time. These examples are Pacific standard time, UTC−8. Timestamps are
Unix milliseconds. All vehicles and people are simulated.

| Local time | Timestamp | What to look for |
| --- | ---: | --- |
| Dec 27, 2026 at 11:42 | 1798400520000 | Ordinary resort traffic |
| Dec 27 at 18:35 | 1798425300000 | Arrival for the evening showroom |
| Dec 28 at 11:35 | 1798486500000 | A car enters the north lot, parks and a pair walks in |
| Dec 28 at 13:42 | 1798494120000 | Two basketball audiences overlap |
| Dec 28 at 13:51:40 | 1798494700000 | The first car backs out and leaves north |
| Dec 29 at 22:10 | 1798611000000 | The last basketball crowd leaves |
| Jan 12, 2027 at 07:00 | 1799766000000 | Main arena doors open |
| Jan 12 at 18:35 | 1799807700000 | Showroom arrivals overlap equestrian departures |
| Jan 17 at 08:00 | 1800201600000 | No morning circuit |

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

## Special doors and late arrivals

The [New Year's at Noon listing](https://southpointcasino.com/nye) supplies a midday event on December 31, 2026. Doors open at noon for a 1 PM show. [Mecum](https://www.mecum.com/auctions/lv-motorcycles-2027/) gates open at 8 AM from February 3 through 6. The [arena ticket](https://www.ticketmaster.com/tuff-hedeman-bull-riding-las-vegas-nevada-03-13-2027/event/17006590D2F1D3A7) gives March 13 doors and a 7 PM start. The arrival peak is estimated. No fixed auction or arena release is assumed.

The [showroom](https://southpointcasino.com/entertainment/showroom) and [individual tickets](https://www.ticketmaster.com/south-point-showroom-at-south-point-tickets-las-vegas/venue/189411) add selected 7 PM dates through April 1. Separate 10 PM starts have an approach only. The busier of two overlapping arrival waves sets the peak. March 17 and 18 remain open questions because published times disagree.

## Getting to the doors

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

## East valet and the airport shuttle

The [hotel timetable](https://southpointcasino.com/hotel/airport-shuttle) identifies the east valet, a white and blue shuttle and thirteen daily departures. The model uses the hotel departure column for December 27, 2026 through January 10, 2027. Airport pickup times and the [public Route 117 bus](RTC117.md) stay separate. The timetable describes scheduled service. It cannot verify operation on a particular day.

At (6428, 4736) watch the driveway east of the hotel. For the 19:15 departure on December 27, start at 19:13:30 Pacific (1798427610000 UTC ms). The shuttle uses two ordinary arrival slots. The estimated 34-second approach leads under the canopy, where the model waits until the published departure. The vehicle emerges along the bend and leaves before the public bus lane. The next hotel departure is at 20:45. Rewinding keeps the same booking and suppresses the ordinary cars in those two slots.

## Geometry and light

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

## Registration and checks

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

## New Year's Eve 2026

The [published resort schedule](https://southpointcasino.com/nye) lists doors at 8 PM in the Grand Ballroom, 9 PM in the Exhibit Hall and 9:30 PM in the Showroom. The final sets end at 12:30 AM, 1 AM and 12:15 AM respectively on January 1. The model applies bounded entrance and departure weights to existing visitor routes, including the calendar change. The number and precise timing of walkers, drivers and passengers are estimates.
