# Two trips over the LINQ Promenade

| [Ten riders toward the High Roller](https://xberenguer.github.io/mini-world-blood/#view=1798424127779,0,0) | [Empty harnesses back to the Strip](https://xberenguer.github.io/mini-world-blood/#view=1798424181379,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798424127779,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/linq.webp?v=28lq1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/linq.gif?v=28lq1" alt="Colored shirts separate along the diagonal between two blue towers. The Flamingo hides the middle of the flight." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798424181379,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/linq-gear.webp?v=28lq1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/linq-gear.gif?v=28lq1" alt="Two amber loads travel back along the outside cables to the tower at lower left." width="360"></picture></a> |
| Sunday, December 27, 2026 · 6:15:27 PM PST · 3× | Same group · 6:16:21 PM PST · 6.6× |

Open **Home** at [0, 0](https://xberenguer.github.io/mini-world-blood/#view=1798424156779,0,0). In the [full view](https://xberenguer.github.io/mini-world-blood/gallery/linq-view.webp?v=28lq1), look just below the High Roller and above the pink Flamingo sign. The blue towers are about 38 characters apart. Ten seated riders leave together from lower left. After a few seconds behind the hotel they emerge at different speeds. The colored shirts overlap at this scale. On the way back, look for [two smaller orange marks](https://xberenguer.github.io/mini-world-blood/#view=1798424201729,0,0).

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798583469228,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/linq-day.webp?v=28lq1" alt="Four guests near the landing deck above the sunlit shops on the Promenade." width="360"></a>

[Tuesday at 2:31 PM](https://xberenguer.github.io/mini-world-blood/#view=1798583469228,0,0) has four riders. [At 8 PM](https://xberenguer.github.io/mini-world-blood/#view=1798603200000,0,0) the cables and lit steel frames remain. The [December 2026 tickets](https://www.ticketmaster.com/fly-linq-zipline-at-the-linq-las-vegas-nevada-12-31-2026/event/39006367956BA880) list noon to 7:30 PM Monday through Thursday, extending to 11 PM Friday through Sunday. The simulation uses that weekly schedule from August 2022 onward. Times beyond the listing are estimates. Dispatches, lights, shirt colors, crowds and unloading are fictional. Rain or storms fade the activity.

The [Promenade](https://linqpromenade.com/tenant/fly-linq-zip-line/) gives ten lines, a 1,121 ft flight and speeds up to 35 mph. The [operator fact sheet](https://s202.q4cdn.com/508919455/files/doc_downloads/factsheets/fly_linq/Updated-April-2023-Fact-Sheet-Fly-LINQ.pdf#page=1) gives launch and landing heights of 114 and 54 ft and describes two automated gear returns. The model uses the current 35 mph figure as a ceiling. [Go City](https://gocity.com/en/las-vegas/attractions/fly-linq-zipline) mentions discretionary standby during Grand Prix hot track hours. We pause launches at full track closure only on the published dates in [2023](https://www.fox5vegas.com/2023/11/13/watch-fox5-drone-gives-look-pit-building-track-ahead-f1-las-vegas-grand-prix/), [2024](https://asra.com/docs/default-source/events-education-documents/pm24/f1-info-sheet.pdf#page=1), [2025](https://www.ktnv.com/news/vegas-grand-prix/heres-a-look-at-what-roads-are-closed-and-when-for-the-las-vegas-grand-prix) and [2026](https://www.fox5vegas.com/2026/11/16/las-vegas-strip-circuit-road-closures-formula-1-race-week-begin-nov-18/).

<details>
<summary>Two decks, a hidden span and the replay checks</summary>

[Fly LINQ](https://www.openstreetmap.org/way/1424252915) spans the [Promenade](https://www.openstreetmap.org/relation/6036584). December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The mapped line spans about 350.5 m. The [simulation](../src/linqride.blood) moves the endpoints in by about 7 and 3 m and centers the group 6.3 m farther south on the [surveyed roofs](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=3). The [steel frames](../src/linqtowers.blood) simplify the roof levels and exposed beams in the [developer’s project overview](https://www.bouldercity.com/wp-content/uploads/2022/09/EliteResorts9.17.22.pdf#page=3).

Local ground drops about 4.6 m from west to east. Allowing 2 m for hangers and an estimated 4.5 m of sag gives 341.68 m of cable over 340.76 m horizontally. Projected lidar elevations hide 77–91 m behind the Flamingo, varying by lane. The [riders](../src/linq.blood) accelerate down the incline with drag proportional to speed squared, then brake over the last 26 m. The modeled crossing takes 32–35 seconds. Both loads of empty gear take 76 seconds to return.

```sh
blood test --release --guard -k 'Fly LINQ'
./projector --view-proof 1798424156779 0 0
./projector --mountain-sequence 1798424127779 0 0 157 250 1450 706 245 182
./projector --mountain-sequence 1798424181379 0 0 159 550 1450 706 245 182
```

On one Mac, 189 selections matched on repeat and fresh redraw, including 42 with the center map alone. Both sequences had distinct frames throughout. Native posters matched the gallery above the credit rows. Altering any of 2,699 daylight samples disabled the scene. Seven runs put median cost before ASCII fitting at 33 µs during the flight and while panning, 28 µs when closed and under 0.1 µs off screen.

</details>

Nearby, visit the [Flamingo habitat](HABITAT.md) and [Palazzo Drive](PALAZZO.md). Farther north, follow an [overnight stay at Circus Circus](CIRCUS-RV.md).
