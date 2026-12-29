# Monday morning on I-15 near Russell Road

| Feb 5 · 8:22 a.m. | Feb 12 · 8:22 a.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707150150000,1830,1790,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-rush.webp"><img src="gallery/weather-vegas-rush.gif" alt="Northbound cars slow on the diagonal approaching the bridge" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707754950000,1830,1790,wx"><img src="gallery/weather-vegas-rush-clear.webp" alt="The same stretch of freeway the following Monday" width="100%"></a> |

[Still · Feb 5 · 8:22 a.m.](gallery/weather-vegas-rush.webp) · [Still · Feb 12 · 8:22 a.m.](gallery/weather-vegas-rush-clear.webp)

[Watch northbound traffic at 8:22:30 a.m.](https://xberenguer.github.io/mini-world-blood/#view=1707150150000,1830,1790,wx)
on February 5, 2024. Follow the diagonal toward the upper left. Cars
approaching the Russell Road bridge draw closer together and brake.
Watch the other carriageway continue toward the lower right.
[Compare the following Monday](https://xberenguer.github.io/mini-world-blood/#view=1707754950000,1830,1790,wx).

The effect runs once from 08:00 to 08:45 Pacific standard time, independent
of the weather switch. The detector reported fewer vehicles passing but
much slower traffic. That suggests more cars per unit of road. The readings
do not tell us the cause, the length of a queue or whether any lane closed.

## What the detectors support

In [RTC Southern Nevada FAST's Freeway Flow Sensors](https://bugatti.nvfast.org/Detectors.aspx),
choose Las Vegas, I-15 NB, detector `49_2_12`, **Volume Time Series Plot**
and **View Table**. Use February 5, 2024 for both date fields and include
Monday and the 08:00 hour. Repeat for February 12. Compare the same reported
lanes (3, 4 and 5) with positive speeds, 15 polls and zero failures.
The 08:45 comparison lacks a complete set, so the effect ends there.

| Local label | Feb 5 volume relative to Feb 12 | Estimated density relative to Feb 12 |
| --- | ---: | ---: |
| 08:00 | 48% | 1.22× |
| 08:15 | 56% | 2.19× |
| 08:30 | 49% | 1.91× |

Sum each lane's volume divided by its speed, then divide that sum by
the corresponding sum on the following Monday. Both intervals are
15 minutes, so the common time conversion cancels. This compares a
subset of lanes and two particular mornings. It gives a density estimate,
with uncertainty from averaging speeds over each interval.

The next northbound site, `49_3_15`, also gives higher density at 08:15
and 08:30. Across the median, the complete 08:00 and 08:30 pairs at
`57_1_13` give lower density. Those two sites serve only as checks.
The control at `57_1_13` lacks complete polling at 08:15.

FAST's [sensor guide](https://bugatti.nvfast.org/Help/Help_Detectors.htm)
describes quarter-hour volumes, one-minute polling and use in simulation.
The public table omits the UTC offset and the convention for labeling
intervals. The same station skips the 02:00 hour on March 10, 2024,
consistent with local daylight saving time. This replay takes each label
as the **start** of a Pacific interval. The February gate is
`[1707148800000, 1707151500000)` UTC milliseconds.

Source credit goes to [RTC FAST and NDOT](https://bugatti.nvfast.org/About.aspx).
The sensor page credits © Nevada Department of Transportation. Its public
table and help pages give no general redistribution terms. We used the
public view only and retain three rounded model coefficients. The
restricted spreadsheet and text exports are unnecessary.

## How the replay works

The detector pin lies about 285 m south of the [Russell bridge](world/CROSSINGS.md).
The city's projection puts it near (1555.6, 1308.8). Its nearest northbound
center sample is (1553.2, 1313), row 481 on the southern plate. Three
survey coordinates must match on the original or joined road before the
two illustrated northbound streams respond.

[The motion model](../src/russellflow.blood) scales local spacing by
the reciprocal of the density ratio. It keeps every existing driver,
lane, departure and Strip handoff. The simulation cannot reproduce both
the observed through-count and speed while retaining that schedule.
The approach braking, two-minute entrance and exit fades, three-minute
transitions between intervals and recovery to the original pace within
70 nominal seconds of travel from the detector are modeled. Drivers
briefly gain speed outside the slow section to recover their schedules.

## Checks

Run `blood test --engine native --release --guard -k Russell` and
`./projector --ascii-check` with the prepared maps. For the camera above
run `./projector --view-proof 1707150150000 1830 1790`.
The [regressions](../src/russellflowtests.blood) cover both directions,
spacing limits, changed road masks, the original and joined surveys and
clock jumps. At one sample per second for six minutes centered in each
quarter, northbound car observations within 6.5 nominal travel seconds
on either side of the station increased by factors of 1.22, 2.19 and 1.92
on the joined survey. The following Monday yielded 1.00.

Native replay matched the original at both time boundaries, the following
Monday and the Strip camera. The active freeway layer alone took
0.23–0.33 ms per frame in four warmed 720-frame checks on one Mac,
including stationary and moving cameras. Future traffic work could
check whether more complete directional data support extending the
measured stretch north toward Hacienda Avenue.
