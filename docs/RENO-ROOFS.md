# East Tropicana and west LAS roof checks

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

## New roofs

| Sheet and kind | Footprint and B22 height | Skins |
| --- | --- | --- |
| hangar 68 | [Motel 6](https://www.motel6.com/us/nevada/las-vegas/motel-near-harry-reid-airport/) at 165 E Tropicana. I and T crossbars near N1326, 1472.5 and 1526. Median 6.6 m. | 0 brown pitch, 1 ridge and hips |
| hangar 68 | Separate C south of [Studio 6](https://www.studio6.com/property/motel-las-vegas-nv-nevada-us-294165/), E1194–1270 N1374–1442.5. Median 6.1 m. Open east around the court and pool. | 2 pale roof, 3 rim |
| corridor 69 | White gable E1274–1339 N895–957. Eaves around 12.5 m, ridge 16 m. White flat roof E1325–1376 N1093–1131 around 16.2 m. Tan bevel E1426–1471 N1092–1136 around 10.7 m. | 0 white, 1 rim or raised equipment, 2 ridge, 3 tan |

The December 2026 grading permits do not establish demolition or completed
replacements. Ridge widths and small edge returns are approximate.

## Checks

Call `reno.extend(grid, out, field, roads)` after the base fits, before
sheet assignment. The three motel roofs lie north of N1138 and all
three hangars lie south. The closest accepted sample clears the join
by 2.12 m. No plan samples enter the illustrated cut, protected roads,
apron paint or taxi masks.
Expect **2506** kind 68 samples (1298, 447, 758) and **3182** kind 69
samples (1628, 788, 766). Verify the C against Candlewood in projection.
Its west wall reaches 33 old receiver taps superseded by the current
Candlewood fit. The new roofs and walls clear the updated fit and the
[active rotor and rings](WESTAPRON.md). Check both joins in final ASCII.
