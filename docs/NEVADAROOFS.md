# Nevada building footprints

The [offline reader](../src/nevadaroofs.blood) supplements two parts of the Las Vegas survey with candidate building outlines. Source © Microsoft, [USBuildingFootprints](https://github.com/microsoft/USBuildingFootprints), [Open Data Commons Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Microsoft extracted these polygons by computer vision from imagery of varying ages. A footprint alone establishes neither current construction nor a building's height, use or occupancy. Keep source credit with any redistributed survey.

## Input and output

Use the [Nevada v2 archive](https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Nevada.geojson.zip) from the Microsoft table. In an external preparation directory, run `unzip -n Nevada.geojson.zip Nevada.geojson`. Preserve the original bytes, including CRLF line endings. Keep both files outside Git. Preparation and playback require no network access.

`read_nevada_roofs(file)` accepts a bounded regular file without following symlinks. `nevada_roofs(data)` accepts the same bytes in memory. The March 26, 2021 archive member is 310,487,266 bytes with CRC32C `05ab3c07`. Both entry points return `.None` on a mismatched snapshot. The checksum catches accidental changes. It is not an authenticity guarantee.

The reader walks the fixed FeatureCollection layout without building a statewide JSON tree. It checks coordinate syntax, the regional bounds, count, ring closure and nonzero signed area before returning a survey. Longitudes are negative, latitudes positive. The input has single-ring Polygons with up to 15 fractional digits. Coordinates beyond the first point never change the selection decision.

A ring qualifies when its first point is within 2,550 m of either site. Compute squared distance with 90,000 m per longitude degree and 111,000 m per latitude degree, matching `strip_xy`.

| Centre | Latitude | Longitude | Exclusive rings |
| --- | ---: | ---: | ---: |
| El Camino Road | 36.091667 | −115.228384 | 6,913 |
| Spanish Trail | 36.095271 | −115.261717 | 9,620 |

The circles share another 3,453 rings, each emitted once. The [projection](../src/mapdata.blood) retains every selected point in source order, including the closing point and adjacent duplicates. Each closed `.Tower` has an exclusive end index and ID `0x4000000000000000 + ordinal`, where the first statewide record has ordinal one. The loader supplies no heights or use tags. Resolving stale outlines, overlaps with existing sites, road conflicts and zero-length edges belongs to the map preparation step.

## Recheck on updates

Run `blood test --engine native --release --guard -k 'Nevada roofs'`. Synthetic cases cover both sides of the first-point cutoff, crossings, the shared area, repeated vertices, precision, unclosed rings, partial rows, invalid coordinates and unsupported layouts.

Independent scans counted 1,006,278 statewide rings and 7,134,970 vertices. The selected survey has 19,986 ways and 154,577 points. The longest ring contains 33 points. There are 141 selected rings with adjacent duplicates. A guarded native read matched those counts, the first and last selected ordinals (14,367 and 998,085), and their full ordinal sum of 10,083,336,625. Separate checks rejected a missing file, a symbolic link, an oversized input, a one-byte truncation and a changed byte. For a new release, verify its license, record layout, imagery dates and independent geometry counts before updating these bounds.

## One exclusion pass across both sheets

Call [`nevada_filter(roofs,base)`](../src/nevadaroofsfilter.blood) before cutting either west or valley rows. It expects untranslated `strip_xy` coordinates and one common, complete OSM survey. The result has one byte per candidate in source order. A value of one allows further review. Mark a candidate `.Ignore` before filtering to remove it from contention. Zero is also returned for all candidates if the base is empty or the pass detects malformed blocking geometry.

The [mask](../src/nevadaroofsmask.blood) has 6,528 × 4,480 bits (3,655,680 bytes), with one bit per ground half-sample. Its world bounds are [−1984, 1280) × [1024, 3264). The selected rings have more than 128 source samples of clearance on every side. The two sheets therefore consult the same decisions at x = −867. The test concerns actual ground contact. A projected upper story can still appear in front of a road.

* Reserve mapped building outlines, parking, work sites, parks, sports surfaces, golf features and water. The broad residential and commercial land-use blocks remain available. Even-odd filling covers interiors and a separate boundary pass catches thin edges between sample centers.
* Give road and trail segments their existing `road_brush` widths, including curbs and round caps. Add the half-diagonal of a grid cell to cover subpixel contact. This conservatively drops some close neighbors.
* Convert each candidate to local metres. Require at least 45 m² and four times area divided by perimeter of at least 5 m. These are display thresholds to reduce small sheds and long slivers. They excluded 186 candidates in the reference extract.
* Probe the entire polygon before claiming any bits. The first acceptable outline wins a conflict. An earlier rejection leaves the mask unchanged.

## District replay

The December 26, 2026 [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). A local replay used the valley tag and relation rules with nodes in [−2650, 1950) × [560, 3800). The complete district contained 93,815 ways and 777,026 points. From the unchanged Microsoft input, 5,992 ways and 40,868 points survived the geometric filter. Of these, 22 rings cross x = −867. Those counts precede any further imagery check.

An independent GEOS pass used projected coordinates rounded to 0.00001 source samples. It checked the accepted polygons against each other and 47,929 mapped buildings, 502 water features, 1,410 sports or vegetation features, 554 other protected areas and 39,873 linear ways with their full road brushes. The check repaired invalid comparison polygons for geometric queries. Every addition was valid and there were no intersections. Repeat this comparison after changing either source or any width or clearance rule.
