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
