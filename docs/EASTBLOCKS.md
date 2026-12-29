# East-side building survey

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798466400000,7236,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-east-blocks.webp?v=29e1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-east-blocks.gif?v=29e1" alt="A Las Vegas block from dawn to the following morning. The low sun casts long shadows across adjoining streets and lights go out at different hours." width="750"></picture></a>

[Start at dawn](https://xberenguer.github.io/mini-world-blood/#view=1798466400000,7236,1408) · [Noon in the full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-east-blocks-view.webp?v=29e1) · [Visit at 9 PM](https://xberenguer.github.io/mini-world-blood/#view=1798520400000,7236,1408) · 15 minutes per frame · December 28, 2026

Select **Load map** when the full valley prompt opens. To compare the
two building surveys on the same street, open [the former eastern
limit at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,7226,1408)
in a fresh tab. Select **Full map**, then **Load map**. The map
keeps the camera in place while the clock runs.

The dawn and evening links open farther along the street. The camera is
five ground samples east of the old travel limit. Follow the curved road
right of center. The houses stay put, the long winter shadows move, and
the simulated windows light up at different times. The first edition used illustrative roof colors and window schedules.
[Measured finishes](ROOFCOLORS.md) now cover part of the neighborhood. Gaps can still mean missing evidence.

## Where the new roofs are

The original city’s east sheet contains mapped OpenStreetMap buildings.
The [older Nevada supplement](NEVADAROOFS.md) covers other districts and
the [outer survey](OUTERHOMES.md) stops at the boundary of [M](VALLEYPLAN.md).
VLB1 adds **8,217 building outlines** to the east sheet and adjoining ground.
A street alone never creates a building.

| Area or measurement | Count |
| --- | ---: |
| Inside M | 8,201 |
| Immediately east of M | 16 |
| Supplied height, sometimes estimated from imagery | 7,627 |
| Height inferred from footprint shape and area | 590 |
| Added without a 2021 built-land vote | 178 |
| Ground samples | 205,203 |
| Distinct samples including walls and raised roofs | 286,958 |

The camera at `9216 -3648` includes 194 new footprint centers. For denser
blocks try `7226 -3328` or `7226 1408`. Compare local noon and night on
December 28, 2026 with `1798488000000` and `1798520400000` UTC milliseconds.
Building use, occupancy and condition cannot be established from an outline.
The date of a data release can be much later than the observation.

## What qualifies

* The [builder](../tools/terrain/east_blocks.py) reproduces both VLT1
  editions before selecting additional rings from Overture Buildings
  `2026-12-16.0`. The OpenStreetMap rings serve as references and obstacles.
  The new Microsoft ML outlines need confidence of at least 0.90 and at
  least four ground samples. At least a quarter must fall on 2021 built
  land unless confidence reaches 0.95. Both paths require a second check
  against a dated image. Ignore parts, underground structures, elevated
  bases, open shelters, construction and other unsuitable classes.
* A temporary [Blood entry](../tools/terrain/east_mask.blood.in) reuses
  the original survey cut, block and streetscape functions. In M, require
  open SUN1 ground and no exclusion from any of the four supersamples.
  Protect streets, curbs, structures, water, vegetation and its shade,
  parks, parking and lamp cores. Outside M, protect existing roofs, trees,
  water and ambiguous glow. Reserve the raised extents of both VLT1 editions.
* The [clearance check](../tools/terrain/east_clearance.py) tests continuous
  polygons and every projected foot, wall and roof sample against the main
  roads, expanded streets, traffic corridors and lamp pools. Reserve 0.25 m
  beyond each envelope. Allow the largest through-lane offset on each
  complete route plus 3 m and the full 13 m or 30 m light radius.
  Reject a whole outline on conflict. Of 30,052 resolved outlines, 12,178
  clear the existing map.
* [Edge evidence](../tools/terrain/east_edges.py) uses RGB and near-infrared
  observations from May 16, 2024. Estimate a common offset for each window
  using **other** outlines. Only the image test follows the offset. Keep all
  map coordinates fixed. Of 42 windows, 41 aligned with sufficient support,
  covering 12,118 candidates. Of these, 11,954 passed the interior checks
  for vegetation, water, shade and missing data.
* Require sustained contrast on at least three edges in different directions.
  Compare the source alignment with four placements each displaced by 7.74 m.
  Before resolving mutual overlaps, 9,139 passed at the source and 444, 261,
  474 and 445 passed at the displaced positions. These are diagnostic controls.
  Adjacent roofs, pavement and trees can also produce strong edges.
* Resolve overlaps by preferring supplied heights, then stronger edge
  continuity, then stable input order. Reject area overlap and shared raised
  samples. Recheck every retained outline and sample. No intersections with
  the five decoded road, traffic and lamp layers remained.

VLB1 shares the [VLT1 directory and eight-byte span format](OUTERHOMES.md#install-or-reproduce)
with different magic. The 47,404 spans start in 83 tiles. In signed source
coordinates, M spans have `x >= 3359` and `x + width <= 4891`.
The neighboring extension has `x >= 4895` with all samples below x = 5632.
Both use `-1650 <= y < 1534` at ground level and
`y - (height + 1) // 3 >= -1664` for raised roofs.

The [offline shade test](../tools/terrain/east_shadow.blood.in) exercises
the Blood drawing and shadow functions at four times on each of June 21 and
December 28, 2026. All eight passes find 286,958 body samples and no blocked
M body samples. Both midnights give zero solar shadow. The winter 4 pm pass
finds 6,307 shadow samples on closed SUN1 receivers. The renderer preserves those
receivers even when the casting building is clear.

## Install the buildings

The [current full installation](VALLEYWORK.md#download-prepared-data) retains
all 8,217 eastern buildings and adds the [outer districts](RIMBLOCKS.md).
The [small city edition](INNERBLOCKS.md#install-the-original-city-supplement)
includes the 8,201 on the original sheets.

The [first release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-east-buildings-20261229)
remains available to reproduce this study. Its `mountain-infill.bin.gz` is
256,522 bytes. The native loader recognizes either checksum. Use the
first edition as the input for the historical reconstruction below.

To reproduce the earlier ten-file installation, keep the original
`mountain-infill.bin.gz` in the archive directory under
`mountain-infill-1c12935caaad23dff412d47237c35677d8d647aa3b22ddb606ab3ba84457e10c/`.
Use that release's installer and matching expanded streets and footprints.
The current installer expects the later survey under its own digest.

The [shared renderer](../src/valleyinfill.blood) shades only eligible
ground. Overlapping shadows use the stronger obstruction. The eastern
cache holds up to 30 sections and allocates 7.5 MiB on first use. The
browser reserves an extra 9 MiB only for a compatible edition. If the
reservation or file check fails it keeps the other layers. No original
map, aerial image or artwork is part of this archive.

## Reproduce outside the checkout

Run from the repository root. Use Blood on the path or pass `--blood` to
both mask commands. Tested with Python 3.12, NumPy 2.3.5, Shapely 2.1.2 and
2.2.0, PyArrow 27.0.0, pyproj 3.8.0 and Pillow 13.0.0.

1. In a private external directory `$work`, prepare the [Nevada GeoJSON](NEVADAROOFS.md)
   and [December 26, 2026 PBF](https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf).
   The PBF is 124,670,407 bytes with SHA-256
   `9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25`.
2. Use a separate `$city` with the [five original terrain and street files](OUTERHOMES.md#install-or-reproduce),
   including the 1,665,044-byte streets file, and the expanded 9,160,756-byte
   `lots.bin`. Include matching `valley.bin`, `sun.bin`, `mountain-traffic.bin`,
   `mountain-lamps.bin` and `mountain-details.bin`. Point `$expanded_streets`
   at the separate [2,567,228-byte VST1](MOUNTAINSTREETS.md#residential-subdivisions).
3. The first two commands acquire or verify the pinned Overture ranges and
   [NAIP windows](../tools/terrain/east_naip.txt). The latter comprise
   178,576,743 bytes from six locked USDA rasters at 0.6 m native resolution,
   sampled bilinearly at 0.9 m in EPSG:32611. Keep the exact bytes locally
   if available. A rotated archive or changed service response requires
   revalidation. The remaining commands run offline and require fresh
   output paths.

```sh
python3 -B -m tools.terrain.outer_source "$work/ranges"
python3 -B -m tools.terrain.east_naip "$work/naip"
python3 -B -m tools.terrain.east_mask "$work/nevada-latest.osm.pbf" "$work/east-mask.bin"
python3 -B -m tools.terrain.east_blocks "$city" "$work/Nevada.geojson" "$work/ranges" \
  "$expanded_streets" "$work/east-mask.bin" "$work/naip" "$work/blocks.bin"
python3 -B -m tools.terrain.east_mask "$work/nevada-latest.osm.pbf" "$work/recheck.bin" \
  --check "$city/sun.bin" "$work/blocks.bin"
python3 -B -m unittest tools.terrain.test_east
```

The builder checks both input editions and the final **422,276-byte**
VLB1 with SHA-256 `1c12935caaad23dff412d47237c35677d8d647aa3b22ddb606ab3ba84457e10c`
and the Blood proof checks CRC32C `802682d7`. Keep the images, scratch
masks and generated map files outside Git. Only the numerical VLB1 is a
distribution candidate. It carries no photographs, addresses or names.

## Credits

Derived database under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Building geometry from the [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)
with Microsoft ML Buildings and © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Existing geometry and exclusion data from [Microsoft US Building Footprints](https://github.com/microsoft/USBuildingFootprints),
OpenStreetMap via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html)
and the [underlying terrain surveys](TERRAIN-BUILD.md). Land cover adapted
from [ESA WorldCover 2021](https://esa-worldcover.org/en/data-access),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Image evidence from the [USDA NAIP ImageServer](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer),
[USDA Farm Production and Conservation](https://www.fpacbc.usda.gov/geospatial-services/customer-services),
public domain.
