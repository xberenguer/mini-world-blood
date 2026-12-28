# Cycling past Calico Hills

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798393044000,-14394,7460"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-calico.webp?v=28r1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-calico.gif?v=28r1" alt="An orange cyclist and a turquoise cyclist climb the bend in Scenic Drive at Red Rock Canyon." width="510"></picture></a>

[Find the second cyclist](https://xberenguer.github.io/mini-world-blood/#view=1798393044000,-14394,7460) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-calico-view.webp?v=28r1) · 4.2× speed · Dec 27, 2026 · 9:37 AM PST

An orange jersey rounds the bend. A turquoise one follows 3.6 seconds later.

Choose **Red Rock · Calico Hills** on the regional map. Look just below the
middle of the screen on the road that runs from right to left. The riders
are tiny flecks of colour, easiest to spot in motion.

## Offline regional replay

Beside the prepared regional maps, run the following command to capture a
single frame in `view-proof.ppm`. The camera is at `-14394 7460`.

```sh
./projector --mountain-proof 1798393056000 -14394 7460
```

For a moving view start at `1798393044000` and advance 350 ms per frame
for 72 frames. Use the whole-cell crop `231 112 51 22` on the 2560 × 1664
display. The pair crosses the centre of the crop about 12 seconds in.

| Las Vegas time in 2026 | UTC milliseconds | What to watch |
| --- | --- | --- |
| December 27 at 9:37:36 am | `1798393056000` | Both riders near the centre |
| December 27 at 9:38:33.6 am | `1798393113600` | The last rider has cleared |
| June 20 at 8:23:36 am | `1781969016000` | Morning climb |
| June 20 at 6:37:36 pm | `1782005856000` | Evening climb |
| July 18 at 3 pm | `1784412000000` | Quiet in the heat |
| November 26 at noon | `1795723200000` | Thanksgiving close |

## Which road

The [Bureau of Land Management](https://www.blm.gov/nevada/red-rock-canyon-nca/recreation)
confirms that cyclists use Scenic Loop Drive and all traffic goes one way.
[Way 14290995](https://www.openstreetmap.org/way/14290995) runs northwest
from the visitor centre toward Calico Hills. The pair follows a 579 m
stretch from 36.143582° N, 115.428837° W to 36.147171° N, 115.433306° W.
Nearby terrain samples rise from about 1,180 m to 1,211 m.

The positions come from the [mountain road survey](MOUNTAINROADS.md).
Section `-6656 4096` contains 26 road records. The riders follow records
3 through 23 in order, counting from zero. A changed section fingerprint
or missing road data leaves the scene quiet. Recheck the direction, access
and station distances before accepting an updated survey. Road geometry
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## When to look

The [BLM byway guide](https://www.blm.gov/visit/red-rock-canyon-back-country-byway)
reports heavier cycling in the mornings, evenings and on weekends from
October through April. The [2026 visitor guide](https://www.blm.gov/sites/default/files/docs/2026-01/RRCKeystone_Jan2026.pdf)
gives the seasonal hours. The drive opens at 6 am and closes at 5 pm in
November through February, 7 pm in March and October, and 8 pm in April
through September. The [BLM hours](https://www.blm.gov/programs/national-conservation-lands/nevada/red-rock-canyon)
give a noon close on Thanksgiving and Christmas Day.

The [simulation](../src/valleycalico.blood) repeats those hours by season
and gives each ten-minute block one chance to show a pair. Each rider
takes 150 seconds to cross the visible stretch. Their start, speed,
spacing, clothes and frequency are illustrative. They start at least 20 minutes after opening
and 15 minutes after sunrise. The model leaves an hour before closing
and 45 minutes before sunset. In June through August it skips 10 am to
6 pm, following the local [summer heat guidance](https://www.redrockcanyonlv.org/red-rock-canyon-is-hot-hot-hot/).
The valley rain and storm effects fade the pair. The scene has no live
canyon weather, temporary closure or rider tracking data.

The [checks](../src/valleycalicotests.blood) cover the 2026 calendar,
holiday exceptions, weather transitions, road registration and camera
edges. Both marks go through the same printable ASCII pass as the road.
