# Three turns at Horseman's Park

Set pan `6680 -3328` with the Valley map and matching sunlight data.
The dirt oval near the middle of the view is the outdoor main arena
at 5800 East Flamingo Road. The east gate is at its upper right.
Watch the rider slow into each red barrel, switch the direction of
the turn, then accelerate through the timing line and back to the gate.
Dust follows the hooves on a dry run.

For one evening ride use public whole-cell crop `238 35 36 21`,
104 frames at 300 ms from `1778295000000`. The wider `232 35 48 21`
has room for both illustrated credits. For the slower practice
ride use 128 frames from `1778284800000` with the same step.

| Las Vegas time on Friday, May 8, 2026 | UTC milliseconds | What to watch |
| --- | --- | --- |
| 4 PM | 1778281200000 | Empty dirt arena |
| 5:00:10 PM | 1778284810000 | First practice turn in daylight |
| 7:15 PM | 1778292900000 | Barrels still in place, gate quiet |
| 7:30:08.100 PM | 1778293808100 | First race turn |
| 7:30:14 PM | 1778293814000 | Second turn |
| 7:30:20 PM | 1778293820000 | Third turn |
| 7:50:23.200 PM | 1778295023200 | Sprint back under the lamps |
| 8:10 PM | 1778296200000 | End of this illustrated session |

## Evidence for the date and location

The Nevada Gay Rodeo Association's [4D Jackpot Barrel Race](https://www.ngra.com/barrel-race)
names the main arena. Its [BigHorn Rodeo weekend schedule](https://www.ngra.com/event-schedule)
also lists May 8, 2026, timed practice from 5 to 7 PM and a
7:30 PM start. [Clark County](https://parkslocator.clarkcountynv.gov/Search/ParkDetail?parkId=4)
gives the lighted main arena as 325 by 160 ft. The covered Flamingo
Arena has different dimensions. A separate [venue map](https://patriotevent.com/patriot-las-vegas/horsemans-park/)
shows the outdoor arena south of the barns.

The December 26, 2026 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
survey shows a [perimeter wall](https://www.openstreetmap.org/way/372744606)
south of the [park marker](https://www.openstreetmap.org/node/357553040).
The [USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
in tile `m_3611564_ne_11_060_20240516`, nominally 60 cm per sample,
shows the rounded dirt ring, grooming lines and an opening on the
east. Center near 36.11189, -115.04928 and a long axis about 1.7
degrees north of east are estimates from that image. The dirt and
rail stay visible year-round. Only the selected event brings out
these three barrels, the riders and the modeled evening lighting.

## What the model infers

The [International Gay Rodeo Association's Exhibit P](https://igra.com/resources/exhibits/exhibit_p_barrel_racing_pattern.pdf)
illustrates a right-first cloverleaf. This model uses its 90 ft gap
across the first row, 105 ft from either barrel to the third and
60 ft from the timer to the first row. The exact setup on May 8
was unavailable. The course, timing line and turns are estimates.

The horse follows straight tangents between 2.75 m turns. The
first turn goes one way and the last two go the other. The rider
leans inward and the head leads the saddle. A 29.705 second pass
includes the approach and slowdown. Between the two crossings the
model takes 21.705 seconds. The practice version runs at four fifths
of that pace. These times describe animation, never a rider's score.

The model allows a practice entry every 90 seconds, leaving some
slots empty. The race replay covers the first 30 minutes with a
simulated entry each minute. Its end does not establish when the
competition finished. Allow ten minutes to set up or clear the
barrels. Fading sunlight brings up four illustrative lamps. Rain
darkens the dirt and suppresses dust. Wind shifts the trail.
The calendar does not repeat on the weekend or the following year.

Sources checked December 28, 2026. Confirm a new dated schedule
and arena assignment before adding more competition. Recheck the
course fit if a measured setup or new enclosure plan becomes available.

## Checks

Run `blood test --release --guard -k "Horseman's Park"`. The four
tests cover both sessions, the empty interval, leap day, the year
change, the spacing and direction of all turns, the two timing
crossings, speed continuity, rain, wind, hidden ground, edge crops,
odd camera positions and a rewind. The local route probe sampled
2,971 positions at 10 ms intervals. Each center and its surrounding
5 by 5 neighborhood lay over visible ground. The public comparison
matched 120 cached and fresh frame pairs.

Run `./projector --survey-check` on public maps and
`./projector --ascii-check` with the matching illustrated plates.
Both cover practice, the break, a race and the next day.

The local macOS release passed 1,605 guards with two Linux tests
skipped. Each ASCII check covered 441 frames. A private release probe
measured 86 to 129 microseconds per active arena draw, excluding
the rest of the district and glyph fit. The public ride produced
103 distinct crops across 104 frames. The wider illustrated crop
also passed the gallery capture check.
