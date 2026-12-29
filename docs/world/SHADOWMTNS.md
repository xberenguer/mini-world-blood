# Air temperature near I-15

[Shadow Mtns](https://wcc.sc.egov.usda.gov/nwcc/site?sitenum=2186) is a
USDA NRCS Soil Climate Analysis Network station, 2186:CA:SCAN (DWMC1).
The published station elevation is 3,580 ft (1,091 m). The three replay
locations span about 796 to 1,423 m of terrain in the 8 m USGS survey.
Hover over the weather line for the source, observation time and distance.
These measurements cannot establish pavement temperature, snow or ice.

| Replay | Observation UTC | Expires UTC | Air °F | Station distance |
| --- | --- | --- | ---: | ---: |
| [Ivanpah](IVANPAH.md) · 64.25 km | 2023-08-28 18:00 | 19:00 | 93.0 | 32.1 km |
| Ivanpah | 2023-09-07 18:00 | 19:00 | 87.6 | 32.1 km |
| [Halloran hold](HALLORAN.md) · 111.81 km | 2024-02-08 13:00 | 14:00 | 33.1 | 9.8 km |
| Halloran reopening | 2024-02-08 15:00 | 16:00 | 31.3 | 9.8 km |
| [Mountain Pass](I15SNOW.md) · 88.8 km | 2024-02-09 18:00 | 19:00 | 41.4 | 14.5 km |
| Mountain Pass | 2024-02-12 18:00 | 19:00 | 45.5 | 14.5 km |

### Same car, two temperatures

| 05:00 PST · 33.1 °F | 07:28 PST · 31.3 °F |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx"><img src="../gallery/weather-drive-halloran.webp" alt="An orange car waits in the southbound queue beneath the dark ridgeline"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-release.webp"><img src="../gallery/weather-drive-release.gif" alt="The same car starts moving after dawn at Halloran"></picture></a> |

On February 8, 2024 the same station reported colder air as the sun
came up. Select either picture and compare the times on the drive clock.
The queue follows the [reported closure](HALLORAN.md). The thermometer
does not decide when the highway reopens.

### Two more stops

| Ivanpah · August 28 | Ivanpah · September 7 |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693245348364,64250000,3500,wx"><img src="../gallery/weather-drive-ivanpah-dry.webp" alt="Dry ground beside I-15 along Ivanpah on August 28"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1694109347983,64250000,3500,wx"><img src="../gallery/weather-drive-ivanpah.webp" alt="Water in the shallow basin beside I-15 on September 7"></a> |

The orange car reaches the lakebed just after 11:34 AM PDT. Shadow Mtns
uses Pacific standard time all year. Its 10 AM standard-time reading was
taken at 18:00 UTC, about 34 minutes before either view.

| Mountain Pass · February 9 | Mountain Pass · February 12 |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707500399968,88800000,3500,wx"><img src="../gallery/weather-drive-snow.webp" alt="Patches of snow beside Mountain Pass on February 9"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707759599968,88800000,3500,wx"><img src="../gallery/weather-drive-thaw.webp" alt="The same slope three days later"></a> |

At Mountain Pass the road is about 330 m above the air sensor.
[Satellite snow cover](I15SNOW.md) and the roadside survey set the
appearance of the ground. A station reading above freezing can coexist
with snow on a slope.

## Historical lookup

`trip_shadow_air(bundled, ms, east, north)` takes the car's scene time in
UTC milliseconds and absolute WGS84 / UTM zone 11N metres (EPSG:32611).
The station metadata gives 35.46607 N, 115.71510 W. Treating those degrees
as WGS84 gives 616584 E, 3925489 N to the nearest metre. The station
response does not specify an original survey datum or a vertical datum.
The lookup reports planar distance to that point, without an elevation
correction. The display rounds to 0.1 km.

Pass true only for the bundled historical replay. A result contains
`at`, `expires`, `tenths_f` and `range_m`. Use `trip_shadow_label` for a nearby
station label. Outside the 48 km radius, in a missing hour or with replay
off, clear any previous reading. Each value applies on
`[at, at + 3600000)`, including after a backward seek. This one-hour
display limit follows the sampling interval. The timestamps describe
observations. The archive supplies no receipt clock for this lookup.
These 17 archived SCAN readings require no download at runtime.
They have no effect on the scene or the interpolation between airfields.
The highway uses the closer eligible thermometer when this station and
an airport both report. Local files and live data never enable the
archived SCAN temperatures. For native captures try the same views.

```sh
./projector --drive-view 1707392700000 4530000 14000 --weather
./projector --drive-view 1707392700000 13379000 14000 --weather
./projector --drive-at 1707500399968 88800000 3500 --weather
```

## Check the source

USDA NRCS National Water and Climate Center, [Air and Water Database](https://wcc.sc.egov.usda.gov/awdbRestApi/swagger-ui/index.html),
retrieved 2026-12-29. [USDA-4252](https://catalog.data.gov/dataset/soil-climate-analysis-network-scan)
lists the SCAN data as public domain. The source is provisional. The checker
pins the responses so a revision requires review.

The five windows include one preceding and one following hour around the
selected replays, with hourly coverage between the two Halloran views.
Use hourly air temperature at observation (TOBS), accepted only when the
original and current values match and both quality flags are V. SCAN uses
[local standard time](https://www.nrcs.usda.gov/wps/portal/wcc/%21ut/p/z0/04_Sj9CPykssy0xPLMnMz0vMAfIjo8ziLSycTQz9TQx83E2NjA0CjRz9DJ19vI0MnI30C7IdFQHGjjnj/).
For this station add eight hours all year, including the August and
September replays. One example is the [February 9 TOBS response](https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets=2186:CA:SCAN&elements=TOBS&duration=HOURLY&periodRef=END&returnFlags=true&returnOriginalValues=true&beginDate=2024-02-09%2009:00&endDate=2024-02-09%2011:00).

Use a cache outside the checkout. The first command fetches six public
JSON responses totaling 3,387 bytes if absent. The second works offline.

```sh
python3 tools/weather/check_shadow_air.py ../scan2186 --download
python3 tools/weather/check_shadow_air.py ../scan2186
blood test --engine native --guard -k 'Shadow Mtns'
```
