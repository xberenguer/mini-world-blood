# Measured roof colors

The December 29, 2026 survey assigns one daylight color class to
**115,270 of 225,240** supplementary building outlines. The remaining
109,970 keep their existing finish. It covers 106,353 of 214,334
[outer buildings](OUTERHOMES.md) and 8,917 of 10,906
[infill buildings](RIMBLOCKS.md). The original Strip hotels have no
records in these layers.

| Region | Eligible outlines | Assigned colors |
| --- | ---: | ---: |
| West | 18,308 | 9,615 |
| North | 101,102 | 48,735 |
| South | 16,780 | 8,780 |
| East | 80,849 | 41,304 |
| Original M | 8,201 | 6,836 |

Regions follow the [common grid](RIMBLOCKS.md#a-common-grid). At camera
`7226 1408`, 1,912 of 2,288 supplementary building centers in the view
have measured colors. Across the map, 28,208 roofs use grays and whites,
69,879 use muted browns and creams and 17,183 use warmer clay tones.
The data describes the top surface seen from above. It cannot identify
the construction material, wall paint or a change since the flight.

## Roof finishes in the city and beyond

| Original eastern edge | Outer eastern streets |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-east.webp?v=29i" alt="East side streets and roofs at the former travel limit." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,14080,-4416"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-east.webp?v=29i" alt="The daylit roofs and roads in the eastern expansion." width="362"></a> |

The [original city supplement](INNERBLOCKS.md) keeps the 6,836 measured colors in the overlap and adds 28,792 more. Across the two surveys combined, 144,062 of 258,318 supplementary outlines have measured color classes. Each building counts once. The 15 possible colors describe the observed material under daylight. Roof pitch and shading vary with the current sun. Individual window lights follow a simulated schedule.

## Observations and uncertainty

The [USDA National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery)
provides natural color and a near-infrared band. The survey uses 41 locked
rasters from **May 16, May 19 and June 1, 2024**. The 263 windows include
216 at 0.9 m and 47 at 1.8 m, sampled bilinearly in EPSG:32611. Each
window uses other outlines for [alignment](../tools/terrain/roof_tones.py).
Two independent sets of controls must agree within one pixel per axis.
Only the observation moves. Every roof stays on the original projected grid.

The test shrinks each footprint by 2.1 m and screens out vegetation,
water, deep shade and clipped samples. It checks the interior median
after four one-pixel shifts and requires contrast on multiple sides.
Finer observations take priority. Reject a disagreement of more than
24 levels in any channel between passing observations. A failed check
leaves the entire roof on the fallback.

* 55,508 outlines lacked a complete window and 7,480 lacked alignment.
* 5,622 had too few samples, 1,873 were obstructed and 35,017 were unstable.
* 4,022 lacked boundary support, 446 fell outside the palette and two
  had conflicting observations.

Among 10,028 roofs passing at both scales, the largest channel difference
had median 2 and 90th percentile 6 out of 255. The same imagery underlies
both scales. Across accepted roofs, quantization to 15 colors cost 7.40
levels on average per channel. The worst channel per roof had 90th
percentile 18 and maximum 27. On every eighth outline, 16,367 of 23,203
window tests passed at the mapped position versus 1,543 when displaced
by 7.74 or 9 m. These counts include overlaps. A displacement can land
on another roof, so the test cannot estimate the actual error rate.

## Verify a pack

Use Python 3 alone with raw or gzip files. The [standalone verifier](../tools/terrain/check_roof_colors.py)
checks all three decoded hashes, CRC32C values, counts and final padding.

```sh
python3 tools/terrain/check_roof_colors.py "$city/lots.bin" "$work/outer-blocks.bin" "$work/roof-colors.bin"
```

The 600,733-byte VRC1 has CRC32C `57a1acb2` and SHA-256
`5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65`.
A 64-byte little-endian header binds it to these exact VLT1 and VLB1
editions. The arrays start at byte 64 and byte 569,921 respectively.
Each follows the original span order, low nibble first. The unused high
nibble is zero. Codes 1 through 15 use the [daylight palette](../tools/terrain/roof_tones.py).
Zero preserves the existing finish. Every span of a building receives
the same code, including spans across section boundaries.

## Reproduce offline

Keep the [infill inputs](RIMBLOCKS.md#reproduce) in a private directory
outside Git. The first command downloads or verifies 278,670,919 additional
bytes from [52 pinned windows](../tools/terrain/roof_naip.txt). The second
rebuilds both input editions, checks every span against its original
polygon and writes a new output only after verifying the expected digest.
The full local check took 256 seconds including the earlier geometry
surveys. Shapely 2.1.2 and 2.2.0 produced identical bytes.

```sh
python3 -B -m tools.terrain.roof_source "$work/roof-naip"
OSMIUM_POOL_THREADS=1 PROJ_NETWORK=OFF python3 -B -m tools.terrain.roof_colors \
  "$city" "$work/nevada-latest.osm.pbf" "$work/Nevada.geojson" "$work/ranges" \
  "$expanded_streets" "$work/east-mask.bin" "$work/naip" "$work/rim-mask.bin" \
  "$work/rim-naip" "$work/roof-naip" "$work/roof-colors.bin"
python3 -B -m unittest tools.terrain.test_roof_colors
```

Keep all images and scratch data private. Only the numeric categories
and header belong in the supplemental pack. Retain the [underlying
credits](EASTBLOCKS.md#credits) and [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
for the derived database. Credit the public-domain observations to USDA
Farm Production and Conservation, Business Center, Geospatial Enterprise
Operations.
