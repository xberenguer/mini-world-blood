# East and south of the airport

<a href="https://xberenguer.github.io/mini-world-blood/#view=1774713603900,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/long-drive.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/long-drive.gif?v=vegas1" alt="A pink disc crosses Sunset Park and skips across the grass near a basket." width="505"></picture></a>

[Follow a throw at Sunset Park](https://xberenguer.github.io/mini-world-blood/#view=1774713603900,6072,365) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/long-drive-view.webp?v=vegas1) · Look from the upper right toward the basket at lower left.

The camera now reaches Sunset Park east of the airfield and follows Las Vegas Boulevard and I-15 south past Town Square and Silverton to South Point. The optional map adds 14,499,840 samples. These three regions have 28,016,640 samples, just over twice the area of the earlier north and south maps together. The size of a city block on screen stays the same.

For North Las Vegas Airport, Springs Preserve and Lake Sahara, add the [west valley survey](WEST.md).

## Prepare the extension

Build the [southern map](../MAP.md) and [northern map](NORTH.md) first. Use the same local `nevada-latest.osm.pbf` from [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html) for all three. In the directory containing the two original PNGs, both caches and the executable, run

```sh
./projector --valley-prepare
./projector --valley-check
```

The first command writes `valley.bin` offline. It needs about 1 GiB of working memory during preparation. Allow another 147 MiB of free disk space for the twelve check images. Running preparation again with identical data succeeds. A different file with that name is left in place. Build a new edition in a separate directory and compare the images before switching. At runtime the new map occupies about 83 MiB plus the local display caches. The PBF is only needed for preparation.

The viewer needs the original margins, `south.bin`, `north.bin` and a valid `valley.bin` for the additional range. Leave out the final file to return to the previous bounds. A missing, truncated or damaged layer falls back to the earlier usable map. In the Linux installation, save data records the selected position and clipped equivalents for earlier readers. Holding still on an older map preserves a stored valley position. Moving deliberately selects a new one. The Mac viewer keeps the camera in memory.

## Where to look

Drag up and left from a border to move southeast. Offsets below are display pixels from the original center. On the Mac desktop choose a destination in the **LV** menu or choose **Tour the map**. The valley loop includes return visits along the same roads. It has 20 stops, each with a 24-second hold and eight seconds of travel. The [camera table](../MAP.md#what-moves) covers all installations.

| View | x | y | Features to inspect |
| --- | ---: | ---: | --- |
| [Tropicana & Ballpark](BALLPARK.md) | 1360 | 1060 | Arches, cranes and the south delivery gates |
| [Allegiant Stadium](FIELD.md) | 1252 | 1552 | Field tray, parking lots and the Hacienda pedestrian bridge |
| [UNLV · Thomas & Mack](MACK.md) | 2358 | −356 | Connected courts, pregame lines and departing cars |
| [Fontainebleau & Oasis](OASIS.md) | −368 | −1243 | Skating, tree, summer pool hours and dated evening programs on the north map |
| [Ethel M Cactus Garden](GARDEN.md) | 7226 | −1400 | Henderson lights, seasonal walkers and a small pavilion east of center |
| [Town Square](TOWNSQUARE.md) | 3008 | 2196 | Park, bridge, shoppers, I-15, airport approaches and [I-215 ramps](BELTWAY.md) |
| [Sunset Park](SUNSET.md) | 6072 | 365 | Pond and island, lawns, eleven animated diamonds, scrub and eastern road network |
| [Silverton](SILVERTON.md) | 4195 | 3805 | Hotel, casino, entrance drive, valet shuttles and seasonal pool |
| [South Point](SOUTHPOINT.md) | 6428 | 4736 | Towers, arena visitors, parking, valet and the southern end of [the freeway](VALLEYROADS.md) |

The [site registration guide](VALLEYSITES.md) shows how the renderer checks a detailed building against the local map. The survey describes the road layout. I-15 vehicles continue on the mapped carriageways using simulated times, speeds and lane changes. Two [Exit 10 ramps](BELTWAY.md) carry traffic between the beltway and Airport Connector. Other ramps and many smaller streets are still static. Building outlines and measured lighting guide the image. Many heights, roof details, individual lamps, visitors and schedules are inferred. All individual visits are simulated.

The [aircraft model](AIRPORT.md) can follow the longer approaches into the valley. The original Strip boundary no longer determines whether a whole aircraft or shadow is visible. The report query and its coverage stay the same. See [travel](TRAVEL.md) and [fixed cameras](QUIETVIEWS.md) for the separate rendering measurements.

## Follow a journey

[RTC Route 117](RTC117.md) now reaches South Point on the published timetable. Look for people waiting at the curb, boarding and leaving the hotel stop. On I-15 a simulated [two-car stop](INCIDENTS.md) can narrow the road. Passing traffic slows, makes space and returns to speed after the lane opens. These scenes use aggregate traffic and service data. They do not reproduce individual trips or live incidents.

Use `./projector --valley-events` alongside the map checks above. It needs the December 26 registered valley v2, the matching south and north maps and the original city inputs. It writes 68 local 960 × 672 crops named `activity-*.ppm` (about 126 MiB). Use identical inputs on both systems, including the optional bus timetable. No display, network or saved camera is needed.

The [replay](../src/valleyactivity.blood) samples Town Square, Sunset Park, the South Point curb and parking, northbound takeoffs and all four stages of a freeway call. Five views follow a [simulated 01L arrival](AIRPORT.md) from the south valley through landing, waiting for a crossing, taxi and gate arrival. The same airport view in January, April and July exercises the separate runway shares for daylight and civil night. Ten views cover the two seasonal venues. The garden crop moves east because the site lies beyond the camera’s centering limit. Another 24 views show the Tropicana lot over time, two Allegiant crowd phases, both UNLV halls, an arrival from the north and two different airframes on the same approach and stand. Five views at [Symphony Park](SYMPHONY.md) follow the Downtown Loop, audiences for three rooms and a quiet morning. Five [Discovery Museum](DISCOVERY.md) visits include the school arrival, return, early opening, theater crowd and a closed morning. The test changes both camera parities and compares 708 complete frames to forced redraws. Ten scenes also drive the time controls through a hold, release and return to real time. A missing site or an unregistered road fails the check before rendering.

## Terrain and water

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep the extract, prepared art, raster caches and proof images local.

The two new pieces use the existing projection. The east strip is 1536 × 3200 samples, beginning at (3357, −1664). The lower band is 5760 × 1664, beginning at (−867, 1536). The full world extends from (−867, −1664) through (4892, 3199). [Preparation](../src/valleybake.blood) paints 128 extra samples around each piece before cutting back to the final bounds so roofs and road edges can cross the joins.

The [coverage checks](../src/valleysurvey.blood) require 70,000 retained ways and 540,000 point references. At least 32 of 64 subcells in each of the 51 districts must contain mapped points. Road crossings are checked on both joins, including the southeast corner. Local checks look for buildings at the resorts and recreation features at the park. These checks detect large holes but cannot guarantee an exact map. The Nevada extract stamped 26 December 2026 at 21:21:21 UTC yielded 132,984 ways and 1,084,509 point entries before filtering.

[Land tags](../src/valleyland.blood) separate dry washes, scrub, golf features and playing surfaces. Intermittent pools and detention basins are shown dry. The model does not predict floods. The valley reader also supports [multipolygons](../src/valleyrings.blood) for water, recreation areas, lots and selected ground covers, with one complete closed outer way and up to seven complete closed holes. It skips unsupported or incomplete outlines. Multi-way shorelines are still a limitation.

One visible case is [Sunset Lake](https://www.openstreetmap.org/relation/3214896). The water tag belongs to a relation joining the [shoreline](https://www.openstreetmap.org/way/27696978) and [island](https://www.openstreetmap.org/way/238471947). The park boundary alone would fill both with park colors. For local context see [Clark County's park guide](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/area_reservations/sunset-park-webpage) and [Nevada's pond description](https://www.ndow.org/waters/sunset-park-pond/).

## Night light

| [Daylight](https://xberenguer.github.io/mini-world-blood/#view=1798401600000,6072,365) | [After dark](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,6072,365) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798401600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-day.webp?v=vegas1" alt="Sunset Park in daylight." width="332"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-dark.webp?v=vegas1" alt="The same view after sunset." width="332"></a> |

This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. See the [EOG data notice](https://eogdata.mines.edu/files/EOG_products_CC_License.pdf), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050).

The [expanded table](../src/valleyradiance.blood) retains the original 740 medians, 959 outer cells and 82 interior cells. The western lighting survey adds another 772. The inputs came from the [Esri NighttimeLightsMDNB service](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer), using the same five monthly composites as the north. Follow these steps to reproduce the additional medians.

1. Invert the Strip projection at every ground sample in the full rectangle. Keep the four grid neighbours used for bilinear interpolation. For a new extension, subtract cells already present and enlarge the grid if the bounds change.
2. For column i and row j, take the nearest raw radiance at longitude `−115 − 12.5/60 + (i + 0.5)/240` and latitude `36.15 − (j + 0.5)/240`. Use January, June, August, October and December 2025, monthly V1 `vcmslcfg` composites with stray-light correction.
3. Require positive cloud-free coverage for all five readings. Take the median of five, round to integer and cap at 1,400. The 4,795 outer samples yielded medians from 17 through 636 with a sum of 75,122. Another 410 samples filled gaps in the south including the airport. The 82 additional medians range from 25 through 294 and sum to 11,015.
4. For the western survey, use the [raw monthly samples](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer/getSamples) at the same pixel centres. The five raster IDs were 132, 137, 139, 141 and 142. All 3,860 new readings had 9 to 20 cloud-free observations. The 772 new medians range from 30 to 214 nW/cm²/sr and sum to 55,830. A fresh check of the 630 readings in the 126 shared cells reproduced every earlier median. The table stores each shared value once.
5. Use `world_zone` on every sheet, including the lighting pass over the central view. The 78 × 63 grid starts at column −33, row −22. All 2,553 measured cells retain their original geographic positions. Only discarded padding beyond the outer boundary can clamp. The earlier 64 × 53 [valley grid](../src/valleyradiance.blood) remains available to callers working within its original bounds.

The [western coverage tests](../src/westradiancetests.blood) check the light field from x = −3,555 to 4,892 and y = −1,664 to 3,199 inclusive. All 28,016,640 earlier readings remain unchanged. Each of the 13,074,432 western positions has all four measured neighbours. Across the join at x = −868 and −867, 4,505 rows have identical integer radiance and the other 359 differ by one unit. Overlapping night renders of the same neutral surface agree across this join. The lighting coverage is independent of the camera and available terrain files.

Rebuild the exposures together in a fresh directory with `--sun-prepare`. An old file remains readable but mixing generations can bring back a lighting step where sheets meet. In the Sunset Park view the old lookup held an airport pavement sample at 212 and then transitioned into the next sheet over 24 samples. The common grid reads 67 at both (3356, 545) and (3357, 545).

These are area-level nighttime measurements. Each cell covers several blocks. Street lighting and hotel window activity still respond to the model's local clock.

## Western sunlight

The [western bake](../src/westsolar.blood) leaves the daytime ground clear of fixed shadows. After the two RGB exposures, each of 1,344 × 2,432 tiles stores a height and four ground visibility bits. The 128-sample halo supplies nearby obstructions. The [shadow calculation](../src/solarfield.blood) attaches these 6,537,216 bytes once after restoring the original terrain from a matching `sun.bin`. The SUN1 file format stays unchanged.

A ray keeps its original map coordinates when it crosses x = −867. The [tests](../src/westsolartests.blood) check silhouettes against the original encoder, both directions across the join, the first and last western pixels and diagonal shadows during a pan.

## File and replay checks

[The reader](../src/valley.blood) accepts a regular file with a 32-byte MWLE header, two packed 24-bit exposures and a trailing CRC32C over all preceding bytes. Version 1 uses 86,999,076 bytes. Version 2 adds 13,312 bytes of road information before the checksum, for a total of 87,012,388. The [I-15 survey](VALLEYROADS.md) must agree with the adjacent map before through traffic can continue.

[The offline replay](../src/valleycheck.blood) compares every visible terrain sample at 40 camera positions at noon, local sunset and 22:00 Pacific on December 27, 2026. It writes `valley-{town,sunset-park,silverton,point}-{noon,sunset,night}.ppm`. Compare the twelve pictures using identical map inputs and bus timetables on each host. The last pass compares 121 rendered frames to full redraws including odd camera offsets, clipped corners, stops, changes of direction and the stadium apron. This exercises the same Blood renderer used in the window and on the desktop.

## Southern join to the west survey

The southern sheet and the west map meet between x = −868 and −867, from y = 1536 through 3199. The original map reader dropped [residential land-use way 179891483](https://www.openstreetmap.org/way/179891483). One of its 62 node references lay 492.97 samples beyond the cut and the reader had a 480-sample margin. A missing vertex invalidates the whole ring. The southern reader now retains 512 samples on its west side, without changing the saved dimensions.

The two bakes already overlap by more than a roof height. Where a roof, fairway, wash or other mapped land cover crosses the boundary, the southern bake now uses the western texture origin across the entire polygon. Street seeds match across the first four samples so nearby crowns and their shadows continue into the next sheet. Only texture coordinates move. The geometry and camera stay on the original grid.

For a local replay, use the December 26, 2026 Nevada extract and the [north edge procedure](NORTH.md#west-edge-of-the-northern-cache), comparing the last west column with the first southern column. Count closed ways with a recognized map type and bounds overlapping the three-sample strip [−869, −866) along the join. All 107 western IDs also passed the new southern intake. Previously the southern set had 106.

| Mean absolute luma step, 1,664 pairs | Original | Wider intake | With street seeds | With crossing textures | Local median after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Day | 24.10 | 21.22 | 19.73 | 17.67 | 17.44 |
| Night | 19.88 | 18.99 | 17.98 | 17.49 | 16.05 |

The full v2 bake changed 38,694 day samples and 46,664 night samples, all in the first 220 columns of the southern sheet. The east strip, header, I-15 route bytes, terrain heights and ground masks stayed identical. Of 217,778 valley shadow corrections, 129 changed color and none changed location. The five valley site checks passed, including RTC 117 and 11 ballfields. Regenerate the matching sunlight cache after a bake. Run `blood test --engine native --release --guard -k 'Valley west'` for the cutoff, seed alignment and polygon tests.
