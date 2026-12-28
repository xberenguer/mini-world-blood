# Build the Las Vegas terrain and seasonal grids

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-35040,10912"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-charleston-year.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-charleston-year.gif?v=28r2" alt="A year of seasonal color and changing sunlight near Charleston Peak, seen at three-day intervals." width="840"></picture></a>

[Explore Charleston Peak](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-35040,10912) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-charleston-year-view.webp?v=28r2) · Three days per frame · Jan 1, 2026 · 12:00 PM PST

The optional regional camera runs from the Spring Mountains to Lake Mead. Its
[relief](../src/valleyrelief.blood) and [seasonal model](../src/valleyseason.blood)
use two numeric files. The [ordinary city](VALLEY.md) keeps its own detailed
survey. [Main roads](MOUNTAINROADS.md) and [local streets](MOUNTAINSTREETS.md)
have separate preparation steps. No artwork, credentials or saved game state
enter this build.

## Reproduce the registered edition

Use an isolated Python environment from the repository root. The reference
environment used Python 3.12, GDAL 3.12.2 and PROJ 9.8.1 with the package
versions below. Allow roughly 2 GiB of scratch space plus the environment and
2 GiB of available RAM for the relief pass. These are working estimates.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.18.1 pyproj==3.8.0 rasterio==1.5.2 requests==2.34.2
export PROJ_NETWORK=OFF OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B tools/terrain/test_prepare.py
survey=../vegas-terrain
python3 -B tools/terrain/prepare.py fetch "$survey"
python3 -B tools/terrain/prepare.py ridge "$survey"
python3 -B tools/terrain/prepare.py season "$survey"
python3 -B tools/terrain/prepare.py verify "$survey"
```

Choose a new directory outside Git. Only `fetch` needs the network. It reads
public numeric products, keeps the two WorldCover tiles and reduces the other
sources to local arrays. It requests temporary public MODIS links in memory.
A repeated fetch checks and reuses complete files. Add `--only ground`,
`--only sentinel`, `--only night` or `--only modis` to resume a single provider.
Keep the directory private and on a filesystem that supports hard links.

The other commands work offline. `ridge` needs the ground and Sentinel cache.
`season` needs the verified ridge, night and MODIS caches. Each builder checks
the complete output in a temporary file and refuses to replace an existing
target. `verify` checks both finished files independently of the cache.
Neither builder installs files into a running application.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `ridge.bin` | 352,548,900 | `c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2` |
| `season.bin` | 4,149,144 | `0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321` |

The [pins](../tools/terrain/pins.py) identify the December 28, 2026 build.
They cover the WorldCover files, decoded DEM windows, paired Sentinel blocks,
monthly radiance reduction, masked MODIS arrays, intermediate ground and both
outputs. Six MODIS catalog records point to files with different production
timestamps. The actual asset names are pinned separately. Public endpoints
can move, USGS `current` can change and historical observations can disappear.
If a check fails, retain the previous verified cache. A new observation or
numerical revision needs a separately reviewed edition.

## Registration and surface measurements

The [inverse of the city projection](../tools/terrain/registration.py) covers
32,768 × 21,504 source samples from (−18,944, −10,752) to (13,824, 10,752),
with the upper limits excluded for visible ground. Both grids include their
far edge. Rows increase in projected y and columns in projected x. All
records are little-endian, row-major, with no header or trailer.

* **Elevation.** [USGS 3DEP](https://www.usgs.gov/3d-elevation-program)
  one-third arc-second NAD83 tiles n36w115, n36w116, n37w115 and n37w116
  supply the elevation windows. The [builder](../tools/terrain/relief.py)
  rounds to decimetres before bilinear interpolation at cell centres. It
  treats the local NAD83 and WGS84 geographic coordinates as coincident.
  Decimetres are storage precision. Source resolution is roughly 10 m.
* **Land.** The containing 10 m cell of [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221)
  supplies the class. Codes 10, 20, 30, 40, 50, 60, 70, 80, 90, 95 and 100
  map to indices 0–10 in that order. © ESA WorldCover project 2021,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* **Rock and vegetation.** Contains modified Copernicus Sentinel data
  (2024 and 2026). The [paired measurements](../tools/terrain/sentinel.py)
  use [Sentinel-2 C1 Level-2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
  tiles 11SPA, 11SPV, 11SQA and 11SQV. July 3 and August 27, 2024 supply
  10 m red, green and near-infrared values. Keep land in scene classes 4
  and 5 with all three reflectances strictly between 0.01 and 1. Average
  valid red–green normalized contrast, NDVI and visible brightness over
  the available dates. Contrast is a colour cue and cannot identify minerals.
  86,756,686 of 88,137,225 sites had at least one usable observation.
* **Lake Mead.** The December 10 and 15, 2026 scene classifications have
  20 m resolution. Both must agree on water or exposed land. The largest
  connected water body and water within 20 cells of its repeated 10 m grid
  can add water below 410 m in the low basin. Agreed exposure converts old
  water there to bare ground. Other classifications retain the 2021 class.
  This dated proxy cannot establish water depth or a live shoreline.

`ridge.bin` contains 8,195 × 10,755 four-byte records. The stride is four
source columns and two source rows with one extra guard site on each side
for slope estimates. Bits 0–15 hold elevation in decimetres, 16–19 the land
index, 20–24 contrast (zero for missing), 25–28 vegetation and 29–31
brightness. The Blood renderer chooses colour and moving light at runtime.

## Typical seasonal conditions

* **Night.** This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/)
  data produced by the Earth Observation Group, Payne Institute for Public
  Policy, Colorado School of Mines, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use the [raw monthly radiance service](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer)
  for January, June, August, October and December 2025. Take the pixelwise
  median on the 324 × 264 grid, clamp negatives to zero and interpolate
  bilinearly. November was absent from the catalog. Cloud-free counts
  were unavailable. Treat brightness as relative and individual lights as simulated.
* **Vegetation.** NASA [Terra MOD13Q1.061](https://doi.org/10.5067/MODIS/MOD13Q1.061)
  via the [Planetary Computer](https://planetarycomputer.microsoft.com/api/stac/v1/collections/modis-13Q1-061)
  supplies 127 nominal 250 m composites from tile h08v05. There are 23,
  23, 23, 22, 21 and 15 starts in 2020–25 respectively. Missing starts
  are February 18, 2023, August 12 and December 18, 2024, and eight
  consecutive 16-day starts from July 12 through November 1, 2025.
* **Monthly support.** The [reducer](../tools/terrain/climate.py) accepts
  reliability 0 for NDVI, then selects composite midpoints within 24 days
  of the 15th, clipping the last composite at year-end. Take the median by
  start year, then across at least three supported years. Fill remaining
  gaps around the annual cycle. 123,274 of 172,881 nodes support all twelve
  months and 20,875 support none. The renderer uses a fallback for the latter.
* **Red reflectance.** Use June 25 and July 27 of 2020 and 2024, plus
  June 26 and August 29 of 2022. Require three valid observations with
  matching NDVI quality. Red reflectance is a surface-brightness proxy.
* **Snow.** Require two reliability-2 flags and divide by all selected
  composites, including unknowns. Fade the signal from 1,200 to 1,700 m.
  Sparse observations can suppress it. A zero code cannot establish clear
  ground. The seasonal model describes typical detections only.

`season.bin` contains 513 × 337 records at 64-source-sample intervals.
Each 24-byte record begins with uint16 metres plus 512, the same land
index in both nibbles of byte 2 and weight 255 in byte 3. Byte 4 holds
`round(28 × log1p(radiance))` capped at 255. Byte 5 combines supported
month count (low) and red code in steps of 0.04 (high, zero for missing).
Bytes 6–17 encode January through December NDVI from −0.2 in steps of 0.005.
Bytes 18–23 hold paired snow frequencies from 0 to 15, earlier month low.
The renderer interpolates between local Pacific noons on each month's 15th.
