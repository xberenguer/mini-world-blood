# Roads across the whole map

The standing goal is to trace every road from the survey to the pavement on screen and then to the people and vehicles that can use it. Start with the [traffic guide](REGIONALTRAFFIC.md) for observations and simulation limits. The cameras below replay the December 28 checks in Las Vegas time.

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

## Release checklist

| Check | Evidence to collect | Follow-up |
|---|---|---|
| Survey coverage | Source ID, class, access, direction, level and clipped length | Separate skipped features, duplicates and real restrictions. |
| Connections | Nodes, gates, turns and changes of grade | Investigate unexplained ends, seams and parallel roads. A crossing can be a bridge. |
| Appearance | Pavement samples, bends, shadows and overlaps with ground or buildings | Distinguish real roofs hiding the street from a house placed on pavement. Check moving and stationary views. |
| Driving | Eligible distance by direction, traffic paths and moving vehicles at multiple times | Check lane counts, junction continuity and traffic demand. A single empty frame proves little. |
| Walking | Mapped paths, safe crossings, entrances and access restrictions | Flag homes far from the network. Do not infer a public walkway from a nearby road. |

Run the [street preparation tests](MOUNTAINSTREETS.md), compare the [traffic evidence](REGIONALTRAFFIC.md), then render reference views in daylight and darkness with the native and browser engines. Include boundaries of the original city and any new extent. Preserve failed examples until the cause is understood. The first bend under review is [I-15 at Sloan](https://xberenguer.github.io/mini-world-blood/#view=1798474200000,11494,11987).

Road geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The measurements above use the December 26, 2026 Nevada extract.
