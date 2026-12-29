# Measured road tones

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.gif?v=29g1" alt="The light changes over the homes and long avenue at Bossa Nova Drive in Summerlin." width="580"></picture></a>

[Watch the light change in Summerlin](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368) · Follow the broad diagonal avenue past Bossa Nova Drive. At midday each surveyed stretch keeps a quarter of its original texture. The rest comes from one of three road colors measured in 2024.

| East side at noon | Living Rose Street |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-east.webp?v=29g1" alt="East side streets and roofs at the former travel limit." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,7122,3160"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-rose.webp?v=29g1" alt="A daylight crop of the houses off Living Rose Street." width="362"></a> |

## Coverage

The December 29, 2026 preparation assigns a broad daylight tone to
**933,899 of 3,813,892** verified plain road samples across all seven
original map sheets. At camera `7226 1408`, 54,153 of 85,867 qualify.
The original illustrated center and both wings have no entries.
The classes describe apparent brightness at the survey date. They cannot
identify the paving material, current surface condition or access rules.

| Sheet | Eligible | Assigned | Dark | Medium | Pale |
|---|---:|---:|---:|---:|---:|
| Summerlin | 882,662 | 230,357 | 98,768 | 95,542 | 36,047 |
| West | 1,021,597 | 229,462 | 83,549 | 95,759 | 50,154 |
| North | 578,348 | 122,247 | 50,525 | 46,501 | 25,221 |
| NW | 97,252 | 6,839 | 3,080 | 2,712 | 1,047 |
| South | 169,334 | 11,012 | 5,031 | 3,467 | 2,514 |
| Lower | 696,362 | 150,063 | 69,048 | 43,369 | 37,646 |
| East | 368,337 | 183,919 | 77,091 | 68,612 | 38,216 |
| Total | 3,813,892 | 933,899 | 387,092 | 355,962 | 190,845 |

## Use the survey

The [browser](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,1408) loads the same survey in the city and full map. To add it to an existing native map, run this from the repository root with the path to your prepared files.

```sh
python3 -BS tools/terrain/stage.py pavement ../prepared-city
```

