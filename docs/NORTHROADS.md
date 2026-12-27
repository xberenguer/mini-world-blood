# Traffic around Fremont Street

Look along Main Street west of the canopy, at Casino Center below it and on Fourth Street to the east. The existing [Sahara traffic](NORTHTRAFFIC.md) keeps its reservations. The added vehicles use the shared Blood renderer on both hosts.

Use a new private directory to [prepare the northern map](NORTH.md#prepare-locally). A v1 `north.bin` still loads, including the original people and boulevard traffic. The new roads require v2. The application never replaces a different map in place. Keep both maps, artwork, the Nevada extract and proof images outside the checkout.

## What the counters measure

The [Nevada DOT station service](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) publishes 2025 annual average daily traffic in `AADT_2025`. Each value is for the whole road at one counter. Linked short-term hourly tables provide the shape of a week and the directional split. Their observation dates come from the report headings, including the 2025 documents served under a 2023 path.

| Station and location | Local sample dates | North for the week | South for the week | 2025 daily average |
| --- | --- | ---: | ---: | ---: |
| [0030297, Main 190 feet north of Clark](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030297.pdf) | Feb 21–28, 2023 | 44,870 | 56,202 | 14,000 |
| [0030627, Fourth 100 feet north of Fremont](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030627.pdf) | Feb 5–12, 2025 | 63,359 after filling two gaps | One way | 8,750 |
| [0030625, Casino Center 100 feet south of Fremont](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030625.pdf) | Feb 5–12, 2025 | 19,447 | 39,074 | 7,850 |

The [hourly inputs](../src/northcounts.blood) run Sunday to Saturday. Combine partial days at the beginning and end of each report. The Fourth Street Wednesday 14:00 and 15:00 bins were missing. The simulation uses the mean of Tuesday and Thursday at each hour, 543 and 530. Rescale each hourly direction by seven times the road's daily average divided by its weekly total. Divide the result between the illustrated lanes. Centre observations at half past each hour and interpolate using the departure time, even when the Pacific clock repeats or omits an hour.

The counters do not identify drivers, measure every block or give a live traffic feed. Individual vehicles, entries, travel speeds, passenger counts and lane choices are synthetic. A through stream shares one counter's demand along its whole length. This is a limitation near side streets, turn pockets and diversions.

## Geometry and movement

The [five directed paths](../src/northroadmap.blood) use the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Stations are metres along the path. East and north positions are decimetres from the same origin as the southern survey. Offset pairs by 1.75 m each way on the ground before the oblique map projection.

| Direction | Metres | Streams | Signals | Model speed, m/s |
| --- | ---: | ---: | ---: | ---: |
| Main north | 4,516 | 2 | 17 | 11.1 |
| Main south | 2,701 | 2 | 10 | 10.9 |
| Fourth north | 2,299 | 2 | 10 | 10.8 |
| Casino Center north | 2,070 | 1 | 13 | 9.8 |
| Casino Center south | 1,696 | 1 | 11 | 9.9 |

The signal positions follow mapped intersections. Green starts, a 96-second cycle, 47 seconds of green and four of amber are illustrative. A driver who cannot enter before amber waits for the next green. The [queue calculation](../src/northroadflow.blood) reserves downstream space, keeps the first 32 m of short blocks clear for crossings and reuses the southern stop, brake and launch rules. It reconstructs from the selected motion clock, so a jump or rewind needs no saved cars.

During preparation, check the exposed centres of all lanes and access curves against the current ground classes at one-metre intervals. An incompatible survey retains v1 behaviour. A separate quarter-metre check on the reference extract found all visible centres on pavement. Minimum line separation was 3.13 m on parallel lanes and 3.72 m in opposing directions. An occlusion mask checks four subpixels per map sample and includes the special roof shapes. Headlights, tail lamps and signal lights also respect that mask. Bridge intervals separately suppress the traffic below them.

## December 31, 2026 to January 1, 2027

The [city notice](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/43379b1) and [closure map](https://content.govdelivery.com/attachments/fancy_images/NVLASVEGAS/2026/11/14774039/7266980/fsenye_crop.png) apply from 17:00 through the 04:00 reopening, Pacific time. Casino Center closes from Carson to Ogden. Fourth closes at Fremont. The short closure on Main affects the east lane. The model shows amber markers and turns at open approaches. Turns and the brief clearing fades are illustrative. The ten curves had 1,807 exposed quarter-metre samples on pavement and 433 concealed behind buildings.

The [Plaza](https://www.plazahotelcasino.com/entertainment/new-years-eve/) also identifies a viewing area on Main Street closed to vehicles during its midnight show. It does not publish separate traffic-control times. In the simulation, remaining through traffic waits at Carson and Ogden from 23:57 so the block can clear before midnight. It resumes on green after the estimated 64-second show. That extra hold and the car routes are estimates. The scene has no police control feed or event cancellation feed.

## Checks

Run `blood test --release --guard -k 'Downtown'`, then `./projector --north-check` with both local maps. Inspect the three `north-fremont-*.ppm` files. The new comparisons cover both ends of the closure and the Plaza hold at even and odd camera offsets.

A private replay counted crossings every two seconds from January 3 to January 10, 2027, starting at midnight Pacific. The counter distances were 2,174.3 and 2,338.9 m on Main, 1,979.4 m on Fourth and 1,332.4 and 363.2 m on Casino Center. It recorded 214,185 crossings across 2,419,208 stream samples, compared with 214,200 expected from the three published daily averages. The same averages set the probabilities, so this checks implementation and sampling. It does not independently validate actual January traffic. Across 36,148,624 vehicle transitions there were no reversals, unexpected mid-route arrivals or departures, or steps beyond the modeled free speed.

A separate 125 ms replay stressed the three affected Main through lanes with observed demand, 40%, 89% and full dispatch. Across 5,396,087 consecutive vehicle transitions, the minimum following distance exceeded 10.68 m. No vehicle entered on red or occupied the viewing block during the modeled fireworks. The separate east lane continued to turn away from the closure.
