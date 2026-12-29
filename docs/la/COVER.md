# Ground cover in Los Angeles

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1574000,2160000,4000"><img src="../gallery/la-lake.webp" alt="Echo Park Lake and the neighborhoods surrounding it" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

The two [building districts](BUILDINGS.md) share one 2 m grid. Every one of the 6,906,250 cells holds a material category. Together they cover 27.625 km². The release carries no imagery, source colors, personal details, addresses or point cloud. Its renderer uses a separate illustrative palette for daylight, twilight and night. Roads, shadows, buildings and activities can draw over it.

## Data and permission

* USDA Farm Production and Conservation Business Center, Geospatial Enterprise Operations, [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery). The federal catalog marks NAIP as public domain. [USDA's ImageServer](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) provided the May 6, 2024 California acquisition. The [seven locked windows](../../tools/terrain/la_cover_windows.txt) use four quarter quadrangles, requested separately for RGB and near infrared with bilinear interpolation. The 14 responses total 20,326,967 bytes.
* U.S. Geological Survey, [3D Elevation Program](https://www.usgs.gov/3d-elevation-program). USGS places no use restrictions on these products. The [Los Angeles B23 survey](https://www.fisheries.noaa.gov/inport/item/80274) was collected in winter 2023 through winter 2024. The [192 elevation tiles](../../tools/terrain/la_cover_lidar.txt) provide 6,676,007 returns before clipping. Their 65,219,586 compressed bytes share 154 inputs with the building surveys. Only 13,951,080 more bytes are needed after those surveys.
* County of Los Angeles, LARIAC, Pictometry and EagleView. 2020. [Countywide Building Outlines](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a), County of Los Angeles Enterprise GIS. See the [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use) and [building credits](BUILDINGS.md#dated-sources-and-permission). The building packs supply a footprint mask. The County makes no warranty. No endorsement is implied.

All sources were accessed December 28, 2026 Pacific time. The exact NAIP raster IDs and names are listed below.

| ID | Quarter quadrangle |
| ---: | --- |
| 16243 | m_3411863_nw_11_060_20240506 |
| 16245 | m_3411863_sw_11_060_20240506 |
| 16246 | m_3411862_ne_11_060_20240506 |
| 16248 | m_3411862_se_11_060_20240506 |

## Reproduction

Start with both uncompressed building packs in `$work` and the external `$cache` from [the building recipe](BUILDINGS.md#reproduction). Additional measured dependencies were Pillow 13.0.0, Rasterio 1.5.2 with GDAL 3.12.2, and affine 3.0.1. Keep raw observations in that private cache. The download option requests only missing files. The reader verifies byte size and SHA-256 before it decodes them. Changed service responses require review.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_cover
python3 -B tools/terrain/la_cover_sources.py "$cache" --download
python3 -B tools/terrain/la_cover.py "$cache" "$work" "$work"
python3 -B tools/terrain/check_la_cover.py "$work/la-cover.bin" --packs "$work" --sources "$cache"
python3 -B tools/terrain/check_la_cover.py "$work/la-cover.bin.gz"
```

The last command uses the standard library. The [checker](../../tools/terrain/check_la_cover.py) checks raw and gzip pins, CRC32C, district seams, geographic controls and every class count. Both outputs reproduced byte for byte from the pinned cache. The raw file is 3,453,189 bytes and its gzip is 1,921,099 bytes.

## Interpretation and uncertainty

[The classifier](../../tools/terrain/la_cover.py) uses the red and near-infrared normalized difference, visible channel ordering and local brightness variance. Elevation votes use first returns on unclassified and building points, with a nearest classified ground sample less than 9 m away. Water needs near-infrared absorption and support from at least three distinct LiDAR water cells in a connected component. Different dates, tree cover, deep shade, interpolation, water edges and off-nadir roof displacement limit confidence.

| Code | Meaning | Cells |
| ---: | --- | ---: |
| 1 | Neutral under a building | 1,893,573 |
| 2–5 | Dark through bright hard surfaces | 2,184,635 |
| 6–7 | Warm mineral or soil tones | 642,890 |
| 8 | Dry planting candidate | 161,386 |
| 9–10 | Low planting candidate | 193,316 |
| 11 | Green with uncertain height | 373,363 |
| 12–13 | Elevated green candidate | 417,653 |
| 14 | Water with corroboration | 14,669 |
| 15 | Indeterminate, rendered as ordinary hard surface | 1,024,765 |

An independent point-in-polygon pass compared every center to the Q4 outlines. All 1,893,202 strictly interior centers received the neutral underlay. Of 746 centers exactly on a boundary, the rasterizer included 371. Zero centers strictly outside the footprints received that class.

A deterministic fifth of cells is excluded from height votes and water confirmation. Their spectra and the surrounding ground estimates still participate. This measures agreement within one survey. It cannot estimate the number of trees or the current vegetation.

| Held-out observation away from roofs | Total | Elevated estimate | Low estimate | Height uncertain |
| --- | ---: | ---: | ---: | ---: |
| Green and 2.5–27.5 m above ground | 33,950 | 19,584 | 3,019 | 11,347 |
| Green and low or direct ground | 14,876 | 4,324 | 5,177 | 5,375 |

Of 368 held-out water observations, 230 were classified as water. A ground return can pass through tree leaves, and tall and short plants can share the same cell. Keep the three green categories distinct when interpreting the estimates. The surface renderer treats the classes as colors and casts no tree shadows from them.

## LAC1 layout

A 64-byte little-endian header starts with `LAC1`. Fifteen unsigned 32-bit values give file size, EPSG 32611, City Hall easting and northing, lower-left easting and northing (381788, 3766814), cell width 2, rectangle width 2750 and height 3125, west cut 750, full-width start 1125, upper cut 2000, sample count, acquisition date 20240506 and palette size 16.

Rows run south to north. Rows 0–1124 own columns 750–2749. Rows 1125–1999 own all columns. Rows 2000–3124 own columns 0–1999. Pairs run west to east with the first class in the low nibble. The excluded corners consume no bytes. Zero means no data and cannot occur inside the surveyed union.

[Shared Blood](../../src/lacover.blood) reads the registered class after the underlying regional map. It blends in 230 parts of the local material to 26 parts of that background. At zoom 1.5 or greater it interpolates colors around the four nearest sample centers, extending the boundary color only inside its own coverage. The two missing corners retain the underlying map.

## South Park and Exposition Park

The additional square begins at 380538 E, 3764064 N. The [two new color and infrared window pairs](../../tools/terrain/la_south_windows.txt) use May 6, 2024 NAIP raster 16248. They total 10,434,565 bytes. A registered earlier window supplies the shared corner for neighborhood analysis. Ground estimates use 116 coarse tiles with 3,531,184 returns from the [additional building survey](BUILDINGS.md#south-park-usc-and-exposition-park). The same terms and credits apply.

The square adds 3,609,375 LAC1 samples. Rows 0–1374 have 2,000 columns. Rows 1375–1999 have 1,375 columns. The missing 625 × 625 corner belongs to the earlier survey. Odd-width rows continue at the next nibble. Only the final byte has a spare high nibble, which must be zero. `la_cover_districts` interpolates across both joins when the extension is present. Neither input overwrites the other in the common corner.

Independent outline checks found 1,154,628 strictly interior centers, 1,111 boundary contacts and 557 included contacts. No strictly exterior centers received a roof class. Of 15,402 held-out green elevated cells, 11,012 were classified as elevated, 1,044 as low and 3,346 as uncertain. Of 5,731 held-out low or direct ground cells, 1,840 were classified as elevated, 2,351 as low and 1,540 as uncertain. No water returns were present in this square.

After building the three LAB1 packs and the base LAC1 pack, run the following.

```sh
python3 -B tools/terrain/la_cover_sources.py "$cache" --download --south
python3 -B tools/terrain/la_cover.py "$cache" "$work" "$work" --south
python3 -B tools/terrain/check_la_cover.py "$work/la-south-cover.bin" --south --packs "$work" --sources "$cache"
python3 -B tools/terrain/check_la_cover.py "$work/la-south-cover.bin.gz" --south
```
