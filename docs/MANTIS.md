# The Mantis at Downtown Container Park

One antenna flares, then the other. The pavement catches the glow.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798425000200,-1088,-3276"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/mantis.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/mantis.gif?v=vegas1" alt="Twin orange plumes rise over the Mantis at the Container Park entrance." width="650"></picture></a>

[Replay both bursts](https://xberenguer.github.io/mini-world-blood/#view=1798425000200,-1088,-3276) · Give the sculpture four seconds after opening the scene.

Follow [East Fremont's walkers](NORTHWALK.md) toward 7th Street.
At display pan `-1088 -3276`, watch the small green lights near the
middle of the view. Try Sunday, December 27, 2026 at 6:30 p.m.
Las Vegas time. Wait four seconds. The two antennae throw orange
plumes in sequence and the pavement briefly catches the glow. The
walkers still decide for themselves when to stop for a photo.

## Where and when

The [park's published hours](https://downtowncontainerpark.com/) put
the Mantis program at sunset on Wednesday, Thursday and Sunday until
10 p.m. On Friday and Saturday it runs until 1 a.m. The next hour
after midnight belongs to the preceding evening. Monday and Tuesday
have no regular display. The time of sunset comes from the existing
Las Vegas solar clock. Retail hours remain separate.

The [park’s dated listing](https://downtowncontainerpark.com/events/community-sunset-drum-circle)
gave 4:30 to 11 p.m. for Sunday, December 27 and Wednesday, December 30,
2026, weather permitting. The page changes dates. Only these two
evenings use that window. The
[Christmas Eve early close](https://downtowncontainerpark.com/events/closing-early-christmas-eve-2026)
at 5 p.m. and the [Christmas closure](https://downtowncontainerpark.com/events/closed-christmas-day-2026)
also apply only to 2026. Check the park's calendar before adding
later holiday changes.

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
place the [sculpture](https://www.openstreetmap.org/node/4728579498)
at the entrance. The park describes it as 40 feet tall and 30 feet
wide. At this scale a few steel-coloured strokes fit into about seven
display rows. The north survey's daylight and night samples identify
the site. Its building cover clips the sculpture and each moving
sample before the final ASCII fit.

## The illustrated sequence

The time of each burst is simulated. At even-numbered minutes the two
plumes take turns, meet briefly and die back. Some cycles have a second,
shorter pair. The flame shapes, colours, reach and intervals are
illustrative. The sequence is silent and repeats after rewinding to
the same instant and conditions.

The advertised show is weather dependent. With the city's weather
input, the model bends the plumes slightly in a breeze and quiets them
during rain, thunder or high wind. These thresholds are estimates.
The model has no live cancellation feed. The sculpture stays in the
plaza when the fire is off.

## Replay and checks

A full-cell crop starts at column 239, row 108 and spans 33 columns
by 14 rows. All three December shots use the same local Sunday.

| UTC in 2026 | Unix milliseconds | What to look for |
| --- | --- | --- |
| December 28 02:30:00 | 1798425000000 | Quiet antennae |
| December 28 02:30:04.2 | 1798425004200 | Two plumes and the reflection below |
| December 28 02:30:08 | 1798425008000 | The light has receded |
| July 19 02:30:04 | 1784428204000 | Still waiting for sunset |
| July 19 07:30:04 | 1784446204000 | Saturday's display after midnight |

Run `blood test --release --guard -k 'Container Park'` for the sunset
calendar, holiday exceptions, repeated hour, visitor stop, weather,
both camera parities and ASCII. A prepared north and valley survey
also exercises an active burst in `./projector --ascii-check`.
The next site to check is an everyday neighborhood activity away
from the Downtown attractions.
