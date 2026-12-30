# Greater Los Angeles

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1288000,-8814000,19"><img src="../gallery/la-basin.webp" alt="The whole survey from the Santa Monica coast to the San Gabriel Mountains" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

[Full region in daylight](https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1288000,-8814000,19) · [Same view after dark](https://xberenguer.github.io/mini-world-blood/la/#view=1798430436217,-1288000,-8814000,19) · [LAX](https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-15417000,-12240000,435) · [Mount Wilson](https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,17356000,18795000,147)

The basin camera looks across the first 64 × 48 km window. Full region
pulls back to a 128 × 96 km rectangle. Its north edge crosses the San
Gabriel Mountains, its south edge crosses the Pacific and Orange County.
The black corners in this view lie outside the rotated survey. The camera
stays still until you move it.

| Layer | Where to look | Resolution |
| --- | --- | --- |
| [Regional ground](../../src/laregion.blood) | Santa Monica Bay to the San Gabriels | 12 million sites at 32 m with a 128 m overview |
| [Regional roads](../../tools/terrain/LA_REGIONAL_ROADS.md) | The interchanges crossing the basin | 883,534 segments in 768 spatial tiles |
| [Regional buildings](BASINBUILDINGS.md) | West of Downtown to Santa Monica, the Valley and Long Beach | 2,641,552 County records, filtered by visible size |
| [Freeway traffic](../../tools/terrain/LA_REGIONAL_TRAFFIC.md) | I-10 and I-405 at night | 15 pairs of carriageways, 1,044.54 km |
| [Central streets](../../tools/terrain/LA_ROADS.md) | Civic Center, Echo Park and South Park | Detailed lanes, bridge levels and selected lamps |
| [Local roofs](BUILDINGS.md) | Financial District through Exposition Park | 36,058 outlines, including 1,988 additional roof tiers |

In the outer area you can see measured surface variation, the shore,
roads, rows of homes and industrial roofs. A neighborhood visible
from afar can still lack individual buildings, traffic or signs. At the
coast, water color is an estimate based on distance to shore. There is
no live description of shipping or water depth.

## The coast

Santa Monica Pier separates the two stretches of beach. At the same
time of day in Long Beach, the much taller waterfront blocks cast long
shadows toward the harbor.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-23449000,-4540000,880"><img src="../gallery/la-coast.webp" alt="Santa Monica beach, pier and rows of homes" width="100%"></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,4328000,-32076000,1540"><img src="../gallery/la-longbeach.webp" alt="Downtown Long Beach and the curves of the waterfront" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

## Alignment and time

All coordinates use WGS84 / UTM zone 11N, EPSG 32611. Local offsets use
City Hall at 385288 E, 3768814 N. The regional rectangle runs from
320000 to 448000 E and from 3712000 to 3808000 N. The central 64 × 48 km
window spans 352000 to 416000 E and 3744000 to 3792000 N. The smaller
three-district survey sits wholly inside both. The camera presets change
the center and scale of the same map. The overview follows the same
east, north and vertical axes as the local building view.

Height gradients and the solar vector affect terrain lighting. The
surface uses a planar map with hill shading. The street elevations and
building heights inside the detailed districts have their own depth pass.
A high sun gives short shadows. The shadow length tapers near the horizon
and the direct lighting vanishes at night. Seasonal vegetation color and
snow use the [same monthly series as the Mojave](../world/MOJAVEPACK.md).
The regional view blends the seasonal response between observation
centres. The optional [8 m daylight materials](MATERIALS.md) use only
registered land outside existing detailed yards and a protected area.
The regional night view distributes observed 2025 radiance over the
different land classes. The survey does not resolve which windows or
businesses were illuminated. The detailed districts include selected
lamp positions. The [desktop regional roads](../../src/laregionalroads.blood)
reflect the available light. The LRS1 layer contains no fixture positions.

## Night light along the runways

In the [4 February 2024 storm replay](../../tools/terrain/LAX.md#february-4-2024-storm)
at 18:21 Pacific, look on both sides of runway 07R as the jet rolls
east. Two isolated 32 m grassland cells sit among built surfaces at
369168 E, 3755920 N and 369360 E, 3755664 N. The 200 m night survey
cannot resolve an abrupt light change along either square. A quadratic
filter blends each cell's response to the measured radiance with those
of its eight neighbours. Terrain, land cover and the water boundary stay
fixed. Runway lights and aircraft are drawn separately.

## Rebuilding LAG1

Use a work folder outside Git. Install NumPy, Pillow, pyproj, rasterio
and SciPy for preparation. The source list fixes 40 color windows, four
height tiles, one land classification tile and one MJV1 file. The
[retriever](../../tools/la_basin_sources.py) only downloads when passed
`--download`. It refuses changed inputs. Prepare [MJV1](../world/MOJAVEPACK.md)
separately or reuse an already verified copy.

```sh
python3 -B tools/la_basin_sources.py "$work" --download
python3 -B tools/pack_la_basin.py "$work" "$work/world" "$mojave" "$work/la-basin.bin"
python3 -B -m unittest discover -s tools -p 'test_la_basin*.py'
```

The USDA service returns 2,000 × 2,000 RGB samples in each 16 km window.
The [manifest](../../tools/la_basin_inputs.txt) locks raster IDs in mosaic
order. Each 32 m color aggregates 16 samples, omitting two dark and two
bright values in each channel. WorldCover classes vote on the same
8 m sampling grid. Fifteen non-water cells had insufficient color
coverage and fall back to class colors. Offshore no-data must have zero
height and no observed color. The original imagery stays out of the
release. The source dates range from May through September 2024.

A 64-byte little-endian header is followed by 4,000 × 3,000 height/class
words, then RGB565 words. The low 12 bits of each height word hold metres
plus 64. The high four hold the one-based index into the eleven WorldCover
classes. The same layout repeats at 1,000 × 750. The final 640 × 480
climate records are a row-major extract from the MJV1 tiles. A four-byte
CRC32C covers the preceding 58,372,864 bytes. SHA-256 of the complete
file is `6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa`.

The native viewer accepts the older local bundle for close views. For
the regional view, put both `la-basin.bin` and `la-regional-roads.bin`
beside the other numeric files. The browser carries the pair inside its
offline HTML file. See [credits](SOURCES.md) and [the camera guide](README.md).
