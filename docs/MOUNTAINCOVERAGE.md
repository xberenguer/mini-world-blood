# Which city footprints fit the mountain study?

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-2190,-5270"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-north.webp?v=28r2" alt="A morning view across North Las Vegas streets and rooftops." width="840"></a>

[Explore North Las Vegas](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-2190,-5270) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-north.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

The [mountain rectangle](VALLEYPLAN.md) contains the **entire boundary polygons** of Henderson, North Las Vegas, Las Vegas and Census urban area 47995. The registered map M covers about 3.77% of Henderson and 4.27% of North Las Vegas by area. With the [expanded street edition](MOUNTAINSTREETS.md#residential-subdivisions), the main and local road packs add roughly 2,534 km and 1,668 km of road centreline in those cities respectively. Area coverage alone tells us little about street density, population or building detail.

The counts and lengths below are **outside M**. The urban area overlaps all three cities and extends beyond them. Read that row separately. The first table uses the original VST1.

| Area | Total km² | In M km² | Added km² | VRD1 pieces | VRD1 km | VST1 pieces | VST1 km |
|---|---:|---:|---:|---:|---:|---:|---:|
| Henderson | 314.64 | 11.87 | 302.77 | 24,813 | 793.8 | 42,970 | 1,238.8 |
| North Las Vegas | 272.95 | 11.67 | 261.28 | 14,300 | 646.2 | 23,835 | 805.6 |
| Las Vegas | 367.49 | 199.27 | 168.22 | 11,799 | 476.7 | 17,970 | 654.0 |
| Urban area | 1,128.79 | 505.70 | 623.09 | 60,179 | 2,359.4 | 108,339 | 3,742.1 |

The expanded VST1 keeps the main roads and survey boundaries unchanged.
It adds mapped subdivisions and connected residential service streets
that clear the [published building outlines](OUTERHOMES.md).

| Area | Original VST1 km | Expanded VST1 pieces | Expanded VST1 km |
| --- | ---: | ---: | ---: |
| Henderson | 1,238.8 | 69,788 | 1,740.1 |
| North Las Vegas | 805.6 | 32,157 | 1,021.5 |
| Las Vegas | 654.0 | 27,151 | 917.6 |
| Urban area | 3,742.1 | 171,353 | 5,199.8 |

[VRD1](MOUNTAINROADS.md) covers major roads, links and selected local approaches. [VST1](MOUNTAINSTREETS.md) adds residential, unclassified, living and selected service streets. Parking aisles, tunnels, conflicts with mapped buildings and incomplete surveys can still leave visible gaps. These counts include separate carriageways. A piece is a line segment after subdivision and may be only part of a mapped way. A visible street implies no right of access. The counts describe geometry only.

## Reproduce

Use the Census Bureau’s [2025 Nevada places](https://www2.census.gov/geo/tiger/TIGER2025/PLACE/tl_2025_32_place.zip) and [2020 urban areas in TIGER/Line 2025](https://www2.census.gov/geo/tiger/TIGER2025/UAC20/tl_2025_us_uac20.zip). The [2025 release](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html) represents legal boundaries as of January 1, 2025. Both road packs use the December 26, 2026 [Geofabrik Nevada survey](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep all four inputs outside Git.

Run the [offline report](../tools/valley_coverage.py) once for each street edition in the road preparation environment. Supply the original or expanded `mountain-streets.bin` as the last argument. The test used NumPy 2.3.5, pyproj 3.8.0, pyshp 3.2.0 and Shapely 2.2.0.

```sh
PROJ_NETWORK=OFF python3 -B tools/valley_coverage.py /path/to/tl_2025_32_place.zip /path/to/tl_2025_us_uac20.zip /path/to/mountain-roads.bin /path/to/mountain-streets.bin
```

The report checks all four SHA-256 digests and requires the outer polygon to contain every selected boundary. It removes section copies using ordered endpoints on the common 1/64-sample grid, inverts the street projection and measures in WGS84 / UTM 11N. Map edges are subdivided every 20 source samples or less before projection. Areas include water. A piece counts once per region when its clipped length is positive. Lengths include only the portion inside that region and outside M. Both published street editions pass the digest check. The offline intermediate edition and swapped road files fail validation. This Census comparison uses UTM lengths. The [street converter](MOUNTAINSTREETS.md#residential-subdivisions) measures on the inverse scene projection, which has a slightly different local scale.
