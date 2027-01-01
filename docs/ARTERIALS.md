# Three roads across the illustrated Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682527000,1740,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strip-green.gif?v=vegas1" alt="Brake lights clear at Russell Road on Las Vegas Boulevard." width="450"></picture></a>

Watch the signal release one queue at a time. Compare the movement with the hourly counts below.

[Road checks](ROADCHECKS.md) exercise both directions at named counter locations. These are estimates of historical traffic at Pacific local time. The replay has no live count feed or origin and destination survey.

## Dates with measured hours

The [station table](../src/crosshourdata.blood) has 30 complete local station-days, 1,440 directional hour counts and 1,161,501 recorded passages. Use the calendar printed **inside** each Nevada DOT Short-term Hourly Traffic Volume report. The archive folder can be years away from the survey date.

| NDOT count line | First survey used | Second survey used | Complete days | Both directions |
|---|---|---|---:|---:|
| 0037064 Desert Inn, 270 ft east of Procyon St | [Aug 8–13 2020](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0037064.pdf) | [Jul 12–15 2023](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037064.pdf) | 10 | 418,895 |
| 0030576 Flamingo, 425 ft east of Koval Ln | [Jun 7–12 2022](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030576.pdf) | [Apr 25–26 2023](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030576.pdf) | 8 | 395,055 |
| 0030835 Paradise, 135 ft south of Tony Bennett Way | [Jun 16–21 2022](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030835.pdf) | [Apr 17–22 2024](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030835.pdf) | 12 | 347,551 |

On ordinary playback each [225-second quota](../src/crossdemand.blood) uses the Pacific date and hour **at estimated arrival**, on the motion clock. The lead times remain 22/100 seconds east/west on Desert Inn, 237/84 on Flamingo and 61/51 south/north on Paradise. Where a group overlaps two hours, take the difference of cumulative integer shares separately on each side. This also works when one day is missing. Only the exact measured direction, day and hour replace the usual profile. A printed zero is a count. A partial survey date, a blank or another station supplies no replacement. Forced-hour inspection always uses the original profile.

For an offline check, keep the six PDFs outside the project. Use the station number as the filename stem in the 2023 archive and prefix the 2022 archive stems with `2022-`. Keep each `pdftotext -layout` result beside its PDF with a `.txt` extension. From the project root run `python3 -B tools/terrain/crosshour.py FOLDER` to verify the SHA-256 pins for both files, printed calendar, direction headings, location, hour sums, day totals and exact generated Blood source. The [transcriber](../tools/terrain/crosshour.py) maps W/E into lanes 7/6 and 9/8 and S/N into 10/11. `--write` regenerates only the table. Optional `--audit` also checks the observed columns of `passages.csv` and `chart.json` if available in that folder. Simulation outputs never enter the transcription or the demand model. Playback reads no external count files.

## Fallback and weekday scaling

Use the Nevada DOT hourly reports below. Read both directions from the printed column headings. Verify each pair sums to the road column and each daily total matches the printed total. Leave blank hours out. Take the hourly mean of complete days for Monday through Thursday, Friday and the weekend separately, rounding ties to even. Each direction has 72 entries.

| Path | Source and grouping | 2025 two-way daily reference |
|---|---|---:|
| Desert Inn at Procyon | [0037064](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037064.pdf), July 12–15 2023. Only Saturday supplies the weekend. | 47,000 |
| Flamingo east of Koval | [0030576](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030576.pdf), April 25–26 2023. Friday and weekend use [June 10–12 2022](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030576.pdf) at the same site. | 41,500 |
| Paradise south of Tony Bennett | [0030835](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030835.pdf), April 17–22 2024. | 28,500 |

For each road, sum both directions across four regular days, one Friday and two weekend days. Scale both directions by the smaller of one and seven times the [2025 station average](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) divided by that weekly sum. Round to the nearest vehicle. This controls for busy survey weeks. A given Monday or Friday can differ from the annual daily average.

* At Paradise cap the estimate at the same hour and direction of [0030261](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030261.pdf), June 15–18 2022, by Flamingo.
* On Flamingo also take the minimum against the grouped counts at [0030063](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030063.pdf) from April 2024 and [0031064](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031064.pdf) from June 2022. Use one further ceiling from complete common dates June 8–12 2022. Group the hourly observations separately for [0030063](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030063.pdf), 0031064 and [0030576](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0030576.pdf) and use the smallest directional profile for each hour. These ceilings constrain the through estimate. Turn shares between detectors remain unknown.

## What gets drawn

The [directional budgets](../src/crossdemand.blood) cover the six directions of these three paths only. The earlier roster keeps its individual outward trips, returns and attendance scores. Its adjacent-road profiles and interpolation between neighboring hours still affect which drivers attend. Debit each occupied ticket once, including a return. Keep existing bookings when they already exceed the budget. Allocate only the remaining volume to complete journeys. A vehicle passes multiple counters without creating another trip.

In a surveyed hour below the original roster's full ticket rate, a busy group can already use the spare places of a quieter neighbor. The [admission check](../src/crosshour.blood) balances up to four consecutive groups (15 minutes) of that direction inside the hour. Deduct all occupied slots from the block budget. Divide any remaining room proportionally among positive shortfalls by cumulative integer differences. This can only reduce added traffic. The group that crosses the hour is handled separately. No excess is moved to another direction or date.

