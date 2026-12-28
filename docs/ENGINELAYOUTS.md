# Engine positions on reported aircraft

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1" alt="A simulated Boeing 727-200 moving diagonally across the sunlit runway" width="750"></picture></a>

[Open the simulated 727](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1) · Follow the narrow wings back to the thicker tail. This offline example uses a synthetic B722 report.

The renderer selects an outline from the exact aircraft type. This pass preserves the existing [FAA length and span](jettypes.md) of each model. Engine count and layout change in the compact drawing, the airport pass and the shadow. Photographs and diagrams guide the placement of nacelles and control surfaces. Their projected positions are estimates.

[FAA Order JO 7360.1K](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_JO_7360.1K_Aircraft_Type_Designators.pdf), PDF pages 24, 31, 33, 56–57, 71, 95 and 103, gives the aircraft families and engine counts. The [catalog](../src/jettypes.blood) retains separate designators for closely related variants.

<details>
<summary>Engine positions and sources by designator</summary>

| Designators | Layout and reference |
| --- | --- |
| SF50 | One engine on top of the aft cabin and a swept V-tail. See the [type certificate](https://www.easa.europa.eu/en/downloads/24242/en#page=7) and [Cirrus drawing](https://cirrusaircraft.com/wp-content/uploads/2016/04/Cirrus-Vision-Jet-Digital-Brochure-2016.pdf#page=7). |
| FA50, F900, FA7X, FA8X | Two aft nacelles and a third intake at the base of the tail. See the [Falcon 50](https://www.dassault-aviation.com/en/passion/aircraft/civil-dassault-aircraft/falcon-50/), [900LX and 7X](https://www.dassault-aviation.com/wp-content/blogs.dir/2/files/2013/05/Falcon_Family_of_Business_Jets_-_at_a_glance.pdf#page=2) and [8X](https://www.dassaultfalcon.com/businessjets/falcon-8x/). |
| B721, B722, R721, R722 | Three engines aft, with the stabilizer on the fin. The [Boeing 727](https://www.boeing.com/content/dam/boeing/v2/company/history/pdf/Boeing_Products.pdf#page=5) has a longer, narrower body than the Falcons. The re-engined variants keep the layout of their respective originals. |
| C130, C30J | Four turboprops in a row along the straight leading edge. See the [Hercules drawing](https://cdn.arstechnica.net/wp-content/uploads/2017/05/vacrmanual.pdf#page=114) and [Lockheed Martin C-130J-30 specifications](https://lockheedmartin.com/content/dam/lockheed-martin/aero/documents/C-130J/MG180389_C-130Brochure_NewPurchase_Final_Web.pdf#page=13). |
| C17 | Four engine pods ahead of a high swept wing, with the outer pair farther aft. See the [C-17A drawing](https://cdn.arstechnica.net/wp-content/uploads/2017/05/vacrmanual.pdf#page=113) and [Air Mobility Command](https://www.amc.af.mil/About-Us/Fact-Sheets/Display/Article/977489/c-17-globemaster-iii/). |
| K35R | Two underwing engine pairs. The [KC-135R](https://www.af.mil/About-Us/Fact-Sheets/Display/Article/1319895/kc-135r/) uses the same approximate four-engine stations as the RC-135. |

</details>

The [single-engine and three-engine outlines](../src/dorsaljets.blood) draw the centre intake over the fuselage. The [transport outlines](../src/transportengines.blood) use separate engine stations and propeller discs. On a 5 × 7 cell grid nearby engines can merge. The model cannot resolve individual propeller blades, the height of a T-tail or the exact engine retrofit. It never infers an agency, role, cargo or route.

## Local coverage and verification

The same [712-hour sample](LIGHTTYPES.md#coverage-check) covered November 27 at 08:00 UTC through December 26, 2026, at 23:59 UTC. It uses [world-flights](https://huggingface.co/datasets/milleleaf/world-flights), based on [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Nine of the 13 designators appeared in the aggregate. The changes affect 5,519 of 1,051,796 observations within 25 nautical miles of KLAS through 12,000 feet, including 1,894 of 425,851 within 8 nautical miles. These are sampled observations, which can include many points from one aircraft.

Run `blood test --release --guard -k 'Engine layouts'`. The [tests](../src/enginelayouttests.blood) count separated nacelle or intake positions, check unchanged projections and render synthetic aircraft at eight headings. The previous outline sits 18 cells to the right at the same subpixel offset. The checks compare the source image and the final printable picture, including shadows and damage masks.

On Apple silicon, all 104 side-by-side comparisons showed a change in the printed aircraft. A private run over the prepared map used synthetic reports and matched 1,560 cached views to full redraws, including 390 blends and 100 views with the aircraft centre offscreen and the shadow centre inside the viewport.

The 38 focused checks and all 908 native release checks passed on this branch. Two Linux-only tests were skipped. A remaining check is to compare the less frequent three- and four-engine catalog entries to type drawings, preserving the projection and category fallback.
