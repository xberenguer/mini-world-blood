# Pier 400 from ship to stack

Follow one red box on December 30, 2026. Start under the LA404 crane and
advance through the same transfer with four fixed views.

| Time into the lift | View |
| --- | --- |
| 95 s | [The straddle carrier takes the box](https://xberenguer.github.io/mini-world-blood/la/#view=1798662870241,-1539809,-35917058,6500) |
| 150 s | [The carrier crosses the open apron](https://xberenguer.github.io/mini-world-blood/la/#view=1798662925241,-1405268,-35928934,7200) |
| 215 s | [The same box passes through the yard](https://xberenguer.github.io/mini-world-blood/la/#view=1798662990241,-1272149,-36086405,20000) |
| 295 s | [Watch the stand and yard portal for another 66 seconds](https://xberenguer.github.io/mini-world-blood/la/#view=1798663070241,-1216775,-36359983,7100) |

The [next carrier waits for traffic](https://xberenguer.github.io/mini-world-blood/la/#view=1798664651146,-1607131,-35939612,4500).
Try the [reverse journey](https://xberenguer.github.io/mini-world-blood/la/#view=1798482517240,-1216775,-36359983,7800)
or [look for the light poles after dark](https://xberenguer.github.io/mini-world-blood/la/#view=1798520743146,-1559856,-36338859,6000).
The linked calls are simulated. They are omitted during private vessel
coverage. The poles remain in the scene.

## Ownership of the load

The [quay crane](PORTYARDS.md) releases the import on the apron. A
straddle carrier raises it 1.30 m by second 99. The carrier waits for
openings in both circulating lanes, then accelerates for five seconds.
The straight sections absorb any delay, preserving the appointment
at the other end. The cargo stays level and follows tangent turns.
A held view, a rewind and a fresh start use the same UTC clock.

* At 295 seconds the vehicle stops over a short transfer stand.
  It lowers the box onto the supports, releases the locks at 299
  seconds and raises its empty spreader before moving off.
* At 329 seconds the yard portal takes the box. It clears the
  neighboring row before turning and lowers the box into one of three
  reserved pockets. At 360 seconds storage owns the same cargo ID.
* An export reverses the handoffs, including the lift and vehicle
  direction. The selected gate and rail calls continue through
  [truck pickup](PORTGATE.md) and [on-dock rail](PORTRAIL.md).
  Other cranes keep their local circulation.

[APM Terminals describes automated straddle carriers at Pier 400](https://www2.apmterminals.com/en/los-angeles/practical-information/news-and-alerts/2025/250625-pier-400-auto-strad-pilot).
Its [electric export demonstration](https://akamai.apmterminals.com/en/los-angeles/practical-information/news-and-alerts/2025/251120-pier400-is-leading-the-charge)
documents a top handler, terminal tractor, straddle carrier and
ship-to-shore crane. The operator has not supplied manifests or
vehicle traces. The support stand, portal, carrier assignments,
motion profiles, dispatch times and exact trajectory are illustrative.

## Where the aisles are

The [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
survey used for [rail](PORTRAIL.md) includes the transverse ways
706516273, 706519573 and 706519583. Their centerlines are offset from
the open strips in [USDA NAIP imagery from 2024](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer).
We used the visible gaps and the measured mast rows for the three
through paths. The final turn joins the vicinity of service way 706513494.

Distances below are in metres relative to the shared
[Pier 400 quay](PORTYARDS.md). The first coordinate runs along the
quay and the second runs inland. The orientation comes from the
two surveyed ends of that face.

| Crane key | Crane x | Through aisle x | Path length to stand | Stand x at y = 540.6 |
| --- | ---: | ---: | ---: | ---: |
| 66 | 540 | 565.6 | 576.4 | 526.0 |
| 72 | 1293 | 1093.0 | 781.0 | 1127.4 |
| 73 | 1364 | 1446.0 | 820.0 | 1208.6 |

For the [USGS B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json),
use UTM 11N, NAVD88 and the LA origin (385288, 3768814). The returns
near the twelve masts date from October 3, 2023 UTC. Start at x 561.3,
1088.6 or 1441.2 and y 89.4, 229.4, 369.4 or 509.4. Take the median
of class 1 returns between elevations 16 and 34 m, within 1.2 m on
each axis of the starting point. For crown height, use median class 1
elevation above 33 m minus median class 2 elevation below 8 m within
a 10 by 8 m rectangle. The resulting heights span 36.5–37.5 m.
The crossbars, warm downlight and elliptical falloff are modeled.
The nearest light footprint ends over 21 m inland. A moving load
receives the local downlight without changing its paint selection.

## Replay checks

```sh
blood test --release --guard -k "LA Harbor box"
./projector --la-view 1798662990241 -1272149 -36086405 20000
./projector --la-view 1798520743146 -1559856 -36338859 6000
```

On December 30, 2026 UTC, an independent sweep of a 12.19 by 4.98 m
envelope over the three routes left at least 14.2 m to the coastline,
1.6 m to a mast axis, 1.9 m to the modeled piles and 159 m to a
county building footprint. These checks describe the illustration.
The tests also cover both transfer directions, stationary locks,
aisle clearance, daylight, depth, printable output and private data.

A native Mac comparison included the simultaneous storage changes.
Eighteen pairs covered three sites at 8× and 1.42× by day, at dusk
and at night. Mean luma rose by at most 1.95 levels at 8× and
0.23 at 1.42×. The share of high-chroma pixels did not increase.
Nine pan and zoom reversals matched the same camera on return.
The isolated moving layer averaged 13–27 µs at 8× over 240 samples
per run. Cold scene loading, ASCII conversion and presentation
are separate costs.
