# Building footprints across Greater Los Angeles

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-3200000,-300000,3300"><img src="../gallery/la-neighborhood.webp" alt="Individual houses, apartment courtyards and roofs west of Downtown" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

The two Los Angeles County LAH1 layers add **2,641,552 County building records** around the [three detailed districts](BUILDINGS.md). Both layers share the [basin camera](BASIN.md) and its City Hall origin. The map draws individual measured outlines where they are visible at the current scale. A blank place can be outside the County source, filtered out, too small to show, or genuinely open. The optional [Orange County layer](ORANGEBUILDINGS.md) extends coverage to the southeast.

| Quantity | Core | Outer ring |
| --- | ---: | ---: |
| County candidates after the first filters | 2,131,468 | 615,652 |
| Rejected quantized shapes | 4,212 | 857 |
| Older duplicate records | 1 | 4 |
| No usable height or color | 100,477 | 17 |
| Accepted buildings | 2,026,778 | 614,774 |
| Of these, flat with observed color | 11,716 | 3 |
| Observed RGB565, including flat surfaces | 339,855 | 144,582 |
| Two or more eligible observations | 121,553 | 42,669 |
| Occupied 250 m tiles | 33,593 | 16,530 |
| Tallest accepted mass | 175.2 m | 106.1 m |
| Raw bytes | 65,594,942 | 23,873,988 |
| Gzip bytes | 45,625,745 | 15,114,777 |

The 36,058 more detailed buildings remain in LAB1. These five files contain 2,677,610 buildings. The [expanded repair file](NORTHBUILDINGS.md) retains the [initial 204 repairs](BASINREPAIRS.md), supplies 9,383 more outlines and raises 2,607 previously flat observations. A County outline can include several adjoining structures or a secondary wing. These records carry no occupancy information.

## Sources

