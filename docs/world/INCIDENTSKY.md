# The sky at two I-15 incidents

These short observations belong to the historical **weather replay**.
They use the clock and position of the southbound car. Neither weather
nor cloud cover changes the traffic timetable. The separate road reports
explain the [Barstow merge](BARSTOW.md) and [Halloran hold](HALLORAN.md).

| Replay camera, Pacific time | MRMS at the car | GOES-18 sky | Local observation window, end excluded |
| --- | ---: | --- | --- |
| [Barstow, February 6, 2024 at 13:15:30](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707245610000,8520000,7000,wx) | 1.90 mm/h | Cloudy | 13:15:00–13:16:00 |
| [Halloran Summit, February 8 at 05:00:30](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx) | 0.00 mm/h | Clear | 05:00:00–05:01:00 |
| [Halloran reopening, February 8 at 07:27:59](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,7000,wx) | 0.00 mm/h | Cloudy | 07:27:30–07:28:24 |

At Barstow, look for darker pavement and light rain as the northbound
traffic merges. The rate varies by location. It cannot establish the
depth or exact position of standing water. The first Halloran view
remains clear and dark. Radar estimated no precipitation near the car
during these two Halloran samples. The earlier snow report explains
the hold, but does not establish falling snow at either replay time.

## Source times and scope

Derived from NOAA [Multi-Radar/Multi-Sensor System](https://registry.opendata.aws/noaa-mrms-pds/)
PrecipRate and [Geostationary Operational Environmental Satellites](https://registry.opendata.aws/noaa-goes/)
GOES-18 ABI-L2-ACMC, accessed December 29, 2026. These reprojected
and filtered observations and their visual interpretation are independent
of NOAA. No NOAA affiliation or endorsement is implied.

| February 2024 UTC | MRMS valid | MRMS posted | GOES scan end | GOES posted |
| --- | --- | --- | --- | --- |
| 6, 21:15:00 | 21:12:00 | 21:14:44 | 21:08:54.5 | 21:10:07 |
| 8, 13:00:00 | 12:56:00 | 12:58:45 | 12:53:54.7 | 12:54:59 |
| 8, 15:27:30 | 15:24:00 | 15:26:41 | 15:23:54.7 | 15:24:58 |

Each pair uses the latest eligible rate and mask by the beginning of
the window, taking S3 Last-Modified as the publication proxy. Keep
that pair fixed for the short interval. No future readings. A rate
expires after ten minutes and the mask after twenty. The two Halloran
samples do not cover the intervening hours.

The [sampling code](../../src/tripincidentsky.blood) requires a matching
incident, no ordinary fresh station or regional scan, and a car inside
the following half-open EPSG:32611 bounds, in metres.

| Site | Easting | Northing |
| --- | --- | --- |
| Barstow | [498000, 501000) | [3859000, 3862000) |
| Halloran | [608000, 611000) | [3917000, 3920000) |

Each 3 km square has a 1 km border to support visible surroundings.
Use the existing [Mojave projection and quality checks](MOJAVEWEATHER.md).
The rate at each 1 km cell center is stored losslessly in tenths of
mm/h for these samples. The [ABI clear sky mask](https://www.nesdis.noaa.gov/our-satellites/currently-flying/goes-east-west/goes-r-series-data-products)
classifies each satellite pixel. The displayed fraction counts cloudy
or probably cloudy pixels among the valid 3 × 3 neighbors. Each of these
windows has a uniform central class and fraction. All other cells and
products stay missing. Rain streaks, pavement tone and light are
illustrative. No archived regional file changes.

## Repeat the checks

Use the Python dependencies in the Mojave guide and an external cache.
The first command permits fetching six SHA-256-pinned objects, about
10 MB total. Omit `--fetch` for subsequent offline checks. Compare the
reported times, mask states and row-major rates with the Blood constants.

```sh
python3 tools/weather/incident_skies.py "$CACHE" --fetch
python3 tools/weather/incident_skies.py "$CACHE"
blood test --engine native --release --guard -k "Incident skies"
./projector --drive-view 1707245610000 8520000 7000 --weather
./projector --drive-view 1707392700000 4530000 14000 --weather
./projector --drive-view 1707392700000 13379000 7000 --weather
```

The weather summary shows MRMS and GOES ages in whole seconds. At the
three linked clocks the age pairs are 210 and 395, 270 and 395, then
239 and 244. Removing the archive or using a separate local weather file
leaves these incident observations off.
