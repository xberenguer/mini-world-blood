# Surveyed ground in the original city

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-12420,-1470"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/ground-summerlin.webp?v=1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/ground-summerlin.gif?v=1" alt="The afternoon sun fades over open ground between the streets at the edge of Summerlin." width="580"></picture></a>

[Summerlin at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-12420,-1470) · [Wide view](https://xberenguer.github.io/mini-world-blood/gallery/ground-summerlin-view.webp?v=1) · [After dark](https://xberenguer.github.io/mini-world-blood/#view=1798434115000,-12420,-1470)

Watch the open ground along the edge of the neighborhood as daylight fades. The clip advances six minutes per frame through 6:24 pm. Roof and street lighting continue to use the original night samples.

| Eastern side streets | Open ground in the south |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,6420,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/ground-east.webp?v=1" alt="Roofs and warm open blocks south of the eastern approach." width="360"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,3900,3068"><img src="https://xberenguer.github.io/mini-world-blood/gallery/ground-desert.webp?v=1" alt="A road crosses ground with gradual changes in brightness in the south valley." width="360"></a> |

## Coverage

The December 29, 2026 UTC preparation assigns daylight tones to
**3,712,869 of 11,951,443** verified open ground samples. The illustrated
Strip, roads, parking, water, registered sites, planted surfaces, roofs,
walls and lamp cores stay clear. Dry, neutral and green tones describe
observed appearance. These measurements cannot establish a vacant parcel,
shared yard, parking use, turf type, aggregate or soil composition.

| Sheet | Eligible | Aligned 0.9 m | Direct tones | Broad tones |
|---|---:|---:|---:|---:|
| Summerlin | 3,315,680 | 867,151 | 151,637 | 1,108,654 |
| West | 2,425,967 | 937,303 | 170,294 | 380,426 |
| North | 1,186,051 | 415,794 | 93,096 | 44,033 |
| Northwest | 138,567 | 10,985 | 1,866 | 1,914 |
| South | 424,616 | 68,267 | 12,991 | 40,375 |
| Lower valley | 3,279,207 | 629,437 | 140,578 | 1,264,823 |
| East | 1,181,355 | 990,298 | 189,988 | 112,194 |
| **Total** | **11,951,443** | **3,919,235** | **760,450** | **2,952,419** |

The last two columns are disjoint. The 10 m survey continues across the
high-resolution coverage boundary. A finer reading can veto an ambiguous
broad tone. An aligned observation alone does not qualify a location.

## Registration

The [offline Blood replay](../tools/terrain/ground_field.blood.in) requires
all four subpixels to have zero height, the correct zone and a common
seeded block, plain earth or sand brush. The [original foreground and solar
fields](INNERBLOCKS.md) exclude structures, vegetation, shade, curbs and
protected surfaces. Faint lamp spill alone is allowed. The [land pass](../tools/terrain/ground_land.py)
checks December 26, 2026 Nevada OpenStreetMap way polygons, all VIB1
bodies and all 313,137 Overture geometries touching the extended bounds.
One sample of clearance surrounds the covered centers. Edge tests include
thin polygons with no center. The [loaded survey](../tools/terrain/ground_light.blood.in)
must match the predicted daylight exactly. This rejected 71 more sites.

The [independent geometry check](../tools/terrain/ground_land.py) found
no intersections between closed unit sample squares and building polygons.
The [portable verifier](../tools/terrain/check_ground.py) also found zero
overlaps with 1,354,653 VIB1 projected positions and 933,899 VPM1 samples.
Keep original exposures intact for registration and night lighting.

## Measurements and uncertainty

* Direct measurements use the [pinned USDA NAIP windows](../tools/terrain/inner_naip.txt)
  from May 16 and June 1, 2024. The [pavement alignment](PAVEMENT.md)
  uses two independent groups of control positions. Of 213 training
  windows, 175 passed. Keep one East window separate. The [classifier](../tools/terrain/ground_tones.py)
  reads a 3 × 3 median, checks four one-sample shifts, and rejects
  ambiguous 5 × 5 surroundings. Green requires local near-infrared
  support and a vegetation signal on the regional survey. Reject mapped
  tree cover for these readings. Require the same tone on a neighbor
  and agreement on repeated observations. Cap green and less stable
  tones at half strength. Across the union of usable windows, the first
  8 interior image samples receive no direct assignment. Thresholds
  of 8, 18 and 32 samples allow quarter, half and three-quarter weights.
* Broad tones require a complete 7 × 5 patch of plain earth or sand
  outside mapped development. On the [registered terrain](TERRAIN-BUILD.md)
  require ESA WorldCover bare, grassland or shrubland, low vegetation
  and compatible red/green contrast and brightness at three or more of
  four adjacent knots. July 3 and August 27, 2024 Sentinel-2 observations
  support brightness and warmth only. Cap this contribution at half
  strength and use one quarter for weaker results. All 26,123 neighboring
  eligible pairs crossing the aligned image boundary had zero direct
  assignments. Across those pairs, the largest absolute channel step
  introduced by the blend averaged 0.74 levels with a peak of 29.
* Of 5,681 assignments in the withheld window, 4,812 had a comparable
  reading there and 4,273 agreed exactly (88.8%). Mean absolute RGB
  error fell from 39.36 to 13.40 levels after the final blend. These
  are alternate samples of the same dated imagery. They test registration
  and resampling. Repeated observations agreed on
  31,725 of 37,119 classes before the consensus check.

The 10 m and finer readings matched only 196,269 of 338,167 comparable
classes (58.0%). The table compares their agreement before the veto
with the daylight residual on retained locations. The color estimates
use the same fine observations for calibration, so this is a consistency
check. Each error is the mean absolute difference across RGB channels
on a 0–255 scale before dynamic shade, weather and ASCII conversion.

| Sheet | Equal / comparable | Retained | Original error | Blended error |
|---|---:|---:|---:|---:|
| Summerlin | 19,085 / 32,856 | 32,059 | 22.13 | 14.44 |
| West | 67,636 / 112,129 | 110,132 | 19.70 | 12.55 |
| North | 5,616 / 10,723 | 10,578 | 27.22 | 17.66 |
| Northwest | 80 / 102 | 102 | 22.15 | 15.34 |
| South | 1,969 / 4,100 | 4,048 | 22.92 | 15.49 |
| Lower valley | 74,496 / 116,895 | 116,398 | 18.35 | 11.33 |
| East | 27,387 / 61,362 | 58,371 | 21.27 | 14.46 |
| Total | 196,269 / 338,167 | 331,688 | 20.02 | 12.84 |

For a native daylight comparison at `1798488000000`, use `7226 1408`
(East, 50,558 assignments) and `-11518 -1368` (Bossa, 46,694).
The center crop at `990 573`, size `580 504`, changed 1,105 and 340 of
8,352 ASCII cells respectively. At `1798434115000` both crops were
byte-identical to the previous edition. The full Blood exposure replay
changed zero samples at light levels 0 and 1, 1,755,684 at 1,024, and
all 3,712,869 by 49,152. Check broader soil at
`-12420 -1470`, `-10728 4736`, `3900 3068` and `6420 1408`.
These views still include unmeasured ground. Recheck the observations
and masks when the source imagery, roofs, geometry or daylight bake changes.

## Install

The city and full browser downloads share a [1.60 MB survey](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-ground-20261229). To add only this file to an existing prepared map, run the following command from the source directory. Use the [full installation](VALLEYWORK.md#download-prepared-data) for a new map.

```sh
python3 -BS tools/terrain/stage.py ground ../prepared-city
```

The [Blood renderer](../src/cityground.blood) applies this file only when the original city and its solar survey agree. It reads the visible part of each row once per new exposure. A stationary camera at a fixed light level reuses the previous result. Missing or incompatible files leave the original colors intact.

## VGM1

The 2,655,920-byte file has CRC32C `f3c813f9` and SHA-256
`3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4`.
The little-endian 64-byte header uses `<4s15I`.

```text
VGM1 11136 4864 6243 1664 15 3 1798320081 19524
     659099 3712869 4864 510292 2661585 540992 0
```

At byte 64, 4,865 unsigned 32-bit cumulative run counts index rows from
y = −1664. At byte 19,524, each unsigned 32-bit run stores the x offset
from −6243 in bits 0–13, palette index in 14–17, strength in 18–19 and
width minus one in 20–31. Each row is sorted, disjoint and coalesced.
Of 659,099 runs, 128,880 span at least eight samples, covering 2,491,993
positions. The longest spans 292. Strength 1, 2 or 3 mixes that many
quarters of the observed RGB median into the original daytime color.

```text
1–5     4d5639 616a49 797b77 9b9a93 c0c2b9
6–10    958673 ac9e89 c4b6a0 d8c9b0 e5d9c2
11–15   a78065 bd9f7d cdb28e dec49f e5d0ad
```

## Reproduce

Reuse the [original map inputs](INNERBLOCKS.md#reproduce) and
[pavement controls](PAVEMENT.md#reproduce), the pinned `ridge.bin`
and SciPy. Work offline with Blood on PATH and fresh private output
paths outside Git. Use the raw VIB1 for these checks.

```sh
export PROJ_NETWORK=OFF OSMIUM_POOL_THREADS=1
python3 -B -m tools.terrain.ground_mask "$city" "$work/nevada-latest.osm.pbf" \
  "$work/nevada-roofs.bin" "$work/ranges" "$work/original-blocks.bin" \
  "$work/original.mask" "$work/ground.mask"
python3 -B -m tools.terrain.ground_materials "$work/ground.mask" "$work/pavement.mask" \
  "$city/ridge.bin" "$work/original-naip" "$work/city-ground.bin"
python3 -B tools/terrain/check_ground.py "$work/city-ground.bin" --sites "$work/ground.mask" \
  --ground "$city" "$work/original.mask" --blocks "$work/original-blocks.bin" \
  --pavement "$work/city-pavement.bin"
python3 -B -m tools.terrain.ground_land "$work/ranges" "$work/city-ground.bin"
python3 -B -m tools.terrain.ground_mask "$city" "$work/nevada-latest.osm.pbf" \
  "$work/nevada-roofs.bin" "$work/ranges" "$work/original-blocks.bin" \
  "$work/original.mask" "$work/ground-control.mask" --controls "$work/city-ground.bin"
python3 -B -m unittest tools.terrain.test_ground
```

Retain the [building and NAIP credits](INNERBLOCKS.md#credits) and
[terrain attribution](TERRAIN-BUILD.md). Derived database under
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Overture Maps Foundation, Microsoft and © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright) via Geofabrik.
USDA NAIP, Farm Production and Conservation, Business Center,
Geospatial Enterprise Operations, public domain.
Land cover © [ESA WorldCover project 2021](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Contains modified Copernicus Sentinel data (2024 and 2026).
Keep all imagery, scratch masks, captures and generated data outside Git.
