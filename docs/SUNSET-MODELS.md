# Radio-controlled boats at Sunset Park

Seven model boats round the first turn at Sunset Park.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1775930760000,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sunset-race.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-race.gif?v=vegas1" alt="Small coloured hulls leave short streaks of foam as they race clockwise across the dark pond." width="720"></picture></a>

[See the race start](https://xberenguer.github.io/mini-world-blood/#view=1775930760000,6072,365) · The April 11, 2026 heat sets the timing. The boats follow simulated paths.

[Clark County](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/area_reservations/sunset-park-webpage) lists an RC boat ramp at Sunset Park. [Nevada Department of Wildlife](https://www.ndow.org/waters/sunset-park-pond/) describes a 14-acre pond and possible fishing closures along the southwest bank during model boat events. The scene draws miniature powered craft on this pond. I found no confirmed sail regatta at this site.

## Race records

The [District 19 announcement](https://www.namba19.com/news-items.html) moved the 2026 Las Vegas race to April 11–12. The four linked LiveRC events each identify Sunset Park Las Vegas in the race track field, despite the Tempe name in the hosting site's heading. The [2027 calendar](https://www.namba19.com/schedule.html) lists Las Vegas on May 22–23 without confirming this pond or individual heats. There is no programmed 2027 race.

| Pacific date and results | First to last listed start | Heats | Boats with a timed lap | Laps |
| --- | --- | ---: | ---: | ---: |
| [May 3, 2025](https://namba19.liverc.com/results/?id=466460&p=view_event) | 08:08–17:40 | 67 | 298 | 1,538 |
| [May 4, 2025](https://namba19.liverc.com/results/?id=466459&p=view_event) | 08:05–15:33 | 45 | 205 | 976 |
| [April 11, 2026](https://namba19.liverc.com/results/?id=497598&p=view_event) | 08:05–16:54 | 47 | 218 | 975 |
| [April 12, 2026](https://namba19.liverc.com/results/?id=497600&p=view_event) | 08:04–14:12 | 38 | 172 | 786 |
| Total | | 197 | 893 | 4,275 |

[Heat data](../src/pondheats.blood) retain each displayed minute and aggregate timed results. Count each boat once per heat, grouping by completed laps. Among the boats that reached the longest distance, round the earliest, mean and latest elapsed times to tenths of a second. For example, the [11:06 Sportsman Mono heat](https://namba19.liverc.com/results/?id=6679983&p=view_race_result) had three boats complete two laps and four complete six. The latter group took 113.8–158.4 seconds with a mean of 127.3. The [08:54 Sport Hydro heat](https://namba19.liverc.com/results/?id=6671088&p=view_race_result) the next day recorded only one lap per boat.

[Playback](../src/pondrun.blood) treats listed minutes as local Pacific starts at second zero. It preserves the lap histogram, both ends of the finish window and its approximate mean. Shorter runs use an estimated lap time within 4% of the full-distance average. The model assigns anonymous lanes, hull colors and continuous paths for each heat. It has no participant data, actual trajectories or live race feed. Activity fades at the start and finish of each run. Gaps between heats stay clear.

## Course and other dates

[NAMBA section 13, pp. 2–4](https://namba.com/content/library/rules/rulebook_update_2026-1.pdf#page=4) describes clockwise turns and a one-mile example over six laps. Use its 330 ft straights and five buoys per bend at about 34.775 ft radius. Boats round the outside on 11.8–20.8 m radii, slowing through the turns. The location and orientation within the pond are estimated. A subpixel hull highlight and short curved foam trail keep the craft small at map scale.

The [Las Vegas Review-Journal](https://neon.reviewjournal.com/?p=2279594) describes recreational model boating and [a local hobby shop](https://www.friendlyhobbies.com/blogs/our-blog/best-remote-control-boat-for-beginners) cites the pond and typical battery durations around 15–20 minutes. The county lists park hours of 06:00–23:00. No verified practice timetable is available. The pond stays clear outside the listed heats. Activity fades as rain or wind increases, disappearing during storms, heavy rain or wind around 15 kt.

[Drawing and clipping](../src/pondink.blood) use the existing [pond](https://www.openstreetmap.org/relation/3214896), [shore](https://www.openstreetmap.org/way/27696978) and [island](https://www.openstreetmap.org/way/238471947) from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Four small registration patches recognize the original day survey and its measured 2024 water palette. Unknown terrain stays untouched. Every sample under a changed 5 × 7 glyph must be water, including adjacent samples on half-step pans.

Follow the [outside wake through both bends](MOMENTS.md#sunset-park) in the one-lap heat on April 12, 2026.

## Checks

Run `blood test --release --guard -k 'Sunset models'`. On the valley map use camera offset (6072, 365). The following times are Unix milliseconds.

| Time | Expected activity |
| ---: | --- |
| 1775930759000 | Clear just before the listed start |
| 1775930768000 | Seven timed boats in a first-lap group |
| 1775930840000 | Four boats spread around the race course |
| 1775930918400 | The last six-lap finisher has cleared |
| 1798408868000 | No listed heat, water clear |

Against `5703728`, 30 fixed public frames per survey kept identical checksums outside the pond crop. Every changed glyph inside passed an independent check of every underlying water sample. The four-boat frame changed 802 pixels on the measured palette. A sweep across 140 camera alignments and 1,024 points on each of ten curves found no missing bow samples on either survey. Future confirmed heat records can extend the table without introducing an annual repeat.
