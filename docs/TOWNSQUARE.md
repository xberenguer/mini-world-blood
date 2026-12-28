# Town Square Park

A burst of color falls onto the lawn as the New Year’s Eve countdown reaches noon.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798747199300,3008,2196"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/balloons.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/balloons.gif?v=vegas1" alt="Tiny colored balloons descend and bounce on the event lawn beside the palm walk." width="660"></picture></a>

[Replay the balloon drop](https://xberenguer.github.io/mini-world-blood/#view=1798747199300,3008,2196) · December 31, 2026 just before noon.

With the extended survey, choose **Town Square** or pan to (3008, 2196).
Look near (1191, 972) in a 2560 × 1664 frame. The lawn lies left of a
palm-lined walk. A bridge separates the two ponds above it. The bright
play shade, a smaller blue sail and the splash pad lie to the right.

## Times to try

The [park calendar](../src/townhours.blood) follows Las Vegas civil time.
The timestamps are Unix milliseconds. Historical examples use offline
conditions. Guests and particles are illustrative.

| Pacific time | Timestamp | What changes |
| --- | ---: | --- |
| July 4, 2026 at 13:25 PDT | 1783196700000 | Summer pop jets and weekend visitors |
| July 5 at 10:30 PDT | 1783272600000 | Sunday play precedes shopping hours |
| October 30 at 13:30 PDT | 1793392200000 | Dry play area |
| December 27 at 19:12 PST | 1798427520000 | Evening bridge lamps and walkers |
| December 31 at 12:00:04.750 PST | 1798747204750 | Balloon drop over the event lawn |
| December 31 at 13:00 PST | 1798750800000 | The scheduled lawn program has ended |
| July 4, 2027 at 13:25 PDT | 1814732700000 | No confirmed splash season in this model |

The [centre](https://tslv.com/) generally opens Monday to Thursday
10:00–21:00, Friday and Saturday 10:00–22:00 and Sunday 11:00–20:00.
Restaurants may keep later hours. The [Children's Park](https://tslv.com/childrens-park)
opens at 10:00 daily and closes at 20:30, 21:30 and 19:30 respectively.
The seasonal splash pad shares those hours. The model starts on the
[May 18, 2026 confirmation](https://tslv.com/blog/post/splish-splash-and-play-our-splash-pad-is-open)
and leaves it dry from the posted October 30 closure date. This is a
conservative visible interval. The exact opening day and final operating
hour are uncertain. No later season repeats automatically.

The operator's [Noon Years Eve listing](https://tslv.com/events/950-noon-years-eve)
gives December 31, 10:00–13:00, with a noon countdown and balloon drop.
[98.5 KLUC](https://www.audacy.com/kluc/events/noon-years-eve) identifies
the year as 2026 and links back to the venue. The station calendar lists a
later end time. The scene uses the venue's local hours. The [one-off
sequence](../src/townparty.blood) builds attendance over the first 42½
minutes, shows a short fall and bounce following noon and thins out before
13:00. The drop, colors and attendance curve are estimates.

The main fountain, walkway lighting and [walking groups](../src/townwalk.blood)
track the centre's ordinary hours with slower transitions around opening
and closing. A group can stop at the bridge railing for four seconds.
Approaches use the separate motion clock, with the city's ordinary blend
on release. The dated celebration follows the selected calendar directly.
The [existing weather input](../src/weather.blood) thins visits in wind
and rain and suppresses jets and the lawn gathering in thunderstorms.
These are modeled responses. Actual site conditions, holiday hours and
closure thresholds are unknown.

## Survey and model

* [The venue](https://tslv.com/town-square-park) describes the lawn,
  pavilion, footbridge and fountain. The [landscape architect](https://www.cdpcinc.com/las-vegas-town-square)
  documents the shade structures, paved seating areas and pop jets.
  The [renovation contractor](https://burkecgi.com/project/town-square-park/)
  also describes the kiosk and improved restrooms.
* The [local plan](../src/townplan.blood) uses metres east and north of
  36.0680546° N, 115.17693242° W. The [park boundary](https://www.openstreetmap.org/way/206891151)
  measures roughly 56 × 61 m in the city transform. The [gazebo](https://www.openstreetmap.org/way/206895115),
  [lawn](https://www.openstreetmap.org/way/1254246718), [play enclosure](https://www.openstreetmap.org/way/1254246717),
  [islet and pond](https://www.openstreetmap.org/relation/18042613),
  [east pond](https://www.openstreetmap.org/way/1254246713) and
  [kiosk](https://www.openstreetmap.org/way/1254246719) have separate outlines.
  Ways [1513777323](https://www.openstreetmap.org/way/1513777323),
  [269468116](https://www.openstreetmap.org/way/269468116),
  [269468115](https://www.openstreetmap.org/way/269468115) and
  [269468112](https://www.openstreetmap.org/way/269468112) define the
  central path, bridge and approach. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) from the
  December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html).
* [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  supplied 810,745 returns within roughly 122 m of the centre.
  The local ground fit retained 183,209 class 2 points, clipping at 30 cm
  with a final RMS residual of 0.14 m. The bridge centre is about 0.7 m
  above that plane. The pavilion reaches about 5 m, lower play sails
  about 4 m, the upper sail about 6 m and palm crowns roughly 11–12 m.
  These estimates use the [2022 survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf).
* USDA NAIP coverage from [June 11, 2022](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_ne_11_060_20220611)
  and [May 16, 2024](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_ne_11_060_20240516)
  informed the sail shapes, paths, palm spacing and orange seat shades.
  The splash jets occupy the round opening at the east edge of the play
  area. The main fountain, exact lamp locations and short play approach
  are approximations within the mapped spaces. The [relief](../src/townrelief.blood)
  and [lights](../src/townlight.blood) use only procedural colors and
  measurements. No survey, imagery or commercial artwork ships in Git.

## Verification and next steps

The [site loader](../src/townrelief.blood) accepts three local day
signatures, covering the first valley terrain, the pond update and the
[daylight water colors](MAP-WATER.md). The last change affects six of
54 reference samples at the pond.
Unknown terrain retains the plain survey. The loader leaves the RGB bytes
and highway data alone. The [cell guard](VALLEYSITES.md) protects both
surrounding streets, even when one colored source sample would influence
a much larger text character.

The [program checks](../src/towntests.blood) cover all seven weekdays,
Pacific standard and daylight time, single-use dates, storms, the bridge
pause and the complete set of balloon trajectories. The [render
checks](../src/townrenderchecks.blood) verify clipping, motion release,
foreground damage and every combination of half steps and text positions.

* In native macOS proofs, the original v1 terrain, the revised v1 water
  survey and the v2 highway extension each passed 120 independent terrain
  comparisons and 121 full redraws. The revised v1 and v2 local crops
  were byte-identical at all 140 camera alignments.
* Of 53 standard captures, 50 stayed byte-identical. At noon, sunset
  and night the Town Square preset changed exactly the 1,000 native
  pixels inside the park mask. The closest changed pixel was 4.46 pixels
  from a street centre, outside the 4.334-pixel road and kerb radius.
  All 280 before-and-after crop pairs across the original v1 and v2
  surveys also stayed inside the mask.
* Fresh renders matched cached renders on 1,189 frames over 29 cameras
  and 882 additional frames during time acceleration, reversal and
  release. On one Apple silicon Mac, the site took 0.44 ms to prepare.
  Medians over five runs of 1,250 calls were 0.028 ms at winter noon,
  0.033 ms in the evening, 0.032 ms on a summer afternoon and 0.044 ms
  during the drop. These timings cover the isolated Blood site passes.
* Blood 0.0.22 passed 702 native tests on macOS, with two Linux-only
  skips. The portable check passed 680 tests and both 56-frame window
  simulations. The pattern and original city show and New Year proofs
  matched all four reference hashes.

Future updates could use dated splash reopening announcements, current
information about the play entrance and an operator-confirmed path for
the [Cactus Coaster](https://tslv.com/cactus-coaster). The current model
keeps vehicles off the pedestrian paths.
