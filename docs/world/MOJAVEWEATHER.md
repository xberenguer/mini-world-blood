# Mojave weather observations

[Prepare](../../tools/weather/mojave_observation.py) one optional 384 by 320 km
snapshot from public NOAA [MRMS](https://registry.opendata.aws/noaa-mrms-pds/)
and [GOES-18](https://registry.opendata.aws/noaa-goes/) on AWS. Mini World
resamples and filters these data for illustration. NOAA has not endorsed
this derivative. Never use it for weather alerts or navigation.

## Reproduce

Use Python 3.11+, NumPy, pyproj and Rasterio with GDAL GRIB2 and netCDF
support. Tested with Rasterio 1.5.2 and GDAL 3.12.2. Choose a fresh directory
`$work` outside the checkout. The 90 [historical scenes](../../tools/weather/mojave_events.txt)
use 445 NOAA source references (1,413,517,336 bytes before deduplication).
The five February and March 2023 scans lack the 2 km cloud-height
product. They keep that slot empty. The
additional publication-time test stays outside the viewer. Build the two
shared inputs with the following commands. Add `--offline` after the
first pass to rebuild them from the checked caches. Each output path
must be new.

```sh
python3 -B tools/weather/regional_reports.py "$work/regional-replay.csv" --cache "$work/iem" --replay
python3 -B tools/weather/mojave_observation.py "$work/regional-skies.bin" --cache "$work/raw" --replay
```

To inspect a single time, use the commands below. The last command
samples current conditions once.

```sh
python3 -B tools/weather/test_mojave_observation.py
wx=tools/weather/mojave_observation.py
python3 -B "$wx" "$work/storm.bin" --cache "$work/raw" --at 1707170160
python3 -B "$wx" "$work/clear.bin" --cache "$work/raw" --at 1707774960
python3 -B "$wx" "$work/night.bin" --cache "$work/raw" --at 1798543282 --as-published
python3 -B tools/weather/check_mojave_observation.py "$work/storm.bin" "$work/clear.bin" "$work/night.bin"
python3 -B "$wx" "$work/current.bin" --now
```

`--at` selects observations by UTC epoch seconds, including products
published later. `--as-published` also requires S3 Last-Modified at or before
that instant. This is archive availability, separate from local fetch time.
`--now` uses both cutoffs. No account, device position or polling is needed.
The two radar products expire after 600 s. Among matching satellite scans
ending within 1,200 s, prefer the most complete, then the newest. Never
combine different scan intervals. Empty coverage or invalid files fail closed.

## MWX1

983,172 bytes, little endian. The 128-byte header begins with `MWX1` followed
by 31 u32s. Words 1–8 are size, EPSG 32611, 320000 E, 4032000 N, 384, 320,
1000 m and 8-byte stride. Words 9–15 are request UTC seconds, availability
bits, published mode (0/1), 600, 1200, satellite 18 and zero. Words 16–30
are five observation times (satellite scan end truncated to whole seconds),
five archive times and five valid counts in field order. Unavailable fields
have zero entries. Word 31 is zero. A final u32 CRC32C covers all prior bytes.

At `128 + 8 * (384*y + x)`, sample the nearest native cell to
`(320500 + 1000*x, 4031500 - 1000*y)`. Each site ends with a flags byte.
Bits 0–4 mark usable fields. All-ones values mean missing in each field.
Bits 5–6 hold the central ABI class, clear through cloudy (0–3), usable
only with bit 2. Bit 7 is reserved.

| Bit | Field | Interpretation |
| --- | --- | --- |
| 0 | u16 PrecipRate | hundredths of mm/h, capped at 655.34. Zero is dry |
| 1 | u8 MergedReflectivityQCComposite | 1–254 encode (code − 64) / 2 dBZ, clipped at −31.5 and 95. Zero is a missing return in coverage |
| 2 | u8 ACMC | percent of good 3 by 3 ABI samples probably cloudy or cloudy, requiring a good centre |
| 3 | u16 CODC | hundredths of 640 nm optical depth |
| 4 | u8 ACHA2KMC | cloud-top geopotential height in hundreds of metres above mean sea level |

[MRMS](https://www.nssl.noaa.gov/projects/mrms/operational/tables.php) uses
0.01 degree cells. Rain −1 or −3 and echo −999 are unavailable. Echo −99
becomes code zero and cannot establish dry ground. Radar can miss shallow
rain in mountains. The rate estimates precipitation intensity, without
identifying phase. ABI cells span 2 km at nadir. Source grid coefficients
matter even near cell boundaries. Use cloud tops only for illustrative
solar projection. They give neither cloud base nor shadow position, and
satellite parallax remains.

## Cloud edges in the regional views

The Mojave map, Los Angeles and the drive keep the original containing
cell for the weather readout. The visible cloud layer interpolates
the optical response of the four surrounding MWX1 centres. A missing
neighbour contributes no new measurement. The response tapers on the
cloud side of a confirmed clear cell. The same registration applies
to the estimated sunward shadow. This leaves station observations,
MRMS rates, precipitation type and observation times unchanged.

On the north-up map the sampling points stay fixed in UTM metres while
the camera moves. Compare the western side of Cajon Pass on February 12
at 21:56 UTC with its appearance in the storm a week earlier. The later
scan has no measured rain here, but still shows cloud west of the pass.
Use `mojave.bin` and the two regional archive files. The
[50 m terrain supplement](MOJAVERELIEF.md) is optional.

```sh
./projector --mojave-weather 1707774960000 456287 3796833 25
./projector --mojave-weather 1707774960000 456787 3796833 25
./projector --mojave-weather 1707170160000 456287 3796833 25
./projector --mojave-weather 1707170160000 456787 3796833 25
blood test --engine native --release --guard -k 'Regional cloud' -k 'Regional weather'
```

The 500 m eastward pan moves the same terrain left by 40 output pixels,
exactly eight glyphs. The tests check the two sides of a cell edge,
missing and clear observations and movement across the 150 m scale change.

## Rain at the edge of a shower

| February 5 · Edge of the shower | February 12 · Clear |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,25711500,1511360,3500,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-showers.webp"><img src="../gallery/weather-la-showers.gif" alt="Rain over part of the streets near the edge of an east LA radar cell" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,25711500,1511360,3500,wx"><img src="../gallery/weather-la-showers-clear.webp" alt="The same streets in dry weather one week later" width="100%"></a> |

In the first view the camera sits just inside a dry cell. The wet cell
beside it still gets rain. Compare a week later at the same local hour.

The drive and LA place each visible part of a rain streak or snowflake
over its own 1 km radar cell. Wind and the animation clock stay continuous
across the frame. A station can still take precedence within 2 km.
A missing rate allows local station evidence, including precipitation
type, to fill in. Zero is a measured rate. The surface can stay damp
after the drops stop. These are simulated drops, and the cell edge
cannot establish a shower boundary to metre accuracy.

The following pairs hold observation time fixed by adjusting the drive
departure or moving the LA camera. Use the [drive](DRIVE.md) and
LA surveys with both regional files. At Mountain Pass
on September 3, 2023 at 01:32:20 UTC, the car crosses from 7.2 mm/h into
a dry cell. At Cajon on September 2 at 02:05 UTC the rates are zero and
1.1 mm/h. East of LA on February 5, 2024 at 21:56 UTC they are zero and
4.9 mm/h. GOES-West reports 100% cloud at each of these positions.
Watch the wet part of the view persist as the central reading changes.

The Mountain Pass commands are camera tests. An [I-15 closure near Primm](https://www.ktnv.com/news/flood-watch-stay-updated-as-las-vegas-could-experience-rain-gusty-winds)
that evening complicates a trip from Las Vegas. The test times do not
establish that a car could have made the trip.

```sh
./projector --drive-at 1693701416093 85415950 3500 --weather
./projector --drive-at 1693701416020 85417950 3500 --weather
./projector --drive-at 1693608197750 333128740 3500 --weather
./projector --drive-at 1693608197664 333130740 3500 --weather
./projector --la-weather 1707170160000 25711500 1511360 3500
./projector --la-weather 1707170160000 25712500 1511360 3500
blood test --engine native --release --guard -k 'Regional rain'
```

## Filtering and controls

The four-state [mask](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC01503)
works where the probability layer is fill. Depth and [height](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC01505)
require centre class 2 or 3 and good quality. Old COD quality bytes use
day/night 0/1, newer 16-bit flags use 2/1. Apply [NOAA quantitative limits](https://www.ospo.noaa.gov/operations/goes/product-quality-overview/ps-pvr/goes-18/ABI/Cloud%20Optical%20Depth/Full/GOES-18_ABI_L2_CloudOpticalProperties_Full_ReadMe.pdf#page=1)
of 0.5–50 day and 1–8 night, excluding zenith 65–90 degrees plus a one-degree
margin. An unavailable depth leaves any valid sky class and top intact.

| UTC request | Wet sites | Depth candidates | Quality rejects | Low / high rejects | Kept depths | Kept tops |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024-02-05 21:56:00 | 74,266 | 122,856 | 20,953 | 0 / 39,485 | 62,418 | 122,872 |
| 2024-02-12 21:56:00 | 0 | 7,844 | 5,726 | 0 / 13 | 2,105 | 7,478 |
| 2026-12-29 11:21:22 | 10,355 | 42,376 | 19,382 | 2,298 / 4,801 | 15,895 | 34,978 |

Each has 122,880 usable rain, echo and sky entries. No twilight exclusions.
The repeated daytime maximum 158.489 occurred at 10,374 and 151 sites
respectively. Nighttime saturation at 16 affected 6,575 sites. These totals
include quality rejects. None reached the output. At LA City Hall the storm
gave 3.8 mm/h and an 8.2 km cloud top. The clear control was dry there.

## Check the desktop radar decoder

The [Blood reader](../../src/noaamrms.blood) accepts only the observed
surface precipitation-rate product described above. It checks the gzip
wrapper, time, GRIB sections, geographic extent, sample packing, PNG
checksums, row filters and the inflated size before resampling. The
input cap is 3 MiB and the inflated rows occupy 49,003,500 bytes during
decoding. This reader makes no network requests on its own.

Use `blood test --release --guard -k "NOAA MRMS"` to verify the grid
registration, filters, missing and dry cells and rejection cases. For
a data comparison run the following from the project directory. Supply
a local MRMS file and an independently prepared MWX1 snapshot from the
same precipitation observation. You can append more input pairs.

```sh
tools/weather/check_mrms.sh rate.grib2.gz snapshot.bin
```

The check compares all 122,880 rates per observation. All 90 archived
scans matched 11,059,200 cells, including 2,147,439 with precipitation
and three unknowns. Missing data stays distinct from a measured zero.
Raw products and snapshots stay outside Git.
