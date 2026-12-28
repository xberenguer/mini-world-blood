# Desert Shores from the water

A gold paddle boat draws a white V above the swimmers.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1784395894800,-10080,-700"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.gif?v=75324cd" alt="A gold boat trails a widening wake on the dark lake above a bright turquoise swim lagoon." width="660"></picture></a>

[Follow the paddle boat](https://xberenguer.github.io/mini-world-blood/#view=1784395894800,-10080,-700) · Look for three swim caps below the sand rim on July 18.

Choose **West valley → Desert Shores** with the matching [Summerlin
survey](SUMMERLIN.md). At pan `-10080 -700`, look just below the centre
for a sand rim around a bright turquoise lagoon. Follow the gold paddle
boat and the white V behind it across the darker lake above. In warm
weather, look for purple, red and blue swim caps in the lagoon itself.

## Replay

These are clear-sky survey examples in 2026. The clock is Las Vegas
local time. Use whole cells `294 115 36 19` for a close view. Start
the July morning at the time below and advance 800 ms for 30 frames.

| Local date and time | UTC milliseconds | Clue |
| --- | --- | --- |
| January 17 at 11:30:51 AM | 1768678251000 | Both stretches of water are quiet |
| February 7 at 11:30:51 AM | 1770492651000 | A weekend circuit without swimmers |
| May 3 at 4:59:38 PM | 1777852778000 | The boat turns back toward the park |
| May 3 at 5:00:12 PM | 1777852812000 | Only the swim caps remain |
| May 3 at 6 PM | 1777856400000 | The last cap has gone |
| July 18 at 10:30:54 AM | 1784395854000 | Paddle boat, spray and three caps |
| July 18 at 3:00:44 PM | 1784412044000 | A hot afternoon with an empty boat slot |

## What sets the hours

The Desert Shores Community Association describes a members' swimming
pool, sand beach, paddle boats and kayaks at [Lagoon Beach Park,
2500 Regatta Drive](https://www.mydesertshores.com/lagoon-beach-park).
The park and boats have longer seasons than the pool. Swimming runs
Friday through Sunday in May and September outside the summer session.
On those dates the park opens daily from 10 AM to 6 PM. From Memorial
Day through Labor Day the swimming and park hours are 10 AM to dusk
daily. Local sunset stands in for dusk. February through April and
October through November have weekend park hours of 10 AM to 4 PM.
December and January are quiet.

The [February 2026 Shore Talk schedule, page 16](https://www.mydesertshores.com/files/2026%20February%20Newsletter.pdf#page=16)
starts on February 7 and gives May 22 through September 7 for the
daily summer session. Its September schedule ends on the 27th. The
simulation leaves September 28 through 30 quiet that year. Only 2026
uses those special dates. The posted one-hour lead for returning boats
is also used as an estimate in other seasons. This only models the
park boat service. [Privately registered boats](https://www.mydesertshores.com/our-lakes)
have separate rules. No individual, reservation or live occupancy
data is used. Checked December 27, 2026 in Las Vegas. Recheck the
spring newsletter before the next season and any special closure.

## Motion and checks

The December 26 [OpenStreetMap survey](https://www.openstreetmap.org/copyright)
separates [the pool](https://www.openstreetmap.org/way/1018377748) from
[Lake Jacqueline](https://www.openstreetmap.org/way/27549660) by
[the park](https://www.openstreetmap.org/way/27549535). Six small
daylight samples register the site. Every tap checks the Summerlin
ground mask before the shared printable ASCII pass.

A simulated two-minute circuit slows near the park. Its wake shrinks
as it returns. Boat trips are seeded by day and twelve-minute slot.
The [monthly temperature model](BREEZE.md) reduces departures in cold
or very hot conditions and brings more swimmers out as the day warms.
Rain and storms can clear both sites. The boat route, turnaround,
attendance, strokes and timing are illustrative. The model leaves the
sand, lake, pool, palms and surrounding houses unchanged.

Run `blood test --release --guard -k "Desert Shores"` and check the
prepared survey with `./projector --ascii-check`. Keep both the active
July and quiet winter cases. On the December survey, 1,000 positions
per path stayed inside their respective water polygons. A sweep of
393,000 projected taps including wake and stroke extremes found no
land or roof samples. With matching maps, 100 cached and fresh
frame pairs matched during stationary, one-sample and reversed jumps.
A local release probe took about 12 to 13 microseconds to draw the
active group and under a microsecond for a closed park. These timings
exclude the district and final glyph fit. Review route containment
after a survey update. The next candidate is a dated holiday parade
in Downtown Summerlin, subject to a verified route.
