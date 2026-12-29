# LA street traffic on the desktop

The local street layer schedules 177,836 complete routes and one additional route up to its last safe signal. Of 178,399 paths in the raw Greater Los Angeles survey, 563 had been withheld in full for overlapping pavement. The overlap check still excludes every conflicting section. Downtown's eight movements, Broadway, US 101 and the regional freeway clocks have their own coverage. A route means an oriented path through mapped road segments. A trip can traverse many segments. This is a simulation of movement.

## Where the numbers come from

* Street geometry and permitted turns use the December 28, 2026 Southern California extract from [Geofabrik](https://download.geofabrik.de/north-america/us/california.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The offline matcher works in UTM zone 11N on the Census and local road layers. The graph has 2,090,316 points. Paths stop at actual endpoints.
* The reference survey clips 79,853 [FHWA HPMS 2024](https://www.arcgis.com/home/item.html?id=d903901ec1604ab5a37932b6dbbc2f3a) sections to the map. Require a compatible name and type, alignment, direction, lateral distance and travel length. Hold ambiguous intersections, incompatible volumes, ramps and the separately served mainlines. The representative cross section is a distance-weighted median along the main named road. A two-way count is split once. A one-way count requires a compatible one-way road.
* 15,161 paths use a matched historical section. The rest use estimates based on road class, local network density, length and whether the road ends. The model uses 778 movements per day in both directions as a local street reference, the median over 243 screened LADOT residential street sides. Short, isolated and dead-end streets taper from there. One in a day is possible. No perpetual vehicle is guaranteed.
* Hourly patterns use 35 [LADOT daily reports](https://navigatela.lacity.org/dot/traffic_data/automatic_counts/) across 25 intersections. The weekend weight of 0.85 is rounded from 0.847571 in the county paired-day sample. Fractional admissions carry through the hour. The ordinary seven-day count is seven times the directional average. Local daylight-saving jumps use real Pacific hours.
* This gives an estimate of traffic at a location. Routes have independent admissions, with one budget per continuous path. Vehicle identities end at the end of each path. There is no claim of complete origin-to-destination coverage or current road conditions. Lane splits, missing speed limits, stop durations and the signal phases are modeled. Further checks include turning queues, short driveways, one-way splits, bridges and representative counts along long corridors.

A second check uses the original street centerlines when nearby paths
claim the same section. One-way direction at Anaheim remains an inference.
Street coverage is unchanged. Seven daily budgets were revised around
Anaheim, Lorena, Potrero Grande and Unruh. The input distances are in
[la_local_offsets.tsv](../../tools/terrain/la_local_offsets.tsv).
Recompute them if the source graph or count records change.

## Southbound La Brea

The [registered prefix](../../src/labrea.blood) runs from vertex 0 through signal 68 of LST1 route 172543. It restores 3,672.04 metres of the 3,714.77 metre line. The last 42.73 metres contain the overlap with 153569. Keep the other route and the opposing 130819 unchanged. At the signal the modeled journey ends. Do not infer a turn. Keep the raw pack unchanged and reject a different geometry, control list or clock. This adds no fixed light.

The 2024 HPMS match covers 3,670.83 metres across 39 sections. The length-weighted median record 1339189 gives 25,656 daily vehicles in both directions. Split this once into 12,828 southbound and 12,828 northbound. Southbound therefore has 89,796 weekly admissions shared across three streams and follows 17 modeled signals. These are estimates. No measured turn or signal timing is available here.

Check the street, district and southern endpoint using these matching cameras. Each command verifies printable ASCII and writes `la.ppm` in the prepared directory. Save the image before the next run. Compare 25 seconds later and again at 4 AM Pacific with timestamp `1798459200000`.

```sh
./projector --la-view 1798506000000 -9306200 2033800 1000
./projector --la-view 1798506000000 -9306200 2033800 450
./projector --la-view 1798506000000 -9499800 504900 1000
```

## Inspect and replay

From the desktop release folder, render the SR 60 and Wilcox area with
`./projector --la-view 1865035620000 10750973 -2052009 1000`.
The two Wilcox directions share a representative annual average of 22,669 vehicles a day. At the same coordinates compare `1864985040000` for a quieter hour. The nearby SR 60 freeway clock is independent. Check speed and headway within each direction, road ownership at the district boundary, and stationary versus moving frames.

The [probe](../../tools/la_street_probe.blood.in) checks a full nominal week, 12 cameras and zoom settings, time reversal, a covered surface and empty overview work. It counts contributing vehicles before ASCII fitting. The ordinary street schedule uses [Vegas admissions](../../src/rimclock.blood) and [the four-second ticket cache](../../src/cityschedule.blood). Only a bounded set of visible routes is retained. Road schedules are independent of zoom. Detail fades by projected size before subpixel traffic becomes unresolved. Lighting comes from vehicles and separate fixture inventories.

## Data

[Build the demand table](../../tools/terrain/la_local_demand.py) from the LST1 handoff, LA-AADT extracts and an empty output directory. The desktop reads the four files together and verifies their sizes and CRC32C values. A missing or mixed edition leaves other traffic intact. Keep the graph, private audit and all diagnostic renders out of source control.

| Data file | Bytes | CRC32C |
|---|---:|---|
| la-graph.bin | 55,760,980 | deb92b8f |
| la-graph-windows.bin | 2,856,640 | bd9b2504 |
| la-graph-opposed.bin | 261,290 | 82de649f |
| la-demand.bin | 13,367,848 | 73456565 |
