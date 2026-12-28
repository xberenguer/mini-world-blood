# Luxor and Allegiant Stadium

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1540,920"><img src="https://xberenguer.github.io/mini-world-blood/gallery/luxor.webp?v=vegas1" alt="The Luxor pyramid and its beam stand above the south Strip." width="637"></a>

[Find Luxor at night](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1540,920) · From the pyramid, look across I-15 for Allegiant Stadium.

Follow the Strip south to the glass pyramid, then look across I-15 for the stadium. At 22:00 Pacific on December 27, 2026 the corner tubes and beam are visible, and the stadium roof has gone dark. For a game under lights try January 25, 2027 at 18:10. For a concert try October 9, 2027 at 21:10. These are offline simulations driven by the selected Las Vegas date and time.

## Shape and light

[The common Blood pass](../src/landmarks.blood) uses the [map projection](../src/mapdata.blood) and 0.275 source samples per vertical metre. Ground footprints come from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The [USGS Clark County survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=1) ran July 8 to August 1, 2022. I compared cross sections from the public [3DEP](https://registry.opendata.aws/usgs-lidar/) point cloud `NV_ClarkCo_2_B22` to the nearby median classified ground. Reflective surfaces produce gaps and outliers. The contours and heights are approximate.

| Structure | Centre latitude, longitude | Ground x, y | Projected high point | Structural bounds in source samples |
| --- | --- | --- | --- | --- |
| [Luxor](https://www.openstreetmap.org/way/27858544) | 36.095471, −115.175805 | 1312.6, 970.3 | 1312.5, 941 | x 1264–1361, y 936–1004 |
| [Stadium](https://www.openstreetmap.org/way/691478555) | 36.090733, −115.183332 | 1265.7, 1199.2 | 1266.1, 1182.2 | x 1218–1313, y 1143–1237 |

[Luxor](../src/landmarkluxor.blood) has a roughly 185 × 183 m base. The [350 ft, 30-storey profile](https://www.skyscrapercenter.com/building/luxor-pyramid/13708) agrees with the cluster of upper returns around 103–106 m. Inclined glazing, edge reflections and scattered window lights follow the facets. The [276 programmable corner tubes](https://www.travelweekly.com/North-America-Travel/New-lighting-adds-splashes-of-color-to-the-Luxor) use a steady blue here, with a separate dusk-to-dawn fade. The [reported beam schedule](https://lasvegas.citycast.fm/explainers/luxor-light-sky-beam-las-vegas) is about eight hours from sunset. The model uses two-minute fades within that interval and counts elapsed time through midnight and clock changes. The glow at the apex stays attached to the glass. A white core and softer blue haze fade upward over the streets for up to 1,040 display pixels. Panning can reveal the column before the pyramid enters the frame. Both the beam and its upper edge follow the map as the camera moves. The visible height, tint, intensity and window pattern are illustrative.

[Allegiant Stadium](STADIUM.md) has a 61 m crown, a roughly 171 × 214 m opening measured along its own axes and a dark curtain wall leaning out at the rim. The fine pass picks out the individual cushions, two transverse joints, silver ribbons and two arcs of [ordinary city lettering](../src/stadiumlettering.blood). The glass and roof respond to solar direction. The existing fixture drives the gate lights and a diffuse wash through the membrane. See the [exterior survey and checks](STADIUM.md) for the visible faces, dimensions, shading assumptions and matched renders.

The [September entrance view](https://www.youtube.com/watch?v=TS9yd-SGJgY) shows a slender reflection on Luxor’s dark glass. The [ridge pass](../src/landmarkluxor.blood) follows the projected pyramid edges inside the existing silhouette. The daytime reflection and the color of the blue night trim are visual estimates. Compare pan (1540, 1120) and (1541, 1121) at noon, dusk and night.

## Stadium calendar

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798428140000,1280,1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/field-tray.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/field-tray.gif?v=vegas1" alt="The field tray rolls into view beside the stadium." width="620"></picture></a>

[Open the moving field](https://xberenguer.github.io/mini-world-blood/#view=1798428140000,1280,1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/field-tray-view.webp?v=vegas1)

[The schedule](../src/landmarkevents.blood) is a December 27, 2026 snapshot. Dates are specific and never repeat. All times below are Pacific. The [Raiders schedule](https://www.raiders.com/schedule/) identifies eight completed regular-season home games. Venue pages supply openings and starts. NFL game books supply elapsed durations and paid attendance.

| Date | Raiders opponent | Lots | Doors | Start | Duration and paid attendance |
| --- | --- | --- | --- | --- | --- |
| 2026-09-13 | [Dolphins](https://www.allegiantstadium.com/events/detail/raiders-vs-dolphins-week-1-2026) | 09:00 | 11:25 | 13:25 | [183 min, 62,541](https://static.www.nfl.com/image/upload/v1789384531/gamecenter/a9a881ca-4feb-11f1-abca-2c54536568a9.pdf#page=1) |
| 2026-10-04 | [Chiefs](https://www.allegiantstadium.com/events/detail/raiders-vs-chiefs-week-4-2026) | 09:00 | 11:25 | 13:25 | [199 min, 62,593](https://static.www.nfl.com/image/upload/v1791157975/gamecenter/aa4b6d71-4feb-11f1-abca-2c54536568a9.pdf#page=2) |
| 2026-10-18 | [Bills](https://www.allegiantstadium.com/events/detail/raiders-vs-bills-week-6-2026) | 09:00 | 11:25 | 13:25 | [187 min, 62,618](https://static.www.nfl.com/image/upload/v1792409925/gamecenter/aad57852-4feb-11f1-abca-2c54536568a9.pdf#page=2) |
| 2026-10-25 | [Rams](https://www.allegiantstadium.com/events/detail/raiders-vs-rams-week-7) | 09:00 | 11:25 | 13:25 | [190 min, 62,550](https://static.www.nfl.com/image/upload/v1793014735/gamecenter/aaf700e5-4feb-11f1-abca-2c54536568a9.pdf#page=2) |
| 2026-11-15 | [Seahawks](https://www.allegiantstadium.com/events/detail/raiders-vs-seahawks-week-10-2026) | 09:00 | 11:05 | 13:05 | [172 min, 62,624](https://static.www.nfl.com/image/upload/v1794829726/gamecenter/ab78a43c-4feb-11f1-abca-2c54536568a9.pdf#page=1) |
| 2026-12-13 | [Chargers](https://www.allegiantstadium.com/events/detail/raiders-vs-chargers-week-14-2026) | 09:00 | 11:05 | 13:05 | [185 min, 62,411](https://static.www.nfl.com/image/upload/v1797207358/gamecenter/ac4128a9-4feb-11f1-abca-2c54536568a9.pdf#page=2) |
| 2026-12-20 | [Broncos](https://www.allegiantstadium.com/events/detail/raiders-vs-broncos-week-15-2026) | 09:00 | 11:25 | 13:25 | [181 min, 62,553](https://static.www.nfl.com/image/upload/v1797813235/gamecenter/ac7f60fe-4feb-11f1-abca-2c54536568a9.pdf#page=2) |
| 2026-12-27 | [Titans](https://www.allegiantstadium.com/events/detail/raiders-vs-titans-week-16-2026) | 09:00 | 11:05 | 13:05 | [175 min, 62,235](https://static.www.nfl.com/image/upload/v1798416435/gamecenter/ac9e442c-4feb-11f1-abca-2c54536568a9.pdf#page=1) |

The following starts are published. Durations are **estimates**. A dash means the model opens lots three hours before the first start and doors 90 minutes before it.

| Date | Venue listing | Lots | Doors | Start | Modeled duration |
| --- | --- | --- | --- | --- | --- |
| 2026-12-31 | [Las Vegas Bowl](https://www.allegiantstadium.com/events/detail/las-vegas-bowl-2026) | 08:30 | 11:15 | 12:45 | 220 min |
| 2027-01-25 | [College Football Playoff championship](https://www.allegiantstadium.com/events/detail/2027-college-football-playoff-national-championship) | 10:00 | 13:30 | 16:30 | 235 min |
| 2027-02-27 | [Rugby League Las Vegas](https://www.allegiantstadium.com/events/detail/rugby-league-las-vegas-2027) | — | — | [16:00, 18:15, 20:30](https://www.nrl.com/news/2026/12/15/nrl-takes-centre-stage-as-vegas-kick-off-times-locked-in) | 375 min in total |
| 2027-05-21 | [Noah Kahan](https://www.allegiantstadium.com/events/detail/noah-kahan-27) | — | — | 18:30 | 210 min |
| 2027-10-09 | [U2](https://www.allegiantstadium.com/events/detail/u2-the-greatest-show-on-earth-world-tour-2027) | — | — | 19:30 | 210 min |

`stadium_pressure(ms)` returns separate inbound and outbound intensities from 0 to 256. The eight replays scale peak demand by paid attendance relative to [65,000 capacity](https://www.allegiantstadium.com/stadium/about-allegiant-stadium). Future dates use a normalized peak of 256. These curves estimate relative activity, without asserting attendance, vehicle counts or live road conditions.

Early arrivals crest 20 minutes after lots open. The main arrival peak is one hour before the start. Departures peak 22 minutes after the finish and taper to zero over the next 123 minutes. For December 27 this gives modeled peaks at 12:05 and 16:22. For the October 9 concert, departures run until 01:25 the following morning. Rugby has smaller changes of spectators around the second and third starts. Quiet dates have zero demand outside these tails.

Roads receive different arrival and departure bonuses. Russell has the strongest response. Sinatra, Tropicana and Las Vegas Boulevard receive smaller increases. Airport access and I-15 keep their own traffic. Each driver keeps the admission probability at the time of entry. The calendar retains the fixture for 35 minutes beyond the last pulse, covering the longest reconstructed trip. Crossing a half-hour anchor, midnight or the end of the pulse cannot evict a car that was already admitted.

The [parking and pedestrian pass](STADIUMLOTS.md) uses the same fixture window. Game Day Express stops, tailgate stands, accessible drop-offs and rideshare have separate schedules. See the [six event comparisons](../DATA.md#event-checks).

## Rendering and verification

Call `landmark_overlay(mut view,pan,now,t)` after the lot overlay and before the signs, arena, moving roads and aircraft. Use the selected epoch in milliseconds for both public calls. The stamp mixes horizontal neighbours before vertical neighbours like the map sampler. At partially covered edges it blends against the exposed terrain. No images, local surveys or live feeds are required by these routines.

The structural masks contain 3,321 pyramid and 7,529 stadium samples. A local map bake recorded the topmost way in each of the four half-samples. I retained fully covered columns, rounded the profiles inward and kept the foreground roof at x 1300, y 993–995 clear. No building sample coincided with a visible road. At night a further 248 samples changed near the beam. Its upper haze crosses short driveway and path segments with at most 26% tint at any pan parity. The closest moving lane was 12.1 source samples from a structure and more than 28 from the beam. A separate sweep of 1,024 combinations of fixture times, animation ticks and pan parities found no overlap with the signs, arena crowds or moving traffic from `9ddf273`, `0ba3d1c` and `d0de59f`.

Run `blood test --release` for the [self-contained tests](../src/landmarktests.blood). They cover every listed start and departure peak, quiet days, midnight, Pacific clock changes, clipping, foreground masks and redraws. The isolated macOS check used Blood 0.0.22, `6d36a0d` with and without the landmark hook, identical terrain, an empty timetable and no network. All 24 `--south-check` views and five airport stages passed. At December 27, 2026 noon, sunset and 22:00, changed cells were confined to the projected structural and beam masks.

| South camera | Local | Changed ASCII cells | Before SHA-256 prefix | With landmarks |
| --- | --- | ---: | --- | --- |
| 1240, 920 | 12:00 | 1,340 | `e3dfc57ed8b4` | `9fc02084d475` |
| 1240, 920 | 16:33 | 1,342 | `2f3b7113caa6` | `81af616dea97` |
| 1240, 920 | 22:00 | 1,371 | `3430bd2078d5` | `dd40fcf7ad8c` |
| 200, 832 | 12:00 | 1,342 | `e4445f02f8cc` | `6759fd2941ce` |
| 200, 832 | 16:33 | 1,343 | `5afca5135f1c` | `f95cd0e4d32b` |
| 200, 832 | 22:00 | 1,371 | `f86dbd242baf` | `f6b22791e4fe` |

The east, KLAS, airport, show and New Year's Eve frames stayed byte-identical. To repeat the isolation check, compare corresponding PPMs with only the landmark call toggled. For a source sample at (x, y), project its four display pixels at (2x, 2y) minus the camera offset. The affected cells have column `pixel_x / 5` and row `(pixel_y + 1) / 7` using integer division. Subsequent overlays can change full-frame hashes.

Next steps are to replace estimated finishes with published game books as they appear, add newly timed fixtures and recheck foreground coverage after any map rebake.
