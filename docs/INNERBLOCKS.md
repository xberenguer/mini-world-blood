# Restoring streets with missing houses

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.gif?v=29g1" alt="The light changes over the homes and long avenue at Bossa Nova Drive in Summerlin." width="580"></picture></a>

[Bossa Nova Drive at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368) · December 28, 2026 · The clip follows the same block from 6 a.m. to midnight in 15-minute steps. Select a picture to open its camera. The original city can show every example here without downloading the mountains.

| Living Rose Street | Hope Valley Street |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,7122,3160"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-rose.webp?v=29g1" alt="A daylight crop of the houses off Living Rose Street." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,1250,4736"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-hope.webp?v=29g1" alt="Small roofs fill the streets near Hope Valley and Anticline." width="362"></a> |

| Florrie Avenue | Elm Drive |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,4738,-3128"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-florrie.webp?v=29g1" alt="New roof outlines along the northern streets near Florrie Avenue." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,2530,-3328"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-elm.webp?v=29g1" alt="The junctions and nearby buildings in the Elm Drive neighborhood." width="362"></a> |

| Palace Monaco Avenue after dark | Eastern survey at noon |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798434115000,-5294,2632"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-monaco.webp?v=29g1" alt="Warm and unlit windows on side streets near Palace Monaco Avenue." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-east.webp?v=29g1" alt="East side streets and roofs at the former travel limit." width="362"></a> |

## What changed

This page records the first VIB1. The [second survey](INNERGAPS.md)
retains all its buildings and adds 1,921 more.

The December 29, 2026 UTC survey adds **33,078 building outlines** along
residential streets in the [original map](VALLEYPLAN.md). It retains all
8,201 [east-side outlines](EASTBLOCKS.md) with their exact geometry and
[measured colors](ROOFCOLORS.md). In total, 35,628 of 41,279 roofs
have measured daylight colors. The other 5,651 keep the illustrative
finish. The original Strip illustration and its wings remain clear.

## What was missing

Most original sheets used buildings from the OpenStreetMap extract.
The [earlier supplemental bake](NEVADAROOFS.md) admitted 4,258 Microsoft
outlines on the lower band and its west join. The [outer building
survey](OUTERHOMES.md) deliberately stops at M. Of 173,939 qualifying
OpenStreetMap reference rings, only 107 have four or more ground samples
and open solar coverage over their entire base. Many other buildings
visible in the dated observations had empty ground on the same map.

| Sheet | Open Microsoft bases | Eligible for image review | New | New with color |
| --- | ---: | ---: | ---: | ---: |
| Summerlin | 31,400 | 18,322 | 12,516 | 11,286 |
| West | 29,254 | 16,282 | 10,828 | 9,446 |
| North | 8,818 | 3,835 | 2,788 | 2,086 |
| Northwest | 420 | 73 | 57 | 49 |
| South | 2,293 | 777 | 473 | 389 |
| Lower valley | 21,381 | 9,430 | 5,685 | 4,836 |
| East | 18,830 | 2,233 | 731 | 700 |
| Total | 112,396 | 50,952 | 33,078 | 28,792 |

The open-base count requires confidence of at least 0.90, at least four
ground samples and exposed ground at every one. It includes the 8,201
retained buildings. Centers determine the sheet. The eligibility test
checks **whole buildings**. The counts describe surveyed outlines.
They cannot establish use, occupancy, street access, a completion
percentage for the city or changes since the observations.

For a daylight comparison use `1798412115000` and the indicated camera.
The counts cover the entire 1280 × 832 source view and the central
290 × 252 samples respectively. A view can cross a sheet boundary.

| Camera | Location | New centers in view | New centers in middle |
| --- | --- | ---: | ---: |
| `1250 4736` | Hope Valley | 1,009 | 310 |
| `7122 3160` | Living Rose | 3,222 | 408 |
| `-11518 -1368` | Summerlin | 1,978 | 358 |
| `-5294 2632` | West | 1,067 | 311 |
| `-1928 642` | Northwest | 57 | 54 |
| `2530 -3328` | Elm | 908 | 138 |
| `4738 -3128` | Florrie | 1,190 | 210 |
| `6880 1318` | East | 170 | 19 |
| `7226 1408` | East edge | 196 | 15 |