The [County and USGS credits](BUILDINGS.md#dated-sources-and-permission) apply. County of Los Angeles, LARIAC, Pictometry and EagleView, [Countywide Building Outlines](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a), 2020, accessed December 28, 2026 Pacific time. The source includes earlier capture years. [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use) apply. The County provides the survey for information without warranty. No endorsement is implied.

The U.S. Geological Survey [3DEP archive](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) supplies public elevation observations from winter 2023–24. The [height inventory](../../tools/terrain/la_basin_peaks.txt) fixes the 225 nodes used for unusual heights. USDA Farm Production and Conservation Business Center, Geospatial Enterprise Operations, [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery), California, May through September 2024, public domain. Forty registered color windows come from the [regional survey](../../tools/la_basin_inputs.txt). See the complete [source credits](SOURCES.md).

The release contains no photography, point clouds, addresses, identifying attributes or parcel data. County feature numbers in the preparation inventories serve only to reproduce ownership and the height checks.

## Reproduce and verify

Use the Python preparation environment from [LAB1](BUILDINGS.md#reproduction) with Pillow. Keep downloaded inputs, temporary geometry and generated files outside the checkout. The regional observation windows and the original three district County pages are shared with existing preparations. A complete retriever run also verifies the other regional inputs. If they are already present, omit the download commands.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_basin
python3 -B tools/terrain/la_sources.py "$districts" --download
python3 -B tools/terrain/la_sources.py "$districts" --echo-park --download
python3 -B tools/terrain/la_sources.py "$districts" --south --download
python3 -B tools/la_basin_sources.py "$regional" --download
python3 -B tools/terrain/la_basin_county.py "$county" --download
python3 -B tools/terrain/la_basin_buildings.py "$county" "$districts" "$regional" "$out"
python3 -B tools/terrain/check_la_basin.py "$out/la-basin-buildings.bin.gz"
python3 -B tools/terrain/check_la_basin.py "$out/la-basin-ring.bin.gz" --ring
python3 -B tools/terrain/check_la_basin_color.py "$out/la-basin-buildings.bin" "$regional"
python3 -B tools/terrain/check_la_basin_color.py "$out/la-basin-ring.bin" "$regional" --ring
```

Use an empty output directory. The [standalone verifier](../../tools/terrain/check_la_basin.py) needs only the Python standard library for raw or gzip files. It checks the complete edition and transport hashes, CRC32C, every ring, tile ownership, footprint extents, peak heights and the core exclusion in the ring. All 29,239,763 vertices fit in the 50,123 occupied tiles with their recorded overhangs. A new conversion from the pinned inputs reproduced all four files byte for byte.

## Coverage and checks

The [retriever](../../tools/terrain/la_basin_county.py) requests the geometry and four fields, `OBJECTID`, `HEIGHT`, `AREA` and `DATE_`. It verifies 824 disjoint ranges against [canonical page digests](../../tools/terrain/la_basin_county.txt). Each page must use EPSG 32611 with no transfer truncation. No network access is needed to prepare an already verified cache.

The [first pass](../../tools/terrain/la_basin_stage.py) starts with 3,115,967 County records labeled Building. It reserves 38,168 records already considered for the original districts, even when deliberately omitted there. It excludes 100,465 below 15 m² and 12,637 with a nonzero height outside 2–400 m. It also excludes 1,175 outlines with an area change over the larger of 3 m² or 13%, one with more than 640 vertices and 216,401 outside the regional extent.

The [second pass](../../tools/terrain/la_basin_buildings.py) checks the exact half-metre rings. It rejects self-intersections, ambiguous courtyards and quantized areas below 13 m². Within each temporary 4 km group, a duplicate must cover at least 95% of the larger shape. The newest survey wins, followed by usable height and feature number. Separate groups can still contain near-duplicates. Neighboring walls can move slightly with coordinate rounding.

The [height audit](../../tools/terrain/la_basin_heights.py) checks heights of at least 120 m, heights of at least 35 m where either box side is below 25 m, and heights of at least 20 m exceeding three times the longer side. One of the original 398 cases failed geometry checks. Of 397 remaining outlines, 272 had support and 125 lost their height. Each needs four nearby classified ground returns outside its bounds and two interior unclassified or building returns between 55% of the reported height and 145% plus 10 m above the median ground elevation. This loose test catches gross errors. It cannot validate every rooftop. Sparse sampling, demolition and sloped streets can all change the result. If the height is absent or withheld, only a supported color permits a flat observation. A flat observation casts no shadow and has no wall.

## Roof colors

An observation needs an entire 8 m square within the measured roof. A height-dependent extra margin reduces displacement on tall buildings. Cells beyond the owning 4 km group, likely vegetation, strong blue, dark shade and near-white clipping are excluded. The upper median per channel produces one RGB565 estimate. One observation receives a lower rendering weight than several. The source represents reflected daylight in the dated aerial survey. These colors cannot identify current roof materials. Unobserved finishes, walls, glazing and window light remain illustrative.

The [independent color check](../../tools/terrain/check_la_basin_color.py) decoded all 484,437 observed records and recovered their exact packed values from 1,844,146 eligible 8 m cells. A second fit held out one in five grid positions by coordinate hash. Only roofs with eligible positions in both groups contribute to this check. It measures variation within the same survey and leaves single-sample roofs untested for that variation.

| Within-roof test | Core | Outer ring |
| --- | ---: | ---: |
| Roofs in both groups | 68,701 | 21,996 |
| Held-out cells | 234,895 | 63,224 |
| Mean absolute error per channel, 0–255 | 10.453 | 10.679 |
| All three channel errors below 30 | 208,390 | 55,676 |

## LAH1 layout

All integers are little-endian. A 64-byte header contains `LAH1` and fifteen 32-bit words for raw size, EPSG code, City Hall easting and northing, west, south, east, north, tile size, columns, rows, coordinate units per metre, record count, occupied tile count and region. The final word is 0 for the outer ring, 1 for the core and 2 for Orange County. The core spans 352000–416000 E and 3744000–3792000 N. The outer directory spans 320000–448000 E and 3712000–3808000 N with all core cells empty.

* Each tile is 16 bytes. The absolute byte offset is 32-bit. Count and peak height in decimetres are 16-bit. Four signed 16-bit bounds give west, south, east and north in half metres from the southwest tile corner. Order is west to east in rows starting at the south. The bounding-box midpoint owns the whole outline.
* Each record starts with a one-byte ceiling of the largest physical dimension in metres capped at 255 and a one-byte vertex count. The next word stores height in decimetres in bits 0–11. Bit 14 marks a single color sample and bit 15 selects wide coordinates. Two signed 16-bit offsets locate the southwest box corner. A 16-bit RGB565 value follows. Zero means no measurement.
* A zero vertex count introduces a 16-bit ring count followed by a 16-bit length for each ring. All vertex pairs are unsigned, relative to the box corner and in half metres. Each component occupies one byte, or two for a wide record. Closing edges are implicit. The records in each tile are sorted by decreasing size, then by ascending County feature number.

The [shared Blood reader](../../src/labasinbuildings.blood) inverts the screen rectangle, accounts for overhangs and off-screen casters, then checks tile and individual projected bounds. Below zoom 0.012 the regional blocks disappear. Within a visible tile the scan stops once the size rank falls below the smaller of 255 or the ceiling of 3.2 divided by zoom. Both broad and detailed layers use one ground shadow pass and one depth field.

The native proof checked 19 cameras with 121,856 printable cells in each. The local cameras at (80, 28) zoom 6, (−1600, 2200) zoom 5 and (−4160, −4310) zoom 9 preserved the existing district frames exactly, including shadows. At (−3200, −300) zoom 10 the new layer supplied 516,379 covered working samples. The southern join at (0, −24814) zoom 1.6 exercised buildings from both regional files.
