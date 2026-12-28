# Bighorns above the courts

<a href="https://xberenguer.github.io/mini-world-blood/#view=1784497382000,24458,-6118"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-hemenway.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-hemenway.gif?v=28r2" alt="Pale bighorn sheep pause and graze on the grass above the courts in Hemenway Valley Park." width="510"></picture></a>

[Watch the herd](https://xberenguer.github.io/mini-world-blood/#view=1784497382000,24458,-6118) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-hemenway-view.webp?v=28r2) · 6.7× speed · Jul 19, 2026 · 2:43 PM PDT

A few pale backs move across the grass. One pauses and raises its head
while the others keep grazing.

## Offline regional replay

Find Hemenway Valley Park in Boulder City at pan `24458 -6118` with the
regional map and `basin.bin`. Look on the lawn immediately above the two
blue patches of court. At this scale a sheep occupies about one character.
The bright rump makes it easier to follow a turn.

```sh
./projector --mountain-proof 1784497410000 24458 -6118
```

This writes one verified frame to `view-proof.ppm`. For a moving example,
start at `1784497382000` and take 96 frames at 560 ms intervals using the
whole-cell crop `231 105 51 22`. Each visit in the table is simulated.

| Boulder City time in 2026 | UTC milliseconds | On the lawn |
| --- | --- | --- |
| June 21 at 9:38:30 am | `1782059910000` | Six moving across the grass |
| July 19 at 9:30 am | `1784478600000` | No sheep during the morning talk |
| July 19 at 2:43:30 pm | `1784497410000` | Six grazing, some staying near the trees |
| July 19 at 3:12 pm | `1784499120000` | The last one has gone |
| December 15 at 8:20:30 am | `1797351630000` | A pair in winter |
| December 27 at noon | `1798401600000` | A quiet day |

## What brings the herd here

[Boulder City](https://www.bcnv.org/Facilities/Facility/Details/Hemenway-Park-10)
describes the park and the wild bighorns that come down for water and
grass. A [Nevada wildlife educator](https://bouldercityreview.com/news/a-look-at-hemenway-parks-popular-visitors-76373/)
explains how summer shade, irrigation and the availability of forage
on the mountain affect visits. Some animals can visit year-round.

The [Nevada Department of Wildlife](https://www.ndow.org/events/bighorn-sheep-table-chat-20/)
listed a morning talk on July 19, 2026 and cautioned that the herd might
stay away. The replay illustrates that possibility. Actual sightings on
that date are unknown. The scene models only the visiting sheep.

## How the visits work

The [model](../src/valleyherd.blood) draws one chance per local day,
highest in July and lowest in January. A successful draw places two to
six animals on the lawn for part of the day. They appear and leave at
different times, pause between steps and occasionally lift their heads.
Some take shorter steps near the trees on warm afternoons. The
[white rump and brown coat](https://www.nps.gov/teachers/classrooms/bighorn-sheep.htm)
are colour cues. Group sizes, seasonal odds, timing, shade preference and
paths are illustrative. The simulation receives no camera or tracking feed.

The [park boundary](https://www.openstreetmap.org/way/158249732) and
[Lake View Path](https://www.openstreetmap.org/way/1217406248) locate
the open ground. Geometry ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The scene checks two rows of four 8 × 8 blocks in regional section
`124 31` before painting the animals. If the neighbourhood survey is
missing or those blocks change, the herd stays hidden. Recheck the
patches against the paths, courts and shelters before accepting a new
survey.

The [tests](../src/valleyherdtests.blood) cover 2026, both ends of a
visit, individual motion, absent data and clipping on all four sides.
A replay at the eastern map limit also keeps the herd in view.
