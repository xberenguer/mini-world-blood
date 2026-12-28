# Stock cars at Las Vegas Motor Speedway

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791150723500,-930,-12108"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-speedway.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-speedway.gif?v=28r2" alt="The group of cars follows the bank through the north bend of the main oval." width="510"></picture></a>

[Watch the turn](https://xberenguer.github.io/mini-world-blood/#view=1791150723500,-930,-12108) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-speedway-view.webp?v=28r2) · 1.32× speed · Oct 4, 2026 · 2:52 PM PDT

Follow a bright group into the banked north turn. Under yellow the
cars slow and gather behind the leader. They spread out again when
racing resumes.

## Offline regional replay

Use pan `-930 -12108` to see the whole oval. This command writes
a native ASCII frame to `view-proof.ppm` on the regional survey.

```sh
./projector --mountain-proof 1791150729660 -930 -12108
```

For the bend, take 113 frames from `1791150723500` with whole-cell
crop `257 78 51 22` and 110 ms steps. The first two frames hold an empty turn as the
cars approach. Frame 56 catches the pack.

| Pacific time in 2026 | UTC milliseconds | Look for |
| --- | --- | --- |
| October 4 at 2:30 pm | `1791149400000` | Empty oval before the green flag |
| October 4 at 2:52 pm | `1791150720000` | Fast group on the right |
| October 4 at 2:52:18.5 pm | `1791150738500` | Cars between the grandstands and pit road |
| October 4 at 3:07 pm | `1791151620000` | Compact group and amber signals |
| October 4 at 3:11 pm | `1791151860000` | Restart and increasing gaps |
| October 3 at 6:35 pm | `1791077700000` | Evening running |

## Along the frontstretch

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791150738500,-930,-12108"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-speedway-stands.webp?v=28n1" alt="The infield pit road runs across from the frontstretch seating sections on race day." width="840"></a>

[Inspect the Speedway grounds](https://xberenguer.github.io/mini-world-blood/#view=1791150738500,-930,-12108) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-speedway-stands.webp?v=28n1) · Oct 4, 2026 · 2:52 PM PDT

Keep the same camera and look at the left side of the oval. The wider
curve is the grandstand. The narrow, striped road on the infield side
of the grass is pit road. Use whole-cell crop `200 83 48 71` to frame
all three seating sections and the pit entrances.

```sh
./projector --mountain-proof 1791150738500 -930 -12108
```

Pit road follows the mapped [entry from Turn 4](https://www.openstreetmap.org/way/27545409),
[middle stretch](https://www.openstreetmap.org/way/1548033198) and
[exit toward Turn 1](https://www.openstreetmap.org/way/1548033197),
about 926 metres in all. The [October 4 stall chart](https://www.jayski.com/wp-content/uploads/sites/31/2026/10/3/12631_PITSTALL.pdf)
numbers 43 boxes. Their spacing here is illustrative. The low wall
and paved apron follow the infield side of the lane, clear of the
[Media Center](https://www.openstreetmap.org/way/51319167).

The [lower terraces](../src/valleyspeedwaygrounds.blood) stay inside
[Section 1](https://www.openstreetmap.org/way/265375511),
[Section 2](https://www.openstreetmap.org/way/265375512) and
[Section 3](https://www.openstreetmap.org/way/265375513).
Cross-sections of the [2022 USGS survey](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22)
show seating climbing roughly 8 to 21 metres above the local ground
between 24 and 54 metres outside the racing line. Seven bands suggest
the tiers. Their colours and aisle intervals are modeled. The upper
roofs, gaps between sections and separate access buildings retain the
regional survey. Both the pit road and terraces follow daylight. At
`1791176400000`, 10 pm that evening, they add no lighting.

## Race reports

The [track's October announcement](https://www.lvms.com/media/news/chase-nascar-returns-las-vegas-motor-speedway-one-month.html)
gave 4:30 pm Saturday and 2:30 pm Sunday. The model uses the later
green flags in the completed races. Each start and caution interval
comes from FOX Sports in Eastern time, converted to Pacific time.
The linked race results supply elapsed time and lap totals.

| Date and race log | Local green | Duration from results | Total laps | Cautions | Laps under yellow |
| --- | --- | --- | --- | --- | --- |
| [March 14](https://www.foxsports.com/nascar/the-liuna-nascar-oreilly-auto-parts-series-mar-14-2026-racetrax-6133) | 2:36 pm | [2h 34m 05s](https://www.jayski.com/wp-content/uploads/sites/31/2026/3/14/5-noaps-2026-results.pdf) | 200 | 8 | 42 |
| [March 15](https://www.foxsports.com/nascar/pennzoil-400-presented-by-jiffy-lube-nascar-cup-series-mar-15-2026-racetrax-6087) | 1:13 pm | [2h 41m 17s](https://www.jayski.com/wp-content/uploads/sites/31/2026/3/15/12605_UNOFFRES.pdf) | 267 | 3 | 20 |
| [October 3](https://www.foxsports.com/nascar/nascar-oreilly-auto-parts-series-race-at-las-vegas-nascar-oreilly-auto-parts-series-oct-03-2026-racetrax-6134) | 4:45 pm | [2h 13m 38s](https://www.jayski.com/wp-content/uploads/sites/31/2026/10/4/28-noaps-2026-results-i.pdf) | 201 | 3 | 21 |
| [October 4](https://www.foxsports.com/nascar/south-point-400-nascar-cup-series-oct-04-2026-racetrax-6088) | 2:40 pm | [2h 43m 04s](https://www.jayski.com/wp-content/uploads/sites/31/2026/10/4/12631_UNOFFRES.pdf) | 267 | 4 | 21 |

Flag times have minute precision. The [simulation](../src/valleyspeedway.blood)
uses the beginning of each reported minute. On March 14 the first
caution shares the start minute, so the scene opens under yellow.
The model apportions green and yellow laps over their respective
intervals, easing each speed change over eight seconds and adjusting
the gaps over a minute. Only these four races activate the cars.

The 18 anonymous cars represent part of the field. Their positions,
lanes, paint, lighting and marshal signals are illustrative. The scene
omits individual drivers, pit stops and incidents.

## The main oval

Three one-way sections close the main oval. The [north bend](https://www.openstreetmap.org/way/27545411),
[short connector](https://www.openstreetmap.org/way/1548033196)
and [south bend](https://www.openstreetmap.org/way/1548033195)
follow the main track, separate from pit road, the smaller circuit and
the infield road course. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The [venue](https://www.lvms.com/tracks/) describes a 1.5-mile oval
with 20-degree banking in the turns. The mapped line measures about
2,478 m in UTM zone 11N. Its 64 equally spaced samples define a smooth
closed curve. Lap timing follows the official race totals.

Fitting the cross-track slope at 32 stations to [USGS 3DEP Clark County
lidar](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22)
from 2022 gives grades near 36 percent in both turns, about 20 degrees.
The surface and cars share that slope and the normal map projection.
Four checks of local blocks in `basin.bin` protect the alignment.
The [tests](../src/valleyspeedwaytests.blood) check all four races by
the second, total laps, flag transitions, closure of the curve and
absent data. Everything passes through the ordinary printable ASCII fit.

## From empty track to caution

Choose **Las Vegas Motor Speedway** in **Mountains & Lake Mead** for the current time. These two views use the same camera on race day. The replay shows a representative group of cars.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791149400000,-930,-12108"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-oval-quiet.webp?v=28r2" alt="The full oval before the simulated race starts." width="780"></a>

[Compare the quiet circuit](https://xberenguer.github.io/mini-world-blood/#view=1791149400000,-930,-12108) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-oval-quiet.webp?v=28r2) · Oct 4, 2026 · 2:30 PM PDT

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791151620000,-930,-12108"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-oval-yellow.webp?v=28r2" alt="Cars draw together on the full oval under a modeled caution." width="780"></a>

[Look for the field under yellow](https://xberenguer.github.io/mini-world-blood/#view=1791151620000,-930,-12108) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-oval-yellow.webp?v=28r2) · Oct 4, 2026 · 3:07 PM PDT
