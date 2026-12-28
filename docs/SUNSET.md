# Sunset Park ballfields

As dusk settles, two infields stay green while the one between them goes dark.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798422060000,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sunset-fields.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-fields.gif?v=vegas1" alt="Floodlights pick out fields 8 and 10 around an unlit diamond at Sunset Park." width="735"></picture></a>

[Find the lit fields](https://xberenguer.github.io/mini-world-blood/#view=1798422060000,6072,365) · Watch 91 minutes of winter light change in the clip.

Select Sunset Park or pan to `6072,365`. In the middle of the view, fields 11–14 surround a common plaza. Another cluster sits above and to the left. Fields 8–10 are below and to the right. The [county park guide](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/area_reservations/sunset-park-webpage) lists the park hours as 06:00–23:00. The [field plan on pages 5–7](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A0e0d2724-b292-4855-92a1-e6fb5085ca08/original/as/sunset-park.pdf#page=5) identifies the complexes and the alternative distances between bases. The model uses 60 feet for 3–4 and 70 feet for the others.

On October 9–11, 2026, the [Age of Chivalry festival](CHIVALRY.md) adds a jousting ring and an encampment above the pond. The market stays open between the simulated riding demonstrations.

## Layout and ground measurements

The [local field frames](../src/parkfield.blood) come from the 26 December 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Intersect the two longest fence edges and split their angular error to get perpendicular axes pointing toward first and third. Estimate the backstop setback and project once with the existing map transform. The home plates and base configuration are estimates.

| Field | OSM way | Fitted inner arc radius, m |
| --- | ---: | ---: |
| 3 | 27737772 | 25.8 |
| 4 | 27737766 | 17.5 |
| 5 | 27737763 | 23.2 |
| 6 | 27737759 | 25.8 |
| 8 | 238471943 | 24.4 |
| 9 | 238471944 | 19.1 |
| 10 | 238471955 | 21.6 |
| 11 | 27737742 | 24.2 |
| 12 | 27737740 | 22.7 |
| 13 | 27737749 | 23.7 |
| 14 | 27737744 | 23.8 |

The curved transition from dirt to grass is estimated from [USGS 3DEP](https://registry.opendata.aws/usgs-lidar/) returns for [Clark County, 2022](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf). The [point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) and the OSM extract were processed locally. The survey predates the schedule by four years.

1. Keep returns within 105 Web Mercator units of a mapped field centre, about 85 ground metres. The local selection from 126 nodes contained 2,284,562 returns, including 1,725,430 classified as ground.
2. Sum ground intensity in 0.5 m bins and smooth with a 0.5 m Gaussian. Look along 91 rays a degree apart, stepping outward from 15 to 53 m by 0.15 m. Require a sustained transition at the candidate sample and 0.3, 0.9 and 1.65 m farther out. Use 2,180 on fields 3–4 and 2,380 on the rest.
3. Fit a circle twice using a Cauchy loss with a 0.45 m scale. Median radial residuals ranged from 0.10 to 0.22 m across the fields. These measure internal agreement with the fitted circle. They cannot establish the absolute accuracy of a base or fence position.
4. Use 24 compact high clusters around fields 8–14 as candidate lamp heads. Their estimated heights above grade were 21.5–21.8 m. Assign each once to a field. The glow, uniforms, grass stripes and widened lines are illustrative.

A local geometry check put all 21,706 painted half-sample centres inside their individual mapped fences. The third-base line on field 8 ends early where the fence bends. Each field independently checks nine local map samples after the valley reader validates the file. A mismatch leaves that pitch in the original terrain. No new map format or source download is required at runtime.

## Night games

The [ground pass](../src/parkfield.blood) keeps the sun and the field lamps separate. A lamp adds a muted reflection of the underlying grass, clay or chalk. Its footprint is strongest around the bases and falls off with squared distance toward the fence. The radius is shorter for the two small fields. The [lamp heads](../src/parkchalk.blood) retain their own positions and brightness. The ground response and falloff are estimates. No fixture aim or measured lux values are available.

At 17:41 Pacific on December 27, 2026 with dry offline conditions, fields 8 and 10 have ordinary simulated sessions and adjacent field 9 is idle. The grass should look distinctly brighter on the two active fields, with less contrast at the far fences. The [tests](../src/parkfieldtests.blood) also check rain, storms, neutral chalk, all eleven daylight plates and the dark periods. All four half-step positions use precomputed lamp contributions.

## Dated games and ordinary play

The [2026 Senior Softball USA event](https://www.seniorsoftball.com/?event=2253) published tentative schedules. The [calendar](../src/parkhours.blood) uses only occupied start slots on fields 11–14, excluding conditional games, breaks and blocked fields. It has no participant or result information.

| Published grid | Starts by date in 2026 | Starts |
| --- | --- | ---: |
| [Session 1](https://www.seniorsoftball.com/wc/wc2026/SSWC-26-Grid-S1.pdf) | Sep 17, 18, 19 | 24, 20, 20 |
| [Session 2](https://www.seniorsoftball.com/wc/wc2026/SSWC-26-Grid-S2.pdf) | Sep 21, 22, 23 | 18, 20, 11 |
| [Session 4](https://www.seniorsoftball.com/wc/wc2026/SSWC-26-Grid-S4.pdf) | Oct 1, 2, 3 | 20, 16, 30 |

The 179 starts use 90-minute slots from 08:00 Pacific. On September 23 at 11:30 only field 12 has a game in that cluster. Compare September 17 at 10:00, October 3 at 18:52 under the lights and 22:00 when the fields are empty. The same dates in other years have no tournament override.

The [plays](../src/parkplay.blood), durations, arrival and departure waves are simulated. A pitch, hit, scoop and throw to first share one ball position with a separate ground shadow. The players follow the movement clock through a held time change and ease back on release. Visible field use depends on local time, daylight and weather. A storm stops the play. On ordinary dates the seed uses the date, slot and field, with different weights for weekdays, evenings, hot summer afternoons and winter. There is no live occupancy feed.

## Checks

Run `blood test --release --guard -k 'Sunset '` and the regular `--valley-check` with prepared local maps. The [geometry and schedule checks](../src/parkfieldtests.blood) cover all starts, a year boundary, weather and millisecond continuity. The [render checks](../src/parkdamage.blood) exercise clipped edges, four alignments, ground recovery, clock release and the native upload masks. A separate 732-frame replay including two 15-second passages at 24 Hz matched fresh full redraws throughout.

Next, verify actual lamp assignments against a newer site plan and compare other published park allocations before extending the dated calendar.
