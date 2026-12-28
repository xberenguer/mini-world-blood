# A small wake across Boulder Basin

<a href="https://xberenguer.github.io/mini-world-blood/#view=1781968220550,23490,-13372"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-boulder.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-boulder.gif?v=28r2" alt="A cream boat draws a V-shaped wake across the blue-green water of Boulder Basin." width="500"></picture></a>

[Follow the wake](https://xberenguer.github.io/mini-world-blood/#view=1781968220550,23490,-13372) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-boulder-view.webp?v=28r2) · 3.6× speed · Jun 20, 2026 · 8:10 AM PDT

Set pan `23490 -13372`. Watch the center of the lake for a cream bow
and two thin, spreading lines of foam. The stern is amber. Halfway
through the crossing the boat points almost straight up or down.

| Replay | Local time at the center | Start in UTC milliseconds |
| --- | --- | --- |
| Toward Callville | June 20, 2026 at 8:10:30 am PDT | `1781968220550` |
| Toward Hemenway | December 15, 2026 at 1:21:30 pm PST | `1797369680550` |
| Still water | June 20, 2026 at 8:23:30 am PDT | `1781969010000` |

For either moving example use whole-cell crop `243 107 26 24` with
64 frames at 300 ms. Both passages are simulated. They carry no vessel
identity, observation or published departure time.

## What the map supports

The [National Park Service](https://www.nps.gov/lake/planyourvisit/motorized-boating.htm)
describes the types of motorboats in use. A
[local boating guide](https://www.lakeboatrental.com/lakes/nevada/lake-mead)
places both Hemenway Harbor and Callville Bay around the open water
of Boulder Basin. The [Callville operator](https://callvillebay.com/complete-guide-to-renting-a-boat-at-lake-mead/)
describes summer demand and quieter winter fishing.
[Las Vegas Boat Harbor](https://boatinglakemead.com/rental-reservation/all-rentals/)
lists morning starts and season-dependent returns.

The model shows only a middle stretch of the basin. It omits marina
approaches, beaches and launches. The
[Nevada rules in NAC 488.455 and 488.465](https://www.leg.state.nv.us/nac/nac-488.html)
cover flat wakes at harbors and buoyed zones, and exclusion areas.
The [park compendium](https://www.nps.gov/lake/learn/management/superintendent-s-compendium.htm)
identifies restricted waters. The [park water-use guide](https://www.nps.gov/lake/planyourvisit/upload/water-use-regs-2011.pdf)
also describes near-shore and proximity restrictions. This scene
has no live positions of buoys, people, hazards or other craft.
It provides no navigational guidance.

| Modeled point | Latitude | Longitude | Signed source samples |
| --- | --- | --- | --- |
| Southern end | 36.0630894 | -114.7577521 | `12700 -5340` |
| Middle | 36.0904903 | -114.7377260 | `12385 -6270` |
| Northern end | 36.1086908 | -114.7058079 | `12640 -7200` |

The fitted arc is about 7.1 km under the city's local registration.
Sampling it at 2,001 points put it more than 3 km from the measured
[marina centers](HARBORS.md) and over 400 source samples from the
nearest dry survey knot. The shoreline uses modified Copernicus
Sentinel data from December 10 and 15, 2026. Map context ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Recheck the arc when the shoreline or designated restrictions change.

## Simulation and checks

A date-seeded chance per local minute rises from 3 per thousand
in winter to 20 per thousand in summer. A candidate needs 20 clear
minutes behind it. The daylight margins, rates, 13-minute crossing,
direction, speed, hull and foam are artistic choices. The model uses
the city clock and daylight without a live wind or vessel feed.
The 2026 calendar test produced 47 January and 271 July appearances
over the whole course. A stationary camera sees only its own stretch.

The hull moves at about 8.8 to 9.7 m/s. Position uses milliseconds,
including during replays. The wake widens from previous positions for
under five seconds. A 53 by 27 knot water check surrounds the entire
hull and wake. Any dry sample suppresses the pass at that position.

Call `valley_craft(mut grid,source,ms,raw)` once on the fresh exterior
grid, after the city cut and before `sample_south`. Pass the actual
clock in milliseconds. The minute-rounded lighting key is separate.
The stored relief tiles stay clean.

Four targeted Blood release guards cover the calendar, motion, dry
edges, clipped strokes and time changes. An isolated macOS probe used
the real survey mask, a flat water backdrop and the shared
`sample_south`, `convert` and `ascii_frame` functions. It checked
62,400 positions in both directions at 25 ms intervals. All 268 fixed,
moving, quiet and rewind frames passed. Each moving crop had 12 to 20
changed cells. In 4,096 calls per case an active pass took about
3.2 microseconds per draw and a quiet view about 0.43 microseconds.
These timings exclude the map and glyph conversion. Integrated
renderer and platform checks belong to the regional build.
