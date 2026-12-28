# Two-car stops on I-15

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798084195000,2097,1992"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/assistance.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/assistance.gif?v=75324cd" alt="Traffic moves around two stopped cars on northbound I-15 as an amber service light flashes." width="760"></picture></a>

[Find the service pickup](https://xberenguer.github.io/mini-world-blood/#view=1798084195000,2097,1992) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/assistance-view.webp?v=75324cd) · Dec 23, 2026 · 7:49:55 PM

Two stopped cars can slow one side of the freeway. Traffic moves inward and brake lamps pick out the approach. A service pickup can arrive and stay after the traffic lanes reopen. Its amber bar and the two hazard flashers have independent cycles. The other carriageway keeps its own traffic.

These are fictional scenes generated from aggregate patterns. No individual report, name, incident number, location trace or live alert is part of the project. A position and date on this map say nothing about current or historical road conditions there.

## Replaying a call

Choose the [extended map](VALLEY.md). The camera positions use screen pixels from the central view. Reference times are Pacific.

| Camera | Simulated date and time | Unix milliseconds | View |
| --- | --- | ---: | --- |
| 2097, 1992 | Dec 23 2026, 19:39:46 | 1798083586000 | [Ordinary northbound traffic](https://xberenguer.github.io/mini-world-blood/#view=1798083586000,2097,1992) |
| 2097, 1992 | Dec 23, 19:49:55 | 1798084195000 | [Two cars and the pickup under amber lights](https://xberenguer.github.io/mini-world-blood/#view=1798084195000,2097,1992) |
| 2097, 1992 | Dec 23, 19:55:50 | 1798084550000 | [Cars along the shoulder, passing traffic recovering](https://xberenguer.github.io/mini-world-blood/#view=1798084550000,2097,1992) |
| 2097, 1992 | Dec 23, 20:40:50 | 1798087250000 | [Clear again](https://xberenguer.github.io/mini-world-blood/#view=1798087250000,2097,1992) |
| 2372, 2218 | Dec 28, 14:18:18 | 1798496298000 | [Southbound traffic near Town Square](https://xberenguer.github.io/mini-world-blood/#view=1798496298000,2372,2218) |
| 5281, 4312 | Jan 18 2027, 07:51:49 | 1800287509000 | [A shoulder-only stop](https://xberenguer.github.io/mini-world-blood/#view=1800287509000,5281,4312) |

These episodes replay on the movement clock. A held time key keeps the cars moving at a readable rate. After release the two render samples join over the usual half second. Jumping straight to the middle needs no background job or persisted event state.

## Calibration

<details>
<summary>Crash report filters, aggregate counts and timing assumptions</summary>

The [NDOT five-year rolling layer](https://gis.dot.nv.gov/rhgis/rest/services/TSE_Crash/PublicCrashData/FeatureServer/0) was queried on December 27, 2026. Rates cover all 1,826 days in 2021–25. The layer changes over time. To repeat the aggregation on the same vintage use geographic envelope `-115.185,36.009,-115.176,36.090` in EPSG 4326, intersect, omit geometry and count rows in grouped statistics. Use these filters.

```sql
RouteID IN ('1CL','403CL')
AND CrashDate >= DATE '2021-01-01' AND CrashDate < DATE '2026-01-01'
AND CrashType = 'PROPERTY' AND NumInjured = 0 AND NumFatalities = 0
AND NumVehicles = 2 AND HitandRun = 'NO'
AND LocationFirstEvent = 'TRAVEL LANE'
```

The 396 qualifying reports comprised 149 southbound (403CL) and 247 northbound (1CL). Group the four-digit crash clock by hour within each direction. For the longitudinal distribution split the measurement into half-open intervals. Geographic rectangles sharing an edge had counted one report twice. These intervals reproduce the single corridor total.

| Lower measure included | Upper measure excluded | Southbound | Northbound |
| ---: | ---: | ---: | ---: |
| 35.55 | 36.66 | 20 | 158 |
| 34.25 | 35.55 | 52 | 36 |
| 32.70 | 34.25 | 43 | 19 |
| 31.00 | 32.70 | 34 | 34 |

Use elapsed minutes from crash to arrival, roadway clearance and final incident clearance. Count midnight rollover once, reject missing or malformed clocks and discard intervals over 180 minutes. Arrival had 380 usable values and a median of 17 minutes. Roadway clearance had 387 and a median of 9. Incident clearance had 365 and a median of 65. The first of those times describes the reported response. Treating it as the visible pickup's arrival is a modeling choice.

For cases with a usable roadway clock, group by clearance at minute zero, 1–10, 11–30, 31–60 or 61–180. These groups have 104, 103, 79, 58 and 43 reports. For each interval use its 10th, 30th, 50th, 70th and 90th percentiles within each group, selecting the nearest index on the zero-based sorted range. The [clock code](../src/incidentclock.blood) uses independent draws from those five points. It reserves at least two minutes after arrival and reopening, and treats a zero-minute lane obstruction as a shoulder-only stop. These assumptions smooth the long tail and cannot reproduce every correlation.

Starting in 2026, each direction can draw at most one call per local date. The seed uses the date and direction. The hour, location band and duration are separate draws. Late calls survive midnight. An overlapping call on the same side is dropped. The spring gap cannot start an event, and the autumn repeat uses the second occurrence. A five-year replay from January 2026 produced 158 southbound and 248 northbound calls including overnight cases. The broader area, ramps and injuries are outside this model.

</details>

## Layout, timing and restoration

The candidate locations cover 291 southbound and 227 northbound rows in selected open stretches. They do not correspond to reported crash sites. The [survey guard](../src/incidentflow.blood) needs eleven exposed columns across 75 rows and thirteen across the middle 29. A missing, short or covered survey suppresses that call. The earlier 704-row map still supports a complete stop in the northern reach.

An integrated speed curve compresses approach spacing, then eases each vehicle back to its existing reservation over 60 seconds. Maximum displacement is 5.525 seconds. Even the outside stream retains 57.5% of its shortest nominal headway at peak compression. At 1.54 seconds of prior separation and the slower outside pace, this leaves over 7.8 source samples between centres. A long illustrated rig occupies 6.25. Both streams shift along the normal to the freeway axis to preserve that room. The travel times and lane shifts are estimates. No intermediate collision, closure order or dispatch feed is implied.

A separate check sampled each stop at 0.1-row increments through the taper and five stages of the lateral move. The smallest separation between passing centre lines was 2.84 source samples, rounded down. Both the moving and stopped bodies use their own placement from the same traversal. The native lamps and roofs carry a small [pavement mask](../src/incidentink.blood) into projection. This keeps odd camera offsets and partially clipped cars on the correct side of the curb.

Run `blood test --release --guard -k 'Freeway call'` to check counts, time changes, separation, damaged map rows, foreground restoration, clipping and release endpoints without private inputs. With prepared maps compare the fixed views above. A separate run with ordinary traffic and four calls matched 978 full redraws. It sampled approaching assistance, movement onto the shoulder, clearance, odd offsets and reverse time jumps.

Further work can compare the slowdown with published link speeds and model adjacent ramp queues. The separate [short shoulder visit](../src/assistance.blood) on the original Strip and the [published work zones](WORKZONES.md) keep their own schedules.
