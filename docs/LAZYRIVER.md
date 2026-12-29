# A wave from the bridge at MGM Grand

| [Two crossings on one lap](https://xberenguer.github.io/mini-world-blood/#view=1786205298200,1360,1060) | [The lunchtime crowd](https://xberenguer.github.io/mini-world-blood/#view=1786217424000,1360,1060) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1786205298200,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lazy-river.webp?v=28r1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lazy-river.gif?v=28r1" alt="Small colored tubes drift around the island. A red shirt moves from the lower bridge up and right to the next crossing." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1786217424000,1360,1060"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lazy-river-busy.webp?v=28r1" alt="Red, gold and orange specks crowd the turquoise bends above the two oval pools." width="360"></a> |
| Saturday, August 8, 2026 · 9:08:18.2 AM PDT · 9× | Same day · 12:30:24 PM PDT |

Open **South Strip** at [1360, 1060](https://xberenguer.github.io/mini-world-blood/#view=1786205318000,1360,1060). Near the top of the [full view](https://xberenguer.github.io/mini-world-blood/gallery/lazy-river-view.webp?v=28r1), look just above the two oval pools. At this scale each person takes up only a few characters. The tiny red mark on the lower bridge is a guest waving as a friend floats underneath. [Follow the red shirt across the island](https://xberenguer.github.io/mini-world-blood/#view=1786205363000,1360,1060). The walker has time to wait on the [next bridge](https://xberenguer.github.io/mini-world-blood/#view=1786205416000,1360,1060) for a second wave before taking the stairs down.

## When to look

The [MGM Grand pool page](https://mgmgrand.mgmresorts.com/en/amenities/grand-pool-complex.html) lists the river separately from the other pools in the 6.5-acre complex. The [resort map](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt22733b3704b95a55/mgm-grand-pool-complex-map.pdf#page=1) shows the island and river pods.

The [simulation](../src/grandriver.blood) uses **9 AM to 6 PM daily from April through September**, following the [2026 summer guide](https://www.lavishvegas.com/news/las-vegas-hotel-with-lazy-river-7492.html). October uses **10 AM to 5 PM** from an [October 17 observation](https://vegasvisitorguide.com/best-time-to-visit-las-vegas/). The river was closed by [November 1](https://temperature.vegas/pool-season) and still listed as closed on December 28. These month boundaries approximate the season. Replays use this calendar from the end of the 2022 survey. The river quiets in rain and storms. There is no live closure feed.

<details>
<summary>Mapped water, simulated guests and checks</summary>

The [route](../src/riverpath.blood) runs between the banks of [OpenStreetMap relation 9833019](https://www.openstreetmap.org/relation/9833019). The outer bank measures about 306 m. The centerline measures 291 m, simplified to 290 m in 79 points. Each tube slips out of sight beneath four footbridges and a low cover at the east bend. The [walk](../src/riverwalk.blood) follows 68 m of connected paths from the [first crossing](https://www.openstreetmap.org/way/133764518) along the [island](https://www.openstreetmap.org/way/1425416633) to the [second crossing](https://www.openstreetmap.org/way/133764521). December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [USGS Clark County lidar](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=3) places both bridge decks roughly 3 m above the water.

A [rider’s estimate](https://www.tripadvisor.co.uk/ShowTopic-g45963-i10-k7525804-MGM_Grand_Lazy_River_anyone_been-Las_Vegas_Nevada.html) sets a ten-minute lap. The model assumes steady flow at constant depth. Tubes drift counterclockwise at about 0.42–0.64 m/s, faster through the narrow sections. Direction, daily attendance, colors and the friends’ timing are invented. Summer weekends bring more pairs. The last group has enough time for a lap and the steps before closing.

Run `blood test --release --guard -k "MGM lazy river"` for the [five checks](../src/rivertests.blood). Replay with the [prepared maps](VALLEYWORK.md#download-prepared-data).

```sh
./projector --view-proof 1786205318000 1360 1060
./projector --mountain-sequence 1786205298200 1360 1060 157 900 1045 90 240 133
```

On one Mac, 147 camera and time selections matched on repeat and fresh redraw, along with 42 selections using only the central map. All 157 clip frames differed. At the first wave the river changed 54 ASCII cells, including 10 for guests and tubes. A change to any of the 1,131 local daylight samples disabled the scene. In six paired runs the median added frame time was 0.06 ms at South Strip and 0.10 ms while panning.

</details>

For another morning by the water, follow the [tram](TRAM.md) to [Mandalay Bay Beach](MANDALAY.md).

Behind MGM Grand, watch a ball land in a lit ring at [Topgolf](TOPGOLF.md).
