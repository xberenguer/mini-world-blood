# The Llama Lot on East Fremont

A fan of violet light sweeps the lot above a line of amber lamps.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798430560000,-1540,-3212"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/llama-lot.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/llama-lot.gif?v=vegas1" alt="Stage lights change color over the crowd between Fremont Street and Ogden Avenue." width="660"></picture></a>

[Open the evening set](https://xberenguer.github.io/mini-world-blood/#view=1798430560000,-1540,-3212) · December 27, 2026 just after 8 p.m. The stage is silent.

Choose Downtown and Fremont Street. The lot is to the right of the canopy, between Fremont Street and Ogden Avenue. In a fixed view at `north_pan(-1540,-3212)` the main stage sits near pixel (1888,637). Look for warm vendor lamps along the lower edge, a changing fan of light from the upper edge and queues on three nearby streets. The scene is silent.

## When to look

All dates and hours below are Las Vegas local time.

- The [city notice](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/43379b1) and [closure map](https://content.govdelivery.com/attachments/fancy_images/NVLASVEGAS/2026/11/14773524/7266979/jackpotfestivals_crop.png) identify a restriction from Saturday, December 26, 2026 at 04:00 until Monday, December 28 at 15:00. Four temporary barricades mark the ends of the affected Fremont and 10th Street sections. The through traffic simulated on the west end of Fremont does not traverse these blocks.
- The [festival FAQ](https://jackpotfestlv.com/frequently-asked-questions/) places the event at 900 E Fremont Street. Early entry is at 16:30. The public program runs from 17:00 to 01:00 on both nights. The [published timetable](https://jackpotfestlv.com/lineup/) and [dated schedule image](https://jackpotfestlv.com/wp-content/uploads/2026/12/download-10-819x1024.jpg) give the individual start and end times. The indoor room is represented by a small change of light at the entrance. The model leaves its roof intact.
- On Sunday evening, 17:22 is a continuous outdoor handover. At 23:40 the main stage is between sets. It restarts at 23:45 and closes at 01:00 Monday. Try the scene just before and after each transition. No annual recurrence is assumed.

The [venue and access plan](https://edmidentity.com/2026/12/23/jackpot-festival-2026-set-times/) places the main stage on the Ogden side of the lot and the secondary room in the Western Hotel. The pickup streets are Carson between 7th and 8th, Stewart between 8th and 9th, and South 11th from Fremont toward Carson. These locations are distinct from the [New Year restrictions](NEWYEAR.md) several blocks west.

## Registration and assumptions

The [lot boundary](https://www.openstreetmap.org/way/255442885) comes from the December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the ODbL. It measures about 92–94 m across and 121–123 m deep in the project's local calibration. A bilinear patch follows the taper. The [registration check](../src/festival.blood) samples both exposures at 18 points on the site, adjacent buildings and all three approaches. If the colours change the overlay stays off until the location is reviewed. Both [northern map versions](NORTH.md) use the same underlying colours.

The simulated [pedestrian legs](../src/festivalwalk.blood) follow visible sections of [the north sidewalk](https://www.openstreetmap.org/way/1487275066), [the entry](https://www.openstreetmap.org/way/1417593821) and [the hotel side](https://www.openstreetmap.org/way/1417593780). The [curbs](../src/festivalrides.blood) are registered to [Carson](https://www.openstreetmap.org/way/651364958), [Stewart](https://www.openstreetmap.org/way/1364237990) and [11th Street](https://www.openstreetmap.org/way/1429421617). Their stopping lanes are estimated. The model samples short sections and fades at the ends. It does not route a particular visitor all the way to a car.

Setup and removal take four simulated hours each. Entry, floor activity, queue pressure, the break between arrivals and departures, all motion and all lighting cues are illustrative. The floor symbols represent density. They cannot establish attendance. At most six vehicles wait at each curb. A vehicle slows from 4.8 m/s or less, stops 10.9 m behind the next stop position, opens a passenger door and waits before leaving. A rider appears beside a stationary car. The three curb cycles run independently. Direction is chosen once per arrival or walking party. Releasing a held clock key blends the moving detail over the usual half second while the selected date controls the published program.

## Verification

Run `blood test --release --guard -k 'East Fremont'` without a map. The checks cover all sixteen intervals, both midnights, entry and clearance, the 41 × 41 registration grid, crop boundaries, per-glyph restoration and clock release. Queue sampling every 100 ms verifies spacing, speed, colour continuity and passenger service on all 18 stops.

Run `./projector --north-check` with [prepared local plates](NORTH.md). This includes 139 full redraw comparisons, with additional cuts through opening, set changes, teardown and rewind on both camera parities. A separate local replay used 16 camera crops at 32 instants and 372 more held, released and reset frames. It compared each warm image with a fresh projection and checked that every changed pixel in the event area reached the desktop damage maps.

A local survey sampled each pedestrian path at 1,001 positions with lateral and head offsets. The visible sections cleared the projected roofs. Recheck this after a new map bake. Before extending the pickup routes, verify where through traffic and turning movements interact with each stop. Future events need their own dated sources and access plans.
