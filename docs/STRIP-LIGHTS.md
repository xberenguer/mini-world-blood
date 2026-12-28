# Strip lighting and display evidence

The main pass follows the original center artwork. The extended map uses survey coordinates. Visible faces end at the illustrated roofline, arch, foreground or road. Exposure follows Vegas daylight. A fixed pictured display can remain bright without a guessed series of ads.

| Location | What plays or lights up | Limits |
| --- | --- | --- |
| [Sphere](SPHERE.md) | Reviewed local images and video samples | Program order and holds are local |
| [Paris Las Vegas](parisiron.md) | Golden lattice, decks and colored show, [hotel towers](parishotel.md), [balloon](parisglobe.md), [entrance and Arc](parisstreet.md) | The [current property fact sheet](https://newsroom.caesars.com/files/doc_downloads/2026/10/Paris-Las-Vegas-Fact-Sheet_October-2026.pdf) establishes a half-hour cadence. Cue timing and brightness are estimates |
| [South Point](SOUTHPOINT.md) | [One tall I-15 screen](pointdisplay.md), [hotel](pointlights.md), [flag](pointflag.md) and moving [shade](pointshade.md) | The confirmed still does not establish a rotation |
| Caesars Palace | Reduced red and white Brasserie B field on the existing sign footprint | [June 2026 installation photo](https://www.fox5vegas.com/2026/06/30/new-caesars-palace-marquee-lights-up-las-vegas-strip/) and [builder](https://www.yesco.com/yesco-unveils-colossal-marquee-for-caesars-palace/). Full new marquee geometry remains unresolved |
| Palazzo and Wynn | Existing Palazzo face and Wynn’s [white-blue field](https://www.youtube.com/watch?v=pY5rlmQnbnU) with moving eraser | Motion period estimated. No fresh ad sequence verified |
| [Resorts World](rwglass.md) | West wall, narrow east return and separate roof lighting | Two installed CES 2026 views, with a simulated rotation |
| [Mandalay Bay and Allegiant](MARQUEES.md) | Two tall freeway faces, pale warm and white | Low boards unresolved |
| [Luxor and Mandalay Bay](desertpanels.md) | Blue-white obelisk and gold architectural strips | Estimated brightness and chase rate |

The latest evidence pass covers these ten destinations. Older installations elsewhere retain their base artwork and existing architectural lighting. The central display masks use backlighting when new evidence cannot establish ad content. Check the final printable view at noon, dusk and night, at rest and after a half-step camera move.

## Shadows in the illustrated Strip

The original City 1 illustration has daylight cast shadows painted across a paved lot and an open sandy patch. A sharp step in the source brightness also produced a row of inferred lamps. The [night preparation pass](../src/nightlot.blood) checks each location against its own RGB fingerprint. An unfamiliar crop keeps the old lighting. The day image, separate day/night artwork and public survey are unchanged.

Inside each outline, two 12 × 3 patches of the same surface estimate the light lost in shadow. The pass adds back up to 91% of the local color difference before the existing lamps and bloom. It rejects off-color marks, greenery and water, and limits inferred edge contrast to its original strength. This is a local estimate. Other painted shadows and their daytime direction remain. A further receiver needs clear paired material samples and an independent registration check.

On December 27, 2026 at 8:59 PM Pacific, median luma before glyph conversion changed as follows against `7393aa7`. Coordinates are inclusive in the 1280 × 832 center.

| Sample | Source x, y | Before | After |
| --- | --- | ---: | ---: |
| Paved cast | 1080–1094, 603–619 | 13 | 34 |
| Nearby pavement | 1079–1095, 621–623 | 41 | 41 |
| Sandy cast | 488–509, 58–64 | 24 | 45 |
| Nearby sand | 488–509, 66–68 | 50 | 50 |

Run `blood test --release --guard -k 'Night lot'` for the material, registration and edge tests. The private City 1 comparison matched every screen pixel at 12:30 PM. At 4:45 PM, 8:59 PM and the two fixed evening proofs, changes stayed within the two areas and their local glow. The locked center, both half-step directions and both outer margins passed the same local check.

Before bloom, 1,039 samples changed. At a luma threshold of 130, 57 fell below it and none rose above it. On one Apple silicon Mac, two receivers together took 0.057 ms median during preparation (51 batches of 20 release calls). The per-frame path has no new work.

## Quiet water and working fountains

The [illustrated water pass](../src/stripwater.blood) runs once after bloom. Wet samples within the existing Bellagio jet area start a four-way flood on both sides of the fountain pipes. Reaching the edge of the search area rejects the fill. The existing [small pool checks](../src/poolfield.blood) keep isolated glass and parasols separate. Four additional anchors correspond to pool sites on the terrace south of the lake in the [December 26 Nevada survey](../MAP.md), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). One anchor uses an adjacent wet sample where the two projections differ.

Separate RGB checks cover the basin, terrace, 42 existing center pools and five east-margin pools. Unknown groups retain their former lighting. Blue-green light fades toward the [survey pool exposure](MAP-WATER.md), with more retained at the rim. Warm light and already dark samples stay intact. A [short reflection](../src/lakeglint.blood) uses the brightest nearby warm light after a distance penalty. It stops at dry ground or a fountain pipe. The lamps, reflections and water brightness are illustrative. The original day, sign animations, jet timing and spray remain separate.

At 8:59 PM Pacific on December 27, 2026 the following mean luma values were measured before glyph conversion against `c7122b0`.

| Surface | Samples | Before | After |
| --- | ---: | ---: | ---: |
| Bellagio water | 3,238 | 47.6 | 28.4 |
| Dry fountain hardware | 99 | 42.5 | 42.5 |
| Four terrace pools | 147 | 58.7 | 37.0 |
| Other center pools | 1,789 | 80.7 | 41.4 |

Warm bank lights reached 204 wet samples in 35 columns. At 16, 82 and 200 seconds into the 9 PM show, 362, 558 and 886 lake samples gained at least 80 luma over the quiet frame. The full noon view matched exactly. At dusk, at night and in the show, changed screen pixels stayed inside glyphs touching the identified water, including half-step and margin views.

Run `blood test --release --guard -k 'Strip water' -k 'Bellagio' -k 'pool'` and the [portable proofs](../tools/vegas_check.py) with a private prepared RGB input. Inspect any newly proposed pools against the map and nearby glass before accepting additional anchors.
