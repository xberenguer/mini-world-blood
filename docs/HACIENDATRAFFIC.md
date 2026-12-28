# West Hacienda Avenue and West Russell Road

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682736000,-1052,3150"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/russell-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/russell-green.gif?v=vegas1" alt="Cars queue on the diagonal approaches to Torrey Pines. The first cars move off when the light changes." width="760"></picture></a>

[Cross Torrey Pines on Russell](https://xberenguer.github.io/mini-world-blood/#view=1798682736000,-1052,3150) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/russell-green-view.webp?v=vegas1) · Dec 30, 2026 · 6:05:36 PM

In the full view, find Russell Road below center. The light changes five seconds into the replay. [Watch the signal on Hacienda at Torrey Pines](https://xberenguer.github.io/mini-world-blood/#view=1798682762000,-1052,3150) and look above and to the left.

Two streams travel in each direction between South Rainbow Boulevard and South Jones Boulevard, continuing about 300 m beyond both intersections. West Hacienda Avenue passes north of St John the Baptist Greek Orthodox Church. Russell lies farther south. These are simulated through trips. They do not follow individual cars or use church attendance, festivals, shuttle schedules, stadium events, live traffic or signal feeds.

## How traffic changes through the week

[Nevada DOT Traffic Information](https://www.dot.nv.gov/doing-business/about-ndot/ndot-divisions/operations/traffic-information) publishes hourly counts and a [TRINA station layer](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0). Match `Name` to each report and read `AADT_2025` for annual average daily traffic in both directions. Use the dates printed on the reports, which share a 2023 directory.

| Station and hourly report | Pacific hours observed | Westbound | Eastbound | 2025 daily average |
| --- | --- | ---: | ---: | ---: |
| [0031590](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031590.pdf), Hacienda 515 ft west of Decatur | July 14 at 10:00 to July 21 at 10:00, 2025 | 37,174 | 34,598 | 10,200 |
| [0037049](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037049.pdf), Russell 370 ft west of Duneville | July 17 at 12:00 to July 22 at 17:00, 2023 | 52,015 | 49,469 | 21,900 |
| [0037047](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037047.pdf), Russell 120 ft west of Rosanna | July 14 at 15:00 to July 21 at 15:00, 2025 | 69,648 | 67,252 | 19,500 |

The end hour is exclusive. Each directional pair reproduced the report's road total and all daily subtotals. Both main counters sit east of Jones in NDOT's Rainbow–Decatur sections. The model extends those hourly patterns west across Jones. It cannot measure local turning demand or infer how many drivers visit the church.

* Hacienda uses all 168 hours. The busiest westbound hour was Wednesday at 17:00 with 548 vehicles. The busiest eastbound hour was Wednesday at 07:00 with 387.
* Russell uses all 125 reported hours at Duneville. For the 43 missing hours in each direction, take the equivalent weekday and hour from Rosanna west of Rainbow. Multiply westbound counts by 52,015 / 55,592 and eastbound counts by 49,469 / 53,294, the ratios over the overlapping weekday slots. Round each to the nearest vehicle. This adds an estimated 13,152 westbound and 12,954 eastbound trips. Duneville's observed Friday 16:00 westbound peak was 1,270.
* Scale both directions by seven times the main station's 2025 daily average divided by the full two-way week, 71,772 on Hacienda or 127,590 on Russell. The shared demand code interpolates between local half-hour anchors at each candidate's entry time. Adjacent UTC hours keep the two Pacific clock changes in order.

Each lane gets an equal share. A 144-second queue supports up to 24 entries per lane per cycle. Hacienda uses 8.6-second slots and Russell uses 6 seconds. Four scaled Russell westbound peaks exceed 1,200 vehicles per hour. Capping those anchors removes about 484 expected weekly trips. Replaying the actual admission decisions for December 27, 2026 through January 2, 2027 produced 36,734 westbound and 34,276 eastbound entries on Hacienda, and 78,121 westbound and 74,606 eastbound entries on Russell. Those totals measure the simulation.

## Geometry and signals

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html). The working area extends from −6,630 to −4,380 east metres relative to the `strip_xy` origin. The older Russell route near the Strip begins another 1.68 km east. The stadium's Hacienda pedestrian bridge is separate.

Each 2.25 km directional axis runs between two through lanes spaced 3.3 m apart. Where the road uses a single line, the axes sit 4.3 m from the midpoint on [Hacienda](https://www.openstreetmap.org/way/234201714) and 3.4 m on [Russell](https://www.openstreetmap.org/way/625448226). At wider [divided sections](https://www.openstreetmap.org/way/1460940556), add 70% of the extra half-width. Average the resulting northings over 37 one-metre samples to smooth merges, simplify at 0.35 m, then round positions to decimetres and distance to metres. The model uses two continuous lanes even where local approaches add turn pockets or a third travel lane. Lane placement is approximate.

Hacienda speeds of 13.1–13.9 m/s are illustrative. Russell uses 17.2–18.0 m/s below its [mapped 45 mph](https://www.openstreetmap.org/way/1428152805). The shared queue solver brakes behind leaders, holds the first car's center 3 m behind each gate and staggers departures. Trips fade over 16 m at the two ends.

On Hacienda, the signal approaches are mapped at [Rainbow](https://www.openstreetmap.org/node/13072067449), [Torrey Pines](https://www.openstreetmap.org/node/13401920087) and [Jones](https://www.openstreetmap.org/node/13059015527). Russell has mapped approaches at [Rainbow](https://www.openstreetmap.org/node/137565960) and [Jones](https://www.openstreetmap.org/node/137565949). For [Russell at Torrey Pines](https://www.openstreetmap.org/way/1428152807), the extract lacks signal nodes. An [October 2026 LVMPD description of the intersection](https://www.lvmpd.com/Home/Components/News/News/3190/263?npage=3&os=appref%3Dapp) confirms signal control. The two modeled gates sit about 15 m either side of the intersection center. Curb lamps, offsets and the 61-second green and 4-second yellow in each 144-second cycle are simulated. No cross traffic, turn phases or emergency preemption are inferred.

## Rendering and checks

<details>
<summary>Road registration, shadows and vehicle counts</summary>

`scheduled_hacienda` needs matching valley and solar surveys. Six 2 × 2 daylight patches register each road independently before painting. The shared road shader routes a `SOLAR_BASE` cover to `hacienda_traffic_open`, which checks every contributing ground bit on half-sample pans. Vehicle shadows use the valley sun direction and cloud attenuation, a representative 1.45 m roof and a shortened reach near the horizon. Bookings reuse unused third-lane slots 20, 23, …, 41 with distinct stream IDs. Downtown cannot share this view. The outgoing time blend uses fresh queues.

Run `blood test --engine native --release --guard -k 'Hacienda traffic'` for counts, clock changes, spacing, release, replay, clipping and lighting. On the matching survey a quarter-metre sweep put all 72,040 lane centers inside the projected road widths with the nearest ground sample open. A local run with the shared shader hook compared 112 cold and cached frames across four cameras, both axis parities and seven time selections. Pixels and dirty marks agreed and no covered samples changed.

At camera (−1052, 3150) with the same local survey, all four projected frames passed the printable ASCII check. The change count compares each frame with its terrain alone.

| Pacific time | Visible vehicles | Changed ASCII cells |
| --- | ---: | ---: |
| Dec 29, 2026 at 12:00 | 121 | 324 |
| Dec 29, 2026 at 20:30 | 61 | 266 |
| Dec 30, 2026 at 16:05 | 179 | 503 |
| Dec 31, 2026 at 06:55 | 106 | 387 |

Recheck the patches and projected lane clearance after a new map bake. A useful next survey would measure local turns and obtain a full seven-day profile at Duneville.

</details>
