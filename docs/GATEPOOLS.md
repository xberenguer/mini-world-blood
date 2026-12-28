# Two pools at Spanish Trail

One red cap turns at the wall on a December morning.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798391233500,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.gif?v=75324cd" alt="A red swim cap moves back and forth across the turquoise pool beside the west gate." width="650"></picture></a>

[Watch the winter lap](https://xberenguer.github.io/mini-world-blood/#view=1798391233500,-2880,3984) · Try the west gate beside the courts on December 27.

Choose **Spanish Trail** at pan `-2880 3984` with the matching Valley
and West sheets. Look for two small turquoise pools beside the tennis
courts. The red cap at the western pool runs short laps all year.
Across the course, the eastern pool has a shorter season. On some
summer mornings a violet and a pink cap move in step there.

## Replay

Across the course in July, two swimmers move in time.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1783267639500,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/east-pair.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/east-pair.gif?v=75324cd" alt="Violet and pink caps move together at the edge of the eastern pool." width="650"></picture></a>

[Watch the exercise pair](https://xberenguer.github.io/mini-world-blood/#view=1783267639500,-2880,3984) · Visit the east gate on July 5 at 9:07 a.m.

Use whole cells `91 152 34 17` for the west gate and `249 64 34 16`
for the east gate. At the July time, advance about 500 ms per frame
for 40 frames to follow the lap through a turn and see the synchronized
movements. All times are clear-sky examples in Las Vegas in 2026.

| Local date and time | UTC milliseconds | West gate | East gate |
| --- | --- | --- | --- |
| March 31 at 9:07:08 AM | 1774973228000 | Red cap | Outside the season |
| April 1 at 9:22:08 AM | 1775060528000 | Red cap | Exercise pair |
| July 5 at 9:07:08 AM | 1783267628000 | Red cap | Exercise pair |
| July 18 at 3:07:08 PM | 1784412428000 | Quiet in the heat | Quiet in the heat |
| October 31 at 9:22:08 AM | 1793463728000 | Red cap | One swimmer |
| November 1 at 9:22:08 AM | 1793553728000 | Red cap | Outside the season |
| December 27 at 9:07:08 AM | 1798391228000 | Red cap | Outside the season |

## Published seasons and map evidence

The [club's amenities page](https://www.spanishtrailcc.com/Club/Amenities)
lists 12 lighted tennis courts and two heated pools. It gives year-round
swimming for the west gate and April through October for the east.
It also mentions water aerobics. The club's separate spas have their
own year-round operation and remain outside this model. Checked
December 28, 2026. Recheck the club before the next spring opening.

Two groups of courts on the December 26 Nevada survey match these
locations and the advertised court total.

* [West gate pool](https://www.openstreetmap.org/way/1008718205)
  lies beside four tennis courts at the [Spanish Gate Drive fitness
  centre](https://www.aquaticsconnect.com/las-vegas/places-to-swim/spanish-trail-fitness-center).
* [East gate pool](https://www.openstreetmap.org/way/1008228506)
  lies beside eight tennis courts near the [Mission Hills Drive
  tennis facility](https://ustanevada.com/articles/2019/nov/11/2020_captains_responsibilities/directions_to_tennis_facilities.pdf#page=5).

Geometry comes from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The two pools span different [course surveys](SPANISHTRAIL.md).
Each independently checks six small daylight patches before showing
activity. Project each basin in display coordinates and retain the
uncovered water inside the outline. The west mask accepts 73 points
and the east accepts 67. Every mark, including a spray or hand at a
turn, stops at these limits. No residential pools change.

## Simulated use

The club does not provide a public class timetable on that page.
The display assumes daylight use between 6:30 AM and 7 PM, starting
at least 20 minutes after sunrise and ending at least 10 minutes
before sunset. Visits use reproducible 15-minute slots. Short fades
separate them. Weekends are busier. The [local heat estimate](BREEZE.md)
reduces visits in very hot or cold conditions. Storms and rain can
clear both pools without changing the underlying seasonal rule.

One swimmer turns every 20 seconds at the west gate and every
18 seconds at the east gate. During some eastern morning slots an
exercise pair takes two arm sweeps with each coordinated step out
and back. Assigning this activity to the east, its rhythm and the
attendance are illustrative. There are no live access or identity
records. The water surface remains visible during quiet periods.

## Checks

Run `blood test --release --guard -k "Spanish Trail pools"` and
`./projector --ascii-check` with the matching illustrated plates and
surveys. Check the month changes, the clock change on November 1,
partial and odd camera positions, both turns and every mask row.
The illustrated and public survey checks each covered 291 frames.
On the public survey, 120 pairs of cached and fresh frames matched.
The three active caps took about 14 microseconds per draw in a local
release probe. That excludes the rest of the district and glyph fit.
The next candidate is a daily detail near a neighborhood shop.
