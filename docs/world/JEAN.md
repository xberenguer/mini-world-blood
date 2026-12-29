# A rainy Saturday north of Jean

Follow the southbound car at [16:22 PDT on September 2, 2023](https://xberenguer.github.io/mini-world-blood/drive/#trip=1693695266798,1653202,14000,wx).
Across the median, two cars and a truck pass through the three
northbound lanes. The [7× view](https://xberenguer.github.io/mini-world-blood/drive/#trip=1693695266798,1653202,7000,wx)
shows more of the approach. The simulation keeps the southbound trip
and arrival time unchanged. This historical scene gives no current
travel information.

| Aug 26 · dry lanes | Sep 2 · 13 mm/h |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693090466798,39553500,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean-quiet.webp"><img src="../gallery/weather-drive-jean-quiet.gif" alt="The Jean freeway survey one Saturday earlier under clear skies" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693695266798,39553500,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean.webp"><img src="../gallery/weather-drive-jean.gif" alt="Wet asphalt and two cars passing a northbound truck in rain" width="100%"></picture></a> |

## Wet pavement in the drive

Watch the truck on the right as it passes. White glints travel just
ahead of the cab. A broken red reflection sits below the rear lamps.
At speed, the two rear wheel tracks throw up a short fan that drifts
with the crosswind. Stop and the spray disappears, while the brake
lamps can still reflect in wet asphalt.

The [surface and spray model](../../src/triprain.blood) samples the
local weather at each vehicle and road segment. The 1 km radar grid
gives the rain rate. Recent reports can leave a weaker sheen after
rain ends. The [FHWA pavement spray study](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/ltpp/15062/index.cfm)
describes the roles of vehicle speed and surface water. Film thickness,
puddle positions, lamp use and plume size are estimates. Snow alone
produces no water spray. Zoom out below 2× and the small effects fade.

## What the detector saw

In [RTC FAST Freeway Flow Sensors](https://bugatti.nvfast.org/Detectors.aspx)
select Las Vegas, I-15 NB, detector `443_1_344` near 35.80191, −115.31241.
Choose Volume Time Series Plot and View Table. Set both dates to September
2, 2023 and start at 16:00. Repeat for August 26 and September 9. For each
quarter from 16:00 through 16:30, lanes 1–3 had positive speed and volume,
all 15 polls and zero failures. [FAST's guide](https://bugatti.nvfast.org/Help/Help_Detectors.htm)
numbers lanes from the median. The table credits © Nevada Department
of Transportation. Only derived motion coefficients enter the viewer.

| Saturday at 16:15 | Northbound vehicles in 15 min | Representative speed | Estimated vehicles per mile |
| --- | ---: | ---: | ---: |
| August 26 | 349 | 80.9 mph | 17.2 |
| September 2 | 407 | 52.1 mph | 31.3 |
| September 9 | 361 | 79.3 mph | 18.2 |

Sum each lane's volume divided by its speed, then multiply by four for
estimated density. Divide total hourly flow by this density to obtain the
representative speed. The same detector gave 68.7 mph at 16:00 and 66.5
at 16:30 on September 2. As at [Russell Road](../RUSSELLFLOW.md), FAST
does not specify a time zone or interval convention on the table. The
replay treats 16:15 as the start in Pacific time and applies this quarter
only, from 23:15 through just before 23:30 UTC.

At 23:22 UTC the [NOAA MRMS rate](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20230902/MRMS_PrecipRate_00.00_20230902-232200.grib2.gz)
sample was 13.0 mm/h. The [GOES-18 mask](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2023/245/23/OR_ABI-L2-ACMC-M6_G18_s20232452316170_e20232452318543_c20232452319459.nc)
ending at 23:18:54 UTC gave 100% cloud cover. Use the [historical
reader](WEATHERARCHIVE.md) at each date's 23:22 UTC and check column 332,
row 68 of the kilometre grid. Both neighbouring Saturdays gave 0 mm/h
and 0% cloud there. The September 2 radar observation reached the archive
163 seconds after its measurement time. The [regional flood district](https://gustfront.ccrfcd.org/pdf_arch1/Flood%20Event%20Reports/2023%20Storm%20Reports.pdf#page=47)
also documented storms in the area. Rain and slower traffic coincided.
The comparison cannot separate weather from [Labor Day weekend](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/)
or other influences.

## How the replay moves cars

The detector projects to metre 386,942.3 of the [northbound survey](I15RETURN.md),
opposite southbound metre 39,553.5. Its pin is about 18 m from the
northbound survey, 40 m from southbound and 6.5 m from the drawn northbound
road centre. [OpenStreetMap way 33173910](https://www.openstreetmap.org/way/33173910/history)
had three northbound lanes at 23:22 UTC that day. For a dated check,
query `way(33173910);out tags geom;` in Overpass with
`[date:"2023-09-02T23:22:00Z"];`. Geometry © OpenStreetMap contributors,
[ODbL 1.0](https://www.openstreetmap.org/copyright).

The [speed adjustment](../../src/tripjean.blood) is tied to the clock
even with weather off. Convert each lane's measured mph to m/s with
0.44704, divide by its [ordinary speed](../../src/tripdemand.blood) and
subtract from one. Apply that loss within 210 m of the detector in
the ordinary distance clock. Ease it in and out over 90 seconds at the
quarter boundaries. The approach, brake lamps and recovery are modeled.
Cars briefly run faster outside the slow section and return to their
usual positions within 1,300 m on each side.

Each scheduled vehicle keeps its lane, identity and crossing time.
The simulated admissions sum to 438.8, about 8% above the 407 measured
crossings. This sum includes fractional weights for marginal slots before
rendering. The modeled representative speed is 52.1 mph at full strength
and 53.0 mph including both transitions. During the middle twelve minutes
the average weighted number within 100 m of the detector rose by 19%
against the same simulation with ordinary speeds.

## Checks

Run `blood test --engine native --release --guard -k 'Trip opposing'`
and repeat with `-k 'Trip rain'`.
Use the [drive files](DRIVE.md), including the optional return survey.
For the three sky samples, supply the matching historical MWX1 packets
in chronological order as `regional-skies.bin`. Omit `--weather` for a
traffic-only comparison.

```sh
./projector --drive-at 1693695266798 39553500 7000 --weather
./projector --drive-view 1693695266798 1654702 14000 --weather
./projector --drive-at 1693090466798 39553500 7000 --weather
./projector --drive-at 1694300066798 39553500 7000 --weather
```

A 10 Hz sweep of all candidate slots over the quarter checked 1,723,494
positions. Minimum same-lane centre spacing was 26.98 m. Peak absolute
acceleration was 1.04 m/s². A separate 0.1 m sweep matched the pavement
throughout the affected stretch and 20 m beyond both ends. The September 2
frame changed at 1.5×, 7× and 14×. Both comparison Saturdays kept their
original frames at 7×.