An independent check of every projected sample square, including raised
roofs and walls, found no intersections with the mapped polygons of
[Desert Breeze Park](https://www.openstreetmap.org/way/27500457),
[Las Vegas Golf Club](https://www.openstreetmap.org/way/80341618),
[Las Vegas Station](https://www.openstreetmap.org/way/1275885700),
[Memory Gardens](https://www.openstreetmap.org/way/676051725) or
[Palo Verde High School](https://www.openstreetmap.org/way/1409643122).

## How the survey selects a building

* [Seven-plate foreground replay](../tools/terrain/inner_mask.blood.in)
  uses the original Blood survey crops, lane and airport preparation,
  landscaping, lighting and projected northern structures. The private
  mask contains no colors. Keep all four supersamples clear of roads,
  sidewalks, structures, water, plants and their shade, lamp cores and
  protected land. Faint spill alone can reach a facade.
* [Whole-body checks](../tools/terrain/inner_clearance.py) require clear
  SUN1 or western solar bits at every ground, wall and roof position.
  Veto positive-area overlap with earlier or reference outlines and any
  shared projected body sample. Protect both survey street layers, traffic
  lane envelopes and lamp pools with the same 0.25 m reserve as VLB1.
  Protect the complete 1479 × 832 illustration, including both margins.
* Require one simple Microsoft ML Buildings outline in the pinned
  [Overture Buildings 2026-12-16.0 ranges](../tools/terrain/outer_buildings.txt),
  confidence at least 0.90, four ground samples, a mapped residential
  center and a local street within 60 m. Reject conflicting mapped uses
  including schools, parks, golf courses, cemeteries and construction.
  Require at least 25% built land in WorldCover 2021 or confidence of 0.95.
  Only observed outlines contribute geometry.
* [Independent image registration](../tools/terrain/inner_edges.py) uses
  214 locked RGB and near-infrared windows from 22 USDA NAIP
  rasters dated May 16 and June 1, 2024. Sample at 0.9 m in
  EPSG:32611 from 0.6 m originals.
  Each half of a window uses the other half's outlines for alignment,
  requiring offsets to agree within one pixel per axis. Only the test
  follows the offset. Use the first aligned window. Reject contradictory
  colors across windows with more than 24 levels of channel difference.
* Check unobstructed cores and the [three-wall edge test](EASTBLOCKS.md#what-qualifies)
  against four displacements of about 7.7 m. The additional color test
  requires confidence of 0.95, a supplied height and a built vote together.
  Require two wall runs, at least 30% on-edge support and at least 20%
  stronger contrast than the median displacement. At least 35% of boundary
  samples must support the interior color across multiple sides. No displaced
  test may also yield a valid roof color.

Among 49,814 aligned outlines, 35,540 passed the wall test at the original
position. The four displaced controls yielded 1,182, 798, 1,134 and 1,097 matches.
The stricter color check supported another 4,400 at the source and
8, 3, 5 and 3 at the four displaced positions. The control counts
measure sensitivity to displacement. They do not measure occupancy.

Of 50,952 candidates, 1,138 lacked a complete observation. The remaining
outlines all had a registered window. The first failed check excluded 529
with obscured cores, 9,345 without sufficient edge evidence and 6,862
overlapping a selected building. The builder prints the full reconciliation
for every sheet. The data supplies heights for 29,401 of the new outlines.
Some heights are estimates. The remaining outlines use the previous area
and style model.

## Numerical verification

The raw VIB1 is 1,851,652 bytes, SHA-256
`a1f275092d81eeba4eaebae8394063639a2d0042b56cfaab8c1658aa6d467e84` and CRC32C `420e687c`.
VIB1 keeps the little-endian VLB1 layout with a 32-byte header, 10,753
section offsets and eight-byte spans. The low two style bits
keep the original roof style. Bits 2 and 3 are zero. Bits 4 through 7
hold one VRC1 code per building, repeated across all its spans. All 47,353
prior east spans retain their exact source geometry and VRC1 codes.
The 196,754 spans with a nonzero code share the daylight palette.

The pack contains 226,076 spans, 947,149 ground samples and 1,354,653 unique
positions including walls and raised roofs. The sixteen buildings beyond
the east edge in the first VLB1 remain in that layer.
The [seam check](../tools/terrain/inner_shadow.blood.in)
sampled June 21 and December 28, 2026 every 15 minutes. Rays from those
exterior buildings entered M at 24 of 192 times, reaching 35 samples at
most. At `1798471800000`, 95 receivers were open and four were already
covered by the retained roofs.

## Install the original city supplement

The [numeric release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-rim-buildings-20261229) packages the 41,279 outlines, their daylight finishes and compact lighting data in `city-homes.bin.gz`. Run the following command beside the repository with an existing prepared city outside Git. It installs only the 1.34 MB download and refuses to replace an existing file.

```sh
python3 -B tools/terrain/stage.py city ../prepared-city
```

Add `--pavement` for [street colors](PAVEMENT.md) and `--ground` for [yards and open ground](GROUND.md). For the regional atlas as well, use the [full installation](VALLEYWORK.md#download-prepared-data). A missing or mismatched file leaves the earlier city available. Each installed survey must match the registered elevation or map checksums before it receives any new roofs. The worker checks the decoded SHA-256. Both hosts check the header, CRC32C, tile order, building heights and projected bounds in Blood.

### Light at the map edge

`city-homes.bin` starts with the VIB1 data above. Its next 13,552 bytes are a 176 × 77 window of the seasonal night field. The same bilinear interpolation as the full map gives each span its ambient light. The last 202,068 bytes are VSC1, a shadow-only directory of 19,878 exterior spans within 48 samples of an edge. These spans include widths and heights and never draw buildings. They let the small map receive shadows before the mountain download. In the opposite direction, the full renderer reads the city spans directly at the boundary. A single depth comparison keeps the strongest cast and protects existing surfaces.

The combined file is 2,067,272 bytes with SHA-256
`8bfa438d8f7fad137f4bff9e7abeb464730527f14127ed5d2566beb7ff5eee00`
and CRC32C `9d5fd928`. The shared 30-section cache holds up to 7.5 MiB of paint and shadow values. Panning reuses sections for the current minute and cloud cover. Returning to the Strip keeps its own lighting and illustration intact.

## Reproduce

Keep the [east inputs](EASTBLOCKS.md#reproduce-outside-the-checkout)
outside Git. Use the original plates pinned in
[inner_mask.py](../tools/terrain/inner_mask.py), the [district supplement](NEVADAROOFS.md),
the [VLB1 expansion](RIMBLOCKS.md) and matching [VRC1](ROOFCOLORS.md).
`east-v1.bin` is the original 422,276-byte VLB1 used in the optional
seam test. `mountain-infill.bin` is the 536,028-byte second edition.
The first two commands verify or fetch the Overture ranges and 796,774,614
bytes of [registered observations](../tools/terrain/inner_naip.txt).
A changed response requires a fresh review. The remaining commands run
offline with Blood on PATH, Python 3.12, NumPy, Shapely, PyArrow, pyproj,
Pillow and osmium. Use fresh output paths.

```sh
python3 -B -m tools.terrain.outer_source "$work/ranges"
python3 -B -m tools.terrain.inner_source "$work/original-naip"
python3 -B -m tools.terrain.inner_mask "$work/nevada-latest.osm.pbf" "$work/nevada-roofs.bin" \
  "$work/original.mask" --seam "$city/sun.bin" "$work/east-v1.bin"
OSMIUM_POOL_THREADS=1 PROJ_NETWORK=OFF python3 -B -m tools.terrain.inner_blocks \
  "$city" "$work/nevada-latest.osm.pbf" "$work/ranges" "$expanded_streets" \
  "$work/mountain-infill.bin" "$work/roof-colors.bin" "$work/original.mask" "$work/original-naip" \
  "$work/original-blocks.bin" --report "$work/original-counts.csv"
python3 -B -m tools.terrain.check_inner_blocks "$work/original-blocks.bin" \
  --prior "$work/mountain-infill.bin" "$work/roof-colors.bin" --ground "$city" "$work/original.mask"
python3 -B tools/terrain/inner_lights.py "$work/original-blocks.bin" "$city/season.bin" \
  "$work/city-homes.bin" --lots "$city/lots.bin" --infill "$work/mountain-infill.bin"
python3 -B -m unittest tools.terrain.test_inner_blocks
```

The [portable checker](../tools/terrain/check_inner_blocks.py) uses the Python
standard library. The [packaging step](../tools/terrain/inner_lights.py)
combines the verified raw file with a compact night field and the exterior
geometry needed to cast shadows from within 48 samples of the boundary.
The exterior records in `city-homes.bin` supply shadows only.
Keep observations, masks, generated
maps and local survey records out of Git.

## Credits

The derived database uses [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
[Overture Maps Foundation](https://docs.overturemaps.org/attribution/),
Microsoft Global ML Building Footprints and © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright) via
[Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html).
Retain the [earlier survey credits](EASTBLOCKS.md#credits).
[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer),
Farm Production and Conservation, Business Center, Geospatial Enterprise
Operations, [public domain](https://www.fpacbc.usda.gov/geospatial-services/customer-services).
Built-land classification adapted from [Zanaga et al., ESA WorldCover
10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://esa-worldcover.org/en/data-access).
© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
data (2021) processed by ESA WorldCover consortium.
