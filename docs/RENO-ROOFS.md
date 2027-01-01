# East Tropicana and west LAS roof checks

<a href="gallery/readme-bay.webp"><img src="gallery/readme-bay.webp" alt="The hangar district between East Tropicana and the west side of the airport"></a>

Use the hangars along the upper edge, right of center, to locate the row of street-side canopies.

Reviewed January 1, 2027. Coordinates are metres from UTM 11N
(664000, 3995000). USGS Clark B22 supplies heights above grade. USDA
NAIP 126219 (May 16, 2024) and the September 12, 2025 overhead review
guide outlines and materials. Ways © OpenStreetMap contributors, ODbL.
The masks use no photographic brightness or fixed shade.

## Existing ownership

Leave **67 unused**. [Desert Rose](BALLPARK.md#across-the-east-fence)
already installs all four court footprints before SDT1. Preserve the
intentional east cut, pool clearances, lower wing, [solar filter](STRIP-VIEWS.md#desert-rose-courtyard)
and central 118374145. No changes to OYO, its clipped garage 27858541,
Studio 6 comb 118362767, Candlewood 118366175 or hangar 463885983.

West of Haven, all 642 plan samples of 463885981 have SUN1 height 3
and RFS1 receiver 3 three half-samples above grade. The empty SDT1
mask is intentional here. Keep the original open C across E860 and
leave the separate shrine alone. Koval 118369025 already has 4,691
kind 28 samples including the lower attached strips. Preserve this fit
and the Atlantic overlap at 1459549405 and 297836711.

## New roofs

| Sheet and kind | Footprint and B22 height | Skins |
| --- | --- | --- |
| hangar 68 | [Motel 6](https://www.motel6.com/us/nevada/las-vegas/motel-near-harry-reid-airport/) at 165 E Tropicana. I and T crossbars near N1326, 1472.5 and 1526. Median 6.6 m. | 0 brown pitch, 1 ridge and hips |
| hangar 68 | Separate C south of [Studio 6](https://www.studio6.com/property/motel-las-vegas-nv-nevada-us-294165/), E1194–1270 N1374–1442.5. Median 6.1 m. Open east around the court and pool. | 2 pale roof, 3 rim |
| corridor 69 | White gable E1274–1339 N895–957. Eaves around 12.5 m, ridge 16 m. White flat roof E1325–1376 N1093–1131 around 16.2 m. Tan bevel E1426–1471 N1092–1136 around 10.7 m. | 0 white, 1 rim or raised equipment, 2 ridge, 3 tan |
| hangar 69 | Detached stepped roof E1378–1397.5 N1296–1317.5, median 6.5 m. Leave the gap to 118369025. | 0 white, 1 rim |
| hangar 69 | Five street-side canopies E1310–1323, centred near N1573, 1530, 1472, 1417 and 1356. B22 medians 3.9, 3.8, 2.5, 2.4 and 2.5 m. | 0 white |

The December 2026 grading permits do not establish demolition or completed
replacements. Ridge widths and small edge returns are approximate.

## West apron concrete

On 183152837 the first pack partially resolved the tilted H and two
pads. Complete only plain apron 7/0/0/0 with plan 1, matching the
existing pale concrete. The two skewed strips and northeast crossbar
gain 376 samples, the pad near (1224,609) gains 78 and (1106,660)
gains 38. Keep taxi gaps, existing paint and all heights. No helipad,
aircraft, light or fixed shadow is inferred from these slabs.

## Checks

Call `reno.extend(grid, out, field, roads)` after the base fits, before
sheet assignment. The three motel roofs and six Koval additions lie
north of N1138 and the three corridor hangars lie south. The closest
accepted roof sample clears the join by 2.12 m. No new roof samples
enter the illustrated cut, protected roads, apron paint or taxi masks.
Expect **2506** kind 68 samples and **3626** kind 69 samples
(3182 corridor, 156 detached and 54, 47, 64, 65, 58 canopies).
Keep aisle 241974967 clear by 2.9 m in plan, 3.6 m for the higher pair.
The projected lips overhang the aisle margin but stay at least 1.11 m
from its centreline in the cropped check. Verify the C against Candlewood
in projection.
Its west wall reaches 33 old receiver taps superseded by the current
Candlewood fit. The new roofs and walls clear the updated fit and the
[active rotor and rings](WESTAPRON.md). Check both joins in final ASCII.

Scale 128 preview pans and absolute half-sample probes before projection

| Pan | Check |
| --- | --- |
| (1622,815) | Haven (2902,1650) stays empty in SDT1, RFS1 at (2902,1647) stays 3 |
| (1758,552) | Five kind 69 white canopies at (2982,1345), (3005,1362), (3037,1385), (3066,1406), (3100,1429), rises 2, 2, 1, 1, 1 |
| (1884,588) | Detached roof (3164,1424) has kind 69, rise 4, skin 0 |
| (2114,908) | H at (3368,1750), (3393,1739), (3424,1727) and pads (3436,1761), (3346,1782) all read 7/0/1/0 |
