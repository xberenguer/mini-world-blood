# South Strip exterior lighting

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1540,1120"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/desert-gold-night.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/desert-gold-night.gif?v=vegas1" alt="Vertical lines of gold light move across two hotels southeast of the dark Luxor pyramid" width="748"></picture></a>

[Open the night view](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1540,1120) · Watch the gold brighten from left to right on W Las Vegas and Mandalay Bay. Each loop covers one simulated 18-second cycle.

The mapped surfaces fall outside the central 1280 × 832 artwork. Use the extended south view. All coordinates below are source samples measured before printable ASCII fitting. The additions are architectural lights and one fixed illuminated sign. No new video billboard has a sufficiently verified visible mounting point in this view.

## What the camera sees

<details>
<summary>Registered surfaces and excluded displays</summary>

| Property | Visible treatment | Limits and gaps |
| --- | --- | --- |
| [Mandalay Bay](https://www.openstreetmap.org/way/27858550) | Fourteen gold strips across three visible sections, x 1420–1483. The short strip at x 1433 ends at y 1012 above the foreground wing. | The [MGM guide](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt3c94703ac8ed966e/mandalay-bay-meetings-convention-sponsorship-guide-no-pricing.pdf#page=17) lists both marquees. The existing height survey in *The I-15 signs* places the Boulevard pylon near 36.091890, −115.173373 behind the tower. Leave the freeway marquee in place. |
| [W Las Vegas, formerly Delano](https://www.openstreetmap.org/way/118347176) | Nine gold strips on two faces, x 1327–1363. | No verified separate roadside video board added. |
| [Luxor obelisk](https://www.openstreetmap.org/way/399368723) | The blue lettering and white backlight documented in the [UNLV sign survey](https://special.library.unlv.edu/ark%3A/62930/d1pr7n21j) read as a single steady blue-white line at x 1374, y 917–925. The cap and foot remain clear. | UNLV describes a separate small LED pylon at the southeast corner. Its precise base and current face could not be registered. The [new lobby, showroom and walkway displays](https://extrapro.com/case-studies/luxor/) are inside the complex. Existing pyramid lights and beam remain unchanged. |

</details>

[YESCO](https://www.yesco.com/yesco-retrofits-neon-lighting-with-led-strips-on-mandalay-bay-delano-hotel-towers/) confirms the RGB retrofit on both hotels. [KTNV's interview with the lighting supplier](https://www.ktnv.com/news/las-vegas-company-led-connection-helps-iconic-strip-properties-go-green-with-energy-efficient-lighting) documents pixel chasing. The [MGM exterior photograph on page 21](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt4666171f026bc684/mandalay-bay-meetings-conventions-sponsorship-guide.pdf#page=21) shows vertical white light on warm gold. A smooth 18-second chase approximates that effect on the visible dividers. Direction, timing, brightness and dusk fade are rendering choices. There is no sponsor content or event schedule.

See [the I-15 evidence](MARQUEES.md) for the two visible portrait panels.

## Verification

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,1540,1120"><img src="https://xberenguer.github.io/mini-world-blood/gallery/desert-gold-day.webp?v=vegas1" alt="The dark Luxor pyramid and gold hotel wings in full sun" width="748"></a>

[Compare the same roofs at noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,1540,1120) · The gold in this view comes from the buildings. The animated strip lights are off.

At pan (1540, 1120), subtract (770, 560) from each map point. Compare phase 0 and 9000 ms at night on fresh crops. Check W at (557, 465), Mandalay Bay at (650, 440) and the stationary Luxor sign at (604, 361). The foreground break at (663, 453) stays clear. At noon the pass makes no changes.

The registered day and night rasters were inspected directly. An independent coordinate check found all 726 tower samples on continuous gold dividers. The nine obelisk samples bring the full mask to 735. Including horizontal, vertical or both half steps gives 1470, 759 and 1518 samples respectively.

Run `blood test --release --guard -k 'Gold tower' -k 'Desert light'`. Both [lighting checks](../src/desertpanelstests.blood) passed on macOS at `5f002dc`. They cover motion after character fitting, the stationary sign, four camera alignments and the groups marked for redraw.

Map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html).
