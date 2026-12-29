# Snow beside the Halloran queue

| Before sunrise · queue | After sunrise · release |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx"><img src="../gallery/weather-drive-halloran.webp" alt="Snow between shrubs outside the line of stopped vehicles" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-release.webp"><img src="../gallery/weather-drive-release.gif" alt="Southbound cars start to move with patches of snow still beside the roadway" width="100%"></picture></a> |

[Still after the release](../gallery/weather-drive-release.webp) · The snow remains outside the travel lanes.

In the [February 8, 2024 replay](HALLORAN.md), look between the shrubs
beside the interstate [before sunrise](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx)
and [as traffic starts to move](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,7000,wx).
Both [local radar samples](INCIDENTSKY.md) give zero precipitation at
the car. The estimate of snow already on the ground uses separate evidence.

## What was reported and what is modeled

The [NWS Las Vegas storm report archived by Iowa State](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=VEF&sts=2024-02-08T09:00Z&ets=2024-02-08T10:00Z&fmt=csv)
lists an estimated three inches of new snow near Halloran Summit at 09:20
UTC. This law enforcement report supports the presence of snow near I-15.
It gives no measured depth on either the road or the shoulders. The
[NOAA Storm Events archive](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/)
also describes new snow in event 1162703. Its 07:38 PST end for the wider
weather event is ten minutes later than the explicit 07:28 reopening
in the local report. The [traffic clock](HALLORAN.md) keeps the latter.

The [NOAA High-Resolution Rapid Refresh model](https://registry.opendata.aws/noaa-hrrr-pds/)
was accessed on December 29, 2026 through NOAA Open Data Dissemination.
Its 3 km grid cannot resolve roadside patches. The filtered estimates
and illustration here are project interpretations. NOAA does not endorse
this replay.

| Feb 8 UTC cycle | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Central cell modeled ground depth in mm | 0 | 1 | 11 | 35 | 43 | 43 | 40 | 39 | 39 |

Each update starts at the public object's Last-Modified time, a proxy
for when that analysis became available. The [Blood pass](../../src/triphalloranground.blood)
eases from the preceding values over ten minutes. At 05:00:30 PST the
latest analysis was the 12 UTC cycle, posted at 12:49:51 UTC. At 07:27:59
PST it was the 14 UTC cycle, posted at 14:49:01 UTC. In each case all nine
cells around the report had full modeled cover.

The bundled replay permits this local effect from 00:49:03 to 08:30 PST
on February 8, including the approach and the period after reopening.
It fades over the last 15 minutes. The cutoff limits the illustration
and makes no claim about the time of melting. Disabling the archive
removes this effect. The [Mountain Pass survey](I15SNOW.md) starts
separately on February 9.

## Ground detail

Interpolate the nine cell centers bilinearly around the report's rounded
coordinate, 35.40° N, 115.79° W. The local Lambert approximation stays
within 0.02 m of the full projection at sampled points within 1,300 m of
(609877.2, 3918075.2) m in UTM 11N. This checks projection arithmetic
only. The location and modeled snow remain much coarser.

The [8 m ground survey](TRIPRELIEF.md) supplies slope, elevation and
material. Within this radius, 80,860 of 82,966 cell centers qualify after
excluding water, developed surfaces and missing heights. The 5th and
95th elevation percentiles of those cells are 1,232.25 and 1,274.5 m.
The renderer uses these rounded bounds to favor higher terrain. It varies
the tint with each cell's fixed grain, the sun and cloud cover. Opacity
scales with the square root of modeled depth up to 48 mm and fades to
zero by 1,300 m. These choices suggest uneven cover without implying that
any fine patch was observed. Roads, bridge decks, plants and traffic
draw afterward. No treatment, plow, lane condition or active snowfall
is inferred.

## Reproduce the numbers

Use Python 3.12, NumPy, pyproj and Rasterio with GDAL GRIB support. Keep
the cache outside the checkout. Run once with explicit retrieval and
again offline. The optional `--maps` check takes the released `i15-land.bin`
and `i15-height.bin` directory to verify site counts and elevations.

```sh
python3 -B tools/weather/halloran_ground.py "$CACHE" --fetch
python3 -B tools/weather/halloran_ground.py "$CACHE" --maps "$DRIVE"
```

The [verifier](../../tools/weather/halloran_ground.py) requests 6,689,596
bytes across nine bounded ranges. For each CONUS `wrfsfcf00` cycle use
the archived [file index](https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.20240208/conus/hrrr.t12z.wrfsfcf00.grib2.idx)
from record 69 up to the start of record 71. [NCEP identifies](https://www.nco.ncep.noaa.gov/pmb/products/hrrr/hrrr.t00z.wrfsfcf00.grib2.shtml)
records 69 and 70 as surface snow cover in percent and depth in metres.
Check publication, digest, analysis time and units. Use zero-based columns
348–350 and rows 588–590, north to south. Keep depths only for 100%
cover, round to millimetres and compare the eight posting times and
72 values with the runtime. The 07 UTC analysis checks the bare start.

## Replay checks

With the [drive files](DRIVE.md) and the released archive, compare
`./projector --drive-at START 111810000 7000 --weather` with the same
command without `--weather`. None of these four trips waits in the queue.

| Departure UTC ms | Arrival at 111,810 m PST | Local ground tint |
| --- | --- | --- |
| 1707375600000 | 00:06:53 | Off |
| 1707379800000 | 01:16:53 | On |
| 1707403500000 | 07:53:43 | On |
| 1707406500000 | 08:45:58 | Off |

The off frames match byte for byte. All four preserve travel time and speed.
[Guarded tests](../../src/triphallorangroundtests.blood) check the time
limits, interpolation, protected materials and stable position at two
zooms. The [worker test](../../tests/drive.cjs) checks the stop, release and
pull-away against native captures. It also checks sky, incident, speed
and ground appearance on the open road with the archive on and off.
