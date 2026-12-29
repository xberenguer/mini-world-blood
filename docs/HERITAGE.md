# A cup of cocoa on Heritage Street

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797040710000,17814,-2884"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-heritage.webp?v=28c1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-heritage.gif?v=28c1" alt="Two visitors in blue and pink stop between four strings of lights. An amber figure moves toward them from the left, then returns as the pair walks on." width="690"></picture></a>

[Follow the pair](https://xberenguer.github.io/mini-world-blood/#view=1797040710000,17814,-2884) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-heritage-view.webp?v=28c1) · 6× speed · Dec 11, 2026 · 5:58 PM PST

At [Clark County Museum](https://www.clarkcountynv.gov/government/departments/parks___recreation/cultural_division/musuems/clark-county-museum), 1830 S. Boulder Highway in Henderson, four strings of lights frame the walk down Heritage Street. Look in the center of the frame. From **Mountains & Lake Mead → McCullough Vista Park**, move the camera nearly half a screen right and just under one screen up.

Watch the runner in amber carry a tray to the server in green. The visitor in blue steps up to the table while a friend in pink turns toward the lights. At this scale the cup is a pale glint that leaves with the visitor.

* [Friday at 4:45 PM](https://xberenguer.github.io/mini-world-blood/#view=1797036300000,17814,-2884) · Volunteers set up before guests arrive.
* [Saturday at 6:22 PM](https://xberenguer.github.io/mini-world-blood/#view=1797128550000,17814,-2884) · Follow a pair from the other direction.
* [After cleanup](https://xberenguer.github.io/mini-world-blood/#view=1797050400000,17814,-2884) · Return to the same block on Friday at 8:40 PM.

## Two evenings in 2026

Clark County lists Heritage Holidays on [Friday, December 11](https://www.clarkcountynv.gov/calendar/county-commissioners-district-g/121126-heritage-holidays) and [Saturday, December 12](https://www.clarkcountynv.gov/calendar/county-commissioners-district-g/121226-heritage-holidays), from 5 to 8 PM PST. Volunteers of Vegas scheduled [Friday](https://www.volunteersofvegas.org/projects/clark-county-museum-heritage-holidays-2026-12-11) and [Saturday](https://www.volunteersofvegas.org/projects/clark-county-museum-heritage-holidays-2026-12-12) shifts from 4:30 to 8:30 PM. Their [Friday photos](https://www.volunteersofvegas.org/past-events/clark-county-museum-heritage-holidays-2026-12-11) show cookies on red napkins under a canopy. [Saturday’s recap](https://www.volunteersofvegas.org/past-events/clark-county-museum-heritage-holidays-2026-12-12) confirms hot chocolate and cookies again.

The [Henderson Herald](https://hendersonherald.com/articles/clark-county-museum-hosts-free-heritage-holidays-dec-11-12-mxg23k9q) also reported decorated buildings during daytime tours. The [simulation](../src/valleyheritage.blood) invents the people, coats, light patterns and service routine. A single visitor or a pair can arrive in either direction, with more gaps near opening and closing. Before weather, the model schedules 87 groups on Friday and 85 on Saturday. They pause for 12 seconds. The valley rain and storm proxy fades visiting parties while the volunteers stay at work. The lights follow the shift for these two evenings only. Check a new schedule before adding another year.

<details>
<summary>Where to find the table and replay the walk</summary>

The [museum map](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A77619ad8-52ce-463c-9124-3a81a92b86c2/original/as/clark-county-museum-map.pdf) identifies the exhibits. The model puts the canopy in the gap between the Beckley and Goumond houses by the [west walk](https://www.openstreetmap.org/way/1377065849). The sources checked December 28, 2026 did not locate the actual table.

The walk follows the December 26 map, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The model checks 12 terrain blocks on both sides of the map section boundary before drawing. Recheck the path and table if those blocks change. With a [prepared map](VALLEYWORK.md#download-prepared-data), capture the 84-second walk or the handoff 36 seconds in.

```sh
./projector --mountain-sequence 1797040710000 17814 -2884 141 600 1165 748 230 168
./projector --mountain-proof 1797040746000 17814 -2884
```

The [tests](../src/valleyheritagetests.blood) cover both shifts, guest spacing, the handoff, wet weather and crops. On one Mac all 63 views matched on repeat and fresh redraw, including one-pixel pans. Changing a directory entry or either end of a terrain block suppressed the scene in all 36 trials. The Friday handoff changed 20 cells. At 8:40 PM on both nights the entire frame matched the previous build.

</details>
