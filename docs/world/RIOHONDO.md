# Rio Hondo at El Monte

At 407.991 km on the [Las Vegas to LA drive](I15ROUTE.md), I-10 passes
over a bend of Rio Hondo. The Drive and the LA basin view share a 639 m
replay of the current during the storm on 5 February 2024. Compare the
crossing at 21:56 UTC (13:56 PST) with the same time a week later.

| Local date | Drive | LA basin |
| --- | --- | --- |
| February 5 | [Ride over the river](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx) | [Watch the current](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17858516,1758471,7000,wx) |
| February 12 | [Same route](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707760152111,407991200,7000,wx) | [Same view](https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,17858516,1758471,7000,wx) |

```sh
./projector --drive-at 1707155352111 407991200 7000 --weather
./projector --la-weather 1707170160000 17858516 1758471 7000

./projector --drive-at 1707760152111 407991200 7000 --weather
./projector --la-weather 1707774960000 17858516 1758471 7000
```

Drive takes the departure time. Both trips reach the crossing 14,807,889 ms
later. LA takes the scene time. The current follows UTC independently of
the optional [archived atmosphere](WEATHERARCHIVE.md). Other times keep
the ordinary survey, which makes no assertion about when the river fell.

## How much water?

The [USGS main stem](https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-11101250/navigation/UM/flowlines?f=json&distance=5)
places the crossing on reach 22515012. For that reach the
[NOAA National Water Model v3](https://water.noaa.gov/about/nwm) gives
the following 21 UTC analyses. Only 5 February drives the replay.

| February 2024 | Model discharge (m3/s) | Model velocity (m/s) |
| --- | ---: | ---: |
| 4 | 1.68 | 0.51 |
| [5](https://storage.googleapis.com/national-water-model/nwm.20240205/analysis_assim/nwm.t21z.analysis_assim.channel_rt.tm00.conus.nc) | 69.53 | 1.62 |
| 12 | 7.92 | 0.85 |

[USGS 11101250](https://waterdata.usgs.gov/monitoring-location/USGS-11101250)
[recorded](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-11101250&parameter_code=00060&datetime=2024-02-04T00:00:00Z/2024-02-13T00:00:00Z&limit=1000)
3,280 and 3,390 ft3/s at 21:45 and 22:00 on the 5th, and
11.3 ft3/s at 21:45 on the 12th. This is storm context only. The gauge is
about 2.62 km downstream and [two tributaries](https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-11101250/navigation/UT/flowlines?f=json&distance=5)
(22515818 and 22515016) join in between. NOAA assimilates observations,
so a gauge comparison is not an independent test of model accuracy.

Nine hourly [channel analyses](https://www.nco.ncep.noaa.gov/pmb/products/nwm/nwm.t00z.analysis_assim.channel_rt.tm00.conus.nc.shtml)
from 14 through 22 UTC enter at the archived object's Last-Modified time.
The first was available by 14:44:54 and the 21 UTC sample by 21:43:12.
The display blends forward over eight minutes after each update, integrating
velocity along the surveyed bend. This makes a seek reproducible. The bed
updates every ten seconds and fades over 15 minutes at either end, stopping
at 23:00 UTC. Highlights move at 0.8x zoom and above during full coverage.

## Where it goes

The [USGS 3DEP point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
is a [2023-24 terrain survey](https://www.fisheries.noaa.gov/inport/item/80274).
At 20 m intervals the verifier finds the low, level channel floor, using
the 15th percentile of ground elevations and transverse medians within
0.31 m above it. Four obscured sections are interpolated under the deck.
Smoothing and a 2 m inset on both sides give 33 pairs of banks in UTM
11N, widths 20.2 to 36.7 m and floor elevations from 77.16 to 74.79 m.

All 8,200 ground returns inside the strip fall within 0.5 m above the
higher local floor. The bridge exclusion covers all 1,147 deck returns
there. A 13 m margin tones down blue spill on the adjacent slopes. Water
stays inside the inset strip and fades over 64 m at both ends. Flow
modulates the wetted width between 93 and 100 percent. Width, color and
ripples are illustrative. The sources give no instantaneous waterline,
local depth or road conditions.

## Recheck

Use Python 3.12 with h5py, laspy, lazrs, numpy, pyproj and shapely.
Fetch once into an external cache (about 67 MiB). Omit `--fetch` for an
offline rerun. No download occurs during rendering.

```sh
python3 tools/terrain/rio_hondo.py ../rio-hondo-cache --fetch
blood test --engine native --release --guard -k 'Rio Hondo'
```

The [verifier](../../tools/terrain/rio_hondo.py) checks 865 approved
quarter-hour observations and the reach connections. It rebuilds both
[Blood tables](../../src/riohondo.blood) from [pinned inputs](../../tools/terrain/rio_hondo_inputs.txt),
26 lidar nodes and 11 NetCDF prefixes, checking units, times, feature IDs
and coverage. The tests exercise time gates, bridge and foreground
protection, motion, rewind and agreement of the combined Drive pass with
the two LA passes.
