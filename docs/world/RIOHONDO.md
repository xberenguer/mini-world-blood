# Rio Hondo at El Monte

At 407.991 km on the [Las Vegas to LA drive](I15ROUTE.md), I-10 passes
over a bend of Rio Hondo. The Drive and the LA basin view share a 639 m
stretch of channel. Look for a narrow current on February 4, the much
wider storm runoff on February 5 and quieter water on February 12.
Each view shows the crossing at 21:56 UTC (1:56 p.m. PST).

| Local date | Drive | LA basin |
| --- | --- | --- |
| February 4 | [Before the storm peak](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707068952111,407991200,7000,wx) | [Look down at the channel](https://xberenguer.github.io/mini-world-blood/la/#view=1707083760000,17858516,1758471,7000,wx) |
| February 5 | [Ride over the river](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx) | [Watch the current](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17858516,1758471,7000,wx) |
| February 12 | [Same route](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707760152111,407991200,7000,wx) | [Same view](https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,17858516,1758471,7000,wx) |

```sh
./projector --drive-at 1707068952111 407991200 7000 --weather
./projector --la-weather 1707083760000 17858516 1758471 7000

./projector --drive-at 1707155352111 407991200 7000 --weather
./projector --la-weather 1707170160000 17858516 1758471 7000

./projector --drive-at 1707760152111 407991200 7000 --weather
./projector --la-weather 1707774960000 17858516 1758471 7000
```

Drive takes the departure time. All three trips reach the crossing 14,807,889 ms
later. LA takes the scene time. The current follows UTC independently of
the optional [archived atmosphere](WEATHERARCHIVE.md). Between samples on different
days, the surveyed concrete channel stays visible without an animated
current. This makes no claim about when the river ran dry.

| February 5 · Storm flow | February 12 · Narrow current |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17858516,1758471,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-rio.webp"><img src="../gallery/weather-la-rio.gif" alt="Storm water and rain at the Rio Hondo crossing in El Monte" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,17858516,1758471,7000,wx"><img src="../gallery/weather-la-rio-week.webp" alt="A narrow channel under the same pair of express lanes a week later" width="100%"></a> |

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707083760000,17858516,1758471,7000,wx"><img src="../gallery/weather-la-rio-before.webp" alt="Narrow current before peak runoff on February 4" width="50%"></a>

February 4 at the same hour, before the peak. Compare the pale bed on
either side of the stream. The [express lanes](ELMONTE.md) span the channel.

## How much water?

The [USGS main stem](https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-11101250/navigation/UM/flowlines?f=json&distance=5)
places the crossing on reach 22515012. For that reach the
[NOAA National Water Model v3](https://water.noaa.gov/about/nwm) gives
the following 21 UTC analyses. Each applies to its own day.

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

On each date, nine hourly [channel analyses](https://www.nco.ncep.noaa.gov/pmb/products/nwm/nwm.t00z.analysis_assim.channel_rt.tm00.conus.nc.shtml)
from 14 through 22 UTC enter at the archived object's Last-Modified time.
On February 5, the first was available at 14:44:54 UTC and the 21 UTC
sample at 21:43:12. At the crossing, [radar](MOJAVEWEATHER.md) gave
4.90, 1.80 and 2.50 mm/h at 20:56, 21:56 and 22:56 UTC. The river
follows flow from the upstream catchment even as local rain eases.
The display blends forward over eight minutes after each update, integrating
velocity along the surveyed bend. This makes a seek reproducible. The water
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
stays inside the inset strip and fades over 64 m at both ends. The
[Corps of Engineers](https://www.spl.usace.army.mil/Portals/17/docs/LeveeSafetyProgram/Rio_Hondo_Upper_4_Levee_System_PIR_No1_ES_M_20140123.pdf#page=2)
describes a concrete-lined reach. The model shows a broad wet strip
on February 5 and a narrower one with gentler highlights on the two
quieter days. Width, color and ripples are illustrative. The sources give no instantaneous waterline,
local depth or road conditions.

## Recheck

Use Python 3.12 with h5py, laspy, lazrs, numpy, pyproj and shapely.
Fetch once into an external cache (about 145 MiB). Omit `--fetch` for an
offline rerun. No download occurs during rendering.

```sh
python3 tools/terrain/rio_hondo.py ../rio-hondo-cache --fetch
blood test --engine native --release --guard -k 'Rio Hondo'
```

The [verifier](../../tools/terrain/rio_hondo.py) checks 865 approved
quarter-hour observations and the reach connections. It rebuilds both
[Blood tables](../../src/riohondo.blood) from [pinned inputs](../../tools/terrain/rio_hondo_inputs.txt),
26 lidar nodes and 27 NetCDF prefixes, checking units, times, feature IDs
and coverage. The tests exercise time gates, bridge and foreground
protection, motion, rewind and agreement of the combined Drive pass with
the two LA passes.
