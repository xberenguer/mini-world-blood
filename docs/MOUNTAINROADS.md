# Main roads in the mountain study

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-13700,600"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff-day.webp?v=28r2" alt="The highway and residential streets on either side of the western survey boundary in daylight." width="840"></a>

[Inspect the Summerlin join](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-13700,600) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff-day.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

The [mountain rectangle](VALLEYPLAN.md) includes the Red Rock scenic drive, the I-15 approaches to Sloan and Jean, and Nevada’s Lake Mead shoreline. VRD1 indexes **157,608 road pieces** across the 64 × 42 planning tiles. The optional [shared Blood pass](../src/valleyroadink.blood) shades static pavement before the detailed city cut and final ASCII projection. The [Cliff Shadows replay](CLIFF215.md) shows how a separate traffic model crosses this survey.

[Follow vehicles on I-15 at dusk](REGIONALTRAFFIC.md) and compare the freeway with South Las Vegas Boulevard. The optional fleet and streetlight files load separately from the pavement.

## Coverage

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via [Geofabrik’s Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), survey time 2026-12-26 21:21:21 UTC. Keep the attribution with any displayed map and the license with any redistributed derived database. The survey is a snapshot with no live closure or passability information.

* Include motorway, trunk, primary, secondary, tertiary and their link ways. Preserve the separate mapped carriageways. Exclude tunnels, building passages, covered, indoor or submerged roads, area polygons and ways marked against vehicle access. Missing node locations break a stroke.
* Follow selected lower-class segments of Scenic Loop Drive, Red Rock Scenic Drive, Red Rock Visitor Center Road, Calico Basin Road, Moenkopi Road, Village Boulevard, Sloan Road and South Las Vegas Boulevard. Most local streets and parking access remain outside this study.
* [Lakeshore and Northshore roads](https://www.nps.gov/lake/planyourvisit/scenic-drives.htm) are secondary roads. Add the mapped asphalt approaches to [Callville Bay](https://www.nps.gov/lake/planyourvisit/upload/Explore-Houseboat.pdf) and both sides of [Horsepower Cove via Hemenway Road](https://boatinglakemead.com/map-to-lake-mead/). The five unnamed paved ends are selected in the [preparation script](../tools/valley_roads.py). Stop at ground or unconfirmed surfaces. The [park’s low-water assessment](https://parkplanning.nps.gov/showFile.cfm?projectID=111766&sfid=660371#page=56) documents the distance between pavement and the floating marinas. No connection across exposed lakebed or water is inferred.

Of 35,831 included ways, 31 supply a usable width, 26,945 use mapped lanes and 8,855 use class defaults. The model accepts 2.5–48 m widths. Otherwise it estimates 3.1–3.6 m per lane plus 0.5–3.8 m combined edge allowance, capped at 48 m. Missing lane counts default to three on a motorway, one on a ramp or one-way local access and two elsewhere. The 1,182 marked bridge ways receive a paler edge. Draw from low to high layer, clamped to −5…6, assuming +1 for an unlayered bridge and 0 otherwise. Within each layer draw bridge decks last. These widths, edge treatments and vertical ordering are schematic.

## Preparation and checks

Use Python 3.11 or later with the `osmium` package (tested with 4.4.0) for offline preparation. The [web survey build](../web/maps.sh) pins the same PBF. Its SHA-256 is `9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25`. Choose a new output path outside Git.

```sh
OSMIUM_POOL_THREADS=1 python3 tools/valley_roads.py /path/to/nevada-latest.osm.pbf /path/to/mountain-roads.bin
blood test --engine native --guard -k 'Mountain roads'
```

Preparation checks six junctions from the Scenic Loop exit to Hemenway, then checks the complete output. The 2,149,888-byte file reproduced byte for byte with SHA-256 `3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13`. A survey update needs a fresh check of the selected ways, registration, landmark intersections, class mix, counts, digest and reader timestamp. Keep the PBF and VRD1 out of Git.

An independent comparison against the earlier corridor selection matched all 4,147 in-bounds vertex occurrences by position and class. A separate shoreline selection matched 1,321 exposed vertices and confirmed exclusion of the interior point of the [Lakeshore toll passage](https://www.openstreetmap.org/way/461212058). A section audit checked that all 16,718 pieces needing multiple memberships retain identical global endpoints in every required section, including shoulders reaching the next section. The [synthetic guards](../src/valleyroadtests.blood) cover signed origins, hostile offsets, corruption, sorting, the metre scale, bridge overlap, day, dusk, midnight and light interpolation.

An isolated native test of this overlay checked 14 geographic anchors and 15 full 2,560 × 1,664 ASCII frames on solid comparison ground. It included Red Rock, Sloan, Jean, Callville, Hemenway and a dense urban stress view. At source origin (−6656, 4096), a stationary repeat changed zero glyphs, a one-sample move changed 1,396 and a return after night and other views restored the original hash. These tests exercise the road pass separately from terrain registration and the desktop.

## Reader and rendering contract

The [reader](../src/valleyroads.blood) uses signed section origins in `strip_xy` source samples. Read at most `VALLEY_ROAD_MAX` bytes and validate with `valley_roads_valid(raw)` once before exposing the buffer. Pass an empty slice on absence or failure. Use `valley_roads(raw,x,y)` for a constant-time span, then `valley_road(raw,span,j)` for each zero-based record. Each of 10,752 sections is 256 × 256 samples. Of those, 2,459 contain roads. The busiest has 858 records against a hard cap of 1,024.

All fields are little-endian. The 32-byte header holds ASCII `VRD1`, then seven u32 values for timestamp, negated origin x and y, columns, rows, side and record count. A row-major directory holds 10,753 cumulative u32 record offsets including the end. The 175,570 records each store four signed i16 section-local endpoint components in 1/64 sample units, a u16 full width in decimetres, a u8 class (1 local through 7 motorway) and a u8 layer plus eight with bit 4 marking bridges. A trailing CRC32C covers every preceding byte.

Quantize in the [common projection](../src/mapdata.blood) before subdividing long edges to at most 64 samples per axis. Include each complete piece anywhere its physical half-width, 1.5 m soft fringe and one-sample margin could touch. Do not clip endpoints to the section border. Stroke distance uses the inverse affine metric. This preserves the street registration at the expense of small geographic scale errors away from the city.

Use `valley_road_ink` on a 256 × 256 RGB buffer with the local sun. For reflected city light, `valley_road_light` also accepts 65 × 129 row-major night codes at four-column, two-row intervals including the far edges. Share knots between sections. It interpolates the [terrain model’s](../src/valleyseason.blood) 2025 log-radiance proxy over the pavement. Missing samples use dim asphalt. The modeled tint supplies no headlights or individual streetlights.

The optional proxy uses [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). VRD1 contains no radiance samples.
