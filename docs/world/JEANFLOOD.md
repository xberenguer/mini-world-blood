# The evening flood south of Jean

## Compare traffic at the same counter

Use the [Drive](DRIVE.md) on September 2, 2023. The camera is at route
metre 39,553.50 on I-15 south, before Exit 12. Watch the **northbound**
carriageway on the right of the picture. The first command reaches the
counter at 18:00 PDT. The second reaches it at 18:32:20 PDT.

```sh
./projector --drive-at 1693701103391 39553500 7000 --weather
./projector --drive-at 1693703111867 39553500 7000 --weather
```

Both local radar cells read 0.00 mm/h with 100% satellite cloud cover.
The [16:22 scene](JEAN.md) at the same counter had rain. The flooding
was farther south. The counters alone cannot explain each passage or
establish a cause for a particular driver’s speed.

### What the sensors recorded

In [RTC FAST](https://bugatti.nvfast.org/Detectors.aspx), choose Las
Vegas, I-15 NB, device `443_1_344`, Volume Time Series Plot and View
Table. Enter September 2, 2023 as both dates. Use start hours 16 and 18
to include all six quarter hours. Deduplicate overlapping rows per lane.
All 18 lane readings have positive speed and volume, 15 polls and zero
failures. Interpret the labels as local starts in PDT as in [the earlier
pass](JEAN.md). The table does not specify a UTC offset.
[FAST numbers lanes from the median](https://bugatti.nvfast.org/Help/Help_Detectors.htm).
Traffic observations © Nevada Department of Transportation.

| Local quarter starting | Northbound passages | Southbound check at 428_3_344 |
| --- | ---: | ---: |
| 17:30 | 166 | 213 |
| 17:45 | 20 | 205 |
| 18:00 | 26 | 190 |
| 18:15 | 260 | 167 |
| 18:30 | 384 | 161 |
| 18:45 | 578 | 130 |

The Saturday before and after have 311 and 293 northbound passages
at 17:45, 327 and 297 at 18:00. Labor Day weekend may have different
travel demand. Neither comparison date receives an adjustment.
A second pair south of Exit 12, `445_2_347` north and `430_2_347` south,
recorded 37 and 197 at 18:00, then 313 and 155 at 18:15. The 18:30
rows have just one poll there. This incomplete record supplies no
closure or reopening time. The southbound through streams stay active.

### How to reproduce the model

The [motion code](../../src/tripjeanflow.blood) ranks the original
1.5-second [oncoming tickets](OPPOSING.md) by their admission hash at
northbound metre 386,942.3. In each lane and quarter take the midpoint
rounded up between the last selected rank and the next. Keep the original
vehicle identities. Use each lane's speed in mph times 0.44704 and
blend over a minute either side of each interior change. Within 1.2 km
of the detector a smooth displacement changes speed without moving
the crossing time. It has zero slope at both outer edges and the same
monotone position map for every vehicle in the lane.

Each trip passing the site in these six quarters gets a local sample.
Tickets crossing within one minute of the camera's passage use the new
count thresholds. In the next minute on each side a deterministic
subset returns to ordinary traffic. An admission decision stays with
that vehicle even across a clock boundary. The counts describe the
entire detector schedule. A moving camera sees only part of it. Lane
averages are observations. Individual positions, passing times, speed
transitions, truck mix and visibility are estimates.

Run `blood test --engine native --release --guard -k "Jean flood"` for
all six directional samples, spacing, date and position controls.

## Why the through-car leaves the freeway

The [Clark County Regional Flood Control District, 2023 Storm Reports,
pp. 46–47](https://gustfront.ccrfcd.org/pdf_arch1/Flood%20Event%20Reports/2023%20Storm%20Reports.pdf#page=46)
documents a seven-hour I-15 closure, especially affecting southbound
traffic. The Jean Southwest gauge recorded 3.31 inches over two hours.
[KTNV's 17:50 PDT update](https://www.ktnv.com/news/flood-watch-stay-updated-as-las-vegas-could-experience-rain-gusty-winds)
reported flooding by mile marker 8 and diversions around markers 9–10.
The [Review-Journal's overnight account](https://www.reviewjournal.com/local/southbound-i-15-traffic-resumes-near-primm-after-7-hour-closure-2898489/)
describes a forced exit at Goodsprings Road as late as 00:45 on September
3, southbound reopening around 01:00 and northbound reopening around
20:00 the previous evening.

Use the first report and approximate southbound reopening as model
bounds, **00:50–08:00 UTC on September 3**. Actual lane-by-lane closure
times and intermediate releases are unknown. The detector readings
above show that traffic continued through the approaches. The model
keeps both local southbound streams. It does not place a barrier at
Exit 12 or put floodwater in the parking area.

There is evidence against assuming every lane stayed empty throughout.
[FHWA TMAS 2023](https://data.transportation.gov/Roadways-and-Bridges/Travel-Monitoring-Analysis-System-TMAS-Traffic-Vol/kv7k-jsg5)
has no September 2 rows for state 32 station `035440`, the [nearby
NDOT counter](IVANPAHFLOW.md). Its September 3 hour labelled 00:00
has 295 southbound passages across three lanes (direction 5).
This hourly record does not identify the vehicles, give a time zone
offset or resolve when a particular lane was accessible. The driver
waits for the reported general reopening.

The [state mileage convention](https://www.dot.nv.gov/safety/roadway-safety-improvements/milepost-signs)
and [route crossing](I15ROUTE.md) at 62,606.89 m place MM8 near
49,732.14 m. A simulated through-car whose ordinary trip clears that
point before the alert continues normally. So does a car reaching the
exit after the estimated reopening. Other through-cars make a
precautionary turn at the last interchange, wait off the road and
rejoin after the opening. This can put a driver on the exit ramp a few
minutes before the first report. Only the reported interval carries the
closure notice. It describes downstream conditions. The particular
driver, route to the parking aisle and waiting spot are illustrative.

### Follow the same driver

[Leave I-15 at Exit 12](https://xberenguer.github.io/mini-world-blood/drive/#trip=1693701103391,1782271,7000,wx)
at 18:01 PDT. The orange car follows the ramp away from the through lanes.

<a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1693701103391,1782271,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean-exit.webp"><img src="../gallery/weather-drive-jean-exit.gif" alt="The orange car peels off I-15 at the Jean exit" width="620"></picture></a>

Compare the tree and the corner of the roof as the headlights come on.
The parking spot and the time this car pulls out are estimates.

| September 2 · waiting at 18:32 | September 3 · moving at 01:00 |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1693701103391,3636609,14000,wx"><img src="../gallery/weather-drive-jean-hold.webp" alt="The car waits by a tree and a red roof in the evening light"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1693701103391,26899809,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean-go.webp"><img src="../gallery/weather-drive-jean-go.gif" alt="Headlights sweep across the same lot as the trip resumes overnight"></picture></a> |

These commands follow the car that passed the counter at 18:00. Times are
milliseconds **since leaving Las Vegas**. The last frame shows the car
moving again 3.2 seconds into the estimated reopening. There is no
nearby fresh weather in that last frame.

```sh
./projector --drive-view 1693701103391 1782271 7000 --weather
./projector --drive-view 1693701103391 1832792 7000 --weather
./projector --drive-view 1693701103391 3636609 14000 --weather
./projector --drive-view 1693701103391 26899809 14000 --weather
```

The first two show the exit ramp and NV 161. The wait begins at
1,913,392 ms and ends at 26,896,609 ms for this departure. At 18:32:20
PDT the car is still parked near 35.782056, −115.332608. The second
counter camera above uses a later departure. To visit Mountain Pass
at that same instant, [start an independent section in
California](DRIVESECTION.md). A through trip reaches it hours later.

### Exit geometry and limitations

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Request
this dated [Overpass](https://overpass-api.de/) selection. Keep the
way nodes and directions.

```overpass
[out:json][timeout:25][date:"2023-09-03T01:32:00Z"];
(
  way(id:14279114,619764756,1188997443,1188997444,
    697655113,697655110,697655115,697655111,
    1188997442,14309407,227699758);
  rel(9696087);
);
out body geom;
```

Project to EPSG:32611. The southbound exit node 137041164 lies at route
metre 41,775.76. Take the first four ways in order, then 697655113
inbound, 697655110 as far as node 6551854636 and parking aisle
697655115. Rejoin 697655110 at 6551854639, leave via 697655111 and
node 11040414819, then take the last three ways to the southbound
on-ramp. All consecutive ways share nodes. Relation 9696087 has only
a from-way in this snapshot. The car avoids leaving by that driveway.
The simulation cannot certify turn permissions or parking access.

The [steering survey](../../src/tripjeanshape.blood) retains the
[TRS1](../../tools/terrain/trip_streets.py) Census road alignments for
both ramps and the crossing. It fits rounded corners, a waiting point
2.7 m to the side of the short parking aisle and the transitions to
the surveyed carriageway. The [local painter](../../src/tripjeanflood.blood)
adds the missing ramp ends and service roads during this diversion.
Widths and steering are estimates. A continuous 1.12 m buffer on
either side of the 2,031.794 m path fits the combined pavement.
The nearest TRB1 footprint is 8.70 m from the centre path and 3.30 m
from the added paving. The survey joins I15B within a millimetre at
either end. That precision measures numerical alignment only.

The route ruler advances from 41,620 m to 42,980 m along the loop.
The parking point corresponds to 42,300 m. These are equivalent
mainline positions. The speed display follows physical travel along
the branch. The route clock uses continuous distance and speed at both
joins, retains the same destination and remains reversible by seeking.
A section may not start within the diversion and active flood approach.
Run `blood test --engine native --release --guard -k "Jean diversion"`
for the alert limits, motion, wait, reopening and separate section.
