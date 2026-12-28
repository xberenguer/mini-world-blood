# Electric boating on Lake Sahara

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-lake-sahara.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-lake-sahara.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-lake-sahara.gif?v=vegas1" alt="A tiny simulated electric launch crosses a dark green channel on Lake Sahara" width="720"></picture></a>

[Open the simulated launch](https://xberenguer.github.io/mini-world-blood/gallery/example-lake-sahara.gif?v=vegas1) · This offline example covers three minutes. Follow the pale dot from the lower right toward the upper left.

[The Lakes Association](https://www.lakesassociation.com/the_lake.htm) describes a private residential lake. Its [published rules](https://www.lakesassociation.com/regulations.htm) allow battery-powered boats up to 18 feet long and call for lights on all sides after dark. They ask for particular quiet after 10 p.m. The page gives no fixed boating hours or numerical speed limit. The [Las Vegas Sun](https://lasvegassun.com/news/2010/dec/07/annual-boat-parade-festival-light-lakes-community/) announced a light parade for December 11, 2010. The simulation does not repeat that historical event.

## Offline movement test

The launch appears only in the offline `--west-check` exercise and the [gallery test](../tools/gallery.blood.in) with `--example=example-lake-sahara`. The wallpaper, browser and `--view-proof` keep the mapped lake clear. The association documents which boats may use the lake. No verified calendar or boat position is available.

One [simulated electric launch](../src/saharaboats.blood) at most visits the main channel. Its 4.8 m hull first appears about 20 m off the mapped [slipway](https://www.openstreetmap.org/way/1312131907) and returns to the same water. A 1.39 km circuit takes 19 min 45 s to 23 min 50 s. Speed eases near the slipway and stays below 1.5 m/s. A faint wake follows the stern through bends. Red port, green starboard and all-round white lights come on as the sun sets. The route, hull, speed and timings are estimates. There are no real boat tracks or dock assignments.

The offline test date selects occasional morning, midday, sunset and evening outings. Weekends are busier, winter is quieter and summer midday trips are rare. The simulation stays clear from 10 p.m. to 8 a.m. and suppresses activity in rain, thunderstorms and strong winds. The same clock instant recovers the same trip after a restart or rewind with matching weather.

## Shoreline and checks

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798401960000,-6610,3050"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lake-sahara.webp?v=vegas1" alt="The branching green shoreline of Lake Sahara between blocks of houses, with no boat on the water" width="680"></a>

[Open the public lake view](https://xberenguer.github.io/mini-world-blood/#view=1798401960000,-6610,3050) · The regular scene shows the shoreline at the same time. The water stays clear of the test boat.

The Nevada extract has one 831-node closed [lake outline](https://www.openstreetmap.org/way/27514665) and no associated inner rings. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [renderer](../src/saharaboatsink.blood) checks four local 2 × 2 patches in the west daylight exposure. At any hour, every sample behind a changed ASCII cell must match the open-water palette. That includes the extra camera samples on half steps. Unregistered maps suppress the layer.

Run `blood test --release --guard -k 'Lake Sahara'` for [calendar, motion, weather, clipping and replay checks](../src/saharaboatstests.blood). In calm conditions, the offline tests use these fixed instants at camera offset (−6610, 3050) in display pixels.

| Pacific time | Unix milliseconds | Example |
| --- | ---: | --- |
| December 27, 2026, 12:06 p.m. | 1798401960000 | Daytime hull and wake |
| January 30, 2027, 5:58 p.m. | 1801360680000 | Running lights |

A local west survey check sampled both full outings once a second on four camera alignments. All 10,792 frames kept the centre glyph on water. Sampling the course at 1 cm intervals and checking each new centre pixel across all 140 camera and glyph alignments gave 152,040 successful checks. Both examples changed three printable glyphs and restored their original pixels when cleared. On the next survey, verify the four patches and repeat this sweep before accepting a changed palette or shoreline.
