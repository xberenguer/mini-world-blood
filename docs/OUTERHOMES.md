# Homes and streets beyond the original city

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-9984,-5952"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-day.webp?v=28n1" alt="Curving blocks of houses around the green strip at Highlands Gardens Park." width="840"></a>

[Explore Highlands Gardens Park](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-9984,-5952) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-day.webp?v=28n1) · Dec 28, 2026 · 9:30 AM PST

The green bend at the center is [Highlands Gardens Park](https://www.openstreetmap.org/way/552742909). Follow the residential streets around the bend. Move left toward [Centennial and Valley](https://www.openstreetmap.org/node/5575200588) to see the change in the street grid.

Open **Mountains & Lake Mead** from the Mac’s **LV** menu or from **Destinations** in the browser. Four new stops open these blocks directly. Each keeps your current clock. Clicking a picture opens the same camera at the time shown. The browser asks before loading the extra map.

## From afternoon to morning

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798412400000,-9984,-5952"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock.webp?v=28n1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock.gif?v=28n1" alt="Sunlight leaves the roofs and different windows switch on and off around the park overnight." width="800"></picture></a>

[Start at three in the afternoon](https://xberenguer.github.io/mini-world-blood/#view=1798412400000,-9984,-5952) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock-view.webp?v=28n1) · 15 minutes per frame · Dec 27, 2026 · 3:00 PM PST

The clip advances from 3 PM to 8 AM in 15-minute steps. The link opens the scene at normal speed. Watch how the roof slopes catch the light before sunset. On the street side, a changing subset of windows stays warm. The two views below keep the exact same camera.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798430400000,-9984,-5952"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-evening.webp?v=28n1" alt="Windows and streetlights in the north valley at eight in the evening." width="760"></a>

[Open the evening view](https://xberenguer.github.io/mini-world-blood/#view=1798430400000,-9984,-5952) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-evening.webp?v=28n1) · Dec 27, 2026 · 8:00 PM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798452000000,-9984,-5952"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-night.webp?v=28n1" alt="Fewer lit windows in the same blocks at two in the morning." width="760"></a>

[Check the same blocks after midnight](https://xberenguer.github.io/mini-world-blood/#view=1798452000000,-9984,-5952) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-night.webp?v=28n1) · Dec 28, 2026 · 2:00 AM PST

The lighting follows the Las Vegas clock and solar direction. Clouds soften the shadows. A roof casts no solar shadow at night. Window activity follows a simulated schedule, independent of real residents.

## A line of ducklings at Aliante

<a href="https://xberenguer.github.io/mini-world-blood/#view=1781397720000,-10144,-7194"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-aliante.webp?v=28a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-aliante.gif?v=28a1" alt="A gold line of ducks and two faint blue ripples cross the larger pool in the center of a green North Las Vegas park." width="690"></picture></a>

[Watch the crossing](https://xberenguer.github.io/mini-world-blood/#view=1781397720000,-10144,-7194) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-aliante-view.webp?v=28a1) · 9× speed · June 13, 2026 · 5:42 PM PDT

From **Mountains & Lake Mead → Highlands Gardens Park**, move the camera up about three quarters of a screen and slightly left. Find the dark pond in the middle of the frame. A duck leaves the left bank, then five ducklings follow the bend. At this scale they merge into a tiny moving line. Compare [a lone adult in December](https://xberenguer.github.io/mini-world-blood/#view=1798390974000,-10144,-7194) and [the quiet pond in June](https://xberenguer.github.io/mini-world-blood/#view=1781397846000,-10144,-7194).

[North Las Vegas](https://www.cityofnorthlasvegas.com/Home/Components/FacilityDirectory/FacilityDirectory/73/777) lists the artificial lake and waterfall at Aliante Nature Discovery Park. [Vegas Family Guide](https://vegasfamilyevents.com/aliante-nature-discovery-park-dinosaur-park/) reports ducks there. The [Nevada Department of Wildlife](https://www.ndow.org/blog/living-with-waterfowl/) describes year-round waterfowl and spring nesting. The birds here are simulated.

<details>
<summary>How the ducks cross the water</summary>

The [model](../src/valleyaliante.blood) draws one adult or a pair throughout the year. From April 15 through June 30, some crossings instead have three to five young behind one adult. A 12-minute window can have one crossing or none. The model favors cooler hours in May through September and fades the birds in rain or storms. It shows them only in daylight after 6 AM.

The birds travel about 38 meters in 90 seconds. Each follows the turn 7.1 seconds after the one ahead. [Research on formation swimming](https://doi.org/10.1017/jfm.2021.820) informed the single file and speed. The dates, counts, route and spacing are illustrative. No local nesting dates or counts were available in the sources checked December 28, 2026.

The route stays inside the larger pool of [Aliante Park Pond](https://www.openstreetmap.org/way/545580051) in the December 26 map, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Recheck the route after a shoreline change. On a [prepared map](VALLEYWORK.md#download-prepared-data), capture the crossing or its 54-second mark.

```sh
./projector --mountain-sequence 1781397720000 -10144 -7194 141 900 1165 755 230 154
./projector --mountain-proof 1781397774000 -10144 -7194
```

The [tests](../src/valleyaliantetests.blood) cover the full year, both directions, all turns and the edges of the water. In a Mac replay, the birds and wakes changed seven cells at 54 seconds. At 126 seconds the full frame matched the earlier build. Changing any one of the 128 water samples in a test copy suppressed the crossing.

</details>

## After Christmas at Seastrand Park

At [the eastern lot](SEASTRAND.md), two people lift a tree out of a gold pickup. [Follow it to the pile](https://xberenguer.github.io/mini-world-blood/#view=1798490810000,-8719,-7264) on December 28. Come back a few minutes later to see what stayed behind.

## East along Warm Springs

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,15104,-4416"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-warm-springs.webp?v=28n1" alt="An older Henderson street grid meets curving subdivisions above a green park." width="840"></a>

[Go to Warm Springs and Racetrack](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,15104,-4416) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-warm-springs.webp?v=28n1) · Dec 28, 2026 · 9:30 AM PST

[Warm Springs and Racetrack](https://www.openstreetmap.org/node/5302741812) is above and right of center. Look for the transition from long straight blocks to tight curves. Some roads run through open ground. A road alone never creates a row of houses.

At [Pumpkin Park](PUMPKINPARK.md) on Drake Street, a blue shirt and a yellow tub move between the beds. [Follow the produce to the wash station](https://xberenguer.github.io/mini-world-blood/#view=1798304545000,15156,-3758) on market day.

## Past College Drive

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507768074,16640,-1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-college.webp?v=28n1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-college.gif?v=28n1" alt="Headlights and red taillights pass each other on the divided freeway in Henderson." width="600"></picture></a>

[Follow I‑11 past College Drive](https://xberenguer.github.io/mini-world-blood/#view=1798507768074,16640,-1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-college-view.webp?v=28h1) · Normal speed · Dec 28, 2026 · 5:29 PM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,16640,-1344"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-vista-park.webp?v=28h1" alt="I‑11 through the houses and streets near McCullough Vista Park." width="840"></a>

[Explore the McCullough Vista area](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,16640,-1344) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-vista-park.webp?v=28h1) · Dec 28, 2026 · 9:30 AM PST

Between College Drive and Horizon Drive, the two directions of I‑11 follow separate curves. Watch for vehicles disappearing under the Horizon decks. Just to the right of center, the green patch is [McCullough Vista Park](https://www.openstreetmap.org/way/469217443).

[NDOT station 0030912](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0/query?where=Name%3D%270030912%27&outFields=Name%2CLOCATION_D%2CAADT_2025&returnGeometry=false&f=json) lists 76,000 vehicles per day in its 2025 annual field. The [directional report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030912.pdf) gives a more precise road figure of 76,229. We use the station field for the annual target and the report’s May 12–19, 2025 counts to distribute the traffic by hour and direction.

The [Blood model](../src/valleycollege.blood) joins the two parts of Monday, averages Monday through Thursday and keeps separate Friday, Saturday and Sunday profiles. The resulting week has 532,000 simulated passages. Three lanes in each direction share the flow. Speeds, spacing and lane assignment are estimates. [Follow one car off the freeway](#take-exit-20) or stop at the park.

### A pass on the grass

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798392120000,16640,-1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-vista-pass.webp?v=28p1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-vista-pass.gif?v=28p1" alt="Two red shirts and two cyan shirts move across the grass to the left of the blue court. A pale speck travels from right to left." width="690"></picture></a>

[Watch the throw](https://xberenguer.github.io/mini-world-blood/#view=1798392120000,16640,-1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-vista-pass-view.webp?v=28p1) · Normal speed · Dec 27, 2026 · 9:22 AM PST

Choose **Mountains & Lake Mead → McCullough Vista Park**. Find the blue basketball court just right of center. On the grass to its left, a red shirt drops back and throws ahead of the other red shirt. A cyan defender closes the gap after the catch. Follow the receiver back for the handoff. Compare [a June morning](https://xberenguer.github.io/mini-world-blood/#view=1781362685400,16640,-1344) with [the same field after the December game](https://xberenguer.github.io/mini-world-blood/#view=1798392660000,16640,-1344).

[Henderson](https://www.cityofhenderson.com/Home/Components/FacilityDirectory/FacilityDirectory/255/) lists multipurpose fields at 990 Greenway Road and park hours of 6 AM to 10 PM. The [Review-Journal](https://www.reviewjournal.com/local/local-las-vegas/henderson-opens-mccullough-vista-park-photos/) documented four people playing football here on opening day, June 13, 2015. The teams, visits and plays in this scene are fictional.

<details>
<summary>When the game appears and how to replay it</summary>

The [Blood simulation](../src/valleyvista.blood) gives weekends a 24% chance of a game and weekdays 7%. It picks one 12-minute visit at most, starting at least 45 minutes after sunrise and ending at least 40 minutes before sunset. May through September starts fall between 7:10 and 8:25 AM, informed by [Clark County's heat guidance](https://www.clarkcountynv.gov/government/departments/fire/heat-safety). Other months favor weekend mornings and weekday afternoons. The valley rain and storm effects fade the players out. The 2026 model schedules 51 visits before weather.

The [grass outline](https://www.openstreetmap.org/way/567194688) in the December 26, 2026 map sets the field axis. The players stay at least five meters inside that outline, clear of the [court](https://www.openstreetmap.org/way/567194685). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The city listing we checked on December 28, 2026 gave a 2025 target for turf conversion without marking its footprint. Check the field again when a revised plan or map becomes available.

On a [prepared map](VALLEYWORK.md#download-prepared-data), capture a play or the instant halfway through the two-second throw.

```sh
./projector --mountain-sequence 1798392120000 16640 -1344 141 100 1445 769 230 154
./projector --mountain-proof 1798392125400 16640 -1344
```

The [checks](../src/valleyvistatests.blood) cover all 75 routes, catches on both sides of a terrain boundary, cloud cover, shadows and crops. On one Mac, 63 views matched on repeat and fresh redraw, including one-pixel pans. Replacing one byte at a time in the two terrain sections stopped play in all 48 trials. The mid-throw crop differed from the previous build in 14 cells. At 9:31 AM the full views matched.

</details>

## Take Exit 20

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507768300,16640,-1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-horizon.webp?v=28h1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-horizon.gif?v=28h1" alt="A car signals in the right lane and slows as the ramp curves away from I‑11." width="600"></picture></a>

[Follow the exit from the right lane](https://xberenguer.github.io/mini-world-blood/#view=1798507768300,16640,-1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-horizon-view.webp?v=28h1) · 3.2× speed · Dec 28, 2026 · 5:29 PM PST

Look near the left side of the full view, where northbound I‑11 splits before Horizon Drive. An amber signal flashes in the right lane. Follow that car as the ramp bends away. [Jump to the bend](https://xberenguer.github.io/mini-world-blood/#view=1798507784300,16640,-1344) about 16 seconds later in city time. The brake lights brighten as the car slows for the turn lanes.

The [exit counter](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0/query?where=Name%3D%270030899%27&outFields=Name%2CLOCATION_D%2CAADT_2025&returnGeometry=false&f=json) lists 2,700 vehicles a day for 2025. The [hourly report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030899.pdf) gives 2,680. The simulation uses the station field for a seven-day target of 18,900 departures. It selects those cars from the freeway’s existing right lane. At 5 PM on an ordinary Monday, 200 of 2,471 northbound cars take this exit over the next hour.

<details>
<summary>How the counts and ramp were checked</summary>

The May 12–18, 2025 report contains 158 hourly observations. We pooled Monday through Thursday by hour, leaving out Monday’s missing first four hours. To estimate Sunday after 6 PM, we used Saturday’s corresponding six hours scaled by the ratio of the first 18 hours on those two days (1,739 ÷ 1,824). We then scaled the week to the annual target and rounded cumulative counts. The model assigns departures by the hour each car crosses the upstream freeway counter. Cars reach the ramp counter roughly 37 seconds later.

| Day | Simulated exits |
| --- | ---: |
| Monday through Thursday, each day | 2,882 |
| Friday | 3,110 |
| Saturday | 2,182 |
| Sunday | 2,080 |

The 564 m route follows [the split](https://www.openstreetmap.org/way/1442039443) and [the ramp](https://www.openstreetmap.org/way/14279357). We checked the path against the mapped pavement at one-metre intervals. The simulation models the indicator and two stages of braking. The car fades over the last 48 m before the unverified left and right turns. Queues at the end of the ramp remain to be modeled.

</details>

## South to Anthem Highlands

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,13568,5824"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem.webp?v=28n1" alt="The divided roads at Bicentennial Parkway and Anthem Highlands Drive with Aventura Park farther down." width="840"></a>

[Continue south to Anthem Highlands](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,13568,5824) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem.webp?v=28n1) · Dec 28, 2026 · 9:30 AM PST

Follow [Bicentennial and Anthem Highlands](https://www.openstreetmap.org/node/13464809372) near the center. [Aventura Park](https://www.openstreetmap.org/way/728287429) is lower in the full frame. The roads and building outlines share the same oblique projection as the Strip.

## At the eastern edge

[Watch a day on the eastern blocks](EASTBLOCKS.md) or [open the noon view](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7236,1408).
The additional survey fills 8,201 gaps within the older eastern sheet and
16 just outside. The buildings are separate from the outer totals below.

## What the data can tell us

The expanded map adds **214,334 building outlines** beyond the central city. [Overture Maps](https://docs.overturemaps.org/guides/buildings/) provides a height for 140,470 of these, including estimates from imagery. For the other 73,864, roof area and shape guide a simple height model. Wall finishes, roof colors and lit windows remain illustrative. An outline can represent a house, apartments or a business.

In each 1,280 × 832 survey view, the table counts outlines whose centers fall inside the camera. Buildings in the original terrain layer are excluded. Follow the links above to compare the blocks at different times of day.

| Stop | Previous | Added | Total | With an external height |
| --- | ---: | ---: | ---: | ---: |
| [Highlands Gardens Park](#homes-and-streets-beyond-the-original-city) | 7,568 | 268 | 7,836 | 5,175 |
| [Warm Springs and Racetrack](#east-along-warm-springs) | 4,417 | 345 | 4,762 | 3,558 |
| [McCullough Vista Park](#past-college-drive) | 5,141 | 212 | 5,353 | 4,467 |
| [Bicentennial and Anthem Highlands](#south-to-anthem-highlands) | 5,796 | 170 | 5,966 | 3,204 |

### Which outlines changed?

The [December 16, 2026 release](https://docs.overturemaps.org/release-calendar/) adds 17,097 outlines to the 197,237 already mapped. Release dates and imagery dates differ. A gap can reflect the data source, the way a parcel was classified, or limits of the screen resolution.

For 132,018 existing buildings, the new polygon and the original overlap by at least 70% of their combined area. We retain the original footprint and use its best matching height. Another 8,452 heights belong to new outlines. The [matcher](../tools/terrain/block_survey.py) checks proposed additions against mapped water, existing buildings, roads and land cover. It accepts 3,247 additions without a 2021 built-land match where a mapped outline or a high-confidence footprint with a height provides independent support.

| Full survey check | Result |
| --- | ---: |
| Retained building outlines | 214,334 |
| Distinct ground samples | 4,766,524 |
| Spans crossing a vertical section edge | 13,725 |
| Raised roof rows crossing a horizontal edge | 6,661 |

The [audit](../tools/terrain/audit_lots.py) checked every ground sample against the two road files, existing roof and water tags, and the original city boundary. It found no conflicts in this edition. A pitched roof can still appear in front of a road in the oblique view. The existing city remains authoritative inside its rectangle.

The [Blood renderer](../src/valleylots.blood) reads neighboring sections for overhanging roofs and moving shadows. The final image always goes through the same 5 × 7 ASCII cells as the rest of the valley. The [street pass](../src/valleyroadfinish.blood) uses mapped widths for pavement and shoulders. It keeps the lane paint separate and uses the [night map](REGIONALTRAFFIC.md) for local contrast on built-up streets.

## Install or reproduce

Use the [regional installer](VALLEYWORK.md#download-prepared-data) with a fresh directory. The [expanded building archive](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-homes-20261228) is 6,156,027 compressed bytes. It replaces the [original 5,516,645-byte archive](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-lots-20261228). Both decode to a file called `lots.bin`. Keep the two editions in separate directories. The five terrain and street files stay the same.

To check that streets, roofs and terrain stay in place when you pan, run the
[offline Blood check](../tools/terrain/pan_check.blood.in) from the repository root.
Point `$survey` at the directory containing the six uncompressed regional files.

```sh
tools/terrain/check_pan.sh "$survey" --homes
```

The check compares a fresh view with overlapping views after half steps,
tile crossings and returns to the starting point. It visits every regional
menu stop, two subdivisions, the four corners and two approaches to the city
under three lighting conditions. It compares ground samples before city
artwork, moving objects and the final ASCII pass. A fixed map error can
still pass this check, so compare new street geometry with an independent
survey as well.

Omit `--homes` to check the original archive instead.

To regenerate the new edition, use the five registered files plus [Microsoft’s Nevada archive](https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Nevada.geojson.zip). Extract `Nevada.geojson` outside the checkout. Its SHA-256 is `0d99e0dd66a799d615689447e3f5014bff2f349cce0bf51fd105a1e69c39492b`. Use NumPy, Shapely and PyArrow for the numerical conversion. Choose an empty output directory outside the repository and copy in the five terrain and street files. The [range list](../tools/terrain/outer_buildings.txt) pins 86,118,966 bytes of source data. The simulation and the drawing run in Blood.

```sh
python3 -B tools/terrain/outer_source.py "$survey/ranges"
python3 -B tools/terrain/block_survey.py "$survey" "$survey/Nevada.geojson" "$survey/ranges" "$survey/lots.bin"
python3 -B tools/terrain/audit_lots.py "$survey"
python3 -B -m unittest tools.terrain.test_lots tools.terrain.test_block_survey tools.terrain.test_block_edges tools.terrain.test_outer_source
blood test --release --guard -k 'Outer roofs' -k 'Outer streets'
./projector --mountain-proof 1798479000000 -9984 -5952
./projector --mountain-proof 1798507768074 16640 -1344
```

The [converter](../tools/terrain/lots.py) aligns the outlines to the street grid, excludes existing structures and requires built-up land under at least one quarter of each original footprint. The second edition separately checks the additions against the evidence above. VLT1 contains a 32-byte header, 10,753 little-endian offsets in units of records, and eight-byte records. Each record stores local x and y, horizontal length, a stable material seed, estimated metres, roof group, relative row and total rows. The file contains no photographs, names or address fields.

Derived database licensed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Building data from [Microsoft US Building Footprints](https://github.com/microsoft/USBuildingFootprints) and the [Overture Maps Foundation](https://docs.overturemaps.org/attribution/) with Microsoft ML Buildings and © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Road geometry, parks, and exclusion data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html). Land cover adapted from [ESA WorldCover 2021](https://esa-worldcover.org/en/data-access), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [terrain credits and processing](TERRAIN-BUILD.md) for the underlying map.
