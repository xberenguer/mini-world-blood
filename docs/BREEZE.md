# An evening on the concrete at Desert Breeze

Three skaters share a patch of floodlit concrete.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1784435405280,-5358,3115"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/breeze.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/breeze.gif?v=vegas1" alt="Red and blue riders circle separate bowls while a turquoise rider crosses between them." width="660"></picture></a>

[Catch the jump](https://xberenguer.github.io/mini-world-blood/#view=1784435405280,-5358,3115) · Follow the turquoise rider along the winding run at 9:30 p.m.

On the [west valley map](WEST.md), go to Desert Breeze Park east of
Durango Drive. Use display pan `-5358 3115`. Look for the pale concrete
between the road and the ballfields. Try Saturday, July 18, 2026 at
9:30 p.m. Las Vegas time. Follow the red jacket around the large bowl.
The turquoise rider lifts the board in the middle of the winding run.
A third rider in blue circles the raised centre of the smaller bowl.

Visit again at 3 p.m. that afternoon. The same concrete is empty in the
heat. At 11 p.m. the pools of light disappear as the park closes.

## What is known

[Clark County](https://www.clarkcountynv.gov/government/departments/parks___recreation/desert-breeze-park-information)
lists public park hours of 6 a.m. to 11 p.m. The county's
[skatepark directory](https://www.clarkcountynv.gov/government/departments/parks___recreation/special_use_facility/skateparks/)
describes a concrete park with timed lights, shade and benches.
The available listings give no separate light-switch schedule. Recheck
the county listing for changes to access or maintenance. These are
regular park hours without a live closure feed.

The pitch is [way 27504378](https://www.openstreetmap.org/way/27504378)
from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Its projected edge includes the cutouts. All 1,329 display samples
of the concrete lie inside that outline. The west map shows generic
pitch colouring there. Six daylight patches identify the surveyed site.
The scene also checks the matching west ground mask. The
[Concrete Disciples skatepark listing and rider accounts](https://www.concretedisciples.com/global-skatepark-directory/usa-skateparks-guide/nevada/desert-breeze-skatepark-las-vegas/)
describe a main bowl, a winding run and a second bowl with a high
centre. Their interior shapes, positions and the lamp locations here
are estimates. A change to the footprint or resurfacing warrants a
fresh check.

## What changes with the season

The [NOAA 1991-2020 Las Vegas station normals](https://www.ncei.noaa.gov/access/services/data/v1?dataset=normals-monthly-1991-2020&endDate=9996-12-31&format=pdf&startDate=0001-01-01&stations=USW00023169#page=1)
give daily minimum and maximum averages by month. The model blends
between midmonths. A typical day warms from around sunrise through
three hours after solar noon, then cools gradually. This estimate
captures lingering summer heat without treating the airport station
as a live thermometer at the park. Check for a newer normals release
when updating the model.

The attendance model favours weekends and late afternoons. A cold
morning or a hot afternoon lowers the chance of a rider. In the model
the concrete is empty at an estimated 103 F or above, even if the
park is open. The lamps follow fading daylight within public hours.
When the city has rain or thunder data, riding fades out and the
surface darkens. The thresholds, light falloff, visits, half-hour
turnover, paths and speeds are simulated. A fixed day and time replay
the same group in the same weather.

## Replay and checks

Use a 33 by 15 whole-cell crop at column 240, row 112. The first
four local times are on July 18. The last row is October 10.

| Las Vegas | UTC in 2026 | Unix milliseconds | Look for |
| --- | --- | --- | --- |
| 7 a.m. | July 18 14:00 | 1784383200000 | Morning session |
| 3 p.m. | July 18 22:00 | 1784412000000 | Quiet concrete in the heat |
| 9:30 p.m. | July 19 04:30 | 1784435400000 | Three colours under the lights |
| 11 p.m. | July 19 06:00 | 1784440800000 | Lights out |
| 4 p.m. | October 10 23:00 | 1791673200000 | All three lines in daylight |

Run `blood test --release --guard -k 'Desert Breeze'` for local gates,
the two clock changes, winter and summer demand, a leap day, New Year,
weather, path containment, time release and clipping. With the west
map prepared, `./projector --ascii-check` also visits the lit park
with a stationary and moving camera. The next place to check is a
different part of the valley with a seasonal outdoor routine.
