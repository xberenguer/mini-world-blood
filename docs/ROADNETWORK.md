# Roads across the whole map

The [daily-trip replays](DAYLIFE.md) cover two different cases. A Rio
driver has a reserved but untraced commute. A Silverado driver follows
1.241 km to the park and 1.323 km home. The approach uses way 639812359
through node 13593872727 and the exit uses 428980042 through 13593872726.
Leave crossing 1482335416 unmarked. Paths 355755719 and 355755709 lead
to the center, with 355755721 and 355755711 serving the park. The
December 2026 [OpenStreetMap](https://www.openstreetmap.org/copyright)
geometry supplies the route. Trip frequency and yielding are simulated.

The [neighborhood audit](ROADCHECKS.md#las-vegas-neighborhood-round-trips)
separates scheduled residents, connected local streets and cars visible on
the character grid. Keep a per-block list of missing origins, passages and
returns. Reconcile permanent homes, household vehicles, hotel guests and
commercial fleets before comparing valley-wide driving and parking totals.
Draw a parked vehicle only where it can be seen. Indoor and covered spaces
still need a vehicle record. Use a single identity across a change of road
owner and distinguish parked time, moving time and time spent in a queue.

The standing goal is to trace every road from the survey to the pavement on screen and then to the people and vehicles that can use it. Start with the [traffic guide](REGIONALTRAFFIC.md) for observations and simulation limits. The cameras below replay the December 28 checks in Las Vegas time.

Apply the [cross-city checklist](CITYPARITY.md) to both Vegas and LA.
Include SR 60 near 34.036383, −118.126208 as a regression view. Test
directions and actual lane use, time gaps, overtaking, vehicle variety,
visible headlight pairs, bridges and distant travel with an unchanged
clock. Report any one-line fallback or admission thinning separately.

## Target for every road

Lane geometry and intersection behavior are one acceptance check.
At each approach record the actual lane count, usable width, markings,
movement per lane, merge and pocket lengths, speed limit, direction,
signed exceptions and date. Trace a vehicle through each eligible
movement to its receiving lane without a position or clock reset.
Test yielding, control phases and a prohibited movement as well.
A wide painted street with a single simulated queue is unfinished
when several through lanes should carry traffic.

Start with Las Vegas Boulevard near Sunset Road, Silverado Ranch and
South Point. Continue outward to adjoining blocks. Include small
streets and classify missing geometry, excluded access, missing trips
and missing visible cars separately. Repeat across all of Las Vegas,
then carry shared behavior to LA and the connector. Record unknowns
instead of copying another approach's rules.

Aim for 1:1 operation on the whole map, including the original city,
connecting roads and future areas. Record a source, date, direction,
segment limits, coverage and confidence for each feature. Distinguish
a direct measurement, a nearby proxy, a model and an unknown. Log
a discrepancy even when it is too small to draw at the current zoom.
Keep the following cases as release controls.

| Location | What to check |
|---|---|
| Central Strip and resort approaches | Count visible streams and hourly crossings by direction. Separate through lanes, buses, turning traffic, closures and queued vehicles. Compare peaks with quiet hours. |
| I-15 by Sloan and South Las Vegas Boulevard | Retain the measured corridor totals, check each lane against the geometry and keep passing lights independent of poles. |
| [Knight Ranch turn](REGIONALTRAFFIC.md#where-a-road-leads) | Trace departures, upstream delays and returns. Compare a full local year with the unmetered baseline. Inspect bare ground with traffic absent. |
| Southern Highlands Exit 27 and a city light | Preserve inventoried lights at their coordinates while suppressing procedural ones. |
| New region, inner city and every join | Test both directions, legal access, camera motion, daylight and night. Track unresolved links, dispatch limits and rendering losses. |

## I-15 south of Jean

Use the [Jean registration record](world/JEAN.md) for the Las Vegas to Mojave join. Match center, pavement width, soil exposure, lane assignment and ticket clock before a new road enters service. Keep the same traffic through the clipping boundary. Where independent counters describe the next stretch, record the handoff and test for a doubled or missing stream. Apply the same checks at the next city and rural boundary.

## Daylight road edges near Lake Mead

At pan `25088 -8035`, follow both sides of the highway through source samples `(13706,-3508)` and `(13706,-3507)`. The two samples share the same coarse terrain cell and development density. The neighborhood pack tags the first as part of a lamp disc. Its old daylight blend used 134 parts in 256 of neighborhood color against 8 on the adjacent ground.

The [roadside check](../src/valleyroadglow.blood) uses nearby asphalt, ground colors and mapped road coverage to restore the bare-ground blend during daylight. Keep raised roads, markings, curbs and wet cells intact. The lamp retains its original night exposure. Run `blood test --release --guard -k "Road glow"` and compare both edges on a stationary view, a slow pan and a return from night. Use Hemenway Harbor at `25088 -9079` as a shoreline control. Its water and marina should remain unchanged.

## Two different causes of missing roads

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798474298500,13363,19840"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-jean-through.webp?v=28s1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-jean-through.gif?v=28s1" alt="Vehicle lights move along both sides of I-15 near Jean through the former gap at the southern edge." width="575"></picture></a>

[Follow I-15 at Jean](https://xberenguer.github.io/mini-world-blood/#view=1798474296000,13363,19840) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-jean-through-view.webp?v=28s1) · 8:11 AM

**Jean.** Both carriageways and traffic already continued past the point where the pavement disappeared. A separate neighborhood layer lost a line when part of it fell outside its bake. Its bare ground then covered the road. The renderer now reduces that ground's contribution in proportion to the surveyed pavement coverage. Check both directions in daylight and darkness, past the old break to the actual camera limit. The road continues beyond the displayed region.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798474440000,12538,1195"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-hillside-streets.webp?v=28s1" alt="Curved residential streets approach the houses in the foothills on the right of the Henderson view." width="840"></a>

[Explore Henderson](https://xberenguer.github.io/mini-world-blood/#view=1798474440000,12538,1195) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-hillside-streets.webp?v=28s1) · 8:14 AM

**Henderson.** Here the road selection itself dropped gated streets. [The extended street layer](MOUNTAINSTREETS.md) recovers the visible pavement. Of 946 connected groups of added ways across the entire expansion, 901 share at least one node with a previously retained road. Check the 45 others individually, starting with the 13 interior groups outside the edge cases. No visitor access, foot route or simulated trip follows automatically from a shared node. [MacDonald Highlands](https://macdonaldhighlands.com/parks/) and [Ascaya](https://www.ascaya.com/amenities/) describe residents’ facilities.

## South Point east valet

At pan `6428 4736`, watch near display `1290 811`. Replay the [hotel shuttle](SOUTHPOINT.md#east-valet-and-the-airport-shuttle) at `1798427712348` (Dec 27, 2026, 7:15:12 PM PST) or the ordinary car at `1798488064348` (Dec 28, 12:01:04 PM). Start two seconds earlier and follow the lamps out from the canopy. At `1798427610765` the shuttle tail enters near `1202 754`.

The [mapped one-way drive](SOUTHPOINT.md#getting-to-the-doors) keeps its stations and clock. At 155.1 m the car used to snap through 31.8 degrees and the shuttle bent around the corner. Both now use one rigid axis with an estimated wheelbase of two thirds of the displayed length. In 17 ms geometry probes over car ages 60 to 70 seconds, the largest car lamp step fell from 1.040 m to 0.059 m. The shuttle's lamp spacing stays at 6.30 m through the bend. These are model checks. The hotel timetable supplies departure times only. I-15 volumes, Cactus turns and Silverado Ranch signal phases remain unverified here.

Run `blood test --release --guard -k "South Point"`. Compare held and moving views, reverse through the turn and check the [Route 117 crossing](RTC117.md) separately.

## Silverado Ranch Park to South Point

The Dec 26, 2026 survey connects Gilespie Street past the park and Silverado Ranch Boulevard west to Las Vegas Boulevard in both directions. Sampled valley pavement showed no bare-ground gap along those routes. Signal directions at Gilespie are mapped, but phases remain unverified. Follow [Route 117 at the hotel exit](RTC117.md#exit-to-le-baron) at pan `6428 4736`, time `1798494919250`. Check the stop before the crossing, the turn and the return after rewind.

## Spring Mountain Road and Sands Avenue at the Strip

Replay Dec 28, 2026 at pan `0 0` from `1798507619600` (5:26:59.600 PM PST). Watch the westbound compact near display `1279 371` and the eastbound motorcycle near `1103 464`. Each used to creep as the vehicle ahead moved. From green to its own brake release the compact advanced 0.39 source samples and the motorcycle 0.37. Both now hold their booked positions until `1798507622874` and `1798507628246` respectively. The crossing slots are unchanged.

These are model probes. [NDOT 0030068](../src/counters.blood) east of Mel Torme Way supplied directional profiles from Apr 24 to May 1, 2023. [RTC FAST 2192](../src/sands.blood) supplied the Dec 22 and 26, 2026 splits used to estimate signal windows. Neither measures individual stops here. Run `blood test --release --guard -k "Sands"` and replay both holds after a rewind.

## Terminal Island, Los Angeles

[Follow the Pier 400 truck](../tools/terrain/PORTDRAY.md) through the Navy Way junction,
over the tidal channel and into the gate. The December 30, 2026 check
covers five directions on 59 one-way records. Keep the visitor branch
separate, check both directions at the fork and inspect the rail bridge
at night. Lane counts on 24 records, all posted speeds, signal timings,
streetlight operation and local traffic counts need stronger evidence.

## Walking to the South Bay beaches

[Follow a car and a crossing group](la/SOUTHBAY.md) on the public
survey. Check the [two intersection models and 48 access exclusions](ROADCHECKS.md#south-bay-beach-crossings)
when changing regional roads, local trips or the pedestrian map.
Keep through traffic off [the Hermosa walkway and Pier Plaza](la/HERMOSA.md)
while retaining signed access. Repeat the test with the optional
trip graph before reporting coverage for that edition.

## Measured coverage and outstanding work

The [road verification record](ROADCHECKS.md) follows each active renderer,
its sources and its open questions. The desktop release runs
`./projector --road-check` against the prepared files before promotion.
It replays vehicle bookings, crossing times, opposing conflicts and road
illumination. Repeat the visual checks below even if every replay passes.

## Release checklist

| Check | Evidence to collect | Follow-up |
|---|---|---|
| Survey coverage | Source ID, class, access, direction, level and clipped length | Separate skipped features, duplicates and real restrictions. |
| Connections | Nodes, gates, turns and changes of grade | Investigate unexplained ends, seams and parallel roads. A crossing can be a bridge. |
| Appearance | Pavement samples, bends, shadows and overlaps with ground or buildings | Distinguish real roofs hiding the street from a house placed on pavement. Check moving and stationary views. |
| Driving | Eligible distance by direction, traffic paths and moving vehicles at multiple times | Check lane counts, junction continuity and traffic demand. A single empty frame proves little. |
| Lane use | Directional through counts, turn pockets, bus restrictions, reversible lanes, merges and drops | Check each occupied lane on screen and at every change of width. |
| Signs and speeds | Sign location and facing, posted and conditional limits, measured speeds and queue travel times | Respect time windows and restrictions. Never infer a legal speed from a simulated pace. |
| Signals and turns | Stop lines, phase plans, permissive and protected turns, applicable rules and posted exceptions | For turns on red check stop, permitted direction, conflicting vehicles, pedestrian priority, signs and time windows. Flag unresolved cases. |
| Fixed lighting | Fixture inventory, scope and date, lit and unlit controls | Compare the same view with vehicles present and absent. Exclude unsupported lamps and reflections without a source. |
| Urban trip coverage | Eligible segments by built-up block, legal routes, destination access, departures and arrivals on weekdays and weekends | Trace paths through scheduling, active vehicles and final pixels. Flag unexplained zero-service blocks and missing visible vehicles at each zoom. Include the east valley camera at 3759, −1009, field 128/128, in daylight, at peak and at 23:04 Pacific. Empty frames alone do not establish missing trips. |
| Trip continuity | Origin and destination access, approach volume, queue release and turning counts | Preserve upstream delay and vehicle identity across turns. Check peak, overnight and yearly totals separately. |
| Walking | Mapped paths, safe crossings, entrances and access restrictions | Flag homes far from the network. Do not infer a public walkway from a nearby road. |

Run the [street preparation tests](MOUNTAINSTREETS.md), compare the [traffic evidence](REGIONALTRAFFIC.md), then render reference views in daylight and darkness with the native and browser engines. Include boundaries of the original city and any new extent. Preserve failed examples until the cause is understood. The first bend under review is [I-15 at Sloan](https://xberenguer.github.io/mini-world-blood/#view=1798474200000,11494,11987).

Road geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The measurements above use the December 26, 2026 Nevada extract.
