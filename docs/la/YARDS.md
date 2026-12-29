# How a street changes through the day

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798389000000,-7480000,-45000,5200"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-houses.webp"><img src="../gallery/la-houses.gif" alt="Long shadows switch sides across low roofs and street trees over a December day" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Open the same block at [9 AM](https://xberenguer.github.io/mini-world-blood/la/#view=1798390800000,-7480000,-45000,5200) and [3 PM](https://xberenguer.github.io/mini-world-blood/la/#view=1798412400000,-7480000,-45000,5200) Pacific on December 27. Look at the gap between the roof and sidewalk on each side of the road. The cast shadow moves with the local sun. The narrow dark edge stays against the wall. At night the projected solar shadow disappears.

A low roof can cast a very short shadow at midday. A five-metre vertical wall on level ground casts about a metre at summer noon in Los Angeles. In December the shadow can stretch across a garden. At a wide zoom it may still cover less than one printed cell. The simulation keeps the outline and height where known and avoids stretching a short shadow just to make it show.

## Ground and trees

The optional `la-yards.bin` covers 48 by 24 km, including offshore portions. Its upper left corner is 352000 E, 3776000 N in WGS84 / UTM zone 11N. An eight-metre cell combines an inferred ground material with four tree-coverage bits. A bit means that at least four of the sixteen one-metre samples in that quadrant have recorded canopy.

* Six windows of visible and near-infrared [USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) from 2024 distinguish hardscape, dry cover and vegetation. Dark observations keep neutral colors so a photographed shadow does not remain on the ground as the light moves.
* [Los Angeles County Public Works, LARIAC7 tree canopy](https://image.gis.lacounty.gov/image/rest/services/LARIAC7/TREE_CANOPY_2024/ImageServer) supplies 72 windows of 2023–24 observations. Its threshold is ten feet of vegetation height. Short plants can be missing. See [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use).
* There are 18,000,000 sites. Of these, 15,112,773 have a nonzero material code. 3,586,598 sites contain at least one canopy flag, covering 7,666,098 four-metre quadrants. The flags measure area. Multiple flags can represent one tree.
* Crown shape, height, color and species are estimates. The [central districts](CANOPY.md) use a finer survey where available. Tree and building shadows share a mask to avoid darkening overlap twice.

## Rebuild

Use the six matching RGB samples from the [regional terrain recipe](BASIN.md), with the same filenames. Keep all observations and results outside the checkout. The first command retrieves only missing windows and checks their sizes and SHA-256 values. Omit `--download` to work offline.

```sh
python3 tools/terrain/la_yard_sources.py "$observations" --download
python3 tools/terrain/la_yards.py "$samples" "$observations" "$out/la-yards.bin"
python3 tools/terrain/test_la_yards.py
```

The 18,000,064-byte LAV1 file starts with 16 little-endian words. Each following nine-million-byte plane stores two four-bit values per byte in west-to-east, north-to-south order. The first plane describes materials, the second records crown coverage. SHA-256 is `26f74dd5744110580168d9c6232a39bdf109ed67348107037d216078dd7eb2d9`. The renderer checks the header, exact length and CRC32C before use.
