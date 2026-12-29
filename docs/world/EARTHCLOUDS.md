# Earth cloud snapshots

| February 5 at 21:56 UTC | February 12 at 21:56 UTC |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-storm.webp" alt="Storm over the eastern Pacific and Southern California at 21:56 UTC" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-clear.webp" alt="More of Southern California visible at the same hour one week later" width="100%"></a> |

The optional global layer uses [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
model estimates. The independent satellite layer uses the [GOES-18](https://registry.opendata.aws/noaa-goes/)
observation already cached for [MWX1](MOJAVEWEATHER.md). Mini World
processes the public data for illustration. NOAA has not endorsed this
derivative. Do not use it for navigation or weather warnings.

## Reproduce

Use the MWX1 Python environment, an existing external directory `$work`
and its MWX1 inputs in `$work/raw`. Each GFS snapshot uses one index and
one HTTP range, under 1 MB total for the [three control hours](../../tools/weather/earth_cloud_inputs.txt)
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
