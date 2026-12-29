# The tram at Luxor

| [Two trains meet above the driveway](https://xberenguer.github.io/mini-world-blood/#view=1798574893800,1360,1060) | [Under the Luxor beam](https://xberenguer.github.io/mini-world-blood/#view=1798600833400,1360,1060) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798574893800,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bay-tram.webp?v=28t1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bay-tram.gif?v=28t1" alt="Two blue trains pass diagonally alongside Luxor. The train moving down to the right stops under a silver canopy while a rider crosses the footbridge." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798600833400,1360,1060"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bay-tram-night.webp?v=28t1" alt="Lit cabin windows pass each other just to the right of the pyramid’s white beam." width="360"></a> |
| Tuesday, December 29, 2026 · 12:08:13.8 PM PST · 3× | Same day · 7:20:33 PM PST |

Open **South Strip** at [1360, 1060](https://xberenguer.github.io/mini-world-blood/#view=1798574910000,1360,1060). Find the pyramid just left of center in the [full view](https://xberenguer.github.io/mini-world-blood/gallery/bay-tram-view.webp?v=28t1). Follow the blue cars down and right from Excalibur. After the two trains pass, [look at the short bridge](https://xberenguer.github.io/mini-world-blood/#view=1798574933000,1360,1060) for a guest in red boarding at Luxor and a guest in turquoise walking back toward the hotel.

Earlier in the morning a [single train passes Luxor](https://xberenguer.github.io/mini-world-blood/#view=1798567256000,1360,1060) on its way to Mandalay Bay. It reverses and [calls at Luxor on the way back](https://xberenguer.github.io/mini-world-blood/#view=1798567387070,1360,1060). Follow it up and left until it slips behind the Excalibur tower.

## When to look

The simulation uses **10 AM to midnight daily**, year round. [Mandalay Bay](https://mandalaybay.mgmresorts.com/en/amenities/transportation.html) and [Luxor](https://luxor.mgmresorts.com/en/amenities/transportation.html) agree on those hours. [Excalibur](https://excalibur.mgmresorts.com/en/amenities/transportation.html) lists an earlier weekday opening at 8 AM. Checked December 28, 2026. The scene has no feed for maintenance or special closures.

The [model](../src/cable.blood) uses the [single-train pattern](https://en.wikipedia.org/wiki/Mandalay_Bay_Tram) during quieter hours. At the modeled peak the west train stops at Excalibur North, Excalibur Main, Luxor and Mandalay Bay in both directions. The east express serves the endpoints. The two-train period runs from noon to 8:24 PM, extended to 11 AM–9:48 PM on Fridays, weekends and holidays. These times allow complete circuits. The trains wait inside the terminals after closing.

<details>
<summary>Earlier calendars, route and checks</summary>

* A [December 2019 guide](https://alumni.cornell.edu/wp-content/uploads/2019/12/Free-Shuttles-and-Trams.pdf#page=1) lists 9 AM departures through 12:30 AM, extended to 2:30 AM Thursday through Saturday. The historical replay uses these hours until [MGM suspended operations](https://investors.mgmresorts.com/2020-03-15-MGM-RESORTS-INTERNATIONAL-STATEMENT-ON-TEMPORARY-CLOSURE-OF-LAS-VEGAS-PROPERTIES) on March 17, 2020.
* Compare the [idle track in June 2020](https://xberenguer.github.io/mini-world-blood/#view=1592686800000,1360,1060) with a [Friday afternoon in May 2021](https://xberenguer.github.io/mini-world-blood/#view=1621630840000,1360,1060). The [May 17 report](https://www.lasvegasadvisor.com/news/2021-05-31/) gives 2–10 PM on Fridays and Saturdays. A [January 1, 2023 update](https://gamboool.com/is-there-a-monorail-or-tram-from-excalibur-to-the-mandalay-bay-hotel-and-casino) gives daily service. The model switches on those publication dates. Actual changeover days remain uncertain.

The [alignments](../src/cableroute.blood) follow four mapped routes, [local south](https://www.openstreetmap.org/relation/17583059), [local north](https://www.openstreetmap.org/relation/17583061), [express south](https://www.openstreetmap.org/relation/17583058) and [express north](https://www.openstreetmap.org/relation/17583060) routes. The [footbridge](https://www.openstreetmap.org/way/1228777220) measures about 29.6 m. December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [USGS Clark County lidar](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=3) supplied deck and roof height estimates.

[Doppelmayr](https://www.doppelmayr.com/wp-content/uploads/2022/10/DCC_Imagebroschuere_Web.pdf#page=7) describes independent stationary cable drives, five cars each, a steel truss and an 838 m installation. Mapped stop centers are about 807 m apart on the local and 808 m on the express. The model follows Doppelmayr Cable Car’s *Mandalay Bay Tram* reference sheet, page 2, with a speed of 36 km/h and stops of 50 seconds at terminals and 25 at intermediate stations. Allowing ten seconds each to accelerate and brake yields longer dispatch intervals than the listed 300 and 220 seconds. The simulation uses 432 and 288 seconds, with a 38-second stagger. Single-train circuits take six minutes. Pier spacing, colors, passengers, lights and the car widths at 5 × 7 are illustrative.

Run `blood test --release --guard -k "Mandalay tram"` for the [six checks](../src/cabletests.blood). Reproduce the crossing with the [prepared maps](VALLEYWORK.md#download-prepared-data).

```sh
./projector --view-proof 1798574910000 1360 1060
./projector --mountain-sequence 1798574893800 1360 1060 160 300 1150 678 325 238
```

On one Mac, all 147 camera and time selections matched on repeat and fresh redraw. Each of 160 clip frames was distinct. The poster changed 153 cells, including 21 for trains and riders. An edit to any of 4,496 registration samples disabled the overlay. The center, coaster and off-route control views matched the earlier build. In six paired runs the median added frame time was 0.15 ms at South Strip and 0.03 ms while panning.

</details>

Continue south to [Mandalay Bay Beach](MANDALAY.md) or cross Tropicana to [New York-New York](COASTER.md).
