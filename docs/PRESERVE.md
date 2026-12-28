# The little train to Boomtown

A red engine leads three turquoise coaches around the bend toward Boomtown.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798401765000,-3760,-1592"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/boomtown.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/boomtown.gif?v=vegas1" alt="The train curves between two stations at Springs Preserve and returns with the engine in front." width="740"></picture></a>

[Find the upper bend](https://xberenguer.github.io/mini-world-blood/#view=1798401765000,-3760,-1592) · The clip condenses both legs of the trip into eight seconds.

On a [prepared west map](WEST.md), stop at Springs Preserve. On macOS
choose **LV > West valley > Springs Preserve**. Look just above and left
of the centre of the view. A red engine pulls three turquoise coaches
past the trees. As the train clears the far depot, a party walks down
the main street in Boomtown. Watch the trailhead for the next riders.

Try Sunday, December 27, 2026 at noon in Las Vegas. Start one minute
into the hour to catch the train in the open. At two minutes and
45 seconds it rounds the upper bend. By six minutes and 40 seconds
the engine is on the other end of the line of coaches, heading home.

## What the Preserve publishes

The [train description](https://www.springspreserve.org/explore/trails.html)
gives an eight-minute narrated round trip from the Exploration Loop
Trailhead to Boomtown 1905. The actual schedule varies with weather,
road conditions and special events. The
[property map](https://www.springspreserve.org/assets/pdf/property-map-trails.pdf)
marks the train station as 7 and the depot as 10.

[Regular visiting hours](https://www.springspreserve.org/visitor-information/plan-your-visit.html)
are Thursday through Monday from 9 a.m. to 4 p.m. with last entry at
3 p.m. The Preserve closes on Thanksgiving and Christmas. Summer heat
can shorten or suspend outdoor activities.

## How the miniature works

The model sends a train out every ten minutes from 9 a.m. local time.
Each trip gives 225 seconds to each direction and 30 seconds to the
turn at Boomtown. The train clears into the end buildings one coach at
a time. The last modeled trip starts at 3:50 p.m., or 12:50 p.m. from
June through August. This earlier summer finish is a seasonal estimate.
The city has no heat advisory input. Where weather is available, rain
softens the scene and a storm suspends it. Departure times, crowds,
colours, car count and cutoffs are illustrative. The Preserve publishes
no fixed timetable on the pages above.

The lane follows [the train route](https://www.openstreetmap.org/relation/19353249)
from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ways [1414752801](https://www.openstreetmap.org/way/1414752801) and
[1387397626](https://www.openstreetmap.org/way/1387397626). Its sampled
centreline spans about 431 metres in the local map projection. The train
uses its own path. The walking trail has different turns. Each coach
samples both axles separately at a 7.5 metre interval behind the one
ahead. The covered turn itself stays out of sight.

A west survey signature checks six patches along the lane. Each moving
sample also checks ground visibility in the matching west sunlight data.
No train is drawn on missing or mismatched terrain. Only the coaches
and two small groups of riders change. They use the shared Blood
foreground and final printable ASCII pass.

## Repeatable views

Use display pan `-3760 -1592`. A full-cell crop at column 185, row 86,
76 columns wide and 23 rows high includes both ends.

| UTC on December 27, 2026 | Unix milliseconds | Look for |
| --- | --- | --- |
| 20:01:10 | 1798401670000 | Outbound above the trailhead |
| 20:02:45 | 1798401765000 | Upper bend toward Boomtown |
| 20:06:40 | 1798402000000 | Red engine leading the return |

Run `blood test --release --guard -k 'Springs Preserve'` for calendar,
weather, spacing, clipping and cover. On a prepared west map
`./projector --ascii-check` also visits the outbound train with the
camera stationary and moving.
