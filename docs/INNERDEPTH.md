# Full footprints along empty streets

The December 29, 2026 UTC survey adds **6,543 buildings** to the original city.
All 236,377 spans in the [second VIB1](INNERGAPS.md) keep their geometry,
height, style and color. Each addition uses the complete measured outline,
a supplied height estimate and a registered roof material. The 49,743
buildings together have 1,127,217 distinct ground samples and 1,610,348
projected samples including raised roofs and walls.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-12486,-344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/depth-windom.webp?v=29d1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/depth-windom.gif?v=29d1" alt="Sunlight, roof shadows and street lights move across the newly mapped blocks near Windom Point." width="580"></picture></a>

**Windom Point** gains 183 outlines in this crop. Watch the shadows move from
6 AM to 10 PM Pacific in 15-minute steps on December 28, 2026. Open a picture
to visit the same streets at noon.

| Lemon Thyme · 275 added | Gray Sea Eagle · 189 added |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,4040"><img src="https://xberenguer.github.io/mini-world-blood/gallery/depth-lemon.webp?v=29d1" alt="Measured roofs lining the streets near Lemon Thyme." width="354"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-7150,4216"><img src="https://xberenguer.github.io/mini-world-blood/gallery/depth-gray.webp?v=29d1" alt="The previously empty blocks near Gray Sea Eagle." width="354"></a> |

| Original sheet | Previous | Street clusters | Depth overlap | Total |
| --- | ---: | ---: | ---: | ---: |
| Summerlin | 13,158 | 335 | 2,089 | 15,582 |
| West | 11,365 | 119 | 1,700 | 13,184 |
| North | 2,896 | 0 | 138 | 3,034 |
| Northwest | 60 | 0 | 0 | 60 |
| South | 499 | 0 | 41 | 540 |
| Lower valley | 5,990 | 231 | 1,052 | 7,273 |
| East | 9,232 | 0 | 838 | 10,070 |
| All | 43,200 | 685 | 5,858 | 49,743 |

## Two causes of missing houses

**Missing residential tags.** Large groups of verified roofs beside named
residential streets had no containing residential land-use polygon.
Require a street centerline 6–45 m from the building center, at least two
other verified candidates on that same OpenStreetMap way and at least five
other verified candidates within 100 m. Use the nearest named residential
or living street accepted by the original [street selector](../tools/valley_streets.py).
Break exact distance ties in survey order. Each supporting outline needs
WorldCover built-land support on at least a quarter of its base. Any
conflicting mapped land use remains a veto. This identifies plausible
street frontage. It establishes neither occupancy nor access.

**Two roofs projecting onto one sample.** The [Blood compositor](../src/valleylots.blood)
compares the foundation row minus the receiver row. Distinct foundations
at a common screen position have distinct depths. The [offline selector](../tools/terrain/depth_clearance.py)
tests the full cumulative occlusion of each building, including those
admitted earlier. Keep at least 90% of every previous roof, 80% of each
new roof and 75% of each complete projected body. This excluded 109
otherwise eligible outlines. The final depth replay hides only 183 of
988,485 previous roof samples and 191 of 138,732 new roof samples.
The 5,858 additions in this group still require a mapped residential
center and a local street within 60 m.

## Evidence and exclusions

