# Age of Chivalry at Sunset Park

Two riders meet at the rail and the crowd lifts its colors.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791663305000,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/chivalry.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/chivalry.gif?v=vegas1" alt="Red and blue riders pass each other between two groups of spectators at Sunset Park." width="735"></picture></a>

[Replay the joust](https://xberenguer.github.io/mini-world-blood/#view=1791663305000,6072,365) · October 10, 2026 during the afternoon festival.

Choose **Sunset Park** or use camera `6072 365`. Look just above the
pond, near screen position (1447, 678). Two riders travel along a short
straw lane. The crowd lifts its colors as they meet. They turn at opposite
ends and walk back, while visitors wander past the lower row of tents.
At night the stall entrances and rails turn gold.

## What is scheduled

[Clark County's listing](https://www.clarkcountynv.gov/calendar/parks-and-recreation/100926-ren-fair)
and the [festival box office](https://lvrenfair.com/boxoffice/) give the
2026 public gate hours in Las Vegas. Friday October 9 and Saturday October
10 run from 10 am to 10 pm. Sunday October 11 runs from 10 am to 5 pm.
The box office opens earlier. Only the gate hours drive public visitors.
There is no automatic repeat in other years.

The organizer describes [guild encampments](https://lvrenfair.com/activities2/)
and [mounted performances on the Field of Honor](https://lvrenfair.com/performances2/).
The county lists jousting. The [park guide](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/area_reservations/sunset-park-webpage)
describes open turf and the lake.

## What is illustrated

The [clock](../src/chivalry.blood) stages 20-minute demonstrations
at 11 am, 1 pm and 3 pm, also at 5 pm and 7 pm on the longer days.
These are estimates. So are the setup and teardown windows, tent sizes,
show choreography, crowd and lighting. There is no verified 2026 stall
plan, performance timetable or attendance count behind these details.
The camp darkens between festival days and clears by 6 pm Sunday.
A modeled thunderstorm clears the spectators and riders.

The [scene](../src/chivalryink.blood) places fourteen pavilions and a
71 m ring on an open patch of the registered valley survey around
36.06675 N, 115.11192 W. The placement is illustrative. Nine local
3 by 3 daylight patches have to match before anything appears. Map data
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The selected Pacific clock controls admission. The movement clock
controls the pennants, visitors and horses through a time hold. Each
one-minute performance cycle has an eleven-second pass and a slower
return. Each rider keeps one side of the divider. A rider spans only
a few display samples, so the red and blue cloth is the easiest way to
follow the pair. The [existing games](SUNSET.md) and
[boat races](SUNSET-MODELS.md) keep their own dates and footprints.

## Replays

Use `./projector --view-proof 1791663308500 6072 365` with the prepared
valley or choose the same camera and visit a date in the table.

| UTC | Unix milliseconds | Look for |
| --- | --- | --- |
| 2026-10-09 16:59:00 | 1791565140000 | Tents before public entry |
| 2026-10-10 20:15:05.100 | 1791663305100 | Red and blue approaching |
| 2026-10-10 20:15:08.500 | 1791663308500 | Riders together at the rail |
| 2026-10-10 20:15:36.500 | 1791663336500 | Slower return |
| 2026-10-11 02:15:08.500 | 1791684908500 | Lit stalls during a performance |
| 2026-10-11 03:10:00 | 1791688200000 | Market open and ring quiet |
| 2026-10-12 00:00:00 | 1791763200000 | Sunday gates closed |
| 2026-10-12 01:00:00 | 1791766800000 | Original lawn restored |

Run `blood test --release --guard -k 'Sunset Chivalry'` and
`./projector --ascii-check`. The [tests](../src/chivalrytests.blood)
exercise both opening schedules, time reversal, weather, rider separation,
clipping, upload masks and printable output. The prepared survey check
includes the pass at the rail on a held camera, two half steps and a return.
