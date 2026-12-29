# From the Mirage lagoon to a glass guitar

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798138800000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/guitar-build.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/guitar-build.gif?v=29g1" alt="The lagoon gives way to a concrete deck and a rising blue glass guitar. The old hotel's two visible wings turn blue from the bottom up." width="660"></picture></a>

[Find the crane](https://xberenguer.github.io/mini-world-blood/#view=1798138800000,0,0) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/guitar-build-view.webp?v=29g1) · One Thursday per frame from July 11, 2024 through December 24, 2026

Look just west of Las Vegas Boulevard across from the Venetian. Follow the red crane behind the body. Where the glass stops, there is a narrow line of exposed concrete. Watch the two older wings at lower left late in the sequence.

| Stop the clock | What to look for |
| --- | --- |
| [July 11, 2024](https://xberenguer.github.io/mini-world-blood/#view=1720724400000,0,0) | The lagoon and original gold hotel. The [last guests left July 17](https://lasvegassun.com/news/2024/jul/17/volcanos-last-blasts-are-a-must-see-as-mirages-clo/). Both room runs and their guest trips stop at 11 AM PDT. |
| [May 29, 2025](https://xberenguer.github.io/mini-world-blood/#view=1748545200000,0,0) | A fenced site and the first slab. [FOX5 aerials](https://www.fox5vegas.com/2026/08/20/hard-rock-las-vegas-guitar-tower-nears-completion-blue-glass-panels/) show the cleared site on April 30. The [foundation was reported complete](https://www.500nations.com/news/nevada/2025/hard-rock-las-vegas-archive/) in May. |
| [March 5, 2026](https://xberenguer.github.io/mini-world-blood/#view=1772737200000,0,0) | Glazing trails the open decks. [March photographs and floor counts](https://www.500nations.com/news/nevada/2026/hard-rock-guitar-hotel-construction-progress/) place the glass near level 25 and the deck at 36. |
| [October 29, 2026](https://xberenguer.github.io/mini-world-blood/#view=1793300400000,0,0) | [The concrete body reached 542 feet in May](https://www.casino.org/news/video-hard-rock-las-vegas-construction-update/). Steel begins to extend the neck. |
| [December 24, 2026](https://xberenguer.github.io/mini-world-blood/#view=1798138800000,0,0) | The latest modeled stage follows the [December 1 photographs](https://www.500nations.com/news/nevada/2026/hard-rock-las-vegas-guitar-hotel-nears-full-height/). Compare the dark curtain wall and remaining site lights [after sundown](https://xberenguer.github.io/mini-world-blood/#view=1798524000000,0,0). |

The old pool and hotel paths go quiet. Two public walks near [Treasure Island](https://www.openstreetmap.org/way/33959894) still have pedestrians. Their new simulated stays use its two nearer wings. The booking changes at check-in, so a group walks back to the same room it left.

## What is measured

The [new footprint](https://www.openstreetmap.org/way/1468774558) and [30-floor older tower](https://www.openstreetmap.org/way/27727143) use the same isometric projection as the roads. With the pinned December 26 Nevada extract and pyosmium, run `python3 tools/check_guitar_site.py nevada-latest.osm.pbf`. The four corners round to the nearest sample with a maximum residual of 0.468 samples. This measures rounding on the grid. The registration of the original illustration can add its own error. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

[The engineer](https://www.desimone.com/newsroom/hard-rock-las-vegas-tops-out) describes a 660-foot design. The [shared Blood model](../src/guitartower.blood) projects the deck and steel separately. A ray through the visible body also hides the portion of sidewalk behind it. The sun casts onto the bounded site. The crane parks in storms, high winds and outside a modeled working shift. Weather, the viewing angle and the time of day change the reflections.

## Where the model estimates

The [calendar](../src/guitarsite.blood) interpolates the deck and facade heights between reports. It simplifies demolition into a single clearance date. The waist, cutaways, glass tones, work lights, crane position and shift, and the 18-floor December refit are visual estimates. Only the illustrated map has the two original window runs to refit. Both verified city maps use the new footprint. The clock holds the last modeled stage until a later survey documents the crown, crane removal or opening. The rest of the city retains its own survey dates.
