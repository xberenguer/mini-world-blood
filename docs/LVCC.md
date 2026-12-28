# Las Vegas Convention Center West Hall

A hotel shuttle rounds the bend and lets out the first group at West Hall.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1799253000000,300,-1100"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lvcc-coach.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lvcc-coach.gif?v=vegas1" alt="A coach stops on the drive to the left of West Hall’s pointed blue and white roof as passengers head for the lobby." width="730"></picture></a>

[Meet the CES shuttle](https://xberenguer.github.io/mini-world-blood/#view=1799253000000,300,-1100) · The first passengers step out about 32 seconds into the 8:30 a.m. replay.

Look east of the Strip, near the southwest side of West Hall at `north_pan(300,-1100)`. The light roof on the left of the Convention Center campus comes to a raised point above the glass lobby. At this angle the hotel coaches turn into the drive just to its left. Try January 6, 2027 at 08:30 Pacific for drop-offs and 17:00 for pickups. A coach stops about 29 seconds into either replay. The queue advances toward its right-front door.

## A missing building

The December 26, 2026 Nevada extract includes West Hall as [relation 19515850](https://www.openstreetmap.org/relation/19515850), with two outer members (948544684, 1436568213) and two inner rings (1424473295, 1424473294). The way-based map kept the small southern canopy and the link to North Hall, leaving most of the hall at ground level. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).

The [Blood model](../src/lvcc.blood) fits the parcel and roof profiles directly in the two in-memory northern exposures. It checks both exposures across x = 524…729, y = −246…−86 first. The local fingerprints are `4a2a008710d95097` on the reference v1 map, `e2454ff089f96f68` on the original v2, `f489316b83f96f68` for revised water lighting and `33428632d54031b9` for [daylight water colors](MAP-WATER.md). The file format and road mask stay the same. A short, missing or unfamiliar site keeps the original map and skips the shuttle activity.

1. Take [USGS 3DEP](https://registry.opendata.aws/usgs-lidar/) work unit [NV_ClarkCo_2_B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) around 36.13424395° N, 115.15739905° W. The [Clark County report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf) dates acquisition to July 8 through August 1, 2022. A 405.48 m Web Mercator radius, about 327 m on the ground, gave 5,926,698 returns across 241 spatial tiles.
2. Use metres east and south (`e`, `s`) from 36.1359826° N, 115.1595118° W at the [map’s local scales](../src/mapdata.blood). Fit class 2 ground points with −120 ≤ e < 465 and −50 ≤ s < 460. Fit four times, rejecting residuals of 0.55 m or more between passes. The final 1,489,809 ground points have a residual standard deviation of 0.24 m. Subtract the ground elevation `626.1577 − 0.007111 e − 0.001671 s` before fitting roof sections.
3. The exhibit hall roof rises roughly 21–24 m. Its shallow ridge follows `e − 0.365 s ≈ 160.5 m`. Four equipment rows stand about 2.3 m above the roof near offsets 103, 120, 165.5 and 193 m. The meeting wing rises to roughly 25–29 m. The [architect’s description](https://www.tvsdesign.com/projects/project-detail/las-vegas-convention-center-west-hall-expansion/) explains the circulation ribbon between the blocks. The high point at the southern lip is about 46 m above grade.
4. The [February 2022 engineering article](https://media.tvsdesign.com/2022/02/22233520/Modern-Steel-Construction-February-2022.pdf#page=40) places the roof edge 125 ft (38 m) south of the entry wall, which is 350 ft wide and up to 125 ft tall. The [engineer’s overview](https://www.mka.com/projects/las-vegas-convention-center-expansion-phase-2/) also gives a 150 ft cantilever without specifying the wall reference. The model uses the wall-relative measurement and the measured roof profile. The [native-scale detail](../src/lvccdetail.blood) groups the 82 triangular openings into small glazed panels. The terrace openings, window bays, parapets and equipment are simplified.
5. [ERCO](https://www.erco.com/en_us/projects/community/las-vegas-convention-centre-winchester-nevada-7664/) describes a white roof with over 300 individually aimed exterior projectors on masts and the structure. The entrance catches a soft white wash at night. The [colours](../src/lvccink.blood), glass reflections and the distribution of light between bays are illustrative. They follow the existing solar and cloud exposure.

## CES hotel shuttles

The organizer’s [September 29 campus map](https://www.ces.tech/media/1kqatmqa/lvcc-map-ces-2027.pdf) marks hotel shuttles near the southwest corner of the hall beside [Diamond Lot](https://www.openstreetmap.org/way/1137011902). The [2027 transport flyer](https://www.ces.tech/media/ujcpm5xz/final-ces-2027-transportation-flyer_1022.pdf?v=639288840999700000#page=1) lists routes 1–8 at West and South halls. Its [second page](https://www.ces.tech/media/ujcpm5xz/final-ces-2027-transportation-flyer_1022.pdf?v=639288840999700000#page=2) gives exhibit hours. All times below are Pacific standard time (UTC−8) in January 2027. End times are exclusive.

| Date | Inbound every 20 min | Every 30 min | Outbound every 20 min | Exhibits |
| --- | --- | --- | --- | --- |
| Tue 5 | — | 08:00–18:00 all eight | — | Closed |
| Wed 6 | 07:30–10:30 | 10:30–16:00 route 7 | 16:00–18:30 | 10:00–18:00 |
| Thu 7 and Fri 8 | 07:30–10:30 | 10:30–16:00 route 7 | 16:00–18:30 | 09:00–18:00 |
| Sat 9 | 07:30–10:30 | 10:30–14:00 route 7 | 14:00–16:30 | 09:00–16:00 |

[Service](../src/lvccservice.blood) starts and stops on the selected civil date. Short journeys use the city’s motion clock during accelerated travel and the same half-second handoff on release. Each active route follows the indicated headway. Illustrative offsets spread the eight services evenly around the interval, with route 7 first to preserve its cadence through both schedule changes. There is no repeat in 2028. Tech Express, the airport shuttle, freight, setup crews and private hotel operations are outside this model.

[Movement](../src/lvcccurb.blood) follows [the one-way turn](https://www.openstreetmap.org/way/948544683) and [west drive](https://www.openstreetmap.org/way/948544679) northward to a representative bay 102 m from the first modeled point. The campus map is schematic. The exact bay, vehicle paths within the drive, 12 m coach, speed up to 3.6 m/s, 63-second dwell and 20 m walk from the door to [the sidewalk](https://www.openstreetmap.org/way/1214766439) are estimates. The 1.4 m shift to the west side of that sidewalk keeps the characters clear of the roof. Each passenger character represents a small party. Six parties disperse or queue per peak coach. Mixed visits have three each way. Additional two-way walkers appear only during exhibit hours. These are simulated flows without live vehicle or attendance data.

## Replays and limits

Run `blood test --release` and the four offline commands `--north-check`, `--south-check`, `--event-check` and `--newyear-check` with the registered maps. [Geometry tests](../src/lvcctests.blood) check the site guard, roof, openings and damage at all four camera parities. [Service tests](../src/lvccservicetests.blood) cover each minute of the five dates, every route interval, braking, boarding order, rewinds, release and nearby quiet days.

| West Hall replay | UTC milliseconds | What to check |
| --- | ---: | --- |
| January 4 at 08:30 | 1799080200000 | No CES activity |
| January 5 at 08:00 | 1799164800000 | First pre-show coach |
| January 6 at 08:30 | 1799253000000 | Arrivals, first party at +32 s |
| January 6 at 12:00 | 1799265600000 | Through route 7 and pedestrians |
| January 6 at 17:00 | 1799283600000 | Boarding, last group clears at +86.25 s |
| January 6 at 18:30 | 1799289000000 | Curb clear |

In the private macOS replay against `1a928d2`, both registered maps loaded 11,059 detail samples and a different survey enabled none. Both maps passed 36 scalar-map comparisons and 117 full redraws. Of the 41 v2 command-line frames, 34 were byte-identical. The six `north-join` and `north-strat` views and the right edge of `newyear-north` changed only in the hall’s glyphs. The mobile layer was inactive on these dates. Blood 0.0.22 passed 674 native tests with two Linux-only cases skipped, plus 653 portable tests and the four unchanged proof hashes.

To check isolation, compare unprojected day and night crops before and after at an even camera origin. The same 9,404 source samples change, bounded by x = 536…716, y = −228…−107. Each sample covers four native pixels. At odd camera origins include the adjacent sample on the interpolated axis before grouping pixels into 5 × 7 glyphs. Of 37,616 underlying half-samples, 2,483 belong to [the earlier entrance roof](https://www.openstreetmap.org/way/948545269) and the rest have no elevated owner. The 54 samples marked paved or curb fall on [an indoor escalator](https://www.openstreetmap.org/way/1549198119). The [connector](https://www.openstreetmap.org/way/948545266), outdoor streets and sidewalks stay clear.

The movement check sampled each of the four operating modes every 25 ms for a complete 20- or 30-minute cycle. The 240,000 samples touched 989 distinct desktop pixels, all outside the new relief and all other elevated surfaces. The replay matched 1,040 fresh redraws on 26 cameras and 882 accelerated and release frames. Clipping and all 35 alignments within a glyph matched per-pixel drawing in 385 views, including every damage bit. Grouping damage by glyph reduced the median local detail time from 102 to 56 μs across six alternating runs of 800 draws. This measures the fully visible detail pass alone.

Recheck the footprints and surface masks before adding a new survey fingerprint. A published bay-level dispatch plan or dated vehicle observations would improve the curb offsets and dwell model. Verify freight access and move-in timing separately before showing setup vehicles.
