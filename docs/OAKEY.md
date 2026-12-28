# Two nights at the Magical Forest

A pale headlamp threads through the holiday trees with two colored carriages behind it.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798427054000,-4860,540"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/oakey.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/oakey.gif?v=75324cd" alt="A miniature train winds through the lit grove at Opportunity Village." width="680"></picture></a>

[Ride through the Magical Forest](https://xberenguer.github.io/mini-world-blood/#view=1798427054000,-4860,540) · December 27, 2026 shortly after 7 p.m.

Pan to `-4860 540` on the matching West survey. Look just above West
Oakey Boulevard for a patch of holiday lights. On the left, an ivory
headlamp pulls two colored carriages through the grove. The diagonal
ribbon of light below follows the Avalanche Slide. A second group of
lights marks the midway to the right.

Use whole cells `239 111 35 18`. Start at either 7:04:08 PM example
and play 48 frames at 500 ms per frame to follow the train. All dates
and times in the first column are local to Las Vegas.

| Visit | UTC milliseconds | What to watch |
| --- | --- | --- |
| October 31, 2026 at 7:04:08 PM | 1793498648000 | Orange and violet lights with a green and orange train |
| December 25 at 7:04:08 PM | 1798254248000 | A dark park between two runs |
| December 27 at 7:04:08 PM | 1798427048000 | Red and green lights with a blue and red train |
| December 27 at 9 PM | 1798434000000 | The two cream ticket lamps at the upper left go dark while the ride continues |
| December 31 at 8:30 PM | 1798777800000 | Early close |
| January 1, 2027 at 7:04 PM | 1798859040000 | Final evening |
| January 2 at 7:04 PM | 1798945440000 | The regular neighborhood returns |

## Published dates

Opportunity Village gives these hours for the grounds at 6300 W Oakey
Boulevard. Both events open at 5:30 PM and stop selling tickets half
an hour before closing. The two calendars cover 58 evenings. Checked
December 28, 2026. They describe scheduled operations. Recheck the
organizer for changes and for any future season.

* [HallOVeen](https://www.opportunityvillage.org/ovevents/halloveen)
  runs October 2–4 and October 9–31, 2026. It closes at 9 PM Sunday
  through Thursday and 9:30 PM Friday and Saturday.
* [Magical Forest](https://www.opportunityvillage.org/ovevents/magical-forest--)
  runs November 27–29, December 3–24 and December 26 through January 1,
  2027. It closes at 9:30 PM except for the 8:30 PM finishes on
  December 24 and 31. The organizer's December listing includes
  December 7–9. December 25 is dark.

## The site and the model

The [2026 park plan](https://www.opportunityvillage.org/wp-content/uploads/2026/09/2026-Halloveen-Park-Map-4.pdf)
places the train west of the main walk, with the train entrance at
the south of the grove, the box office toward the north and the slide
along Oakey. The organizer lists the Forest Express and slide in both
seasons. Geometry comes from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
in the December 26, 2026 Nevada survey.

* The [campus outline](https://www.openstreetmap.org/way/850566866)
  contains both the grove and the [eastern attraction area](https://www.openstreetmap.org/way/503333864).
  That smaller named polygon covers only part of the festivities.
* The [slide](https://www.openstreetmap.org/way/1427600252) supplies
  its two endpoints. Eight local daylight patches register the site.
  Every point of light checks the West ground mask before drawing.

The train follows a simulated loop in the clear part of the grove.
Each trip takes 41 seconds followed by a seven-second stop. The colors,
bulb positions, box office lamps and slide light sequence are original
illustrations. A brief warmup and last-run interval shorten the train
service. Simulated rain and storms fade the train out while the lights
stay on. The local clock drives the scene without any live connection
to the park.

## Checks

Run `blood test --release --guard -k "Oakey forest"`, then
`./projector --survey-check` for the public maps and
`./projector --ascii-check` with the matching illustrated plates.
The tests cover the schedule, weather, camera edges, rewind, the
train's return and the covered-ground mask.

A local release probe checked all nine central samples of the engine
every 50 ms for one circuit. All 960 positions cleared the West ground
mask. The 120 cached and fresh public frame pairs matched. On this Mac,
the open scene took about 14 microseconds per foreground draw, excluding
the rest of the district and glyph fitting. The illustrated and public
checks each covered 306 frames. The next site to investigate is the
roadside sign at The Orleans.
