# Alexander Road and Hualapai Way

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507719750,-13648,-172"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-alexander.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-alexander.gif?v=28r2" alt="The waiting line at Alexander Road and Hualapai Way breaks up as the signal changes." width="500"></picture></a>

[Replay the queue](https://xberenguer.github.io/mini-world-blood/#view=1798507719750,-13648,-172) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-alexander-view.webp?v=28r2) · Normal speed · Dec 28, 2026 · 5:28 PM PST

Watch the red line below the signal break up as cars turn left toward [CC 215](CLIFF215.md). Follow them west across the old survey edge and over the freeway. The intersection sits beside the entrance to [Majestic Park](https://www.lasvegasnevada.gov/Residents/Parks-Facilities/Majestic-Park). All journeys, queues and signal changes are simulated. The matching Summerlin map shows the city end of the road. Load the full map to follow the cars beyond that edge.

```sh
./projector --mountain-proof 1798507719750 -13648 -172
```

## The three counted roads

The [NDOT TRINA station layer](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) reports 2025 average daily traffic in both directions. These figures constrain the simulation. They count traffic along roads rather than turns at the signal.

| Approach | Station and location | Daily total |
| --- | --- | ---: |
| West | 0032002, Alexander 0.1 mi east of CC 215 | 6,050 |
| South | 0032136, Hualapai 0.1 mi north of Gowan | 7,350 |
| East | 0037124, Alexander 150 ft west of Grand Canyon | 4,550 |

The model balances these three roads alone. A west–south journey contributes once to each of the first two totals. Subtracting the east total from their sum and dividing by two gives **4,425** such journeys per day. The other pairs are west–east **1,625** and south–east **2,925**, each including both directions. This approximation excludes traffic entering or leaving along each road and the fourth arm into the park. No current turning count or observed queue length was established. The [city turning-count inventory](https://services1.arcgis.com/F1v0ufATbBQScMtY/arcgis/rest/services/Traffic_Counts_TM_counts/FeatureServer/266) includes other intersections.

The [hourly report at 0037124](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037124.pdf) covers June 24 to July 1, 2025. Use the six complete days, checking that west plus east equals the road total each hour. Average June 25, 26 and 30 for Monday through Thursday. Keep Friday, Saturday and Sunday separate. Match traffic toward the west arm or from the east arm to the westbound profile, reversing that choice in the other direction. This transfers the eastern timing to the unmeasured west–south pair. Cumulative rounding conserves all **62,825** journeys in an ordinary week. Distinct UTC hours select their own rosters at both Pacific clock changes. The June pattern does not predict December holidays, park events, incidents or live delays.

## Alignment and controls

The [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated December 26, 2026 places the signal at [node 303468402](https://www.openstreetmap.org/node/303468402). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Arm lengths run outward from this node. Positions use the same local metre projection as the city survey.

* West, 1,441 m. Way 191520736 joins the divided bridge. Its two chains are 640084627, 640084622, 640084624 and 640084626, 98412963, 98412965 taken in reverse. Use their midpoint and widen the separation over the deck. Finish on 640084623 before Cliff Shadows.
* South, 648 m. Follow 27631334 and 650732266 in reverse along Hualapai.
* East, 707 m. Follow 685128075 and 1311665984 in reverse along Alexander.

[USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) at 36.23185, −115.31389, acquired May 16, 2024, confirms the park access and the alignment. Hualapai continues straight into eastern Alexander. Traveling the length of Alexander requires a turn. [FHWA HPMS](https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/HPMS_National_Current/FeatureServer/0) records four through lanes on the western and southern links, objects 10611727 and 10670870. The model assigns two paths each way, with separate receiving lanes. The turn pockets, lane assignments, 18 m stop positions and individual head placements are estimates.

[City signal 1038](https://services1.arcgis.com/F1v0ufATbBQScMtY/ArcGIS/rest/services/Traffic_Signals/FeatureServer/44/query?where=OBJECTID%3D1038&outFields=EW%2CNS%2CIN_SERVICE%2CFYA_EXISTING%2CFYA_PHASE&returnGeometry=false&f=pjson) records a flashing yellow arrow installation. Its [actual permissive intervals](https://files.lasvegasnevada.gov/public-works/Traffic%20Engineering/Left-Turn%20Signals%20and%20Phasing.pdf) are unknown. Here all left turns wait for a protected interval. The [city timing note](https://files.lasvegasnevada.gov/public-works/Traffic%20Engineering/Traffic%20Signal%20Timing.pdf#page=2) gives a typical system range of 120 to 180 seconds. The simulation uses a fixed 120-second cycle.

| Seconds of green | Movements from the approach |
| --- | --- |
| 0–34 | East to south and east to west |
| 0–68 | South to east |
| 42–68 | South to west |
| 76–103 | West to south and west to east |

Each group has four seconds of yellow. New releases stop 3.6 seconds before yellow. Conflicting groups have at least eight seconds between greens. The last 13 seconds stay quiet for the unmeasured park access. Cars approach at 13.6 m/s, easing to 6.25 or 7 m/s on turns. The queues use the shared braking ramps and 2.15-second discharge headway. Vehicles fade over the outer 28 m of each arm. Adjacent vehicles and indications can share an ASCII character.

## Verification

Run `blood test --guard -k 'Alexander' -k 'Cliff 215' -k 'Beltway' -k 'Valley city'`. Coverage includes every weekly reservation, clearance of the last car, simultaneous lane separation, standstill spacing, brake release, tangent continuity, bridge coverage and exact rewind. Check the first replay again at `1798507724750` and in daylight at `1798479040000`.

The local Mac proof checked 81 successive 125 ms frames against the final glyph rules. Twelve daylight and dusk comparisons matched overlapping source samples. Five cameras passed the clock hold, half-blend, release and reset. Four unrelated views stayed byte-identical. Missing or damaged regional roads retained the city-only view. An isolated warm sample of 1,200 passes averaged about 57 μs for the junction and its three arms, excluding the terrain and glyph conversion.