The [download](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-pavement-20261229) is 562,680 bytes. For a new installation, see [all layer options](VALLEYWORK.md#download-prepared-data).

[Blood](../src/citypavement.blood) reads only the spans that the camera or changing sky has exposed. It blends the measured color into the day sample before computing twilight. The lamp and night samples stay intact. Controls at the Strip and at night on both sides of the city matched the original frames byte for byte. This survey changes road brightness. The [house outlines](INNERBLOCKS.md), [open ground](GROUND.md) and [outer roads](REGIONALTRAFFIC.md) come from separate files.

## Ground and exposure checks

The [offline Blood pass](../tools/terrain/pavement_field.blood.in)
replays the pinned Nevada survey and district supplement in the original
cuts. All four supersamples must be bare, at ground height and exactly
match one asphalt brush with its original positional grain. Reject raised
decks, non-road transport and their casings. Keep only clear solar
receivers outside protected sites. The [foreground](INNERBLOCKS.md)
also vetoes curbs, structures, water, plants, their shade and lamp cores.
A faint halo is allowed. Of the assigned samples, 558,796 have none.

The four-sample test passed at 5,196,769 positions. After exclusions,
[replaying SUN1](../tools/terrain/pavement_mask.py) rejected 70 of
3,814,002 for a daylight mismatch. The [actual loader](../tools/terrain/pavement_light.blood.in)
recomputes the grain from world coordinates and rejects 40 more positions
changed during site preparation. Only 1,409 assignments require a SUN1
repair. Keep the original survey bytes available for all registration
checks. Apply a tone only with its exact daytime brush and matching map.
Retain the original night exposure.

An independent scan found no overlap with 1,354,653 projected VIB1
positions, any of the 14,621 Country Club ground positions or any of
335 small registration patches reviewed at `7ab395e`. Keep the larger
Garden, Boneyard and playing field registration windows on the immutable
source. Those windows include 143, 55 and 21 road samples respectively.

## Measurements and limits

The [214 pinned windows](../tools/terrain/inner_naip.txt) sample USDA
NAIP natural color and near-infrared at 0.9 m in EPSG:32611 on May 16
and June 1, 2024. Keep one East window separate. The others cover
1,661,281 eligible positions. Each of two interleaved groups of 12 × 12
map cells estimates alignment for the other. Require a peak within three
image samples, 60% neutral coverage and a 12 percentage point advantage
over the median of the 19 × 19 search. Both offsets must agree within
one sample per axis. This registered 175 of 213 windows over 1,508,131
positions.

The [measurement](../tools/terrain/pavement_tones.py) excludes foliage,
water, deep shadow, saturated colors and bright paint. In a 3 × 3 patch
require a clear center and seven neutral samples. The median of
`(R + 2G + B + 2) // 4` must be 72–180, the interquartile range at most
18 and the center within 18 of that median. At least three of four
one-pixel displacements must also pass within ten levels. Dark ends at
104 and pale starts at 135. Of 1,020,020 stable positions, 2,770 failed
repeat agreement on class or a 12-level range. Traffic controls vetoed
four votes, sharp local changes removed 16,123 and 67,224 lacked an
adjacent same-class companion within 14 levels.

The withheld window agreed on 11,620 of 12,229 assignments (95.02%).
All differences were between neighboring classes. Mean absolute
brightness error dropped from 23.09 to 7.53 levels against this window.
The windows share the same imagery, so this tests resampling and
registration. On every sixth candidate, 177,649 of 262,832 window tests
passed at the matched position versus 82,563–86,500 displaced by
±7 and ±5 image samples. A shift can land on other pavement.

## VPM1

The [portable checker](../tools/terrain/check_pavement.py) reads raw
or gzip data. The little-endian 64-byte header is `<4s15I`.

```text
VPM1 174 76 64 8 6243 1664 3 1798320081 52960
     5368 160642 933899 387092 355962 190845
```

From `(-6243,-1664)`, 174 × 76 sections cover 64 × 64 samples each.
The 13,224 unsigned 32-bit offsets at byte 64 use zero for absent
sections. The first occupied section starts at absolute byte 52,960.
Each record has three unsigned 64-bit presence masks for its 8 × 8
subblocks, followed by one 64-bit sample mask per set bit, first dark,
then medium, then pale. All grids use row order, bit zero at top left.
A sample belongs to at most one class. The last six header words count
occupied sections, sample masks, all assignments and each class. The
per-channel medians are `525a5d`, `767976`, `96958d` in RGB order.
Unassigned positions retain their original color.

The 1,466,928 bytes have CRC32C `d0d90eb8` and SHA-256
`3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571`.

## Reproduce

Reuse the [original-map inputs](INNERBLOCKS.md#reproduce), including
`northcast.bin`, the private foreground and the same photos. These steps
run offline. Use new output paths outside the checkout.

```sh
python3 -B -m tools.terrain.pavement_mask "$city" "$work/nevada-latest.osm.pbf" \
  "$work/nevada-roofs.bin" "$work/original.mask" "$work/pavement.mask"
PROJ_NETWORK=OFF python3 -B -m tools.terrain.pavement \
  "$work/pavement.mask" "$work/original-naip" "$work/city-pavement.bin"
python3 -B tools/terrain/check_pavement.py "$work/city-pavement.bin" \
  --sites "$work/pavement.mask" --ground "$city" "$work/original.mask" \
  --blocks "$work/original-blocks.bin"
python3 -B -m tools.terrain.pavement_mask "$city" "$work/nevada-latest.osm.pbf" \
  "$work/nevada-roofs.bin" "$work/original.mask" "$work/pavement-control.mask" \
  --controls "$work/city-pavement.bin"
python3 -B -m unittest tools.terrain.test_pavement
```

The optional replay left 8,519,831 bright, 2,706,201 pale, 33,205,540
warm and 10,819 exact off-road palette matches untouched. The groups
overlap. A fixed 192/256 blend through Blood's sky and exposure functions
changed zero samples at light levels 0 and 1, 790,318 at 1,024 and all
933,899 by 8,192. This control applies no weather or dynamic shadows.

Retain the [original survey credits and source terms](INNERBLOCKS.md#credits).
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Measurements
use [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer),
[public domain](https://www.fpacbc.usda.gov/geospatial-services/customer-services).
Keep all imagery, masks and generated packs outside Git.
