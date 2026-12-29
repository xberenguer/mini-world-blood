# Los Angeles tree cover through the year

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1778872035000,-4571000,-3649000,7000"><img src="../gallery/la-bloom.webp" alt="Violet flowering trees along the southern streets" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

At noon on May 15, 2026, compare downtown streets with the green slopes around Echo Park. Move south for the tree-lined blocks near USC. Violet clusters line parts of [South Vermont Avenue](https://www.openstreetmap.org/way/398780878) and [West Jefferson Boulevard](https://www.openstreetmap.org/way/586604962). The last three views revisit West Jefferson in May, December and January.

```sh
./projector --la-view 1778872035000 0 0 1000
./projector --la-view 1778872035000 -1600000 2200000 1000
./projector --la-view 1778872035000 -3730000 -3690000 2350
./projector --la-view 1778872035000 -4571000 -3649000 7000
./projector --la-view 1778872035000 -3995000 -3197000 7000
./projector --la-view 1796674035000 -3995000 -3197000 7000
./projector --la-view 1768075635000 -3995000 -3197000 7000
```

The southern overview is `(-3730, -3690, 2.35)` in metres east and north of City Hall followed by zoom. The commands use UTC milliseconds, millimetres and zoom in thousandths.

## From measured cover to crowns

The two existing LAC1 packs contain 586,368 two-metre cells classified as tree cover. Classes 12 and 13 combine [May 6, 2024 NAIP](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery) vegetation evidence with the [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) height votes and the [county building mask](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a).

The [shared renderer](../../src/lacanopy.blood) takes a stable sample within each visible eight-metre square. A crown center needs two adjacent tree cells. Every lit or shaded sample also has to fall inside a tree cell, including at the district joins. Roads, park layers and buildings draw over the foliage. The effect fades in between 0.75× and 1×.

Crown size, shadow, foliage and seasonal transitions are illustrative. A green majority and a smaller deciduous group take cues from the [city’s street-tree analysis](https://engpermits.lacity.org/srr/docs/SRP_FEIR_Appendix_FEIR-C.pdf#page=12). The typical [spring jacaranda bloom](https://laist.com/news/los-angeles-activities/la-early-jacaranda-blooms) varies with weather. The simulation uses an April–June envelope with its strongest color in May.

## Where the violet flowers appear

The [city street-tree inventory](https://streets.lacity.gov/resources/tree-inventory) is available in [Matt Stiles’s May 3, 2026 snapshot](https://github.com/stiles/la-trees#treekeeper). The counts below exclude stumps, vacant, obsolete and potential sites. Unknown species remain in the tree count. Where districts overlap, Civic takes precedence.

| Unique area | Tree records | Jacarandas | Selected clusters |
| --- | ---: | ---: | ---: |
| Civic | 9,060 | 410 | 75 |
| Echo | 8,995 | 574 | 114 |
| South | 11,350 | 619 | 148 |

Of 1,603 jacaranda records, 343 lie within three metres of a corroborated canopy cell. Keeping the nearest match in each eight-metre square yields [337 possible flower clusters](../../src/lajacarandas.blood). Street records and earlier canopy observations can diverge, and the inventory omits many private trees.

Run `blood test --release --guard -k "LA canopy"` for [seasonal, registration, masking and replay tests](../../src/lacanopytests.blood). To check the species matches, use Python with pyproj and keep the unmodified [public archive](https://stilesdata.com/trees/los-angeles/la_street_trees_shp.zip) outside Git.

```sh
python3 -B tools/terrain/check_la_canopy.py "$atlas" "$cache/la_street_trees_shp.zip"
```

The public-map check passed 420 ASCII draws. All 4,297,566 changed ground samples fell on tree cover and 1,912,513 opaque road samples matched their road-only rendering. At 1×, adding the layer changed 7,391 character cells in the Civic view and 12,680 in the Echo Park view. Continue to [Echo Park Lake](ECHOPARK.md).
