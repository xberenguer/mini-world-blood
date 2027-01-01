# South Boulevard additions after Clark B22

<a href="gallery/readme-silverton.webp"><img src="gallery/readme-silverton.webp" alt="South Las Vegas Boulevard between the Brightline site and Silverton"></a>

Find the Brightline site near the top and West Robindale farther left. This view covers the two southern sites.

Reviewed January 1, 2027. The May 16, 2024 USDA NAIP frames and September
12, 2025 overhead comparison show changes since the height survey. Positions
below use approach metres from UTM 11N (664000, 3995000). Roof heights
are estimates from plans or construction photos. No as-built heights,
image brightness or fixed shadows enter these finishes.

| Sheet and kind | Evidence and limits | Roof skins and encoded rise |
| --- | --- | --- |
| town 63 | [Element Airport](https://design-cell.com/element-town-square-grand-opening/) opened April 2025. The west and south wings span E16–70, N−1845…−1788 between the framing and roof outlines. Five floors, 20.4 m plan. | White membrane 0, rim 1. Rise 11. Keep the charcoal horizontal bands. |
| outlet 64 | [LMG](https://ndlgroupinc.com/project/lmg-warehouse/) spans E119–183, N−2977…−2924, minus the 31 × 19 m northwest loading recess. Plan maximum 13.1 m. | White 0, rim 1, dark equipment 2. Rise 7. Pale concrete, blue southeast frame. Equipment patches approximate. |
| outlet 65 | [Brightline frame](https://commons.wikimedia.org/wiki/File:Las_Vegas_station_%28Brightline_West%29,_parking_garage_construction_2025-12-23.jpg), [October 2026 status](https://www.reviewjournal.com/local/traffic/funding-delays-slow-brightline-west-rail-line-3905416/). Only garage 1458193576. Two slab edges and open bays. No station, second garage or finished parking paint. | Concrete 0, lip 1, ramp 2, projecting posts 3. Rise 4, ramp 2–4, posts 5. Slab spacing, incline placement and column pitch are modeled. |
| martin 66 | [West Robindale](https://nevadabusiness.com/2026/11/creda-southern-nevada-2026-bus-tour/), six buildings completed April 2026. Ways 1466052756–1466052761. Four east–west bars and two north–south ends. Plan 8.2 m. | Light grey 0, rim 1. Rise 5. |

## Integration and checks

Skip `boulevard.EXCLUDE` in the approach fit. Restore the sheet ways,
then call `boulevard.extend(grid, out, field, roads)` after painting roofs
and before `emit`. Both kind histograms need `minlength=67` or greater.
The small Element court pool at (60, −1810) uses ground kind 6, plan 0,
detail 0. Give it muted cyan and preserve the night field. Its dimensions
and narrow coping are approximate.

SDT1 half-samples (u, v) include Element (4046, 3171), pool (4052, 3149),
LMG equipment (4703, 3560), garage ramp (5048, 3947), posts (5050, 3925)
and Robindale (4776, 4221). For material repeats, `district_metres` uses
the 3990000 northing origin above v=3600, including the garage and Robindale.

With the reviewed road mask, expect 586 Element, 1166 LMG, 2749 garage
and 5954 Robindale roof samples, all in the Silver block. Footway 564948263
reserves 13 samples across the west wing. Without that crossing the L
would be continuous at 599 samples. Check the crossing in projection.
The Martin image ends at N−3860. Only the accepted roof samples extend
coverage, including two fitted northern bars. All six masks match the full
survey ways (© OpenStreetMap contributors, ODbL). Check the loading recess,
six separate roofs and unchanged road and parking aisles after emission.
