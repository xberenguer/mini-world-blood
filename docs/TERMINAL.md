# Airport terminal roads

The optional South Strip bake traces public transit access to Terminal 1 at Harry Reid International Airport. It covers the [RTC RED LINE](https://rtcws.rtcsnv.com/routepdf/redline.pdf) between South Strip Transit Terminal (SSTT) and Maryland Parkway near Tropicana, plus [Route 108](https://rtcws.rtcsnv.com/routepdf/108.pdf) from Paradise Road and toward University Center Drive. The two services share the Level Zero stop. These are public roads outside the aircraft movement area.

## Survey and credit

The four road sequences are derived from the December 26, 2026 21:21 UTC [Nevada extract from Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [The local way references](../src/terminalroute.blood) include five busways and fifteen previously omitted secondary links. Examples include the [Terminal 1 approach](https://www.openstreetmap.org/way/237459266), [Level Zero curb](https://www.openstreetmap.org/way/1430375995), [SSTT entrance](https://www.openstreetmap.org/way/1395343530) and [platform road](https://www.openstreetmap.org/way/133768637).

The [RTC schedule](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs) used to select the corridors is release `August 2026_20261103`, from August 23, 2026 through August 21, 2027. The [public ZIP](https://developer.rtcsnv.com/transitData/google_transit.zip) changes periodically. The SHA-256 of the surveyed release is `1448e595969c5a9ed834e0df434f9fd4f1e2b542edc15deec3f81d7b286afc5f`. [RTC’s service change](https://www.rtcsnv.com/service-change/) replaced the former 109 with the RED LINE.

For each pair of stops the survey followed connected OSM edges in travel order, penalizing disagreement with the RTC shape and its heading. The bake rechecks each join, direction, route length and Level Zero position against the local extract. It interpolates over the source vertices in metres. A modelled right-hand lane offset varies with the tagged width in lanes and tapers for 12 m on either side of a change. The two portal roofs and the tunnel under the runways are excluded in both directions. Every other metre must coincide with a visible drivable surface on the appropriate deck. The same foreground heights used by the map hide the route behind buildings.

| RTC shape | Direction and endpoint stops | Model length | Visible metre samples |
| --- | --- | ---: | ---: |
| 15085 | 108 from 1785 to 2716 | 1,632 m | 1,560 |
| 15086 | 108 from 2062 to 1785 | 1,391 m | 1,186 |
| 15087 | RED LINE from 6043 to 1774 | 9,446 m | 7,801 |
| 15088 | RED LINE from 1775 to 6031 | 8,553 m | 7,132 |

## Compatibility and checks

Run [south preparation](../MAP.md) in a separate working directory with the Nevada extract. No additional download or timetable file is required by the bake. The v1 cache uses 84,120 spare high bytes of its daylight exposure, starting at sample 11,264. Its checksum covers this block and all earlier metadata. Each coordinate has 1/32-sample precision. A zero word hides an obscured metre. Existing readers discard these high bytes. Earlier caches, missing data and mismatched timestamps leave the transit layer off. A detached or invalid route is disabled independently.

A headless Apple silicon release build with Blood 0.0.22 passed `blood test --release -k Terminal` and both `--south-check` and `--north-check` on newly baked and previous maps. The two terminal areas changed 2,076 day pixels and 5,608 night pixels in the source. The previous I-15 and gate metadata remained byte-for-byte identical. The old and new maps retained all 57 surveyed aircraft stands. Twenty of the 24 fixed proofs matched byte for byte, with changes limited to KLAS. Future road splits and service changes require rechecking the corridor and route identifiers before enabling a replacement sequence.
