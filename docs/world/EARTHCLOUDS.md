# Earth cloud snapshots

| February 5 at 21:56 UTC | February 12 at 21:56 UTC |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-storm.webp" alt="Storm over the eastern Pacific and Southern California at 21:56 UTC" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-clear.webp" alt="More of Southern California visible at the same hour one week later" width="100%"></a> |

The optional global layer uses [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
model estimates. The independent satellite layer uses the [GOES-18](https://registry.opendata.aws/noaa-goes/)
observation already cached for [MWX1](MOJAVEWEATHER.md). Mini World
processes the public data for illustration. NOAA has not endorsed this
derivative. Do not use it for navigation or weather warnings.

## A storm over the Mojave

| 26 August | 2 September | 9 September |
| --- | --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1693092120000,35100000,-117000000,560000,1"><img src="../gallery/weather-earth-jean-aug.webp" alt="Clear skies over much of the desert west of I-15" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1693696920000,35100000,-117000000,560000,1"><img src="../gallery/weather-earth-jean-sep.webp" alt="A broad cloud band across the basin and mountains" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1694301720000,35100000,-117000000,560000,1"><img src="../gallery/weather-earth-jean-week.webp" alt="Broken cloud cover with much of the basin visible again" width="100%"></a> |

Open any image to look down from 560 km. All three Saturdays are at
23:22 UTC, or 4:22 p.m. Pacific daylight time in 2023. [Go down to
I-15 near Jean](JEAN.md) at the same instants to see the difference
in the rain rate and traffic. GOES-18 measures the cloud mask.
GFS estimates cover outside the observed area. The ASCII cloud
texture is simulated. A white cloud alone cannot tell you if it
was raining on the road.

[Download Earth with all 96 cloud comparisons](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html). Select February 5, 2024 at 21:45 UTC, then 21:56 UTC. The forecast hour stays fixed while the GOES view changes. The first scan was published after the selected instant, so the viewer labels it as a replay. The second was already available. Check the source readout for the scan and posting times.

The eight named skies come first. The other 88 instants are grouped by UTC date. The 96 [regional captures](WEATHER.md) span 57 GFS hours and 95 distinct satellite scans. In 60 cases the satellite product had been published by the scene time. In 36 it arrived 1–83 seconds later. These are historical reconstructions. They never qualify as current observations for a live request.

The regional and wider masks share a scan. The local grid retains cloud height and optical depth. Blood checks the paired records and uses the most recent eligible request in the same UTC hour. Both satellite grids expire 20 minutes after scan end. The model expires at the hour boundary. A failed download clears the previous comparison. The hosted viewer requests a missing hour again when you return to it.

## Reproduce

Use the MWX1 Python environment, an existing external directory `$work`
and its MWX1 inputs in `$work/raw`. Each GFS snapshot uses one index and
one HTTP range, under 1 MB total for the [pinned hours](../../tools/weather/earth_cloud_inputs.txt)
individually. Add `--offline` once those index and message pairs are cached.
The last command takes a single current snapshot. No account or polling.

```sh
python3 -B tools/weather/test_earth_clouds.py
tool=tools/weather/earth_clouds.py
for case in storm clear night
do
    python3 -B "$tool" "$work/$case-ecl.bin" --cache "$work/gfs" \
        --mwx "$work/$case.bin" --goes-cache "$work/raw" --ecm "$work/$case-ecm.bin"
    python3 -B tools/weather/check_earth_clouds.py "$work/$case-ecl.bin" "$work/$case-ecm.bin"
done
python3 -B "$tool" "$work/historical.bin" --at 1707170160 --cache "$work/gfs"
python3 -B "$tool" "$work/current.bin" --now
```

To reproduce the eight named pairs, start with a verified
[`regional-skies.bin`](MOJAVEWEATHER.md) and its original satellite cache.
Create the two output files in a fresh directory. For an offline rebuild,
add `--offline` after caching the GFS inputs once.

```sh
python3 -B tools/weather/earth_clouds.py "$work/earth-ecl.bin" \
  --replay "$work/regional-skies.bin" --goes-cache "$work/raw" \
  --cache "$work/gfs" --ecm "$work/earth-ecm.bin"
```

## All 96 comparisons

Download both numerical files from the [Earth history release](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-earth-history-20261229) into a new directory named `history` under `$work`. The [input manifest](../../tools/weather/earth_history_inputs.txt) and [builder](../../tools/weather/earth_history.py) describe the forecast products and scans. Use the full `regional-skies.bin` from the [observations archive](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip). The eight named pairs are also verified against their original hashes.

```sh
python3 -BS tools/weather/test_earth_history.py --generated "$work/history"
python3 -BS web/earth/history.py "$work/history" "$maps/regional-skies.bin" "$maps/earth-history"
```

Run these from the directory with `earth.bin`, the generated `earth-history` folder and optionally `earth-mojave.bin`. Use a new output folder when rebuilding.

```sh
./projector --earth-history 1707169500000 35100000 -117000000 560000
./projector --earth-history 1707170160000 35100000 -117000000 560000
```

The browser downloads one hour at a time from the site. The offline page holds all 57 hours locally. Each hour contains a single common forecast grid with separate request headers, wider satellite swaths and complete local observations.

## Fields and timing

Both files are little endian. The 64-byte header is a magic followed by
15 u32s. Each node stores one byte, 0–100 percent cover. ECM1 uses 255
for no observation. A final u32 CRC32C covers all preceding bytes.

| Header words | Global model ECL1 | Satellite ECM1 |
| --- | --- | --- |
| 1–7 | 1038308, 4326, 1440, 721, 4, 1, 1 | 61508, 4326, 384, 160, 4, 1, 18 |
| 8 | UTC request seconds | UTC request seconds |
| 9–10 | Valid UTC hour, next hour | Whole scan end second, end + 1201 |
| 11–12 | Cycle UTC, product S3 Last-Modified | Scan start UTC, product S3 Last-Modified |
| 13–15 | Mode, 0, 0 | Mode, 1420, 144 |

Mode 0 records a historical request. Mode 1 records `--now` or a
publication-aware MWX1 request. Both require archive availability by the
requested second. Begin display at the request. Word 10 is exclusive.
GFS gives an [instantaneous, whole-column forecast](https://www.nco.ncep.noaa.gov/pmb/products/gfs/gfs.t00z.pgrb2.0p25.f003.shtml)
or [cycle analysis](https://www.nco.ncep.noaa.gov/pmb/products/gfs/gfs.t00z.pgrb2.0p25.f000.shtml).
Holding it through the hour is a display convention. Require both index
and model by the cutoff. If the latest six-hour cycle is not available,
use the prior one for the same hour. Maximum lead is 11 h.

Global nodes are at `x = 4 * (longitude + 180)`, `y = 4 * (90 - latitude)`.
Wrap integer x modulo 1440 and clamp y to 0–720. Use `64 + 1440*y + x`.
For ECM1, use `u = (x + 20) % 1440`, `v = y - 144` and `64 + 384*v + u`
inside the smaller rectangle. Interpolate usable neighbours only.
Prefer satellite measurements where available. The scan must match all
122,880 MWX1 centre classifications and neighbourhood percentages.
A quarter-degree sample requires the full cell, a good centre and 73
good taps of 81. It counts probably cloudy and cloudy as covered.

### On-demand observations

The [browser](EARTHVIEW.md) computes both grids from one [GOES-18
mask](GOESMASK.md). It pairs the swath with a cloud-only [MWX1](MOJAVEWEATHER.md)
record for the same request, acquisition and posting. GFS fills unknown
cells. Blood blends in the local grid between 2,000 and 600 km altitude
and fades its edges over 12 km. The two satellite layers share the
stricter regional expiry at 1,200,000 ms from the whole scan end second.

An observation posted after the selected second is eligible only in a
historical view. In that case the transient swath uses `ECW1`, with
the same size, grid, timestamps and CRC as ECM1. Words 13–15 are 2,
retrieval UTC seconds and 0. Retrieval must follow or equal publication.
The [web bridge](../../web/earth/bridge.blood.in) checks the pair before
drawing. Existing ECM1 files keep their publication rule.

### Comparing the satellite layer with the ground

Look southeast of Barstow at 23:22 UTC on September 9, 2023. Both views
use the GOES-18 scan ending at 23:18:55 UTC. These cameras show about
65 metres per sample at the centre. Compare the gaps along the northern
edge of the cloud bank with the exposed ridges on the regional map.

```sh
./projector --earth-weather 1694301720000 34679166 -116721636 63050
./projector --mojave-weather 1694301720000 525500 3837500 65
blood test --engine native --release --guard -k 'Earth cloud' -k 'Regional cloud'
```

Earth now uses the same four [MWX1](MOJAVEWEATHER.md) measurement
centres and clear-edge taper as the regional map. In the local layer,
it blends the optical effect of each column, including any measured
depth, cloud-top relief and estimated sunward shading. The fade occurs
on the cloudy side of a clear cell. An incomplete group of four keeps
the wider sky layer. A mask-only scan has no height or depth effect.

The readout keeps the original cell and observation time. Brightness,
texture and shading are illustrative. The satellite cannot locate a
cloud base or a ground shadow exactly. The surface view also accounts
for nearby station reports, rain and mist.

### Reusing the four measured columns

At the [112 km storm view](https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35100000,-117000000,112000,1),
adjacent rays share 94% of their regional measurement sites. The
renderer keeps four columns for the current frame. Each ray still
interpolates its own cover, slope and optical response. It projects
toward the sun again and reuses that result only inside the same
kilometre cell. A different source also invalidates the result. A new
frame starts empty, so changing the clock or scan cannot retain an old
shadow.

These measurements cover the 5 February 2024 storm at 21:56 UTC above
35.1° N, 117° W. Each row counts billions of CPU instructions retired
for one Mac process, including local survey reads, all 96 regional
records, ASCII conversion and PPM output. The two versions produced
matching bytes. The 560 km view uses the 800 m terrain. The other
three also have the 200 m survey available.

| Camera height | Before reuse | With reuse | Reduction |
| ---: | ---: | ---: | ---: |
| 45 km | 9.585 | 8.445 | 11.9% |
| 112 km | 10.600 | 9.502 | 10.4% |
| 212 km | 11.548 | 10.497 | 9.1% |
| 560 km | 8.589 | 8.325 | 3.1% |

At 112 km both runs used about 218 MiB peak memory. With clouds off,
instruction counts rose by 0.29% above the Strip and 0.02% over Mount
Baldy. To repeat the middle view on macOS, use the same [Earth and
Mojave packs](EARTHMOJAVE.md#rebuild-and-verify-the-supplement) for
both builds and run from the public data directory.

    /usr/bin/time -lp "$projector" --earth-weather 1707170160000 35100000 -117000000 112000

A separate Mac test alternated the two render calls in one process.
All 136 frame pairs matched before ASCII conversion, including a night
scan, the boundary, a return and a clear control. Across eight cameras
and five pairs per camera in each mode, the median change in render
time was −8.8% held, −4.1% during gestures and −4.9% panning. Some
individual runs were slower under concurrent load. These timings cover
the surface computation only. They exclude file reads, conversion and
display presentation.

The [worker timing test](EARTHMOJAVE.md#work-skipped-beneath-the-visible-layer)
matched all 138 full RGBA frames before and after this change, including
gesture previews and returns. The storm pan at 112 km took a median
613 ms in that run, down from 702 ms. All six public data archives
were identical. The staged page grew by 1,556 bytes.

## Checks

| UTC request | Cycle and lead | Model arrival UTC | Area-weighted global cover | Paired gzip bytes |
| --- | --- | --- | ---: | ---: |
| 2024-02-05 21:56:00 | 18Z + 3 h | 21:32:33 | 64.72% | 418,885 |
| 2024-02-12 21:56:00 | 18Z + 3 h | 21:34:32 | 63.79% | 414,688 |
| 2026-12-29 11:21:22 | 06Z + 5 h | 09:30:28 | 66.06% | 439,115 |

Each model has 1,038,240 valid nodes. Each observed footprint has 36,318
nodes (4.43% of Earth), including eight rows crossing the date line.
The 9 by 9 quadrature compared with 17 by 17 differed by at most 0.61
percentage point on average per scene, with a 95th percentile of 3.
Satellite and model differences averaged 21–28 points over the overlap.
They represent different times, spatial footprints and methods. At the
nighttime Las Vegas airport control GFS gave 79% and GOES gave 0%.

Across 96 archived scans and one publication-time check, the browser
matched all 5,959,680 quarter-degree cells,
including unknowns, against the [Python producer](../../tools/weather/earth_clouds.py).
Replaying the two February NOAA inputs with the bundled observations
disabled reproduced the full 11,700 km comparison frames byte for byte.