* Reuse the [original source dates and credits](INNERBLOCKS.md#credits),
  including Overture Maps Foundation, Microsoft Global ML Building Footprints,
  © OpenStreetMap contributors via Geofabrik, USDA NAIP and ESA WorldCover
  2021. The derived database uses [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  Require a simple Microsoft footprint of 70–390 m² with confidence at
  least 0.95, at least ten original ground samples and an estimated height
  of 3–12 m. Verify each addition exactly once against all 313,137 Overture
  geometries in the original rectangle. Reject positive-area overlap with
  any other geometry, including tiny and multipart structures.
* Check all original solar and foreground samples. Also test the continuous
  foundation boundary against closed road, curb, water, protected and
  structure sample squares. Keep the [second survey's shadow limits](INNERGAPS.md#admission-rules),
  street, route and lamp checks, protected areas, 3 m clearance from mapped
  vegetation and the complete [pavement](PAVEMENT.md) and [ground](GROUND.md)
  layers. Test even the hidden parts of each building.
* Of 14,897 candidates, 589 lacked a complete aerial window, 330 had
  obstructed interiors, 1,317 passed a displaced control, 5,132 lacked
  sufficient wall or localized color support and 691 lacked a reliable
  material. All 209 required USDA NAIP windows from May 16 and June 1, 2024
  aligned. The localized color test passed 5,631 times at registration and
  16, 0, 11 and 5 times at the four displaced positions. These figures
  measure registration sensitivity. The data cannot date an individual roof.
* The remaining 6,838 candidates lost 43 to protected land, 25 to other
  surveyed geometry and 107 to weak street clustering. Another 11 were
  explicitly residential, clear of earlier roofs and outside the two
  new categories. All 6,652 proposals had distinct ground footprints.

## Camera checks

Three squares with zero earlier projected or solar building samples gained
131 outlines around Windom Point and Fox Forest (center `-5951 244`, side 200),
117 around Lemon Thyme and Plantain Lily (`4761 2436`, side 120) and
15 around Gray Sea Eagle (`-2935 2524`, side 56). Leave Majestic Park's
detention basin, the sand patch north of it and the intermittent Cactus
Detention Basin clear. A separate 56-sample square at `4729 1260` near
Briar Knoll still has 22 confirmed outlines whose raised parts would
cover sidewalks. None enter this edition.

Compare the second and third VIB1 at `1798488000000` with identical
pavement and soil. View counts use building centers in 1280 × 832 map
samples. Crops start at the indicated display coordinates and include
116 × 72 complete ASCII cells. A color-only change also counts.

| Camera | Street | Crop origin | Added in view | Added in crop | Changed cells |
| --- | --- | --- | ---: | ---: | ---: |
| `-12486 -344` | Windom Point | `290 580` | 553 | 183 | 1,473 |
| `7226 4040` | Lemon Thyme | `1980 580` | 676 | 275 | 1,849 |
| `-7150 4216` | Gray Sea Eagle | `990 580` | 498 | 189 | 1,634 |
| `-6446 3912` | White Mountain | `990 580` | 548 | 64 | 474 |
| `7226 1688` | Briar Knoll | `1940 580` | 379 | 55 | 480 |
| `7226 4104` | Ribbon Grass | `1810 580` | 644 | 221 | 1,489 |
| `1250 4712` | Hope Valley | `990 580` | 204 | 104 | 773 |
| `-6942 4232` | West Cherokee | `990 580` | 513 | 146 | 1,312 |
| `-5278 2664` | Palace Monaco | `990 580` | 353 | 160 | 1,433 |
| `-8862 3752` | Howling Coyote | `990 580` | 478 | 90 | 759 |
| `-11150 792` | Grenville | `990 580` | 390 | 131 | 1,190 |
| `-11518 -1368` | Bossa Nova | `990 573` | 396 | 69 | 596 |
| `7226 1408` | East | `990 573` | 407 | 10 | 91 |

At `1798434115000` the first three crops change in 1,244, 1,558 and
1,404 cells. All 16 native comparisons passed the printable ASCII check.

## Reproduce outside Git

Start with [the second edition and its verified inputs](INNERGAPS.md#reproduce-outside-git).
Use the original masks and unmodified VPM1 and VGM1. Keep all inputs,
reports, numerical packs and captures outside the checkout.

```sh
OSMIUM_POOL_THREADS=1 PROJ_NETWORK=OFF python3 -B -m tools.terrain.inner_depth \
  "$city" "$work/nevada-latest.osm.pbf" "$work/ranges" "$expanded_streets" \
  "$work/mountain-infill.bin" "$work/original-blocks-v2.bin" "$work/original.mask" "$work/shade.mask" \
  "$city/city-pavement.bin" "$city/city-ground.bin" "$work/original-naip" \
  "$work/original-blocks-v3.bin" --report "$work/depth.csv"
python3 -B tools/terrain/check_inner_depth.py "$work/original-blocks-v3.bin" "$work/original-blocks-v2.bin" \
  --terrain "$city" "$work/original.mask" "$work/shade.mask" \
  --materials "$city/city-pavement.bin" "$city/city-ground.bin"
python3 -B -m unittest tools.terrain.test_inner_depth
python3 -B tools/terrain/inner_lights.py "$work/original-blocks-v3.bin" "$city/season.bin" \
  "$work/city-homes.bin" --lots "$city/lots.bin" --infill "$work/mountain-infill.bin"
```

The [standard-library checker](../tools/terrain/check_inner_depth.py)
verifies all earlier records, the VLT1 seeds and per-building visibility.
The raw VIB1 has 270,474 spans, 240,603 with observed colors, and
2,206,836 bytes. Its SHA-256 is
`4fdb5581ab92097f2a7e598c1c5a0202a89d6ed57e1bf7f76a748f86b7531d22`
and CRC32C is `cf65be46`. The compact night field and exterior shadow
records remain identical.
