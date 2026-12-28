# West valley

<a href="https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.gif?v=vegas1" alt="A gold boat leaves a wake in Lake Jacqueline while swimmers move in the lagoon." width="490"></picture></a>

[Explore Desert Shores](https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/lagoon-view.webp?v=vegas1) · Follow the wake, then look for the swimmers beside it.

The western survey runs from the west side of North Las Vegas Airport to the residential canals of Lake Sahara and the neighborhoods around Desert Breeze Park. It adds 2,688 × 4,864 samples at the existing scale. The map through West Valley covers 8,448 × 4,864 samples, or 46.7% more area than the original 5,760 × 4,864 valley. The optional [Summerlin sheet](SUMMERLIN.md) extends it to 11,136 × 4,864.

## Build and explore

Use one [Nevada extract from Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html) for all four regions. Work in a fresh directory with the executable and the two registered local plates described in [the map guide](../MAP.md).

```sh
./projector --sun-prepare
./projector --west-prepare
./projector --west-check
```

The first command prepares the three earlier regions and their shared sunlight data. If those files already match the same extract, start with the second command. The last command renders nine local PPM frames at noon, sunset and night and two offline [Lake Sahara boat test](SAHARA.md) frames. It also rewinds to calm water and checks that replay restores the exact image. The [North Las Vegas Airport](VGTHOURS.md) check adds two frames of the same field with its lights active and then quiet. Allow about 159 MiB for these checks in addition to the map. Preparation leaves a different existing file intact.

Move left past the former Downtown edge. On a Mac the **LV → West valley** submenu is available with the verified layer installed. These are manual stops in display pixels.

| Place | X | Y |
| --- | ---: | ---: |
| North Las Vegas Airport | −6388 | −3316 |
| [Springs Preserve train](PRESERVE.md) | −3760 | −1592 |
| [Las Vegas Mini Grand Prix](KARTS.md) | −7068 | −626 |
| Lake Sahara | −6714 | 3096 |
| [Desert Breeze skatepark](BREEZE.md) | −5358 | 3115 |
| [Spring Valley Community Park dog run](DOGRUN.md) | −3940 | 3011 |
| [Island Pacific curbside pickup](MARKET.md) | −4212 | 4379 |

The western camera limit is −7110, or −12486 with the matching Summerlin sheet. Home returns to the Strip and keeps the extended travel range. On Linux the existing local checkpoint owner records a western position and a legal fallback for each earlier map size. A missing or invalid western layer leaves the previous bounds intact. The Mac viewer can receive a position from an updating launcher. It writes no preference.

[Washington Avenue and Rancho Drive](WESTTRAFFIC.md) use public hourly traffic counts. Their through lanes, signals, congestion and individual vehicles are simulated. The renderer checks each corridor against the installed map before adding traffic.

With live observations enabled, [North Las Vegas aircraft](VGTAPRON.md) can appear on selected paved surfaces across all three runways and parts of the taxiways and aprons. Flight data by [adsb.fi](https://adsb.fi/). Coverage varies and ground reports may be absent.

The [North Las Vegas Airport](VGTHOURS.md) model has three registered runways, 171 runway lamps and 449 blue taxiway fixtures. Daylight and published tower hours determine when the lights appear. The [practice flights](VGTTRAINING.md), examples of after-hours pilot calls and a hypothetical boat trip at Lake Sahara appear only in offline tests.

At the Springs Preserve camera, follow a [Route 207 coach](WESTBUS.md) along Meadows Lane. The route and service times come from the RTC schedule. A [modeled passenger](MEADOWS.md) leaves the eastbound coach, waits on the crossing island, walks toward the mall and returns later to the opposite stop. Vehicle positions between stops and trips on foot are estimates.

## Data and limits

The reader uses [OpenStreetMap](https://www.openstreetmap.org/copyright) ways and bounded multipolygon relations. © OpenStreetMap contributors, ODbL 1.0. On the December 26, 2026 extract it kept 1,140,963 points and 129,263 ways including a margin around the survey. There are three runway ways and 228 taxiway or taxilane ways in that area. The checks count road crossings in all three older regions and measure coverage in 48 districts. Every district contained samples in at least 54 of its 64 subcells on this extract.

[Measured night radiance and sunlight](VALLEY.md#western-sunlight) cover the same coordinates. The building surfaces, street furniture and light intensities are modeled from the available data. Blocks without mapped buildings can still look sparse. The scene does not infer private addresses, residents or vessel tracks.

## Cache

Version 2 reads a wider area along the [Summerlin](SUMMERLIN.md) edge. The earlier version 1 map works on its own. Prepare both western maps with this version for continuous coverage. The 84,983,844-byte local `west.bin` contains a 32-byte MWLW v2 header, two packed RGB24 exposures, 1,344 × 2,432 height and ground-mask pairs, and a CRC32C. Exposure and solar geometry are generated together from four strips, each with a 128-sample overlap for roofs, trees and lamp bloom. Keep the binary and PBF outside Git.

The loader requires validated north, south, valley and sun data from the same edition. It checks the new header, origin, dimensions, timestamp, length and checksum before extending travel. Legacy files and camera coordinates retain their original formats.

## Strip continuity

Asphalt texture, parking paint, trees, windows and roof markings use their position in the full survey. The four-row lighting kernel and two-row solar grid remain aligned at every cut. The south map's I-15 deck tags are disabled in this area so an elevated road cannot gain trees because of a change in local row number.

With the December 26 extract, the ordinary four 1,216-row strips and an independent five-strip bake of 884, 1,000, 812, 1,172 and 996 rows produced byte-identical files. This compares all 13,074,432 samples in each exposure and all 3,268,608 shadow tiles. The earlier maps keep their own material rules. A matching split test inside the west map cannot guarantee that a building or unrecorded road across the old boundary is complete.
