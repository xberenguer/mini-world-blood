# Building gaps beyond the original city

The December 29, 2026 review found **2,689 new outlines** on mapped residential
streets around [the original city M](VALLEYPLAN.md). Many of these blocks
had a street and a high-confidence outline but no height or 2021 built-land
vote. The [previous study](OUTERHOMES.md) required corroboration in those
cases. This survey checks the outline against registered 2024 aerial
observations and the streets, vegetation, water and roofs already on screen.

One optional VLB1 holds **10,906 outlines**. It retains all 8,217
[east-side buildings](EASTBLOCKS.md) in their original tiles, with the
same eight-byte spans and relative order. All additions are outside M.
The 214,334-building VLT1 and the [expanded street survey](MOUNTAINSTREETS.md#residential-subdivisions)
stay unchanged. The new heights follow the existing VLT1 shape and area
model. Outline counts do not establish dwelling counts, use or occupancy.

## Watch the outer neighborhoods

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-6912,-8256"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-north.webp?v=29i"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-north.gif?v=29i" alt="Shadows shorten and windows light up among the curved streets of the northern survey." width="580"></picture></a>

[Northern streets at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-6912,-8256) · December 28, 2026 · Each frame advances 15 minutes. Accept **Load map** to see the outer streets. All three previews below open their exact camera.

| West | South |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-16576,-1600"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-west.webp?v=29i" alt="Roof finishes and small roads beyond the western edge of the original map." width="362"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-3456,6336"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-south.webp?v=29i" alt="The road pattern and roofs south of the earlier survey at noon." width="362"></a> |

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,14080,-4416"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-rim-east.webp?v=29i" alt="The daylit roofs and roads in the eastern expansion." width="490"></a>

[East at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,14080,-4416) · [Install the regional edition](VALLEYWORK.md#download-prepared-data) · [Inside the original city](INNERBLOCKS.md)

## A common grid

Use projected source coordinates. West and east run the full height of
the regional map outside the left and right edges of M. North and south
cover the bands between those two strips. Assign each polygon once by
its center. The labels describe the screen directions in the oblique view.

| Region | Existing VLT1 | First VLB1 | Clear for image review | New | Combined supplementary outlines |
| --- | ---: | ---: | ---: | ---: | ---: |
| West | 18,073 | 0 | 467 | 235 | 235 |
| North | 99,709 | 0 | 2,806 | 1,393 | 1,393 |
| South | 16,447 | 0 | 574 | 333 | 333 |
| East | 80,105 | 16 | 1,352 | 728 | 744 |
| Original M | 0 | 8,201 | 0 | 0 | 8,201 |
| **Total** | **214,334** | **8,217** | **5,199** | **2,689** | **10,906** |

These are exact supplementary counts. The original neighborhood bake
contains further roofs without a per-building directory. The audit counts
overlap with those surfaces separately. Neither a dark roof nor a road in
an unfinished subdivision establishes a missing building.

The optional CSV report covers **all 10,752 tiles**, including zeros. Each
row starts at its signed upper-left source coordinate and spans 256 by 256
samples. To center a 1,280 by 832 source view, use
`2 * sample_left - 1024` and `2 * sample_top - 576` as the camera position,
clamped to the regional limits. A tile can straddle M. Changing a glyph
near a boundary can affect more than one sample.

## What was left out

The [ledger](../tools/terrain/rim_audit.py) charges each omitted outline
to the first test it fails. The same conservation check runs in every
tile and every region. The starting 396,790 are valid single simple rings
from the pinned Overture release, within the size and projection limits
of the outer survey and without the [excluded source classes](../tools/terrain/east_blocks.py).

| First exclusion | Outlines |
| --- | ---: |
| Overlap with VLT1 or first VLB1 polygons | 210,330 |
| Ground sample already covered by a baked building | 171,582 |
| Outside 4 to 90 ground samples | 96 |
| Source confidence below 0.95 | 2,175 |
| Water under the footprint | 34 |
| Existing 2021 built-land or source-height support, outside this study | 132 |
| No residential center or intersects conflicting land use | 2,254 |
| Water, baked roof or vegetation under a raised sample or wall | 860 |
| Raised body overlaps a prior building edition | 1,156 |
| Street core, lane envelope or light pool | 206 |
| Center at least 45 m from local street geometry | 371 |
| Road or curb at the original bake resolution | 1,232 |
| Foliage, local shade or other streetscape marks | 993 |
| Lamp core or reserved land | 170 |
| Image registration unavailable | 1 |
| Obstructed, dark, wet or unresolved image core | 19 |
| Insufficient support on distinct edges | 1,949 |
| Mutual overlap with a stronger addition | 541 |
| **Accepted** | **2,689** |

The [geometric check](../tools/terrain/rim_clearance.py) uses both original
and expanded VLT1 heights and the registered first VLB1. It tests continuous
polygons and every raised sample against the five roadway, traffic and
lighting layers using the [same clearance margins](EASTBLOCKS.md#what-qualifies).
The parking, industrial, school and other land-use exclusions use the
[street survey definitions](../tools/terrain/circuits.py). No access or
vehicle routing rule is inferred.

The [private Blood bake](../tools/terrain/rim_mask.blood.in) replays
86 original sectors with their 128-sample margins and four contributing
subsamples per position. Keep roads, raised structures, water, parking,
curbs, tree crowns and shade clear. A lamp channel of 20 or above also
blocks a body. The weakest ordinary street lamp reaches at least 21
within one sample on each axis. Faint spill alone can fall across a
facade. 700 new outlines touch that spill. The CSV `touch_*` columns
can overlap and show all contacts before applying the foreground vetoes.

The [169 observation windows](../tools/terrain/rim_naip.txt) use 38
locked USDA NAIP rasters from May 16, May 19 and June 1, 2024, totaling
308,754,500 bytes. As in [the first VLB1](EASTBLOCKS.md), only the image
test follows the common local offset. It uses other outlines that intersect
VLT1 or have at least 35% baked roof coverage. All candidate coordinates
stay fixed. The registered edge test passed 3,230 outlines before
removing mutual overlaps. Four 7.74 m displacements passed
179, 164, 144 and 170.
These controls can still meet neighboring roofs and do not measure the
actual error rate.

As a separate check, 1,077 of 1,101 new centers in 12 targeted west,
north and south windows fell inside a valid [USA Structures](https://www.arcgis.com/home/item.html?id=0ec8512ad21e4bb987d7e848d14e7e24)
outline. For 617, at least half the union of both shapes lay in their
intersection. A center match alone leaves uncertainty about the exact
boundary. The check excludes east, uses a nonrandom sample and has no
effect on the generated data. USA Structures credit goes to Oak Ridge
National Laboratory and the FEMA Geospatial Response Office under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Renderer comparisons

The native proof compared both editions at 19 camera positions, using
December 28, 2026 at noon and 21:00 in Las Vegas (Unix milliseconds
`1798488000000` and `1798520400000`). Every one of the 76 frames passed
the printable ASCII check. These views maximize new centers by region on
a 64-pixel camera grid. A changed cell means at least one of its 5 by 7
output pixels changed, including local shadows.

| Region | Camera x, y | New centers | Changed cells at noon | Changed cells at night |
| --- | --- | ---: | ---: | ---: |
| West | -16576, -1600 | 98 | 1,196 | 942 |
| North | -6912, -8256 | 427 | 3,823 | 3,074 |
| South | -3456, 6336 | 147 | 1,402 | 1,162 |
| East | 14080, -4416 | 244 | 2,708 | 2,140 |

The Strip control `0 0` and east control `7226 -3328` remained identical.
At `9216 -3648`, three new centers changed 17 cells at noon and 16 at
night. Across all views every changed cell was within 20 cells of a new
projected body at noon and within two at night, measured on both axes.

## Reproduce

Follow the [east-side preparation](EASTBLOCKS.md#reproduce-outside-the-checkout)
first. Retain its exact inputs, including the original and expanded street
editions, `$work/east-mask.bin` and `$work/naip`. Add osmium 4.4.0 to the
numerical preparation environment. From the checkout, use new output paths
in a separate private directory. The first command checks the observations
or fetches missing files. Everything else runs offline.

```sh
python3 -B -m tools.terrain.rim_source "$work/rim-naip"
python3 -B -m tools.terrain.rim_mask "$work/nevada-latest.osm.pbf" "$work/rim-mask.bin"
OSMIUM_POOL_THREADS=1 PROJ_NETWORK=OFF python3 -B -m tools.terrain.rim_blocks \
  "$city" "$work/nevada-latest.osm.pbf" "$work/Nevada.geojson" "$work/ranges" \
  "$expanded_streets" "$work/east-mask.bin" "$work/naip" "$work/rim-mask.bin" \
  "$work/rim-naip" "$work/outer-blocks.bin" --grid "$work/coverage.csv"
python3 -B -m unittest tools.terrain.test_east tools.terrain.test_rim_blocks
```

The [builder](../tools/terrain/rim_blocks.py) reconstructs and verifies
the earlier editions before checking the extension against the 1 MiB
budget. The combined VLB1 has 61,623 spans, 265,413 ground samples and
374,000 projected samples. Its 536,028 bytes have SHA-256
`b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e` and CRC32C `f8ddebc7`. Keep generated
data, working masks, images and intermediate reports outside Git. Only
the numerical VLB1 is intended for distribution. It contains no
photographs, addresses, names or observation records.

Derived database under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain all [source credits](EASTBLOCKS.md#credits), including Overture Maps
Foundation, Microsoft ML Buildings, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
via Geofabrik, ESA WorldCover 2021 and the underlying terrain surveys.
Image checks use public-domain [USDA NAIP observations](https://www.fpacbc.usda.gov/geospatial-services/customer-services).
