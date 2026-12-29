# The planted banks at El Monte

Look between the parallel roads and the west bank of [Rio Hondo](RIOHONDO.md).
The same belt of green now follows the embankment in LA and on the drive.
Compare the gaps near the houses on the opposite side, too.

The pictures open the same crossing on February 5 at 1:56 PM PST.
Follow the vegetation along the concrete edge through the rain. Use
the table below to match the two cameras more closely.

| LA · above the channel | Drive · approaching the bridge |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17858516,1758471,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-rio.webp"><img src="../gallery/weather-la-rio.gif" alt="Storm water and rain at the Rio Hondo crossing in El Monte"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-rio.webp"><img src="../gallery/weather-drive-rio.gif" alt="The westbound car crossing Rio Hondo in rain on February 5"></picture></a> |

| February 2024 at 21:56 UTC | LA basin | I-10 westbound |
| --- | --- | --- |
| 5, in rain | [West bank](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17839708,1769286,7000,wx) | [Cross the river](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx) |
| 12, quieter water | [Same bank](https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,17839708,1769286,7000,wx) | [Same crossing](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707760152111,407991200,7000,wx) |

The LA cameras include Drive's 21.69 m look ahead at 7x. Drive computes
arrival from departure, adding 14,807,889 ms here. The shared vegetation
survey represents **2024 cover**, including observations later than the
February replays. Monthly colour is seasonal. Clumps and crowns illustrate
the extent of planting. Individual species, stem counts, heights and
conditions on a particular day are unknown.

## Coverage and sources

LA's yard survey ends at easting 400000, over 3 km west of this crossing.
The optional LAF1 file adds 4,291 measured blocks along the next 48 km
east, covering 17.58 square kilometres of the I-10 corridor. Gaps retain
the original LA ground. The file contains numeric observations only.

* [Drive materials](DRIVE-SOURCES.md) use USDA National Agriculture Imagery
  Program 2024 and [ESA WorldCover, Zanaga et al. 2022](https://doi.org/10.5281/zenodo.7254221).
  &copy; ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
  data (2021) processed by ESA WorldCover consortium.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* [Roadside plants](TRIPPLANTS.md) use USDA NAIP red, green and near infrared
  samples and [USGS 3DEP](TRIPRELIEF.md) relief. The extract preserves the
  original classes and occupancy bits. On measured land, 339,267 four-metre
  cells have shrub or canopy support from 966,541 two-metre quadrants.
  Another 24,578 cells indicate continuous low turf.
* All 438 seasonal sites match the [regional observations](MOJAVEPACK.md)
  already installed in LA, including all 24 bytes of each monthly record.
  No extra seasonal data travels with the extract.

## Rebuild from public files

Use Python 3 and the unpacked [Drive surveys](DRIVE.md#reproduce-a-frame)
and LA basin file. The commands use the standard library and work offline.
Choose a fresh output path outside the checkout.

```sh
python3 -B tools/terrain/test_la_freeway_plants.py
python3 -B tools/terrain/la_freeway_plants.py \
    "$maps/i15-land.bin" "$maps/i15-plants.bin" "$out/la-freeway-plants.bin"
python3 -B tools/terrain/check_la_freeway_plants.py \
    "$maps/i15-land.bin" "$maps/i15-plants.bin" "$maps/la-basin.bin" \
    "$out/la-freeway-plants.bin"
```

The reader checks input sizes and SHA-256. The verifier starts from the
original road indices and matches each record to the extract by location. The result
is 1,303,372 bytes (433,272 in a level-9 gzip trial), SHA-256
`8a5054aa388a07fbba1b8a009357114fef0cfe587020ab6c8211b3bf608a911d`
and CRC32C `a005ce54`.

The 64-byte header starts with `LAF1` and 15 little-endian u32 fields.

```text
1303372 32611 400000 3769344 750 45 64 4291 67564 1166060 4 8 2 0xa7743ed1 0x36712d3d
```

These give file size, EPSG, southwest corner in metres, grid width and
height, block side, occupied count, flag and material offsets, three
spacings in metres and the two source CRC32C values. From byte 64, one
little-endian u16 per block runs east, then north. Zero means missing.
Occupied IDs start at one. In ID order, each block has 256 TRV1 bytes
(16 by 16) in the first plane and 32 TRL1 bytes (8 by 8 nibbles, low
first) in the second. Both retain southwest-first order.

## Rendering and checks

`LaSurvey.plants` defaults to empty. [Blood](../../src/lafreewayplants.blood)
validates a supplied file once, then uses the existing LA backdrop scratch
space. Starting above 1.5x it blends 8 m material into LA's shaded terrain
and calls the Drive plant painter with the original grid coordinates.
One soil colour serves a 2 by 2 group of working samples, smaller than
an ASCII glyph. All four neighbours must be measured land. Plants keep
full resolution. Opacity fades inside the last 32 m at survey edges and
toward night. The channel, bridge, streets and buildings draw afterwards.
Outside the strip or without the file, LA retains the previous rendering.

Use these frames to repeat the comparison with and without the optional
file in separate public map folders. Save each output before the next
command overwrites it.

```sh
./projector --la-weather 1707170160000 17839708 1769286 7000
./projector --drive-at 1707155352111 407991200 7000 --weather
./projector --la-weather 1707774960000 17839708 1769286 7000
./projector --drive-at 1707760152111 407991200 7000 --weather
```

Mean absolute RGB difference from Drive, on the 0 to 255 scale, fell on
both banks. This measures agreement between renderers. Weather, relief,
road widths and building detail can still differ.

| Native 2560 by 1664 crop, exclusive right and bottom | Feb 5 before / after | Feb 12 before / after |
| --- | ---: | ---: |
| West bank (704,360) to (1240,712) | 14.44 / 4.95 | 27.13 / 7.17 |
| East bank (1984,96) to (2512,560) | 18.28 / 6.17 | 28.54 / 7.42 |

Average each 2 by 2 group of RGB pixels and truncate to integers. Average
the resulting colours in 4 by 4 groups before comparing channels. The
February 5 before/after check also found zero changes to 181,589 samples
with building depth and to 50,226 opaque channel, 70,142 deck and paving,
and 194,685 regional road samples before glyph conversion. A mask counts
as opaque where drawing on black and white produced identical colours.
Both Drive captures retained their original bytes.