The [road geometry](../src/crossroad.blood) follows the December 26 2026 Nevada OpenStreetMap extract. Use three general positions on Desert Inn and Flamingo and two on Paradise. Keep the Paradise shared center lane and the bus and turn spaces clear. Before the westbound I-15 ramp, merge the extra Flamingo queues to leave room for the existing side-by-side pair. The taper and painted offsets approximate the registration on the illustration.

The extra drivers use 18.5 m/s on Desert Inn and 14 m/s elsewhere, estimated free speeds. The [queue model](../src/crossflow.blood) reserves the same gate windows and protects downstream boxes. The modeled 1.54–1.65 second discharge spacing and roughly 9–10 metre stopped pitch have no field measurement here. Desert Inn has no signals modeled within this run. Separate [access rules](../src/nyegates.blood) retain the New Year's closure envelope across a held clock. These routes add no fixed road lights. Inspect approaching headlights, receding tail lights and the stationary signal aspects independently.

## Limits on additional cars

The through limit applies **after** allowing for the original eligible drivers. Where the limit might bind, repeat the same small ticket lookup with the same first lights. Return a combined quota to `cross_reserve`, which still subtracts the roster exactly once. The existing queue, signal, box, merge and selected-date closure checks remain authoritative. There is no extra stream of cars, per-frame history scan or repayment of rejected volume later.

* Desert Inn has two spare through positions. Two streams at 1.65 seconds per discharge fit more than the 255 permitted additional IDs per group. No measured hour here needs that many.
* For a signal, subtract two 1.1-second easing intervals and 0.59 seconds for restart from the usable green. Count whole 1.65-second headways. On Flamingo take the lowest service estimate at dispatch and 225 and 450 seconds later, using the [actual modeled splits](../src/phases.blood) and the secondary junction limits. A shortened transition cycle gives no extra credit. Westbound, the 18.703 seconds from signal 18 to the merge leave room for 17 stopped pitches of 0.697 seconds beyond the 6.2-second clear box. Only one queue continues through the taper.
* Paradise has one spare through position in each direction. Gate 20 allows 28 seconds of each 74, or 45 additional starts per group. Southbound the stop line at gate 7 is only 4.855 free-travel seconds from entry. Eight positions cap this at 39 starts. The shortest eight-slot span with entry jitter is 7.37 × 225 / 39 seconds, longer than 25.5 seconds of red plus 2.79 seconds of clearance and eight discharges. Seven worst parked pitches could exceed the available length by 24 ms. Check actual consecutive sets of four pitches and reserve three more at their maximum. A run of seven spanning groups contains four from one group. If those four come from a group of 33 or fewer, even 3.18 × 225 / 33 + 3.18 × 225 / 39 seconds exceeds the 39.84 seconds needed to clear seven intervals. Reduce an unsafe request and recompute its draws before booking.

Confidence is high for the transcribed hourly totals at these three positions on the listed dates. The split into through and local movements, travel times and capacity estimates use the illustrated network and its modeled signals. A detector count gives no individual destinations, historical controller state or evidence that every counted vehicle traversed the full route. A linked roster can already exceed an overnight observation. A full approach can reject peak demand. Report these differences against the original observed row, including hours outside 10%.

## Replays

The [dated tests](../src/crosshourtests.blood) exercise all 30 days, midnight entry and exit, inspector overrides, a quiet group with excess bookings, the registered stop lines, and peak queues with clear boxes and green releases. For a dated recount, start at local midnight and sum the first six directional pairs of `cross_passages` separately by hour. Compare with `cross_observed(lane,vegas_date(epoch))` for lanes 6–11. Skip a result of −1. Use the sum of both directions at the same station and hour for a two-way error. Retain the directional errors too. The detector goals are calibration inputs, so a close match measures replay fidelity and says little about an unsurveyed date.

Run the [passage check](../src/crosscheck.blood) with `--road-check` in the prepared map directory. It counts queue crossings before fine linked speed adjustments and the additional drivers' actual movement. Carry-in queues and waits can shift crossings between hours. At 5 PM Pacific on December 28 2026 the following are modeled crossings in a one-hour window.

| Control and direction | Original linked | Additional | Combined | Estimated target |
|---|---:|---:|---:|---:|
| Desert Inn east | 327 | 1,239 | 1,566 | 1,567 |
| Desert Inn west | 361 | 1,841 | 2,202 | 2,211 |
| Flamingo east | 362 | 819 | 1,181 | 1,176 |
| Flamingo west | 381 | 674 | 1,055 | 1,059 |
| Paradise south | 339 | 630 | 969 | 971 |
| Paradise north | 329 | 486 | 815 | 818 |

Repeat on December 18 and 26 at 5 PM and December 28 at 4 AM. At 0030063 and 0031064 inspect the additional passing traffic, never summing it across sites. The 0030576 cut lies behind the drawn cover. Inspect nearby visible cars on both sides and the other two Flamingo cuts. Check the side strips at pan −184 and +184 and the [bus windows](GOLDCOAST.md) separately. Exercise [all 2,688 group boundaries](../src/crosslanetests.blood) in the January 4–10 Pacific reference week, a held hour, the reopening and a cold seek. With no motion clock the unchanged road surface must have no car light.

For other cities reuse the counting discipline, lane exclusions and motion checks. LA has its own per-path budgets, lane split and calendar. Applying these six Vegas profiles to LA would double-charge unrelated streets.
