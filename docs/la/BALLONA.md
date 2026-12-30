# Ballona Creek during the February storm

| Feb 3 · northern barrier | Feb 5 · after the damage |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1706997360000,-19782000,-9907000,7000,wx"><img src="../gallery/weather-la-ballona-quiet.webp" alt="The north boom leaves a passage on the south side of Ballona Creek" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-19782000,-9907000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-ballona.webp"><img src="../gallery/weather-la-ballona.gif" alt="Debris follows the remaining south boom into the collector" width="100%"></picture></a> |

[Still frame](../gallery/weather-la-ballona.webp) · [Look down on the collector at 1:56 PM on February 5](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-19782000,-9907000,7000,wx).
Small clusters drift down the southern side of the creek, catch on the
curved boom and slide toward the conveyor. Compare the
[quiet afternoon on February 3](https://xberenguer.github.io/mini-world-blood/la/#view=1706997360000,-19782000,-9907000,7000,wx)
and the [two arms on February 4](https://xberenguer.github.io/mini-world-blood/la/#view=1707084000000,-19782000,-9907000,7000,wx).
Zoom out to 2.35× to see both jetties and Pacific Avenue Bridge.

## What happened

[LA County Public Works](https://ballonainterceptor.lacounty.gov/updates/)
reported on February 5, 2024 that the storm had ruined Interceptor 007’s
northern barrier. The southern barrier still guided debris into the vessel.
On February 22 the county confirmed a replacement was in place before
the February 19 storm. Neither update gives the hour of damage or repair.
The [county operating description, pages 18–21 and figures 1–4](https://file.lacounty.gov/SDSInter/bos/supdocs/196179.pdf#page=18)
explains how the north boom normally leaves a passage on the south side.
Both arms guide debris during heavy flows. A solar-powered conveyor and
shuttle distribute it among six containers on a barge inside the hull.

## What the replay models

The vessel appears only on February 3–5, Pacific time. It starts in the
normal configuration. The second arm appears at 10:51 AM on February 4,
when [Santa Monica Airport](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=SMO&data=wxcodes&data=vsby&year1=2024&month1=02&day1=03&hour1=21&minute1=00&year2=2024&month2=02&day2=06&hour2=00&minute2=00&tz=UTC&format=onlycomma&report_type=3&report_type=4)
reported light rain after a quiet morning. At the start of February 5
the scene adopts the south-only state in that day’s bulletin. These
times are illustrative. The replay depicts no break or repair.

The [Santa Monica Mirror](https://smmirror.com/video-ballona-creek-on-february-5-around-200-p-m/)
reported strong flow upstream near Culver City around 2 PM on February 5.
The moving demonstration runs from 1:30 to 2:30 PM around that observation.
The debris count, materials, speed and southern curve are illustrative.
The weather toggle controls atmospheric effects independently of the dated
scene. At the first link the archive gives 4.30 mm/h at the camera and
heavy rain and mist at SMO, 6.58 km away. Neither measures creek discharge.

## Registration and checks

The [USGS B23 point survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
places the collector near 33.962088° N, 118.455681° W. In City Hall metres,
rotate the axes 29° counterclockwise around (−19850, −9910). Within
0–140 m upstream and −65 to 2 m across, 2,508 returns above 1.65 m
give a centroid near (60.8, −30.3) and a long axis 39.7° north of grid east.
The model uses the county’s 74 × 29 × 18 ft envelope. Survey points also
locate the northern arm, bank edges and the raised
[pedestrian and cycle bridge](https://hpla.lacity.org/report/cfcba8ba-d772-4bc6-8813-657b6b23e3c0)
near upstream metre 293. The [May 6, 2024 NAIP near-infrared survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/17493)
extends the edges to the jetty tips. The 2 m check uses
`la_cover_sources.query((17493,364700,3758250,680,650),False)`.
These permanent features remain between replays.

## Playa del Rey

| 7:30 a.m. · higher water | 1:56 p.m. · falling tide |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707147000000,-19732000,-10096000,7000,wx"><img src="../gallery/weather-la-playa.webp" alt="The surf comes up to the base of the south jetty near sunrise" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-19732000,-10096000,7000,wx"><img src="../gallery/weather-la-playa-low.webp" alt="An arc of wet sand widens beside the jetty" width="100%"></a> |

Compare [February 5 at 7:30 AM](https://xberenguer.github.io/mini-world-blood/la/#view=1707147000000,-19732000,-10096000,7000,wx)
with [1:56 PM from the same beach camera](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-19732000,-10096000,7000,wx).
Look for the extra width of wet sand beside the south jetty as the tide
falls. The [Culver Boulevard outlet](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-19459000,-10539000,7000,wx)
follows the raised line in the survey and the coordinates in the
[Water Board’s Project 513 order, pages 3–4](https://www.waterboards.ca.gov/losangeles/water_issues/programs/401_water_quality_certification/final_letters/Documents/2019/18-109Project513LineAOceanOutletMod.pdf#page=5).
Its flow and gate state are unknown.

The shoreline uses 37 sections of the [B23 survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CA_LosAngeles_B23/CA_LosAngeles_1_B23/reports/USGS_CA_LosAngeles_1_B23_Summary_Report.pdf#page=2).
In the rotated frame, measure south along −w from 87 to 960 m. Cross each
section along u. Within 4 m either side, use classified ground near the
1.5 m NAVD88 contour and estimate the grade from nearby 1–2.5 m elevations.
The near-infrared window helps distinguish water and exposed sand near the
jetty. The model extends the local grade below the lowest exposed ground
where necessary. The first section joins the bank. The wet margin and
small variations along the swash are illustrative. The original basin
colours return over the last 80 m.

The [Santa Monica gauge](https://tidesandcurrents.noaa.gov/benchmarks/9410840.html)
is 6.74 km from the beach camera. The model transfers its height directly
in NAVD88, without a phase correction. Wave runup, storm erosion, beach
grading and local water levels can all shift the real edge. For example,
a 0.2 m height difference moves this model’s edge by 1.2–3.7 m along u.

To reproduce the short fit, take the [NOAA six-minute series](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240203&end_date=20240206&station=9410840&product=water_level&datum=NAVD&time_zone=gmt&units=metric&application=MiniWorld&format=json)
from February 3 00:00 to February 6 23:54 UTC. Keep the 930 verified
samples with all four flags clear. In hours from February 5 00:00 UTC,
fit a constant and sine and cosine pairs at 24.8412 and 12.4206 hours,
each with a linear term scaled by 48 hours. Mean absolute difference at
the gauge is 0.032 m before display limits. This measures in-sample fit
only. Display heights stay within 0.10–2.00 m and ease toward the
station’s 0.79 m mean during the first and last three hours. The [shared tide model](../../tools/terrain/LA-COAST.md) uses Santa Monica's
2026 and 2027 predictions where available. Remaining dates use the fixed mean. The backdrop refreshes in ten-second steps.

Run `blood test --release --guard -k "LA Ballona"` for the clock, geometry,
capture path, fixed-light tide changes, occlusion, clipped pans, rewind
and printable output. With
the public LA layers and observations, compare the same camera at 7×.

```sh
./projector --la-weather 1706997360000 -19782000 -9907000 7000
./projector --la-weather 1707084000000 -19782000 -9907000 7000
./projector --la-weather 1707170160000 -19782000 -9907000 7000
./projector --la-weather 1707206400000 -19782000 -9907000 7000
```

## Water at the channel entrance

The coast polygon and the inland water grid meet near the shorter
jetty. Follow the [B23 bank coordinates](../../src/laballonabanks.blood)
and blend the water colours in metres before fitting the banks, bridge
and boats. The `bol_mouth_tint` weights are illustrative. They do not
measure discharge, turbidity or depth. Compare a daytime replay at
`--la-view 1798582860000 -19681146 -9965710 1000` against a night
view at `1798625760000` with the same camera.

The December 30 pass follows each bank separately. At the centre of
the opening the creek contributes about 17% of the mixed colour at
the short jetty tip. A 480 m transition runs from 125 m seaward to
355 m inland of the tip. A small world-space variation keeps long
ASCII rows from changing at once as the camera moves. At
`--la-view 1798582662000 -19732000 -10096000 7000`, the entire
printable result must agree between the staged worker and the native
public replay. Check both stone arms and the beach outside the water.
