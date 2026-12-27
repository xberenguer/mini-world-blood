# South Strip traffic

The local model has 14 directed routes covering 56 km of travel, with 24 lane groups and 82 stop lines. Two of these routes (six groups) serve as a fallback for the freeway. If the map has a valid [I-15 survey](../MAP.md#i-15-south-of-the-original-view), four continuous streams from the original district replace the fallback. Cars travel in the mapped direction on each carriageway. The airport pair follows Paradise Road and Wayne Newton Boulevard toward Terminal 1 and University Center Drive on departure. Traffic and signal states are simulated. No live location or traffic service is used.

## Road and count sources

Geometry in [southroadmap.blood](../src/southroadmap.blood) is derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) used for registration is dated December 26, 2026 at 21:21 UTC. The survey simplifies directed ways, splits two-way roads into right-hand carriageways and groups nearby stop lines. One missing eastbound approach on west Tropicana is inferred from its opposite.

The table uses 2024 annual average daily traffic from the [Nevada DOT TRINA station layer](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0). The source field is `AADT_2024`, joined by `Name`. Use the station total once for each two-way corridor, with the directional fractions below. The last two rows represent separate one-way approaches.

| Route IDs in order | Corridor | Station | Vehicles/day | Modelled peak fraction per direction |
| --- | --- | --- | ---: | ---: |
| 0 south, 1 north | Las Vegas Boulevard south of Mandalay Bay Road | 0030264 | 42,000 combined | 1.8% |
| 2 south, 3 north | I-15 fallback south of Tropicana | 0030052 | 177,000 combined | 2.1% |
| 4 east, 5 west | West Tropicana near Dean Martin Drive | 0030058 | 60,000 combined | 1.5% |
| 6 east, 7 west | East Tropicana west of Paradise Road | 0030262 | 75,500 combined | 1.4% |
| 8 south, 9 north | Frank Sinatra Drive near Arena Drive | 0031598 | 26,800 combined | 1.4% |
| 10 east, 11 west | Russell Road west of Frank Sinatra Drive | 0031020 | 20,500 combined | 1.6% |
| 12 inbound | Paradise Road south of Tropicana | 0030263 | 44,000 southbound | 1.1% |
| 13 outbound | University Center Drive north of Tropicana | 0030772 | 31,000 northbound | 1.4% |

The peak fractions are display choices for the subset of lanes drawn at this scale. Local time, direction and day of week modulate admissions using the project's existing [hourly samples](../src/counters.blood) as proxies. The Strip uses 0030270 (May 2025), I-15 uses 0030061 (April 2022), Tropicana uses 0030063 (April 2024), Russell uses 0030068 (April 2023), and Frank Sinatra and the airport roads use 0030766 (April 2025). A game adds inbound demand before the start and outbound demand after the event. Frank Sinatra and Tropicana receive the largest changes.

## Playback and integration

The [district renderer](../src/regional.blood) draws cars on the extended 1280 × 832 map after composing terrain and before drawing aircraft or projecting glyphs. It passes the presence of a surveyed freeway to `south_driving`. The result counts painted cars from the local routes alone. The calendar instant `now` and local `t` select lighting and existing closure rules. The event pulse and occupancy follow the selected date. The continuous detail clock `phase` drives dispatch, movement and signals during a dial hold. The renderer uses `south_driving` with a row mask in the retained airport view. The two clocks coincide during ordinary playback.

A stable entry slot determines each car's paint and travel time. A bounded replay calculates its queue position, reserves space beyond short intersections and delays release behind the preceding car. Green lasts 61 seconds in a modelled 144-second cycle with four seconds of amber. Perpendicular through movements at the airport approaches and Russell are offset by 72 seconds. A stopped queue leaves about 10.7 metres between centres so individual roofs remain visible. The renderer hides cars in 62 lane-specific intervals identified from bridges, ramps and foreground buildings in the map bake.

For local incidents use `south_route(id)` and a zero-based lane numbered from the driver's left. `south_point(road,metres,south_offset(road,lane))` returns the projected position and direction. Measure distance from the first point of that directed route. A future blocked lane can reserve a downstream release time in `south_release` so its approach brakes naturally.

## Verification

Run `blood test --release -k 'South road'`. The tests cover signed lane travel, registration, saturated queues, signal clearance, day and event demand, daylight saving changes, closures, viewport boundaries, reversible animation and restart. A useful replay is January 2, 2027 at 18:15 Las Vegas time, epoch `1798942500000`, with pan `(1740,1408)`. Compare the post-game departure wave at `1798955700000`. Run `./projector --event-check` to compare the local roads with I-15 excluded. After the entry and deck corrections, the game increased the visible count from 362 to 430 on arrival and from 271 to 347 on exit. At 18:15 on January 3 the count stayed at 344.

A ticket samples event demand at dispatch. An attendance change cannot retroactively admit traffic in front of an existing queue. The two route origins inside an intersection, Russell westbound and Sinatra northbound, reserve entry against the opposing light. Each surveyed cover interval now clips individual body and lamp samples at each lip. The old full-vehicle disappearance remains only when every visible part is behind the deck.

An earlier offline stress run on the initial routes checked 32 starting times and four admission levels across all lanes. It sampled 13,394,392 matched vehicle intervals and 72,579 stop-line crossings. The checks found no backward movement, mid-route appearances or entries during red. The smallest observed same-lane separation was 10.7 metres. Useful next work includes turning movements at Russell and measured local signal splits.
