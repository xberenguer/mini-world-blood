# Roadside ground and plants

TRV1 adds 4 m ground classes and 2 m vegetation flags along the
[drive](DRIVE.md). The survey contains 36,812 blocks, each 64 m square,
and covers at least 120 m on each side of the 427 km route. Of 37,695,488
quadrants, 5,257,441 have evidence of vegetation. A large plant can occupy
multiple quadrants. Species, exact heights and individual plants are
unknown. All rendered foliage is illustrative.

## Survey and credit

* USDA Farm Service Agency [National Agriculture Imagery Program](https://www.fsa.usda.gov/sites/default/files/documents/naip_infosheet_2017.pdf),
  provided through the [FPAC service](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer).
  USDA describes this imagery as [public domain](https://www.fpacbc.usda.gov/geospatial-services/customer-services).
  All 310 locked raster IDs for the 34 intersecting [original 8 m windows](../../tools/terrain/trip_inputs.txt)
  are from 2024. The catalogue lists April 29 through August 3 in California
  and May 16 in Nevada. No later records appeared in a regional query on
  December 29, 2026.
* U.S. Geological Survey [3D Elevation Program](TRIPRELIEF.md) supplies
  elevation differences. The [route](I15ROUTE.md) defines the survey
  extent. No road or building mask enters the measurements. The rendering
  stage must keep vegetation clear of pavement and structures.
* The [315 source windows](../../tools/terrain/trip_plant_inputs.txt)
  use 1 m spacing in UTM zone 11N. Each combines near infrared, red and
  green bands. Local contrast uses a 13 by 13 neighbourhood. A 2 m flag
  requires two supporting taps or a stronger infrared response. The
  sparse-cover rule also requires contrast with nearby soil. Very dark or
  exceptionally mixed sites are left alone. The infrared ratio uses image
  values, without calibration to physical reflectance.
* Rough ground needs at least 2.5 m of relief over 16 m. Low-ground codes
  need a centre at least 0.3125 m below the mean of its four 8 m neighbours
  as well as local tone evidence. These observations can suggest dry washes.
  They cannot establish active drainage or locate a narrow ditch.

## Layout

`i15-plants.bin` is 10,322,496 bytes with SHA-256
`aabad5077746f88bc1583add2caf547ea611c3c588c30f4775b89ecb306e67e2`
and CRC32C `36712d3d`. A level-6 gzip trial took 3,270,150 bytes.
The 64-byte little-endian header starts with `TRV1` followed by 15 unsigned
32-bit fields. The [generator](../../tools/terrain/trip_plants.py) pins
the grid, dimensions and original TRL1 checksum. Position uses the same
one-based TRL1 tile number and local metres growing east and north from
the southwest corner. A missing tile or block means no observation.

```text
block = u16le(64 + 2 * ((tile - 1) * 64 + (y >> 6) * 8 + (x >> 6)))
address = 898624 + (block - 1) * 256 + ((y & 63) >> 2) * 16 + ((x & 63) >> 2)
class = data[address] & 15
bit = 4 + 2 * ((y >> 1) & 1) + ((x >> 1) & 1)
supported = (data[address] >> bit) & 1
```

| Codes | Interpretation in order |
| --- | --- |
| 0 | Retain original ground |
| 1, 2 | Sparse or clustered dry cover |
| 3, 4 | Sparse or dense green cover |
| 5, 6 | Dark canopy-like or bright turf-like response |
| 7 | Reserved |
| 8, 9, 10, 11 | Dark earth, warm earth, light sand, pale gravel |
| 12, 13 | Dark or light rough slope |
| 14, 15 | Dark or pale low ground |

## Reproduce

Use the [TRH1 Python environment](TRIPRELIEF.md) plus Pillow. Supply the
public I15B route in `$route`, the verified TRH1 file in `$height` and a
fresh work directory outside the checkout. The optional serial download
takes 665,864,640 bytes. A later service revision can change the bytes.
The converter rejects unregistered results. Reuse cached files by
omitting `--download` and choosing a fresh output name.

```sh
python3 -B tools/terrain/test_trip_plants.py
python3 -B tools/terrain/trip_plants.py "$route" "$height" "$work/infrared" "$work/i15-plants.bin" --download
python3 -B tools/terrain/check_trip_plants.py "$route" "$work/i15-plants.bin" \
    --height "$height" --sources "$work/infrared"
```

The checker verifies the table against an independently enumerated set
of route distances and a minimum radius of 124.74 m. It checks all
151,950 rough sites and 56,638 low sites using direct TRH1 byte lookups.
An integral-image reference agreed with all 2,355,968 sampled decisions,
including the four corners of every block.

Across 587,260 sampled 8 m cells, the mean absolute red/green difference
between averaged 1 m inputs and the original 8 m T windows was 3.44 on a
0–255 scale. Shifting by one 8 m cell in any cardinal direction raised
this to 9.73–11.99. The unshifted samples agreed best in 303 of 315
windows. Local alignment and resampling differences remain possible.

## Spot checks

For two 460 m windows, compare [public USGS lidar](https://registry.opendata.aws/usgs-lidar/)
with sites 22–126 m from the route. Retain 2 m squares with at least
eight ground returns and no nearby evidence of a structure over 4 m.
A raised site has at least two unclassified returns 0.28–5 m above
the median of five ground neighbours within 1.9 m. Clear controls have
no such returns above 0.18 m in their 3 by 3 square neighbourhood.

| Check | Raised sites flagged | Clear controls flagged |
| --- | ---: | ---: |
| Jean km 49.30, Mountain Pass 2019 | 106 of 218 | 574 of 20,382 |
| Cajon km 326.65, [SoCal Wildfires 2018](https://www.fisheries.noaa.gov/inport/item/74383) | 796 of 2,237 | 222 of 5,956 |

These controls indicate registration and selectivity. They include years
of vegetation change and unclassified objects. The older 8 m classes
1–3 mark only 4 of Jean's 218 raised sites. At Cajon they mark more raised
sites (1,080) but also 3,820 clear controls. The new flags deliberately
leave many uncertain sites empty. Moving the new flags 10 m north reduces
matches on raised controls to 22 at Jean and 615 at Cajon.

## Transition to the 8 m texture

At 7×, look toward the corners of the frame [south of Jean](https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,57000000,7000)
or [above Crowder Creek](https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,326650000,7000).
The 64 m coverage steps used to be visible here. Even two matching
8 m land classes could meet with abruptly different densities of scrub.

[Blood](../../src/tripfringe.blood) now adjusts the illustrative texture
only in missing blocks. Every measured block keeps its own flags, including
empty sites. For each unmeasured 32 m square, find the nearest surveyed
32 m square by centre distance on the UTM grid. Only 8 m cells of matching
TRL1 material contribute. Require at least three matches, plants in two
of them, four supported quadrants in total and an average of at least
half a quadrant per matching cell. Ignore turf and retain the exclusions
for water, built surfaces and bright playa. Leave a 30 m margin around the
63 [Victorville river stations](VICTORVILLE.md).

For a centre at distance d metres from the source square, use its local
estimate with weight (1 − (d / 112)²)² up to 112 m. The ordinary 8 m
texture takes over beyond that. Separate hashes of fixed UTM cells choose
the transition, 2 m occupancy and broad colour in proportion to measured
frequencies. Zoom changes the visibility of small crowns. No marks follow
the camera. Asphalt and roofs still draw over the plants. This estimates
density only. Individual stems, heights, local clearing and growth since
2024 remain uncertain. The measured area and file sizes are unchanged.

### Check against unused source margins

Using the same 2024 source windows nearest km 49.30, 53, 57, 58.5, 111.81,
319 and 326.65, classify the full input with the TRV1 recipe. Omit its
outer 8 m. At a block boundary, pair the first two rows of 8 m cells
inside the survey with the corresponding rows outside. Retain identical
eligible land classes. All 17,228 interior 4 m bytes matched the pack.
The exterior cells were absent from the pack.

At 7×, count visible-size plant and rock marks before road, structure
or screen clipping. These are drawing candidates, not counts of living
plants. Across 4,307 pairs the withheld exterior classifications yielded
3.16 marks per 8 m cell. The previous texture gave 0.40 and the transition
gave 2.94. Across 372 block edges with at least four pairs, mean absolute
error of the edge averages fell from 2.78 to 0.82 marks per cell. At the
sparser Jean check the revised average was 0.47 versus 0.41 in the held-out
data. These checks target visible joins and do not establish accuracy
over the entire transition or in other years.

## Exposed soil in seasonal grassland

Compare the flats north of Victorville at
[281.58 km, 7×](https://xberenguer.github.io/mini-world-blood/drive/#drive=1718469000000,281580000,7000)
and [283.86 km, 3.5×](https://xberenguer.github.io/mini-world-blood/drive/#drive=1718469000000,283860000,3500)
with [spring at 283.82 km](https://xberenguer.github.io/mini-world-blood/drive/#drive=1710522000000,283820000,7000).
The first two drives leave at 16:30 UTC on June 15, 2024. The clock
advances with the car. The seasonal colours describe typical conditions.
A storm or an unusual bloom in a particular year can change them.

[Blood](../../src/tripmineral.blood) checks each 8 m TRL1 grass site against
its four 4 m samples. All four must be warm earth or light sand (9 or 10),
with no vegetation bits. The [seasonal record](MOJAVEPACK.md) must have
grass or bare primary cover, red code ≥5, night code ≤30, twelve supported
months and zero snow codes. Require annual NDVI anchors within 0–0.20,
a low ≤0.145 and range ≤0.07. These conservative screens leave 10,285
candidate sites. A low NDVI alone cannot identify bare soil.

Between May 15 and October 15 the blend rises over the first month and
falls over the last, following the Pacific-noon anchors. It fades from
NDVI 0.14 to 0.17 and tapers **inside** the final 32 m of TRV1 coverage.
The target contributes at most 75% of the daylight palette before relief,
weather and road rendering. Missing support and full night retain the old
colour. Plants, roads and their placement are unchanged.

* For a colour check, split the 512 m TRL1 tiles by parity of column plus
  row from the southwest. On even tiles, the median 2024 NAIP 8 m sample
  at sites with four matching codes was RGB (163, 138, 104) for warm earth
  and (174, 148, 113) for light sand. Weight these by the four codes.
  At the June anchor, including the edge taper, mean absolute error over
  the 5,714 odd-tile sites fell from 7.61 to 3.86 per RGB channel.
  This checks the unshaded palette against another scale of the same
  survey. It cannot validate actual lighting or the full rendered scene.
* For an independent alignment check, locate the 8 m centres directly on
  the 200 m Mojave grid. Across 162 distinct cells, the 2020–25 MOD13Q1
  composites with midpoints inside that dry window gave 8,576 valid NDVI
  readings. 99.1% were ≤0.20 and the maximum was 0.247. January–April
  reached 0.4803, supporting the spring exclusion. The nominal 250 m
  satellite measurements cannot resolve individual shrubs or small plots.
