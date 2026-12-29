# A second survey of empty residential blocks

The December 29, 2026 UTC revision adds **1,921 measured building outlines**
inside the original map. It retains every one of the 226,076 spans in the
[first VIB1](INNERBLOCKS.md), including colors. The new total is **43,200
outlines**. The additions have 1,818 measured roof colors and 1,437 supplied
heights. The rest keep the existing material or area-based height model.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-10931,-2497"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/homes-summerlin.webp?v=29h1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/homes-summerlin.gif?v=29h1" alt="Sunrise, roof shadows and evening street lighting in Summerlin." width="580"></picture></a>

[Summerlin at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-10931,-2497) · December 28, 2026 near Las Vegas

Watch the long morning shadows shorten, then cross the street in the afternoon.
This crop includes 39 of the newly visible houses. The clip runs from 6 a.m.
to 10 p.m. in 15-minute steps. Select any picture to visit its block.

| West of the Strip · 29 added | Lower valley · 28 added |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-5788,2627"><img src="https://xberenguer.github.io/mini-world-blood/gallery/homes-west.webp?v=29h1" alt="Homes along the western streets in the midday sun." width="354"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,1187,4656"><img src="https://xberenguer.github.io/mini-world-blood/gallery/homes-lower.webp?v=29h1" alt="Small roofs and trees along lower valley streets." width="354"></a> |

## Where the gaps remain

The first survey rejected every pixel altered by landscaping, including
bare ground under a small simulated shadow. Other roofs had clear ground
and a distinct color but lacked the first survey's wall evidence. Two
independent checks below address these cases.

| Original sheet | Earlier outlines | Shadow only | Clear ground | Revised total |
| --- | ---: | ---: | ---: | ---: |
| Summerlin | 12,516 | 407 | 235 | 13,158 |
| West | 10,828 | 289 | 248 | 11,365 |
| North | 2,788 | 56 | 52 | 2,896 |
| Northwest | 57 | 1 | 2 | 60 |
| South | 473 | 13 | 13 | 499 |
| Lower valley | 5,685 | 175 | 130 | 5,990 |
| East | 8,932 | 178 | 122 | 9,232 |
| All | 41,279 | 1,119 | 802 | 43,200 |

The city contained another 70,457 qualifying Microsoft outlines with clear
solar samples at their bases, outside the illustration and guarded joins.
The table assigns each to its first obstruction before the size, context
and image checks. The last two columns are candidates for further review.
Counts use outline centers. They cannot determine occupancy, access, or the
fraction of the city complete.

| Sheet | Remaining | Solar, street, curb or water | Lamp or protected zone | Earlier geometry | Ground or reserved site | Landscaping | Clear |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Summerlin | 18,884 | 5,624 | 2,525 | 4,390 | 67 | 2,686 | 3,592 |
| West | 18,426 | 6,733 | 1,890 | 3,905 | 64 | 2,627 | 3,207 |
| North | 5,978 | 3,528 | 373 | 423 | 26 | 665 | 963 |
| Northwest | 363 | 270 | 14 | 0 | 0 | 47 | 32 |
| South | 1,458 | 809 | 83 | 107 | 62 | 112 | 285 |
| Lower valley | 15,572 | 6,903 | 1,286 | 2,669 | 61 | 1,688 | 2,965 |
| East | 9,776 | 3,759 | 1,059 | 1,920 | 52 | 1,428 | 1,558 |
| All | 70,457 | 27,626 | 7,230 | 13,414 | 332 | 9,253 | 12,602 |

At Bossa Nova Drive the central crop had 543 such outlines. Earlier bodies
blocked 157. Streets and curbs blocked another 135. The revision adds 21.
At the East camera, streets and curbs alone blocked 124 of 231. Only three
passed every test. Gaps remain where raising an outline would put its roof
over a road or another building.

## Admission rules

* Require a simple 70–390 m² Microsoft outline, confidence at least 0.95,
  at least four ground samples, and a supplied height no greater than 12 m
  when available. Keep the residential center, nearby street within 60 m,
  exclusion polygons and route clearances of the [first survey](INNERBLOCKS.md).
  Check all raised samples, protected land, earlier outlines and the complete
  street and soil overlays. Require 3 m clearance from mapped trees,
  shrubs and hedges for both the polygon and its projected body.
* [Replay the original Blood fields](../tools/terrain/inner_mask.blood.in)
  at four subpixels per sample. If any changed, every changed subpixel must
  be the exact single landscaping shadow transform of warm bare ground.
  Allow at most 12 such subpixels and at most one eighth of the projected
  area. Reject every visible leaf, parked car, water surface, lamp core,
  sidewalk and ambiguous change. Keep the original solar and foreground
  checks in force. Of 59,153 additional projected samples, 1,823 touch this
  single shadow at 3,398 subpixels.
* Use the same [pinned NAIP windows](../tools/terrain/inner_naip.txt)
  from May 16 and June 1, 2024. All 208 windows needed here aligned on
  opposite halves. Of 8,561 candidates, 951 lacked a complete window and
  336 had obstructed cores. The measured interiors must be clear in visible and
  near-infrared bands. Reject any outline passing the earlier wall or
  localized color test at a displaced position. This ruled out 704 outlines.
