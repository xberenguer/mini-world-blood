# Ground relief along the drive

TRH1 adds 28,753,920 ground elevations to the [427.324 km drive](DRIVE.md).
The 7,020 original TRL1 tiles cover 1,840.25 km², including the visible
slopes either side of the road. TRH1 contains no pixels or road adjustments.
It leaves the original 32 m terrain and the 8 m ground materials intact.

## Survey

The U.S. Geological Survey [3D Elevation Program](https://www.usgs.gov/3d-elevation-program)
provides [unrestricted elevation data](https://www.usgs.gov/3dep-product-news).
This edition uses [1/3 arc-second seamless DEMs](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3)
from the historical National Map archive, accessed December 29, 2026.
The [inventory](../../tools/terrain/trip_relief_inputs.txt) pins each TIFF header
and the byte ranges for the 206 full-resolution blocks used here.

| Sheet | TIFF date | 8 m samples |
| --- | --- | ---: |
| n35w117 | 2026-06-10 | 2,884,721 |
| n35w118 | 2026-06-10 | 10,782,898 |
| n35w119 | 2025-09-16 | 1,714,766 |
| n36w116 | 2026-06-10 | 8,011,596 |
| n36w117 | 2026-06-10 | 4,320,111 |
| n37w116 | 2026-06-10 | 1,039,828 |

The original pixels span about 8.3–8.6 m east and 10.3 m north.
Elevation uses NAVD88 metres. The converter treats geographic NAD83 and
WGS84 as coincident at this scale. It projects UTM zone 11N sample centres
to longitude and latitude, chooses the western and northern edges of each
degree sheet inclusively and interpolates the four nearby pixel centres.
The native overlap supplies taps past a sheet edge. It rounds to the nearest
quarter metre, ties to even. Quantization precision does not establish
vertical accuracy. The data describe terrain under bridges. Survey dates,
classification and smoothing affect ridgelines, drains and earthworks.
Keep vehicle motion on the [separate route profile](I15PROFILE.md).

## File and lookup

The 64-byte little-endian header contains `TRH1` and 15 unsigned 32-bit
fields. They record byte length 35,942,464, EPSG 32611, lower-left origin
(380928, 3763200), tile grid 576 by 480, tile side 512 m, 7,020 populated
tiles, 64 sites per side, stride 5,120, pitch 8 m, 4 units per metre,
2 by 4 sites per anchor and TRL1 CRC32C `a7743ed1`.

TRH1 reuses the one-based TRL1 tile index of the
[pinned I15B route](I15ROUTE.md). Zero indicates no tile. The southwest
sample is 4 m east and 4 m north of the tile corner. The first index grows
east, the second north. Use global neighbours for slopes at tile boundaries.

```text
base = 64 + (tile - 1) * 5120
anchor = u16le(base + 2 * ((y >> 2) * 32 + (x >> 1)))
offset = i8(base + 1024 + 64 * y + x)
metres = (anchor + offset) * 0.25
```

For local coordinates 0–63 the anchor is the rounded-up midpoint of the
eight quarter-metre values. The signed offsets span −110 to 109. A wider
4 by 4 group would clip two blocks in steep terrain. This layout preserves
every quarter-metre value, with a single lookup and no dependency on the
previous sample. The raw SHA-256 is
`f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7`
and CRC32C is `7009e2ea`. A level-6 gzip trial took 13,665,829 bytes.

## Hosted drive downloads

The [web packer](../../web/drive/terrain_transport.py) groups 64 tiles
at a time before gzip. The low byte of each elevation is stored as a
difference along both axes. TRH1 also keeps each anchor's high byte
and the correction to a midpoint predicted from its eight sites.
This preserves steep slopes and values that wrap across 255. TRL1
groups the material, coarse elevation and monthly climate fields.

| Survey | Original gzip bytes | Grouped gzip bytes |
| --- | ---: | ---: |
| TRH1 at level 6 | 13,665,829 | 7,929,848 |
| TRL1 at level 9 | 7,754,676 | 6,609,922 |

These sizes are from one build and can vary by gzip implementation.
The [worker](../../web/drive/worker.js) restores each batch in place
with at most 320 KiB of scratch. It checks the original SHA-256 before
passing either layer to Blood. The offline HTML and native viewer
keep the original survey layout.

After [staging the drive](DRIVE.md#reproduce-a-frame), compare every byte
with the two pinned files and check rejection of damaged headers and
altered data in the last batch. The check runs without network access.

```sh
node tests/drive-transport.cjs "$site/drive/index.html" "$maps"
```

## Reproduce outside the checkout

Use Python 3.12 with NumPy, SciPy, pyproj and rasterio. The reference build
used NumPy 2.6, SciPy 1.18.1, PROJ 9.8.1 and GDAL 3.12.2. Supply the public
[route and land packs](DRIVE.md) in `$atlas` and an empty external work
directory in `$work`. The download totals 137,556,547 bytes. A temporary
sparse TIFF uses the original block offsets, one source at a time. A
filesystem without sparse files can require up to 455 MB more. Omit
`--download` on later builds and choose a new output file.

```sh
route="$atlas/i15-route.bin"
land="$atlas/i15-land.bin"
height="$work/i15-height.bin"
python3 -B tools/terrain/test_trip_relief.py
python3 -B tools/terrain/trip_relief.py "$route" "$work/ranges" "$height" --download
python3 -B tools/terrain/check_trip_relief.py "$route" "$land" "$height" --sources "$work/ranges"
```

The optional provenance check uses Shapely 2.1+ and the six USGS project
footprints. The independent point comparison uses the lidar files from
the [TRB1 recipe](TRIPBUILDINGS.md) in `$cloud`, plus laspy and lazrs.
Either option can run separately.

```sh
root=https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical
mkdir "$work/projects"
for key in n35w117 n35w118 n35w119 n36w116 n36w117 n37w116
do
    date=20260610
    if test "$key" = n35w119; then date=20250916; fi
    curl -fsS "$root/$key/USGS_13_${key}_${date}.gpkg" -o "$work/projects/$key.gpkg"
done
python3 -B tools/terrain/check_trip_relief.py "$route" "$land" "$height" \
    --projects "$work/projects" --lidar "$cloud"
```

## Registration and limitations

* The verifier independently reads the TRL1 index and both TRH1 tables.
  SciPy interpolation matched all heights after rounding. All 8,957
  centres checked in the 0.0001° overlap strips agreed between sheets
  within 0.000065 m before rounding. Among 830,336 adjacent centre pairs
  across tile edges, absolute elevation changes at the median, 95th and
  99.9th percentiles were 0.25, 2.25 and 6.75 m. The interior has the
  same three values in both directions.
* All 53,417 route stations, spaced 8 m apart plus the endpoint, fall in
  one of eight lidar projects. The footprint collection windows run from
  August 2017 to September 2025. At the 22 project changes, the largest
  step between consecutive stations was 0.75 m. TRH1 and the original
  [Copernicus surface](DRIVE-SOURCES.md) differ by a median 1 m and at
  most 13 m at these stations. A bare-earth model can differ from a
  surface model under buildings, vegetation and raised roads.
* Across four sets of nearby [3DEP ground returns](TRIPBUILDINGS.md),
  the verifier selects the closest class 2 point within 2 m of each
  sampled centre, once per project. Some survey sources coincide. This
  tests registration and processing, without establishing independent
  field accuracy across the route.

| Lidar check | Pairs | Median absolute difference | P95 | Over 3 m |
| --- | ---: | ---: | ---: | ---: |
| Baker | 67,003 | 0.08 m | 0.35 m | 17 |
| Mountain Pass | 81,077 | 0.14 m | 0.72 m | 923 |
| Victorville | 31,587 | 0.11 m | 0.71 m | 8 |
| Clark | 527,260 | 0.10 m | 0.52 m | 476 |

The largest difference of 95.29 m at (633300, 3927004) is 1,004 m off
the route near the [Mountain Pass mine](https://mpmaterials.com/history).
That site compares a 2019 point with the 2024–25 FEMA Southeast survey.
The cause of the full difference is uncertain. Near Victorville
(470524, 3819124), class 2 points near 882 m and 901 m occur within a
few metres of each other. The 8 m ground grid preserves the source
DEM value of 900.5 m. Neither site receives a local correction.
