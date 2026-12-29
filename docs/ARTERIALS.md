# Three roads across the illustrated Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682527000,1740,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.gif?v=vegas1" alt="Brake lights clear at Russell Road on Las Vegas Boulevard." width="450"></picture></a>

Watch the signal release one queue at a time. Compare the movement with the hourly counts below.

[Road checks](ROADCHECKS.md) exercise both directions at named counter locations. These are estimates of historical traffic at Pacific local time. The replay has no live count feed or origin and destination survey.

## How to reproduce the volumes

Use the Nevada DOT hourly reports below. Read both directions from the printed column headings. Verify each pair sums to the road column and each daily total matches the printed total. Leave blank hours out. Take the hourly mean of complete days for Monday through Thursday, Friday and the weekend separately, rounding ties to even. Each direction has 72 entries.

| Path | Source and grouping | 2025 two-way daily reference |
|---|---|---:|
| Desert Inn at Procyon | [0037064](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037064.pdf), July 12–15 2023. Only Saturday supplies the weekend. | 47,000 |
| Flamingo east of Koval | [0030576](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030576.pdf), April 25–26 2023. Friday and weekend use [June 10–12 2022](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030576.pdf) at the same site. | 41,500 |
| Paradise south of Tony Bennett | [0030835](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030835.pdf), April 17–22 2024. | 28,500 |

For each road, sum both directions across four regular days, one Friday and two weekend days. Scale both directions by the smaller of one and seven times the [2025 station average](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) divided by that weekly sum. Round to the nearest vehicle. This controls for busy survey weeks. A given Monday or Friday can differ from the annual daily average.

* At Paradise cap the estimate at the same hour and direction of [0030261](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030261.pdf), June 15–18 2022, by Flamingo.
* On Flamingo also take the minimum against the grouped counts at [0030063](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030063.pdf) from April 2024 and [0031064](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031064.pdf) from June 2022. Use one further ceiling from complete common dates June 8–12 2022. Group the hourly observations separately for [0030063](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030063.pdf), 0031064 and [0030576](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030576.pdf) and use the smallest directional profile for each hour. These ceilings constrain the through estimate. Turn shares between detectors remain unknown.

## What gets drawn

The [directional budgets](../src/crossdemand.blood) cover the six directions of these three paths only. The earlier roster keeps its individual outward trips, returns and attendance scores. Its old use of adjacent-road profiles still affects which of those drivers attend. The total budget now uses the local controls. Debit each occupied ticket once, including a return. Keep existing bookings when they already exceed the budget. Allocate only the remaining volume to complete journeys, with a fixed lead time toward the controlling count line. Keep unassigned traffic outside the through estimate. A vehicle passes multiple counters without creating another trip.

The [road geometry](../src/crossroad.blood) follows the December 26 2026 Nevada OpenStreetMap extract. Use three general positions on Desert Inn and Flamingo and two on Paradise. Keep the Paradise shared center lane and the bus and turn spaces clear. Before the westbound I-15 ramp, merge the extra Flamingo queues to leave room for the existing side-by-side pair. The taper and painted offsets approximate the registration on the illustration.

The extra drivers use 18.5 m/s on Desert Inn and 14 m/s elsewhere, estimated free speeds. The [queue model](../src/crossflow.blood) reserves the same gate windows and protects downstream boxes. The modeled 1.54–1.65 second discharge spacing and roughly 9–10 metre stopped pitch have no field measurement here. Desert Inn has no signals modeled within this run. Separate [access rules](../src/nyegates.blood) retain the New Year's closure envelope across a held clock. These routes add no fixed road lights. Inspect approaching headlights, receding tail lights and the stationary signal aspects independently.

## Replays

Run the [passage check](../src/crosscheck.blood) with `--road-check` in the prepared map directory. It counts queue crossings before fine linked speed adjustments and the additional drivers' actual movement. Carry-in queues and waits can shift crossings between hours. At 5 PM Pacific on December 28 2026 the following are modeled crossings in a one-hour window.

| Control and direction | Original linked | Additional | Combined | Estimated target |
|---|---:|---:|---:|---:|
| Desert Inn east | 327 | 1,239 | 1,566 | 1,567 |
| Desert Inn west | 361 | 1,841 | 2,202 | 2,211 |
| Flamingo east | 362 | 819 | 1,181 | 1,176 |
| Flamingo west | 381 | 674 | 1,055 | 1,059 |
| Paradise south | 339 | 630 | 969 | 971 |
| Paradise north | 329 | 486 | 815 | 818 |

Repeat on December 18 and 26 at 5 PM and December 28 at 4 AM. At 0030063 and 0031064 inspect the additional passing traffic, never summing it across sites. The 0030576 cut lies behind the drawn cover. Inspect nearby visible cars on both sides and the other two Flamingo cuts. Check the side strips at pan −184 and +184 and the [bus windows](GOLDCOAST.md) separately. Exercise [all 2,688 group boundaries](../src/crosslanetests.blood) in the January 4–10 Pacific reference week, a held hour, the reopening and a cold seek. With no motion clock the unchanged road surface must have no car light.

For other cities reuse the counting discipline, lane exclusions and motion checks. LA has its own per-path budgets, lane split and calendar. Applying these six Vegas profiles to LA would double-charge unrelated streets.
