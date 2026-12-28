# First drive at Sunset Park

A pink disc bends away from the long tee and skips across the grass.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1774713605300,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/long-drive.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/long-drive.gif?v=75324cd" alt="A pink disc crosses the green fairway from the upper right toward the basket at lower left." width="650"></picture></a>

[Replay the opening drive](https://xberenguer.github.io/mini-world-blood/#view=1774713605300,6072,365) · The long tee at the March 28 Spring Fling.

Use pan `6072 365` with the Valley map. The whole-cell crop
`195 104 34 17` frames the lawn between the pickleball courts and
their western parking lot. Follow a pink disc from upper right to
lower left. It bends, skips on the grass and waits. The blue jacket
catches up and a shorter throw reaches the gold rim. The player
retrieves the disc and heads toward the next tee.

| Las Vegas time in 2026 | UTC milliseconds | What to watch |
| --- | --- | --- |
| Mar 28 at 8:59:59 AM | 1774713599000 | Before round one |
| Mar 28 at 9:00:07.300 AM | 1774713607300 | Pink disc from the long tournament tee |
| Mar 28 at 9:00:11.800 AM | 1774713611800 | The disc rests short of the basket |
| Mar 28 at 9:01:08.500 AM | 1774713668500 | The putt |
| Mar 28 at noon | 1774724400000 | Estimated lunch break |
| Mar 28 at 1:00:07.300 PM | 1774728007300 | Turquoise disc from the short tee |
| Jul 4 at 9:00:07.500 AM | 1783180807500 | A longer ordinary drive |
| Jul 4 at 3:00:07.500 PM | 1783202407500 | A quiet hot afternoon |

For a slow look at either tournament drive, start at `1774713603900`
or `1774728003900` for 68 frames at 100 ms. To follow the first player
all the way to the basket use 90 frames at 1,000 ms from `1774713600000`.

## Why the tees change

The [March 28 Spring Fling](https://www.discgolfscene.com/tournament/Player_Two_Presents_Spring_Fling_at_Sunset_Park_Sponsored_by_MVP_Disc_Sports_2026)
was a [PDGA event](https://www.pdga.com/tour/event/99939). Its
[official caddy book](https://m.discgolfscene.com/tournament-docs/107601/player-two-presents-spring-fling-at-sunset-park-3115-2026-spring-fling-at-sunset-park-caddy-book.pdf)
gives a 9 AM start. Lunch at noon, the 1 PM restart and 4 PM finish
were estimates. Actual restart depended on the first round finishing.
Hole one used a 280 ft tee for pool A and 240 ft for pool B. The courts
and parking lot were out of bounds. The model alternates these tees
in ten-minute slots during both rounds. The first drive after lunch
shows the short tee. The order, attendance, flight, skip and successful
putt are illustrative. No actual scores or individual plays are used.

The [Halloween Classic](https://www.discgolfscene.com/tournament/Las_Vegas_Halloween_Classic_2026)
used a different [tournament layout](https://www.pdga.com/tour/event/102197).
This model omits October 22 practice and the October 23–25 rounds in 2026.
Neither event repeats automatically.

## Finding the fairway

[Clark County](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/area_reservations/sunset-park-webpage)
places disc golf along Eastern Avenue. Its park summary says 27 holes
while the [county course map](https://www.clarkcountynv.gov/assets/documents/government/departments/parks___recreation/services/area_reservations/sunsetpark-discgolf-map.pdf)
dated January 2022 and the [UDisc main layout](https://udisc.com/courses/sunset-park-Wrge)
show 24. Only the first fairway is used here. The main layout gives
368 ft. The older [directory point](https://www.pdga.com/course-directory/course/sunset-park-0?qt-course_node=0)
is near the west end. The county plan shows play toward that end.

The December 26, 2026 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
survey gives the [parking boundary](https://www.openstreetmap.org/way/305179041)
and [court area](https://www.openstreetmap.org/way/1447183728).
The [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tile `m_3611564_nw_11_060_20240516` shows the grassy corridor at
60 cm nominal resolution. The tee near 36.06874, -115.11677, heading,
basket positions and curve around the trees are estimates. Recheck
these against any new course diagram or surveyed tee and pin points.

## Ordinary play

The [county gate notice](https://www.clarkcountynv.gov/news/100825-sunset-park-gates)
confirms 6 AM to 11 PM. Within those hours the model uses daylight
only. Weekend mornings have more players. A repeatable draw per
ten-minute slot uses the shared [seasonal heat estimate](BREEZE.md).
A wet or stormy scene reduces play, crosswind shifts the disc in
flight, and cloud cover softens the moving shadow. These choices
do not establish a real closure or report actual conditions.

Public sources were checked December 28, 2026. Check the course
and organizer before adding another tournament or changing tees.

## Checks

Run `blood test --release --guard -k 'Sunset disc golf'`. Four tests
cover both rounds, the date boundary, a leap day, winter light, summer
heat, rain, wind, distance, landing, the putt, clipped and odd cameras,
a rewind and foreground damage. Path checks sample all three layouts
every 100 ms in three wind conditions. A local check found all
2,107 sunlight samples in the viewing area clear. The foreground
took roughly 3 to 4 microseconds per active draw in release probes,
excluding registration, district work and the ASCII fit. The public
comparison matched 120 cached and fresh frame pairs.

Run `./projector --survey-check` using public maps and
`./projector --ascii-check` with the matching illustrated plates.
Both include the drive, lunch break and second-round putt.
The local macOS release passed 1,568 guards and 351 frames per
ASCII check. Two Linux-specific tests were skipped on macOS.
