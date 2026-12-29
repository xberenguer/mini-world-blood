# Across the Boardwalk in Buena Park

Use [the two tower replays](BUENAPARK.md) at 4.2×. On February 12, follow
the violet train on the left. It climbs the narrow arch, slows over the
crest about two seconds into the replay, then sweeps around the tall
banked turn to the right. On February 5 the park was closed for the storm.
The track stays visible in the rain and no train leaves the station.

```sh
./projector --la-weather 1707774960000 22136000 -23274000 4200
./projector --la-weather 1707170160000 22136000 -23274000 4200
```

| February 5 · Park closed | February 12 · Simulated ride |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,22136000,-23274000,4200,wx"><img src="../gallery/weather-la-buena-rain.webp" alt="Rain across the two motionless towers and the empty track" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,22136000,-23274000,4200,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-buena.webp"><img src="../gallery/weather-la-buena.gif" alt="A violet train climbs the arch, turns and returns to the launch area" width="100%"></picture></a> |

## What the records support

[Knott’s](https://www.sixflags.com/knotts/attractions/xcelerator-the-ride-)
gives Xcelerator a 2.3-second launch to 82 mph and a 205 ft crest.
The [Roller Coaster DataBase](https://rcdb.com/1574.htm) lists a 157 ft
launch, a 62-second ride and five cars per train. The colors draw on
the [2022 repaint](https://www.laughingplace.com/w/news/2022/01/08/xcelerator-at-knotts-new-color-scheme/).

Queue Times reports 100% uptime on February
[7](https://queue-times.com/parks/61/calendar/2024/02/07),
[8](https://queue-times.com/parks/61/calendar/2024/02/08),
[10](https://queue-times.com/parks/61/calendar/2024/02/10),
[11](https://queue-times.com/parks/61/calendar/2024/02/11),
[12](https://queue-times.com/parks/61/calendar/2024/02/12) and
[13](https://queue-times.com/parks/61/calendar/2024/02/13), and 97% on
[February 9](https://queue-times.com/parks/61/calendar/2024/02/09).
These daily totals give no dispatch times. The [model](../../src/labuenalaunch.blood)
illustrates one train starting 116 seconds after opening, then every
135 seconds if it can finish before closing. Only those seven days
have dispatches. The station roof hides the low return.

## Survey fit

The [rail](../../src/labuenaline.blood) follows the [station](https://www.openstreetmap.org/way/111252264),
[launch](https://www.openstreetmap.org/way/130700690), [arch](https://www.openstreetmap.org/way/769245124)
and [two](https://www.openstreetmap.org/way/542870405)
[turns](https://www.openstreetmap.org/way/767717378). Map data ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The [2011 USGS Orange County lidar](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_OrangeCo_2011/ept.json)
puts the rail top approximately 62.66 m above median local ground.
The fit uses a 62.5 m crest and a 650.5 m circuit, about 3% shorter
than the published 2,202 ft. The scale follows the measured footprint.

Heights between returns, support spacing, train dimensions and braking
are estimates. The speed profile trades speed for elevation with modeled
rolling resistance and drag. The [tests](../../src/labuenarailtests.blood)
check every millisecond for forward travel and peak speed. Both ends of
each car follow separate points on the same three-dimensional rail.

## East to Fiesta Village

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,22136000,-23274000,4200,wx"><img src="../gallery/weather-la-buena-gardens.webp" alt="The track, two towers, footpaths and lake at the east end of the Boardwalk"></a>

The pale walkway bends between the [narrow-gauge line](https://www.openstreetmap.org/way/1054215984)
and the [lake](https://www.openstreetmap.org/way/113098253), as described
in [June 2023](https://www.insideuniversal.net/2023/06/fiesta-village-reopens-and-summer-nights-returns-to-knotts-berry-farm/).
The [main path](https://www.openstreetmap.org/way/126153654),
[junction](https://www.openstreetmap.org/way/111252289) and
[lake walk](https://www.openstreetmap.org/way/727127326) use pre-storm
OpenStreetMap geometry. The railway gauge is 914 mm. The path widths,
reflections and fixed waterline are illustrative. The pavement darkens
with the same wetness input used by the tower platforms.

The [garden layer](../../src/labuenagardens.blood) fits 15 crowns inside
11 mapped beds. Median vegetation index (NDVI) at these spots ranged
from 0.24 to 0.38 in the red and near-infrared bands of the
[May 6, 2024 USDA survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/17653).
Height estimates of 4.8–13.4 m use the 93rd percentile of 2011 lidar
returns inside each circle minus nearby median ground elevation. These
surveys support the planting pattern. Individual trees, crown shapes
and exact heights on the two February dates are modeled.

At 4.2× the printable crop changed on all 84 steps of a 200 ms replay.
Returning after a pan, a zoom or the storm date restored the same bytes.
For the next stop, compare the [El Segundo pool](WISEBURN.md) on those
two Mondays.
