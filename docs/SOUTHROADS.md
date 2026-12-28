# South Strip traffic

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682527000,1740,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.gif?v=vegas1" alt="A line of red brake lights thins out as cars cross Russell Road on Las Vegas Boulevard." width="760"></picture></a>

[Watch the queue at Russell](https://xberenguer.github.io/mini-world-blood/#view=1798682527000,1740,1408) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/strip-green-view.webp?v=vegas1) · Dec 30, 2026 · 6:02:07 PM

Look right of center in the full view. The signal turns green four seconds into the replay, and the line of brake lights starts to break up.

The local model has 14 directed routes covering 56 km of travel, with 24 lane groups and 82 stop lines. Two of these routes (six groups) serve as a fallback for the freeway. If the map has a valid [I-15 survey](../MAP.md#i-15-south-of-the-original-view), four continuous streams from the original district replace the fallback. Cars travel in the mapped direction on each carriageway. The airport pair follows Paradise Road and Wayne Newton Boulevard toward Terminal 1 and University Center Drive on departure. Traffic and signal states are simulated. No live location or traffic service is used.

## Road and count sources

Geometry in [southroadmap.blood](../src/southroadmap.blood) is derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) used for registration is dated December 26, 2026 at 21:21 UTC. The survey simplifies directed ways, splits two-way roads into right-hand carriageways and groups nearby stop lines. One missing eastbound approach on west Tropicana is inferred from its opposite.

### Counts and dates

The [Nevada DOT TRINA station layer](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) supplies 2025 annual average daily traffic (`AADT_2025`, keyed by `Name`). The linked NDOT hourly reports supply direction and timing. Their headings give the actual dates even when the URL includes `2023`. The daily average combines both directions except on the two one-way airport approaches. The display share is a simulation choice for the through lanes we draw.

| Route IDs | Location | Daily average | Hourly report | Pacific dates | Hours | Display share |
| --- | --- | ---: | --- | --- | ---: | ---: |
| 0 south, 1 north | Las Vegas Boulevard south of Mandalay Bay Road | 42,000 | [0030264](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030264.pdf) | Jun 15–22, 2021 | 168 | 52% |
| 2 south, 3 north | I-15 fallback south of Tropicana | 178,000 | [0030052](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030052.pdf) | Apr 18–25, 2022 | 168 | 67% |
| 4 east, 5 west | West Tropicana near Dean Martin Drive | 61,000 | [0030058](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030058.pdf) | Aug 1–8, 2022 | 168 | 44% |
| 6 east, 7 west | East Tropicana west of Paradise Road | 76,000 | [0030262](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030262.pdf) | Apr 30–May 7, 2024 | 158 | 39% |
| 8 south, 9 north | Frank Sinatra Drive near Arena Drive | 27,000 | [0031598](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031598.pdf) | Jun 14–21, 2022 | 168 | 30% |
| 10 east, 11 west | Russell Road west of Frank Sinatra Drive | 20,600 | [0031020](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031020.pdf) | Oct 14–17, 2024 | 72 | 44% |
| 12 inbound | Paradise Road south of Tropicana, station 0030263 | 44,000 southbound | [0030261 upstream](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030261.pdf) | Jun 14–19, 2022 | 125 | 17% |
| 13 outbound | University Center Drive north of Tropicana | 32,500 northbound | [0030772](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030772.pdf) | Apr 22–29, 2025 | 167 | 17% |

These snapshots cover at most one week per site. Seasonal travel, pandemic-era patterns, construction and special events can bias individual hours. The airport roads also carry local trips. The model has no current congestion, traffic control or incident feed.

### From an hourly report to a lane

The [hourly table](../src/southcounts.blood) uses the median available Monday–Thursday count at each local hour to reduce the influence of isolated spikes. Friday, Saturday and Sunday each have their own profile. The model centres counts on the half hour and interpolates in elapsed time across midnight and daylight saving changes. A weekday [holiday](../src/events.blood) uses the mean of Saturday and Sunday as an estimate. Sports fixtures, work shifts and New Year restrictions still use their own calendars.

- East Tropicana lacks Tuesday 04:00–13:00 and University Center lacks Tuesday 09:00. Those hours use the other three weekdays. University Center supplies a road total only.
- Russell has three weekday counts per hour. Friday through Sunday use the corresponding West Tropicana direction, scaled by the ratio of Russell to West Tropicana weekday totals after taking the hourly medians.
- Paradise uses southbound timing 760 feet south of Flamingo on the same route, with two or three weekday values per hour. The report ends Sunday at 13:00, so Sunday 14:00–23:00 repeats Saturday's values. The annual total comes from the one-way section south of Tropicana.

To reproduce the table, weight the four profiles by 4, 1, 1 and 1. Sum both directions once per station, or just the relevant direction for each airport road. Store each direction's peak hour in millionths of that station week, and each hourly value in thousandths of the directional peak. Multiply seven days of annual average traffic by the display share and peak fraction, then divide by the available lane slots per hour. Round each step to nearest, with ties up. The result is the peak admission probability in ten-thousandths per slot.

Display shares aim to preserve the previous expected weekly admissions at `1a928d2` to the nearest whole percent of the new annual totals. Reduce the share where either direction would exceed the 96% base slot limit. A game adds arrivals before the start and departures after it, with the strongest arena effects on Frank Sinatra and Tropicana. Frank Sinatra's measured northbound share was 60.7% of 186,519 vehicles. The base model also gives that direction 60.7%, up from 45.1% using a Koval Lane proxy.

## Playback and integration

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=75324cd" alt="South Strip traffic approaches the stadium before the January 2 game." width="760"></a>

[Open the game-day approach](https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408) · Jan 2, 2027 · 6:15 PM

Compare the approach with [the departure wave at 9:55 PM](https://xberenguer.github.io/mini-world-blood/#view=1798955700000,1740,1408) from the same camera.

The [district renderer](../src/regional.blood) draws cars on the extended 1280 × 832 map after composing terrain and before drawing aircraft or projecting glyphs. It passes the presence of a surveyed freeway to `scheduled_driving`. The result counts painted cars from the local routes alone. The calendar instant `now` and local `t` select lighting and existing closure rules. The event pulse and occupancy follow the selected date. The continuous detail clock `phase` drives dispatch, movement and signals during a dial hold. The retained airport view uses a row mask. The standalone `south_driving` entry point reconstructs every lane for comparison. The two clocks coincide during ordinary playback.

A stable entry slot determines each car's paint and travel time. A bounded replay calculates its queue position, reserves space beyond short intersections and delays release behind the preceding car. Green lasts 61 seconds in a modelled 144-second cycle with four seconds of amber. Perpendicular through movements at the airport approaches and Russell are offset by 72 seconds. A stopped queue leaves about 10.7 metres between centres so individual roofs remain visible. The renderer hides cars in 62 lane-specific intervals identified from bridges, ramps and foreground buildings in the map bake.

For local incidents use `south_route(id)` and a zero-based lane numbered from the driver's left. `south_point(road,metres,south_offset(road,lane))` returns the projected position and direction. Measure distance from the first point of that directed route. A future blocked lane can reserve a downstream release time in `south_launch` so its approach brakes naturally.

## Verification

<details>
<summary>Counts, signal checks and replay dates</summary>

Run `blood test --release -k 'South road'`. The tests cover signed lane travel, registration, saturated queues, signal clearance, day and event demand, daylight saving changes, closures, viewport boundaries, reversible animation and restart. A useful replay is January 2, 2027 at 18:15 Las Vegas time, epoch `1798942500000`, with pan `(1740,1408)`. Compare the post-game departure wave at `1798955700000`. Run `./projector --event-check` to compare the local roads with I-15 excluded. With local hourly demand, the game increased the visible count from 323 to 389 on arrival and from 272 to 329 on exit. At 18:15 on January 3 the count stayed at 266.

A ticket samples event demand at dispatch. An attendance change cannot retroactively admit traffic in front of an existing queue. The two route origins inside an intersection, Russell westbound and Sinatra northbound, reserve entry against the opposing light. Each surveyed cover interval now clips individual body and lamp samples at each lip. The old full-vehicle disappearance remains only when every visible part is behind the deck.

The [count tests](../src/southcounttests.blood) check every directional profile, weekly totals and morning peaks. They also exercise maintenance, holidays, New Year closures, both clock changes, game-day dispatch, accelerated preview and the return to live time. For fresh hourly data, prioritize a full count on Russell and the one-way inbound airport section.

A separate baseline replay sampled all 24 lanes every five seconds for seven days from December 14, 2026 at midnight Pacific. It counted crossings at the nearest route position to each annual counter. The 12 local roads carried 758,177 simulated cars past the counters against 759,427 expected from the calibrated probabilities. Including fallback I-15 yielded 1,594,247 against 1,594,261. These are implementation checks using the same inputs that set the probabilities. Across 2,903,064 lane samples and 107,231,471 successive vehicle positions, no car reversed, exceeded its lane speed beyond one millisecond of rounding or appeared or disappeared mid-route. Minimum following distance was 10.70 m.

Against `1a928d2`, the centre, north, New Year and show images were byte-identical. Of 44 fixed views, 21 changed, only within glyphs sampling the southern extension. Run `--south-check`, `--north-check`, `--event-check`, `--newyear-check`, `--proof`, `--show-proof` and `--nye-proof` on the same prepared maps. Save `proof.ppm` after each of the last three commands. Run `--tour-check` for moving views and cold redraws.

A private Apple silicon release build alternated the previous and current `south_driving` pass for 672 samples per case after warm-up. Every 15 minutes across that week the Tropicana view averaged 798 then 753 µs of process CPU. KLAS averaged 356 then 343 µs. The KLAS view showed about 68 local cars at 09:00–09:59 versus 58 previously, and 39 at 23:00–23:59 versus 56. Different vehicle counts affect these timings. The measurements exclude terrain, through I-15, presentation and other overlays.

An earlier offline stress run on the initial routes checked 32 starting times and four admission levels across all lanes. It sampled 13,394,392 matched vehicle intervals and 72,579 stop-line crossings. The checks found no backward movement, mid-route appearances or entries during red. The smallest observed same-lane separation was 10.7 metres. Useful next work includes turning movements at Russell and measured local signal splits.

</details>

## Reservation reuse

The [lane cache](../src/southbook.blood) keeps every admitted ticket in order, including hidden leaders. A car’s dispatch instant stays fixed as the motion clock advances. Signal crossings and downstream storage therefore stay fixed in absolute time while the same tickets and demand rules apply. Each new frame evaluates the active stop, acceleration, brake lights and following distance at the exact current millisecond.

A lane plan expires at the next dispatch slot, the first pending car’s entry or the first millisecond beyond the oldest ticket’s inclusive horizon, whichever comes first. A second stop shortens this interval before its brake ramp can begin. Overlapping active stops or a short output buffer disable reuse. The half-hour demand anchor and both event ages must advance consistently with motion. Lanes affected by construction and the outgoing side of a clock release use full reconstruction.

Each camera can hold up to 42 lane plans with 384 tickets each. On this arm64 build the 392,784-byte array is allocated once a south, east or surveyed northern traffic view needs it. A full plan that cannot fit the next ticket is discarded. Reusing a camera requires no saved traffic file. For future incidents, include new variable reservation inputs in `SouthDemand` or run that lane without reuse.

### Verification and CPU

<details>
<summary>Queue reconstruction and timing comparisons</summary>

Run `blood test --release --guard -k 'South bookings'` for [the boundary tests](../src/southbooktests.blood). They cover all surveyed lanes through an overlapping game day, the exact expiry instant, independent dial motion, lane changes, both daylight saving transitions, night work, overlapping stops and truncated storage.

A private Blood 0.0.22 release comparison used a shared Apple silicon development Mac. It alternated the order of the original and revised implementations per frame and measured process CPU. Both included the [parked aircraft change](PERFORMANCE.md#parked-aircraft-on-the-desktop-tour). Each of 19 scenarios ran 900 updates across all 24 lane groups, including the older freeway fallback. All 410,400 evaluations matched the count, ticket, exact distance, paint and brake level of 20,252,092 cars. The largest observed reservation list had 313 entries.

Reconstructing all lanes on each 60 Hz step took 733 µs on a game day and 860 µs with simultaneous stadium and arena demand. Reuse reduced these to 59 and 64 µs. During overnight work the same comparison gave 449 and 149 µs. Rapid independent dial changes, repeated backwards jitter and random clock jumps offered almost no reuse. The updated code cost 7–10 µs more per full lane set in these cases, roughly 1%. These figures exclude the road paint pass.

The complete 30 Hz [desktop tour](PERFORMANCE.md#eight-stop-desktop-tour) used both map caches, the timetable, synthetic weather and aircraft, beginning at noon in Las Vegas on December 27, 2026. The comparison below includes all shared scene work but excludes input, uploads, display and scheduling.

| Camera | Updates | Before | After | Change |
| --- | ---: | ---: | ---: | ---: |
| MGM and Tropicana | 2,400 | 5.677 ms | 5.019 ms | -11.6% |
| KLAS | 1,200 | 3.473 ms | 3.041 ms | -12.4% |
| Northern and central holds | 6,000 | 2.201 ms | 2.194 ms | -0.3% |
| Travel | 1,920 | 10.544 ms | 10.282 ms | -2.5% |
| Entire tour | 11,520 | 4.448 ms | 4.219 ms | -5.2% |

Another 2,160 paired frames included terrain capture. Mean process CPU per frame went from 6.27 to 5.46 ms with two events, 8.60 to 7.93 ms with storm and event traffic, and 7.75 to 7.05 ms during a release. With large date jumps the cost changed from 16.89 to 16.84 ms. An accelerated dial increased it from 5.01 to 5.06 ms. All 13,680 scene pairs matched pixels, projection keys, damage, map samples, prior traffic reservations, coach state and reported aircraft counts.

Separate road-only comparisons with the surveyed freeway enabled and disabled matched 2,880 full 1280 × 832 buffers, painted counts and row masks, covering 935,919 painted vehicles. Including paint, the mean cost of this road pass went from 1.08 to 0.72 ms. Release builds matched all 24 RGB proofs. The guarded suite passed 693 tests with two Linux-only skips. All 672 portable tests passed. The tests exercise scene rendering without measuring real display cadence. The [northern comparison](NORTHROADS.md#shared-reservations) covers the shared storage and timed Plaza closure.

</details>

## Queue and paint costs

The queue optimization kept the same admissions, tickets, vehicle profiles, stop lines and bridge masks. The queue replay skips a road only when every segment lies outside the visible extension. An eight-sample margin covers the projected lane offset, the 54/16-sample lamp radius, the survey coordinate rounding and center quantization. Curb signals and overnight work lights retain their own visibility checks.

Reservations reduce the clock modulo the signal cycle before adding relative arrival times. Elapsed delay is zero before braking and reaches the full delay after launch. The intermediate calculation still runs throughout the stop and covers the 120 ms brake-light tail. Only short blocks read or write reservations in the circular buffer. Cars arrive in order from front to back, so the draw pass traverses each lane's survey knots once. It clips offscreen points before testing bridge lips, retaining the original per-pixel exposure for every visible sample.

Run `blood test --release --guard -k 'South road'` to check the [paint, culling and signal tests](../src/southcosttests.blood) alongside the queue, signal, closure, calendar and deck tests. For a whole-frame comparison, build at `51e369c` and the updated revision and use identical prepared plates in separate directories. Compare the PPM files from `--show-proof`, `--nye-proof`, `--event-check` and `--south-check`, keeping each proof before the next overwrites it. Use `--tour-check` to check redraws after movement.

The offline check used Blood 0.0.22 on Apple silicon. All 455 native release tests with guards and 438 portable tests passed, including 20 targeted `South road` cases. Both portable proof hashes matched. Twenty native proof files on an older map and twenty on a fresh map with surveyed I-15 were byte-identical between revisions.

### Verification against the prior renderer

<details>
<summary>Matched replays and reference frames</summary>

A local comparison build compiled the original functions from `51e369c` and the updated functions into one release process with separate buffers. It checked the following cases.

- All 24 lane groups, 576 timestamps per group and four admission patterns gave 55,296 lane replays. The 2,714,679 output vehicles had identical tickets, distances, paint and brake levels. The cases included full and partial queues, changing event attendance, the final game tail, both daylight saving transitions and shortened output buffers.
- Each of the 124 covered interval edges was sampled from 20 metres before to 20 metres after the edge in quarter-metre steps. Both versions rejected the same 100 deeply covered samples. All 79,456 remaining comparisons matched across the four pan parities and all six local vehicle profiles.
- Fourteen camera and clock cases ran twice, once with local freeway traffic and once with it disabled for the surveyed I-15. They included the extension edge, Tropicana, the airport, the moving camera, arrival and departure waves, a demand step, a dial hold, midnight, dusk, overnight work, the New Year closure and varied dates and views. All 18,200 full 1280 × 832 road buffers, painted counts and requested damage masks matched. These comparisons covered 5,604,663 painted vehicles including the warm-up frames.

</details>

### Local road CPU

<details>
<summary>Road processing measurements</summary>

The comparison alternated the two functions within each frame and used process CPU time. Each case had 10 warm-up frames and 640 measured frames. The median reduction over 28 cases was 31.9%, ranging from 27.0% to 70.3%. The table reports representative cases with the survey flag enabled. It isolates `south_driving` and excludes the separate I-15 stream, terrain, aircraft, glyphs and display. Absolute timings vary with host load.

| Camera and instant | Prior mean | Updated mean |
| --- | ---: | ---: |
| Edge at (202, 1), noon | 656 µs | 203 µs |
| Tropicana at (1360, 1060), noon | 1,405 µs | 909 µs |
| KLAS at (3430, 765), noon | 573 µs | 405 µs |
| Tropicana to KLAS | 946 µs | 635 µs |
| Arena arrivals at (1740, 1408), 18:15 | 1,441 µs | 954 µs |
| Arena departures, 21:55 | 1,103 µs | 751 µs |

A second run with 480 measured frames per case saved a median of 32.8% (27.3–71.4%). It checked all painted counts and marks, and compared the raster every 32 frames.

</details>

### Whole-frame cost and limits

<details>
<summary>Full frame timings and limitations</summary>

A paired release build rendered two independent window states at each instant. The views, glyph keys, damage masks and full 2560 × 1664 pixels agreed on all 1,800 frames. The first eight cases used the tour locations and times. Four more covered arena arrival, arena departure, a held dial and dispersed pans and dates. Each stop included 30 warm-up frames and 120 measured frames. Comparisons ran outside the CPU timers.

Mean CPU per frame for the eight tour views fell from 5.32 to 5.08 ms (4.5%). Tropicana fell from 6.92 to 6.42 ms and the moving view from 12.97 to 12.60 ms. Center changed by less than 0.01 ms and the return to Center took 0.03 ms longer. These are offline renderer timings on one machine. They exclude presentation, live observations and other host work.

Two separate `--tour-check` runs per revision passed the cold redraws. The machine was shared and elapsed times varied. The prior runs had 77 and 5 frames above 16.67 ms out of 960 each. The updated runs had 38 and 0. Worst times reached 141.83 and 73.84 ms respectively. These measurements do not establish a sustained display cadence.

When adding lanes or new vehicle types, recheck the eight-sample survey margin, lamp reach, roof bounds and replay horizon. Future admission changes should keep the event window on each demand record and evaluate attendance at dispatch.

</details>
