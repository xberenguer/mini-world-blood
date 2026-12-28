# Rio event traffic

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798436322000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rio-queue.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rio-queue.gif?v=vegas1" alt="Cars with red tail lights line up near the north exit of the Rio theatre lot while guests return on foot" width="720"></picture></a>

[Open the Rio exit queue](https://xberenguer.github.io/mini-world-blood/#view=1798436322000,0,0) · Watch the row of cars turn toward the upper left, one at a time. The small colored dots below the aisle are walking parties.

[Issue #5](https://github.com/xberenguer/mini-world-blood/issues/5) follows parties from the moment their car reaches the Rio to the moment it clears the exit. Parking, walking and the departure queue share the same booking. A time jump or restart reconstructs the scene from the event start and a slot number. The history sample includes visible walkers without storing identities or introducing another save file.

## Published times

All times are local to Las Vegas. Listings were checked on December 27, 2026.

| Rio event | Dates | Local time |
| --- | --- | --- |
| [Teller & Friends](https://www.riolasvegas.com/shows/teller-friends) at the Penn & Teller Theater | December 25–30, 2026 and January 1–2, 2027 | 8 PM start. See the ticket listings for [December 25](https://www.ticketmaster.com/event/3900647F85D91572), [December 27](https://www.ticketmaster.com/event/3900647F85E3157F) and [January 2](https://www.ticketmaster.com/event/3900654FC3D08748). |
| [VooDoo Lounge New Year's Eve party](https://www.riolasvegas.com/rio-events/voodoo-lounge-new-years-eve-party-2027) | December 31, 2026 into January 1, 2027 | 9 PM to 1 AM for the advertised package. Guests may stay longer. |

These dates do not repeat. A date outside the list adds no event traffic.

## What is simulated

The theatre stay is estimated at 90 minutes. Theatre guests use a sample of 20 spaces in the illustrated north lot. Twelve lounge parties use covered parking near the [Masquerade Tower](https://www.riolasvegas.com/bars-lounges/voodoo-lounge). Cars stay out of sight while inside. The approach and pedestrian paths follow visible pavement, with hidden sections between the lot, doors and lifts. Site references include the [Rio's parking information](https://www.riolasvegas.com/transportation) and [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html).

Arrival spacing, group sizes, lamp levels, routes, occupancy and exit delays are illustrations. Groups of up to four cars yield in sequence on the private drive. No live attendance or parking reports are used. Public-road signals, closures and vehicle counts are unchanged.

## Checks and next steps

Run `blood test --release -k "Rio venue"`. The tests cover all nine dates, a quiet day, midnight carryover, occupied bays, reversing, spacing between cars and walkers, queue release, panning and checkpoint replay. They require no artwork.

Useful replay instants include December 27 at 9:38:42 PM (`1798436322000` ms) and January 1 at 1:08:42 AM (`1798794522000` ms). Both show an exit queue. The first also shows groups walking back to their cars.

Next, verify fresh dates before extending the calendar and check the lot entrances against any updated local map. A later extension could model shared roads when two events overlap.
