# The overnight hold near Halloran Summit

| 5:00 a.m. · stopped | 7:28 a.m. · moving again |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx"><img src="../gallery/weather-drive-halloran.webp" alt="Traffic stopped behind trucks near Halloran Summit" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-release.webp"><img src="../gallery/weather-drive-release.gif" alt="Brake lights go out in sequence as cars pull away" width="100%"></picture></a> |

[Still · 5:00 a.m. · stopped](../gallery/weather-drive-halloran.webp) · [Still · 7:28 a.m. · moving again](../gallery/weather-drive-release.webp)

Choose the **February 8, 2024 weather replay** and follow the southbound
car from a 03:45 PST departure. At [05:00:30](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,4530000,14000,wx)
the car sits in the queue on the approach to Halloran Summit Road. At
[07:27:59](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707392700000,13379000,14000,wx)
press Play to see traffic begin moving. The replay represents a past
incident. It provides no information about current travel conditions.

## Evidence

* [NWS Las Vegas local storm report, archived by Iowa State](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=VEF&sts=2024-02-08T09:00Z&ets=2024-02-08T10:00Z&fmt=csv).
  The law enforcement report at 09:20 UTC gives 35.40° N, 115.79° W.
  It describes snow, collisions and jackknifed trucks near Halloran
  Summit. The stated I-15 closure ran from 01:20 to 07:28 PST.
  The account does not give separate start and end times by direction.
* [Victor Valley News, February 8](https://www.vvng.com/i-15-freeway-near-baker-reopens-after-overnight-snowstorm-prompted-hours-long-closure/)
  reports Caltrans District 8 confirmation of a complete southbound
  blockage around 05:00, northbound lane 3 still open, and both directions
  reopened by 08:45. The account uses Mountain Pass and Baker as regional
  references. It gives no surveyed lane-control coordinates.
* The rounded NWS point projects to (609877.2, 3918075.2) m in EPSG:32611.
  Its nearest points on [I15B](I15ROUTE.md) and [I15N](I15RETURN.md) are
  111,924.2 m and 314,624.1 m along the routes, respectively 344 and 314 m
  from the reported coordinate. The [surveyed crossing](I15PROFILE.md)
  at 111,925.76 m is Halloran Summit Road, OSM way 25516346 and National
  Bridge Inventory structure 54 0347. The corresponding return crossing
  is at 314,629.90 m. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).

## What the replay estimates

[The schedule](../../src/triphalloran.blood) applies the reported interval
to a single southbound control near the crossing. If the ordinary
timetable would cross during 09:20 ≤ UTC < 15:28, the car brakes to rest
at km 111.810. The simulation moves its next crossing after reopening.
An early approach can begin braking seconds before the first report.
A late approach can finish braking seconds after release. Deceleration
and acceleration stay within the ordinary 2.2 and 1.6 m/s² bounds.
Distance seeks to the stop return first arrival. A seek beyond it includes
the wait. Use elapsed time to select a moment during the stop.

The three-lane queue, gaps, brake lights, trucks and exact stop position
are illustrative. Normal through traffic is suppressed locally. The
trailing vehicles join as the car slows and start later as the queue
discharges. The display returns to ordinary through traffic over the first
24 seconds after release. For the 05:00 PST minute only, the two inner
northbound streams fade near the crossing. The outside stream keeps its
usual geometry and simulated speed. The report cannot establish how long
the northbound restriction lasted. No specific crash, emergency vehicle,
snow depth on the pavement, queue length or speed measurement is inferred.
[Two local
MRMS and GOES-18 samples](INCIDENTSKY.md) cover the 05:00 minute and
the reopening. Both have zero estimated precipitation at the car.
The [Halloran ground estimate](HALLORANGROUND.md) shows earlier snow
among the shrubs before, during and after the stop.
The [later snow survey](I15SNOW.md) begins on February 9.

## Activation and replay checks

The browser opts in with the bundled weather archive. Live and local
reports leave the ordinary timetable intact. Native captures require
`--weather` and the released `regional-replay.csv` (611,729 bytes, CRC32C
`e180f6ab`). The earlier 597,725-byte (`05c8e89d`), 502,663-byte
(`f92591fe`) and 412,707-byte
(`b454e6ea`) editions also work. A differing local `regional-weather.csv` takes precedence
and disables the event. A copy of the same released archive is accepted.
The replay mode enters the timetable cache key. Opting out restores the
ordinary timetable. A client retaining position across a mode change
should seek the current distance on the new clock.

With the [drive surveys](DRIVE.md) and the archived regional weather files,
each command produces a 2560 × 1664 ASCII frame.

```sh
./projector --drive-view 1707392700000 4530000 14000 --weather
./projector --drive-view 1707392700000 13379999 7000 --weather
./projector --drive-view 1707392700000 13386000 7000 --weather
./projector --drive-at 1707392700000 111925760 1500 --weather
blood test --engine native --release --guard -k Halloran
```

| Elapsed ms | Distance in m | Speed in m/s |
| ---: | ---: | ---: |
| 4,020,348 | 111,810.000 | 0 |
| 4,530,000 | 111,810.000 | 0 |
| 13,379,999 | 111,810.000 | 0 |
| 13,381,000 | 111,810.800 | 1.6 |
| 13,386,000 | 111,838.800 | 9.6 |
| 13,392,029 | 111,925.757 | 19.246 |

For this departure the trip lasts 25,928,172 ms with the hold and
16,552,264 ms without it. Native checks at 1.5×, 7× and 14× exercised the
queue. Departures 1707375600000 and 1707406500000 yielded byte-identical
7× frames at 111,810 m with and without the archive. Departing at
1707403500000 still shows snow beside an open road at 07:53 PST. Checking the
unmodified crossing one millisecond either side of both cutoffs placed
the affected departures in [1707379982656, 1707402004787) UTC ms for this
edition. The code uses crossing time, so it can follow future clock changes.