* On shadowed ground, require the earlier wall or color test at the
  registered position. A roof without a measured material must have both
  a supplied height and built-land support from ESA WorldCover 2021.
* On clear ground, require a stable roof color at the registered position
  alone, sustained edge runs along two or more walls, at least 26% edge
  support and mean centered contrast of 33. At least 42% of perimeter
  samples must support the interior color across the wall, with directional
  imbalance at most 45% and support at least ten percentage points above
  every displacement. The [same test](../tools/terrain/inner_gaps.py) across
  all reviewed outlines gave 1,746 matches at registration and 13, 2, 11 and
  4 at four offsets of approximately 7.7 m. These controls measure sensitivity
  to placement. They cannot date an individual building.
* Reject positive-area polygon overlap or a shared projected sample.
  Of 1,977 image-supported outlines, 23 failed protected land or tree checks
  and 33 conflicted with a stronger candidate. All emitted geometry stays
  on its original survey coordinates.

## Visual checks

At `1798488000000`, compare the first and second VIB1 with the same
[VPM1](PAVEMENT.md) and [VGM1](GROUND.md). View counts cover 1280 × 832
source samples. The crop is the middle 290 × 252 samples, displayed as
116 × 72 complete ASCII cells. A changed cell can differ in color alone.

| Camera | Area | Added in view | Added in crop | Changed cells |
| --- | --- | ---: | ---: | ---: |
| `-11518 -1368` | Bossa Nova Drive | 94 | 21 | 188 |
| `7226 1408` | East | 90 | 3 | 28 |
| `1250 4736` | Hope Valley | 103 | 28 | 198 |
| `2530 -3328` | Elm | 31 | 7 | 49 |
| `4738 -3128` | Florrie | 52 | 8 | 76 |
| `-10931 -2497` | Summerlin | 137 | 39 | 308 |
| `-5788 2627` | West | 67 | 29 | 294 |
| `1187 4656` | Lower valley | 94 | 28 | 199 |

At `1798434115000`, the Bossa and East crops changed in 154 and 22 cells.
All ten native comparisons passed the printable ASCII check on both sides.

## Reproduce outside Git

Use the [original inputs](INNERBLOCKS.md#reproduce) and first raw VIB1.
Keep that file for the original ground recipe. The revision also needs
SciPy and the verified city pavement and ground files. Use fresh output paths.

```sh
python3 -B -m tools.terrain.inner_mask "$work/nevada-latest.osm.pbf" "$work/nevada-roofs.bin" \
  "$work/shade.mask" --shade
OSMIUM_POOL_THREADS=1 PROJ_NETWORK=OFF python3 -B -m tools.terrain.inner_gaps \
  "$city" "$work/nevada-latest.osm.pbf" "$work/ranges" "$expanded_streets" \
  "$work/mountain-infill.bin" "$work/original-blocks.bin" "$work/original.mask" "$work/shade.mask" \
  "$city/city-pavement.bin" "$city/city-ground.bin" "$work/original-naip" \
  "$work/original-blocks-v2.bin" --report "$work/revision.csv"
python3 -B -m tools.terrain.check_inner_gaps "$work/original-blocks-v2.bin" "$work/original-blocks.bin" \
  --terrain "$city" "$work/original.mask" "$work/shade.mask" \
  --materials "$city/city-pavement.bin" "$city/city-ground.bin"
python3 -B -m unittest tools.terrain.test_inner_blocks tools.terrain.test_inner_gaps
```

The [independent checker](../tools/terrain/check_inner_gaps.py) needs only
the standard library. It resolves the additional span groups, verifies their
seeds and shadow limits, and checks bodies against both material overlays.
The raw 1,934,060-byte VIB1 has SHA-256
`840b791367946d9fd9af03fee9d08d3b4dc52137956982ea3b92cc56741f0e7d`
and CRC32C `6cb68aec`. Its 236,377 spans include 206,506 colored spans.
They cover 988,485 ground positions and 1,413,806 unique projected positions.
The night samples and exterior cast records appended during packaging remain
identical. Keep all observations, masks, numerical packs and captures outside Git.

The [first survey credits and licenses](INNERBLOCKS.md#credits) apply.
The derived database uses [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Sources include Overture Maps Foundation, Microsoft ML Buildings, © OpenStreetMap
contributors via Geofabrik, public-domain USDA NAIP and ESA WorldCover 2021.

## Download the city layer

The [second release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-city-homes-20261229)
is a single 1,398,955-byte download. Both browser map sizes use it.
A desktop that already has the first release can continue to use it.
To check the newer file, create an empty directory beside the source tree.

```sh
mkdir ../prepared-city
python3 -BS tools/terrain/stage.py city ../prepared-city
```

The file in that directory combines the raw spans with the original
night readings and shadow casters. Its size is 2,149,680 bytes, SHA-256
`a130ac349c1c728d70d28d6f24196f6f1241cd87c3a3371614f58be298f78eaf`
and CRC32C `0fd41313`. The existing city, solar and western surveys
must still match before the additional buildings appear.
