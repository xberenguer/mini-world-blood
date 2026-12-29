# Orange County building outlines

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,34280000,-35176000,2850"><img src="../gallery/la-orange.webp" alt="Varying roof shapes on a surveyed Orange County block" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

The optional `la-orange-buildings.bin` layer extends the [regional buildings](BASINBUILDINGS.md) into western Orange County. It uses the same City Hall origin and camera. A separate directory covers 392000–448000 E and 3712000–3760000 N in WGS84 / UTM zone 11N. Only entire outlines inside both the regional map and the Census Orange County boundary can appear. This rectangle cuts through the county, especially in the east and south. Other gaps include rejected measurements, changes since the surveys, and small buildings below the projected size threshold.

## Sources and dates

* Orange County Public Works, [Building Footprints](https://www.ocgis.com/arcpub/rest/services/Map_Layers/Building_Footprints/FeatureServer/0), [CC0 item and metadata](https://www.arcgis.com/sharing/rest/content/items/8db4b58e6bbf4f6cac676f477348be48?f=json), accessed December 29, 2026 Pacific time. Heights are based on 2011 USGS lidar. The service does not give a single reliable construction or capture date for every footprint.
* U.S. Geological Survey, [2011 Orange County lidar](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_OrangeCo_2011/ept.json), [survey report](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/4793/supplemental/ca2011_usgs_orange_m4793_surveyreport.pdf#page=4). The 270 public point-cloud nodes check the published heights against returns from the same survey period. They cannot detect later demolition or reconstruction.
* U.S. Census Bureau, [TIGERweb State and County](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1), 2026 boundary of GEOID 06059. The [regional street credits](../../tools/terrain/LA_REGIONAL_ROADS.md) apply to the crossing check with U.S. Census Bureau TIGER/Line 2026 and Caltrans functional classification.
* [Regional observations](BASIN.md) from ESA WorldCover 2021 v200 and USDA National Agriculture Imagery Program California, May–September 2024. See the [source credits](SOURCES.md). Reflected RGB in aerial photographs is a daylight estimate. Building color, lighting and visibility can vary with time.

The public numeric file carries half-metre outline coordinates, whole decimetres above the ground, RGB565 when supported, and rendering flags. It contains no point clouds, photographic pixels, street addresses, names, parcels, occupancy or source IDs. The preparation inventories use public numeric outline keys for reproducible retrieval and exceptional height checks.

## Reproduce

Use the [building preparation environment](BUILDINGS.md#reproduction) and Pillow. For the optional 10 m check, add rasterio and use the same *world* directory as the regional ground preparation. Keep all inputs and generated files outside the checkout. The *atlas* directory holds the raw [LAG1 regional ground](BASIN.md) and [LRS1 regional streets](../../tools/terrain/LA_REGIONAL_ROADS.md). The *prior* directory holds both verified raw [LAH1 building layers](BASINBUILDINGS.md). The *regional* directory supplies the same pinned NAIP samples used for the basin.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_basin tools.terrain.test_la_orange
python3 -B tools/terrain/la_orange_sources.py "$oc" --download
python3 -B tools/terrain/la_orange_sources.py "$oc"
python3 -B tools/terrain/la_orange_buildings.py "$oc" "$regional" "$atlas" "$prior" "$out"
python3 -B tools/terrain/check_la_basin.py "$out/la-orange-buildings.bin.gz" --orange
python3 -B tools/terrain/check_la_basin_color.py "$out/la-orange-buildings.bin" "$regional" --orange
python3 -B tools/terrain/check_la_orange.py "$out/la-orange-buildings.bin" "$oc" "$prior" "$atlas" \
    --world "$world/ESA_WorldCover_10m_2021_v200_N33W120_Map.tif"
```

Only the explicit download step uses the network. The [retriever](../../tools/terrain/la_orange_sources.py) asks for projected outlines plus `OBJECTID`, `Height` and `Shape__Area`. It verifies 756 unique page ranges of up to 1,000 records each, the single Census boundary and an enumerated sparse set of [USGS nodes](../../tools/terrain/la_orange_peaks.txt). Canonical page hashes in the [inventory](../../tools/terrain/la_orange_county.txt) reject changes, extra attributes, truncated geometry and projection differences. If a live service changes, use the preserved matching cache or review a new survey edition.

## Selection

The [preparation](../../tools/terrain/la_orange_buildings.py) converts US survey feet with 1200/3937 m per foot. It checks projected and published area and uses the same half-metre rings and basic dimensions as Los Angeles. It then requires full coverage of every quantized ring by the Census boundary and more than two metres of clearance from existing Los Angeles geometry. Both earlier files retain their original bytes.

The [height test](../../tools/terrain/la_basin_heights.py) covers all heights of at least 50 m and unusually slender shapes. It needs four nearby classified ground points outside the outline's bounding box and at least two interior returns consistent with the reported height. Orange County also requires agreement from at least 10% of the interior building and unclassified returns. For heights exceeding three times the longer footprint dimension, the share inside must exceed twice that outside the bounding box in a 20 m margin. A second elevated band in one 2011 flight continued across a hillside. This extra check suppresses four 164–203 m spikes there. It can also withhold true narrow towers in dense groups. Unresolved heights become zero. A zero-height record needs a valid daylight estimate and casts no shadow. The camera gives it no raised wall.

At a point on the roof, a built class in the surrounding 3×3 array of 32 m WorldCover votes usually provides enough context. Isolated land sites need both height and two or more accepted 8 m NAIP samples fully inside the roof. Water-class sites require those observations **and** a built class nearby. The evidence can support a waterfront building in a mixed cell. It cannot determine shoreline ownership, current construction, marine access or the use of a building.

Linework is rounded to 2 m in LRS1. A roof is omitted when more than 2 m of mapped centreline intersects its 1 m interior inset. Shared edges and small registration discrepancies remain possible. This conservative test can also remove a covered driveway or overpass. No replacement building is generated. Between competing roofs in the same 4 km sector, the priority is supported height, multiple observations, any observation, larger area, then earlier numeric key. Between sectors, southwest row order wins. Touching boundaries are retained.

## Measured coverage

| Decision | Count |
| --- | ---: |
| Source records | 754,811 |
| Outside the regional extent | 61,988 |
| Below 15 m² or inconsistent area | 309 |
| Invalid reported height | 13,784 |
| Staged | 678,730 |
| Invalid quantized outline | 56 |
| Outside Census county | 36,193 |
| Too close to earlier LA buildings | 14,607 |
| Neither supported height nor color | 1,205 |
| Insufficient land or shoreline evidence | 2,212 + 93 |
| Deep street crossing | 1,738 |
| Conflicts within or across sectors | 1,510 + 10 |
| Accepted | **621,106** |

Of 317 unusual heights, 73 passed the lidar checks. The tallest accepted height is 92 m. There are 534 flat observations, 263,791 with measured color and 99,145 with several color samples. The [wire audit](../../tools/terrain/check_la_orange.py) found no positive-area overlap between any pair of new outlines and no clearance conflicts with either Los Angeles file. It found 1,535 outlines touching regional street lines without triggering the inset test.

The [color audit](../../tools/terrain/check_la_basin_color.py) recovered every recorded RGB565 value from 883,107 eligible 8 m cells. A separate fit held out one fifth of grid positions by coordinate hash. Both fit and holdout data existed for 51,540 roofs. The 139,770 held-out cells had a mean absolute channel error of 11.495 on the 0–255 scale. For 121,544 of them, every channel error was below 30. This measures variation within the aerial survey. A single-sample roof cannot take part in this test.

The 32 m representative sample is directly built for 576,856 records. Of the 112 otherwise eligible water-class cases, 19 passed the extra checks. At the original WorldCover resolution, all 19 contain at least two built posts, 123 in total. Among the 315 retained isolated land records, 209 contain a built post at that finer scale. The other 106 have both a height and multiple color observations. These sources can share errors. The 10 m check samples the same 2021 land survey at finer resolution. It is not a current field survey.

## Wire and rendering checks

Use the [LAH1 format](BASINBUILDINGS.md#lah1-layout), region 2, 224 × 192 directory. Its 17,314 active tiles contain 3,545,212 vertices in 621,107 rings. The busiest tile has 159 records. The [standard-library verifier](../../tools/terrain/check_la_basin.py) accepts both the 14,053,602-byte raw file and its 9,710,323-byte gzip transport. Keep the layer only after `la_orange_building_valid` succeeds. Submit it once to each of `la_basin_building_shadows` and `la_basin_buildings`, using the same clock, LA camera and depth buffer as the two earlier regions.

The native comparison used 13 cameras with and without the new building file. Each frame passed the shared 5×7 printable-cell check. The City Hall control and the wide view at zoom 0.010 had identical output. The three paired day and night views below used 1798488000000 and 1798516800000 Unix milliseconds. The counts refer to occupied depth samples in a 1280 × 832 working frame. The previous building layers had zero coverage at these three cameras.

| East relative to City Hall | North | Zoom | Occupied samples in either light |
| ---: | ---: | ---: | ---: |
| 34,280 | −35,176 | 2.85 | 371,134 |
| 39,744 | −41,520 | 4.25 | 233,547 |
| 16,653 | −37,055 | 4.75 | 341,416 |
