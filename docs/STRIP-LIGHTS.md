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
