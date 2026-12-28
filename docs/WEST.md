# West valley

The western survey runs from the west side of North Las Vegas Airport to the residential canals of Lake Sahara and the neighborhoods around Desert Breeze Park. It adds 2,688 × 4,864 samples at the existing scale. With all layers loaded, the map covers 8,448 × 4,864 samples, or 46.7% more area than the original 5,760 × 4,864 valley.

## Build and explore

Use one [Nevada extract from Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html) for all four regions. Work in a fresh directory with the executable and the two registered local plates described in [the map guide](../MAP.md).

```sh
./projector --sun-prepare
./projector --west-prepare
./projector --west-check
```

The first command prepares the three earlier regions and their shared sunlight data. If those files already match the same extract, start with the second command. The last command renders nine local PPM frames at noon, sunset and night. Allow about 110 MiB for these checks in addition to the map. Preparation leaves a different existing file intact.

Move left past the former Downtown edge. On a Mac the **LV → West valley** submenu is available with the verified layer installed. These are manual stops in display pixels.

| Place | X | Y |
| --- | ---: | ---: |
| North Las Vegas Airport | −6388 | −3316 |
| Springs Preserve | −3760 | −1592 |
| Lake Sahara | −6714 | 3096 |

The camera can reach −7110 horizontally. Home returns to the Strip and keeps the extended travel range. On Linux the existing local checkpoint owner records a western position and a legal fallback for each earlier map size. A missing or invalid western layer leaves the previous bounds intact. The Mac viewer can receive a position from an updating launcher. It writes no preference.

## Data and limits

The reader uses [OpenStreetMap](https://www.openstreetmap.org/copyright) ways and bounded multipolygon relations. © OpenStreetMap contributors, ODbL 1.0. On the December 26, 2026 extract it kept 1,140,963 points and 129,263 ways including a margin around the survey. There are three runway ways and 228 taxiway or taxilane ways in that area. The checks count road crossings in all three older regions and measure coverage in 48 districts. Every district contained samples in at least 54 of its 64 subcells on this extract.

[Measured night radiance and sunlight](VALLEY.md#western-sunlight) cover the same coordinates. The building surfaces, street furniture and light intensities are modeled from the available data. Blocks without mapped buildings can still look sparse. The scene does not infer private addresses, residents or vessel tracks.

## Cache

The 84,983,844-byte local `west.bin` contains a 32-byte MWLW v1 header, two packed RGB24 exposures, 1,344 × 2,432 height and ground-mask pairs, and a CRC32C. Exposure and solar geometry are generated together from four strips, each with a 128-sample overlap for roofs, trees and lamp bloom. Keep the binary and PBF outside Git.

The loader requires validated north, south, valley and sun data from the same edition. It checks the new header, origin, dimensions, timestamp, length and checksum before extending travel. Legacy files and camera coordinates retain their original formats.
