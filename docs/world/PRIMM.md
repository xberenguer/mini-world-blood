# A long wait at Primm

Follow the orange car on I-15 south at [01:00:38 PST, February 22, 2023](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,2264927,14000,wx).
Watch it brake behind the queue. A [northbound car](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,2366927,14000,wx)
passes on the other carriageway. Skip ahead to [05:00:47](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,16673927,7000,wx)
to watch the rows start moving. This reconstruction follows one possible
wait. It gives no current travel information.

## Why the driver stops

| 01:00 · approaching the line | 05:00 · modeled restart |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,2264927,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-primm.webp"><img src="../gallery/weather-drive-primm.gif" alt="Brake lights in a southbound queue at Primm" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,16673927,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-primm-release.webp"><img src="../gallery/weather-drive-primm-release.gif" alt="The line starts to move in the estimated reopening window" width="100%"></picture></a> |

Times are Pacific standard time, UTC−8. The simulation checks when the
ordinary southbound trip would reach West Primm Boulevard at route metre
62,006.22. A car due there in either interval waits upstream of the exit.
Only the public historical replay enables these controls. Turning weather
off or selecting a separate local report restores the ordinary timetable.

* On February 21 the [Las Vegas National Weather Service storm report](https://mesonet.agron.iastate.edu/api/1/nwstext/202302230344-KVEF-NWUS55-LSRVEF)
  places the NDOT southbound closure at Primm at 21:46 due to high winds.
  Its later California report covers the stretch north from Nipton Road.
  [FOX5's account of both closures](https://www.fox5vegas.com/2023/02/23/drivers-stuck-hours-after-complete-closure-i-15-twice-24-hours/)
  describes blowing dust, a temporary opening around 05:00 on February 22
  and a further closure amid wind, snow and ice.
* [RTC's alert](https://twitter.com/RTCSNV/status/1628396004767682560)
  carries a 06:05 timestamp and describes the southbound closure as ongoing.
  [FOX5 reproduces the alert and the 10:40 Nevada State Police update](https://www.fox5vegas.com/2023/02/22/i-15-sb-closed-primm-due-high-winds-low-visibility-into-california/).
  At 10:40 only northbound had a confirmed reopening. [KTNV reported traffic moving at 11:03](https://www.ktnv.com/news/tracking-the-impact-live-updates-on-dangerous-winds-as-they-hit-the-las-vegas-valley).
  The later FOX5 account gives roughly 11:30.

The model uses 21:46–05:00 and 06:05–11:03, excluding both end times.
These are estimates for this driver. The 06:05 report cannot establish
when the later hold began. Neither movement report establishes exactly
when each lane reopened. The ordinary timetable applies between the
two windows even though throughput remained low.

Check the timing against [FHWA TMAS 2023](https://data.transportation.gov/Roadways-and-Bridges/Travel-Monitoring-Analysis-System-TMAS-Traffic-Vol/kv7k-jsg5).
For Nevada station `031110`, state 32, direction 5, sum vehicle counts
across lanes by hour. This counter near metre 62,601 recorded 65, 2, 71
and 60 southbound passages in the hours beginning at 22:00 through 01:00.
It recorded seven in the 05:00 hour and 183 in the 10:00 hour. Some traffic
clearly passed the downstream counter between alerts. The replay cannot
identify those vehicles or reconstruct a continuous ban on every passage.

## Measured approaches

In [RTC FAST Freeway Flow Sensors](https://bugatti.nvfast.org/Detectors.aspx)
choose Las Vegas and Volume Time Series Plot, then View Table. Set both
dates to each Wednesday below and the start hour to midnight. Use southbound
`435_1_359` and northbound `450_2_359`. The model reads the 00:45 and 01:00
labels as local quarter-hour starts. The display omits a UTC offset.
Use the volume and speed columns for lanes with positive readings, all 15
polls and no failures. The [FAST guide](https://bugatti.nvfast.org/Help/Help_Detectors.htm)
numbers lanes from the median. Data © Nevada Department of Transportation.

| Wednesday | Southbound vehicles at 00:45 / 01:00 | Representative mph at 00:45 / 01:00 |
| --- | ---: | ---: |
| [February 15](https://xberenguer.github.io/mini-world-blood/drive/#trip=1676449392619,2207381,14000,wx) | 50 / 54 | 71.1 / 69.5 |
| [February 22](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,2226927,14000,wx) | 50 / 39 | 7.2 / 5.0 |
| [March 8](https://xberenguer.github.io/mini-world-blood/drive/#trip=1678263792619,2207381,14000,wx) | 75 / 62 | 70.9 / 72.2 |

Each speed is the total count divided by the sum of count over speed by
lane. Only February 22 affects motion. The controls keep ordinary simulated
traffic. In the opposite direction, the two reporting lanes on February
22 recorded five then three vehicles at representative speeds of 56.6 and
58.3 mph. Lane 1 returned no rows for these quarters. The model assigns
it no vehicles there. Its actual volume and availability are unknown.

Project the two FAST positions, 35.62118, −115.38717 and 35.6211353,
−115.3865751, into EPSG:32611. Their nearest points on the [southbound](I15ROUTE.md)
and [return](I15RETURN.md) lines are at 61,012.25 m and 365,496.52 m, with
lateral offsets of about 14 m and 10 m. For the contemporary geometry,
request motorway and motorway_link ways in the box 35.602, −115.401,
35.640, −115.380 with an Overpass date of 2023-02-22T09:00:00Z.
[Way 374522454](https://www.openstreetmap.org/way/374522454) had three
southbound lanes up to the exit on way 14284894 near 61,474 m. Way
123222356 continued with two. Northbound way 123222422 had three lanes
after the ramp. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0.

## What moves

The lane counts give 89 southbound admissions. The trip car replaces one
middle-lane admission if its slowed passage falls within the two quarters.
Each other car gets a repeatable time within its share of a quarter.
The lane speeds change gradually around 01:00. A braking envelope slows
the approach, then each vehicle stops 10–12 m behind the previous one.
Two lead vehicles already beyond the detector stand alongside the front
of the line. The later hold uses just these two neighbors. No extra
measured demand is assumed outside the two quarters.

The displayed queue ends before the exit. Rows move off two seconds apart
following the driver's acceleration and bend profile. Cars leave the display
near 62,750 m before normal southbound traffic returns. Release uses the
existing three-lane map through the interchange. The historical lane drop,
exit choices, actual line length, vehicle types, exact passage times and
individual waits are unknown or outside this model. In particular, the
visible queue covers only the surveyed approach.

The eight northbound passages use the two reported speeds per quarter
and the [existing pavement and occlusion checks](OPPOSING.md). This
substitution tapers out within 280 m upstream and 1,100 m downstream of
the detector. Ordinary opposing traffic remains elsewhere.

## Weather at the counter

At 09:00 UTC, [NOAA MRMS](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20230222/MRMS_PrecipRate_00.00_20230222-090000.grib2.gz)
gave zero precipitation at the driver and the [GOES-West mask](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2023/053/08/OR_ABI-L2-ACMC-M6_G18_s20230530856171_e20230530858544_c20230530859553.nc)
ending at 08:58:54 gave 100% cloud. The two control scans gave zero for
both. These observations do not establish pavement conditions or visibility.

The [Clark County Primm gauge](https://gustfront.ccrfcd.org/gaugeinfo/station/4991)
is about 2.9 km away. Check [15-minute chart readings](https://gustfront.ccrfcd.org/gaugeservices/chart/4991?start=2023-02-22T00:15:00&end=2023-02-22T01:15:00&interval=900)
for wind speed 4991 and peak 4990. The 01:00 values were 17 and 23 mph on
February 22, 17 and 21 a week earlier, and 6 and 8 on March 8. The chart
can hold readings between changes. Similar wind at one point on February
15 coincided with much faster traffic. The incident reports establish
why the road was held. No local dust, snow or wind threshold is inferred.

## Repeat the check

Run these commands beside the matching drive files and the public replay.
The elapsed clock keeps a car in place during the wait. Distance seeks
return the first arrival at the selected point.

```sh
./projector --drive-view 1677054173073 2226927 14000 --weather
./projector --drive-view 1677054173073 2271927 14000 --weather
./projector --drive-view 1677054173073 16673927 7000 --weather
./projector --drive-view 1677054173073 16681927 14000 --weather
```

The driver travels at 5.100 m/s near the detector, waits at 61,210 m,
then leaves at 05:00:48 and reaches 11.2 m/s seven seconds later. Without
`--weather`, the same departure has the ordinary timetable. Run
`blood test --engine native --release --guard -k Primm` for both controls,
lane admission counts, 100 ms spacing checks, braking and restart tests.
