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
