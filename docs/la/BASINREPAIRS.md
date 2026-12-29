# Recovering lost Los Angeles building outlines

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798390800000,-23142800,-4138100,3550"><img src="../gallery/la-santa.webp" alt="Roads and surveyed low roofs on the west side of Los Angeles" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

The initial `la-basin-repairs.bin` is the reproducible first step for the [expanded northern edition](NORTHBUILDINGS.md). This step adds **204 surveyed buildings** whose narrow openings or corners failed the original half-metre conversion. It preserves all 104 courtyards across 42 buildings. Together the source outlines cover 426,355 m². The [three district files](BUILDINGS.md), [two Los Angeles regional files](BASINBUILDINGS.md) and [Orange County file](ORANGEBUILDINGS.md) keep their original geometry, hashes and preparation commands. The [LAX terminal](../../tools/terrain/LAX.md#terminal-complex-and-courtyards) has its own measured tiers and is excluded here.

## Sources and coverage

The [Los Angeles County source terms](BUILDINGS.md#dated-sources-and-permission), [regional survey credits](SOURCES.md) and [regional street credits](../../tools/terrain/LA_REGIONAL_ROADS.md) apply. The shape source is County of Los Angeles, LARIAC, Pictometry and EagleView, [Countywide Building Outlines 2020](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a). The 204 outlines carry years 1992 (3), 2008 (107), 2014 (23), 2017 (38) and 2020 (33). Color estimates use USDA Farm Production and Conservation Business Center, Geospatial Enterprise Operations, [NAIP California](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery), May through September 2024, public domain. The street check uses the registered [LRS1](../../tools/terrain/LA_REGIONAL_ROADS.md) derived from U.S. Census Bureau TIGER/Line 2026 and Caltrans Public Road Functional Classification.

The original [LAH1 preparation](BASINBUILDINGS.md) rejected 5,069 quantized records in the geometry check. The review prioritized large roofs, taller buildings and sites within 5 km of City Hall. Among 2,132 candidates examined more closely, 755 had a geometry passing the position and shape limits. Of these, 481 offered a plan clear of existing buildings and 477 remained after screening for through streets. The [204 reviewed keys](../../tools/terrain/la_basin_repairs.txt) also had at least two suitable complete 8 m color samples. Public source identifiers stay in the preparation inventory. The distributed file contains no source IDs, addresses, individual attributes or imagery.

Aerial observations can include shadows or differences since the County survey. The color test establishes registration and usable observations. It cannot confirm present occupancy, use, material or continued existence. Coverage remains incomplete. One height applies to an entire footprint including joined wings. The five outlines lacking accepted heights appear as flat surfaces.

## Reproduction and independent checks

Use the [building preparation environment](BUILDINGS.md#reproduction) plus Pillow. The *county* directory holds the pinned LAH1 County pages, and *regional* contains the [verified NAIP windows](../../tools/la_basin_inputs.txt). The *atlas* directory contains raw `la-buildings.bin`, `la-echo-buildings.bin`, `la-south-buildings.bin`, `la-basin-buildings.bin`, `la-basin-ring.bin`, `la-orange-buildings.bin` and `la-regional-roads.bin`. Use a new output directory outside this checkout. These checks run offline.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_basin tools.terrain.test_la_orange tools.terrain.test_la_repairs
python3 -B tools/terrain/la_basin_repairs.py "$county" "$regional" "$atlas" "$out"
python3 -B tools/terrain/check_la_basin.py "$out/la-basin-repairs.bin.gz" --repairs
python3 -B tools/terrain/check_la_repairs.py "$out/la-basin-repairs.bin" "$county" "$atlas"
python3 -B tools/terrain/check_la_basin_color.py "$out/la-basin-repairs.bin" "$regional" --repairs
```

The [packer](../../tools/terrain/la_basin_repairs.py) first verifies that the original LAH1 quantization really failed. It reads full-precision rings from the pinned pages, tries topology-preserving half-metre rounding, and tries moving rounding thresholds by 0.125 m on either axis. Other alternatives simplify the source at tolerances from 0.15 to 0.75 m before snapping to the same fixed lattice. The smallest symmetric area difference wins among acceptable plans. Direct rounding recovered 38, alternate thresholds recovered 104 and simplification recovered 62.

All compatible shapes must keep the original number of exterior parts and voids. Every courtyard must overlap its corresponding source court by more than 75% of the larger area. The [geometry checker](../../tools/terrain/check_la_repairs.py) decodes the finished file and independently matches each body to a unique measured centroid. It checks the original height and compares all courtyard pairs again. The sampled boundary check uses symmetric Hausdorff distance with each edge split into four segments.

| Test | Limit | Worst measured |
| --- | ---: | ---: |
| Centroid displacement | 0.4 m | 0.381 m |
| Sampled boundary distance | 0.95 m | 0.946 m |
| Symmetric difference divided by source area | 3% | 2.984% |
| Minimum courtyard overlap | >75% | 76.108% |

All 204 outlines are disjoint from one another and from the three earlier LAH1 layers and every tier of LAB1. A one-metre buffer reserves the LAX terminal. More than 2 m of mapped centreline in a 1 m interior inset disqualifies the plan. Small discrepancies near a curb are possible at the regional street resolution.

The [color audit](../../tools/terrain/check_la_basin_color.py) recovered every RGB565 value from 2,606 eligible cells. A separate fit withheld one in five positions by coordinate hash. Of the 122 roofs with observations in both groups, the 489 held-out observations had a mean absolute channel error of 11.439 on the 0–255 scale. All three channels differed by less than 30 on 430 cells.

## LAP1 layout and display

The header uses the [LAH1 word order](BASINBUILDINGS.md#lah1-layout) with magic `LAP1`, region 3 and the complete 512 × 384 tile grid. The directory holds only the 203 active tiles, in strictly increasing order. Each entry contains the 32-bit little-endian index `row * 512 + column` followed by the usual 16-byte LAH1 tile entry. Body records retain the LAH1 layout. The pack has 308 rings, 10,321 vertices, 199 raised and 5 flat outlines. The highest measured building is 56 m. The raw file is 30,276 bytes, CRC32C `d355646f`. The gzip file is 25,183 bytes. The [standalone verifier](../../tools/terrain/check_la_basin.py) pins both SHA-256 values.

Validate with `la_basin_repair_valid`. Submit the optional data to the existing `la_basin_building_shadows` before lighting and `la_basin_buildings` during the roof pass. Every submission shares the same depth buffer and projected size threshold as LAH1.

The native comparison ran 13 cameras with and without LAP1 using the same regional roads, ground, depth, terminal and shadow passes. Every frame passed the 5×7 printable-cell check. The City Hall, Orange County and zoom 0.010 control hashes were unchanged. Below are changes in occupied depth samples out of 1,064,960 at Unix times 1798488000000 and 1798516800000 ms.

| East from City Hall | North | Zoom | Added samples, day and night |
| ---: | ---: | ---: | ---: |
| −23,142.8 | −4,138.1 | 3.40 | 50,912 |
| 2,440.6 | 3,041.3 | 5.25 | 17,223 |
| −3,176.2 | 167.0 | 6.75 | 13,954 |
