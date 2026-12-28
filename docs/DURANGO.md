# South Durango Drive

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507207000,-3020,4350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/durango-hacienda.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/durango-hacienda.gif?v=vegas1" alt="Headlights and red tail lights queue on the diagonal stretch of Durango at Hacienda" width="735"></picture></a>

[Open the evening queue](https://xberenguer.github.io/mini-world-blood/#view=1798507207000,-3020,4350) · Look for the first car to move as the light turns green. The other lanes start to clear a few seconds later.

With the [west survey](WEST.md) installed, look just west of
[Spanish Trail](SPANISHTRAIL.md). The view at display pan (−3020, 4350)
includes all six approaches at Tropicana, Hacienda and Russell. Cars
follow a 2.02 km section in each direction. Individual trips, queues,
traffic lights and shadows are simulated in shared Blood.

## Demand from a public counter

[NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0)
station `0031608` on Durango, 150 ft north of Reno Avenue, lists a
two-way `AADT_2025` of 32,000 vehicles. The
[hourly report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031608.pdf)
covers October 16 at 09:00 through October 23 at 09:00 **in 2024**,
despite its directory name. Join the two Wednesdays at that hour and
start each 168-hour table at Sunday midnight in Las Vegas. The two
directions reconcile to every combined hour and daily subtotal.

| Direction | Vehicles counted in the week | Busiest local hour | Count | Scaled vehicles per hour |
| --- | ---: | --- | ---: | ---: |
| South | 116,543 | Tuesday 17:00 | 1,373 | 1,293 |
| North | 121,342 | Tuesday 16:00 | 1,801 | 1,696 |

The [hourly tables](../src/durangomap.blood) retain the aggregate counts.
Multiply each by `7 × 32000 / 237885` and split evenly among three
lanes. The [western traffic model](WESTTRAFFIC.md) interpolates between
half-hour anchors, using the local time at entry even when the clock
skips or repeats an hour. Six-second slots allow up to 1,800 vehicles
per direction per hour, enough for both peaks. In a deterministic replay
from December 27, 2026 through January 2, 2027, the scheduler admitted
109,596 southbound and 113,990 northbound trips. These are simulated
entries for the chosen replay dates.

One station represents the whole section, including short approaches
past the outer junctions. Lane choice, turning volumes, driveway traffic
and seasonal or special-event changes are unknown. Every trip goes
straight and fades over 16 m at each end.

## Geometry and timing

<details>
<summary>Survey sources, road alignment and signal offsets</summary>

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the
[Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
at timestamp 1798320081. Use local metres east and north of 36.1142,
−115.1728, with 90,000 and 111,000 m per degree respectively. The
[Durango ways](https://www.openstreetmap.org/way/600694737) alternate
between shared and separate carriageways. The
[three-lane](https://www.openstreetmap.org/way/600695307)
[approaches](https://www.openstreetmap.org/way/682608213) guide the
three through lanes assumed over the untagged sections. Additional
[turn pockets](https://www.openstreetmap.org/way/617178696) stay clear.

At each metre from northing −1380 through −3400, take the midpoint of
the westmost and eastmost road axes. For a single axis use that axis.
If their half-separation is `h` metres, offset each directional center
from the midpoint by `4.65 + 0.70 × max(0, h − 4.65)` metres. This
estimate follows median shifts while keeping the outer lanes inside the
painted surface. Smooth over 31 samples centered on each metre, simplify
each curve to 0.12 m tolerance, and round coordinates to decimetres.
Distance follows the northing axis, within 0.4 m of either curve length
over the section. Offset the inner and outer lanes 3.1 m from each
directional center before projection. Lane widths are estimates.

| Intersection | Southbound distance | Northbound distance | Green offset in the model |
| --- | ---: | ---: | ---: |
| Tropicana | [168 m](https://www.openstreetmap.org/node/5711083230) | [1,806 m](https://www.openstreetmap.org/node/5711074817) | 113 s |
| Hacienda | [997 m](https://www.openstreetmap.org/node/13302974705) | [988 m](https://www.openstreetmap.org/node/5922917565) | 66 s |
| Russell | [1,817 m](https://www.openstreetmap.org/node/5711052845) | [163 m](https://www.openstreetmap.org/node/5711052850) | 19 s |

</details>

Each through pair shares a 144-second cycle with 61 seconds green,
4 yellow and 79 red. The 47-second progression northbound approximates
the middle lane's free travel time between lights. Free speeds of 15.2,
17.6 and 20.0 m/s stay below the mapped 45 mph. The queue model uses
a 2.15-second minimum release interval. Phases, signal placement at
the curb, speeds and queue spacing are illustrative. No live controller
data or vehicle tracks are used.

## Registration and verification

The west renderer requires a matching header, six 2 × 2 daylight patches
and the west solar ground mask. It skips the corridor if those checks
fail or the camera misses it. The route lies more than a frame south of
the other west routes, allowing the six lanes to reuse booking slots
0–5 with distinct stream keys. On a clock transition the outgoing pass
reconstructs its queues separately.

Headlights and brake lights follow the shared vehicle model. A 1.45 m
roof estimate and the current direct sunlight move and dim two small
shadow patches. Their reach shortens at low sun to fit the dirty region.
Cars, lamps and shadows all respect the half-step ground mask and enter
the final ASCII pass together.

<details>
<summary>Traffic tests, clock transitions and camera checks</summary>

* Run `blood test --engine native --release --guard -k 'Durango'`.
  The six cases check the hourly counts, daylight-saving transitions,
  approach geometry, queues over two saturated cycles, arbitrary seeks,
  foreground cover, lights, shadows and changed pixel marks. The
  `West traffic` and `Spanish Trail` filters cover adjacent features.
* On both the original and Spanish Trail west surveys, all 48,486 lane
  centers sampled at 0.25 m intervals fell inside the projected pavement
  widths. Their nearest ground samples and all six curb lamps were open.
  Recheck widths, masks and the daylight patches when the map changes.
* A local Mac runner using the public survey terrain and window renderer
  matched 84 cached and cold frame pairs on each west survey and 12
  valley-only pairs. The checks included moving and held cameras, odd
  offsets, a clock blend and wet weather. At (−3020, 4350) on December
  29, 2026, the road pass changed 46 ASCII cells at 02:30, 250 at noon
  and 344 at 17:30. The prepared survey's `./projector --ascii-check`
  validated 9,748,480 cells in 80 frames.

</details>

The next improvement would be to check lane-specific counts and
approach widths before adding turns or cross traffic.
