# North Las Vegas airport lighting

[The Blood timer](../src/vgtcycle.blood) returns a simulated activation level from 0 through 256. Its inputs are the same Unix milliseconds and local Pacific time used for the current scene. The renderer applies daylight and weather separately. This is an illustration, with no live tower status, radio traffic or individual aircraft data. Do not use it for navigation.

## Published timing

[North Las Vegas Airport](https://vgt.aero/pilot-information) lists tower hours of 06:00–21:00 local from April through September and 06:00–20:00 from October through March. The timer returns 256 during those hours. A staffed window permits illumination even when the sun is up, so the renderer can still respond to limited visibility. Actual lighting decisions may vary.

The [FAA Chart Supplement entry for VGT](https://aeronav.faa.gov/afd/02OCT2025/sw_408_02OCT2025.pdf#page=1) and [airport lighting record](https://www.airnav.com/airport/vgt/) describe pilot control after tower hours, including medium-intensity runway edge lights on all three runways and taxiway lighting. [FAA AIM §2-1-8](https://www.faa.gov/Air_traffic/publications/aim_html/chap2_section_1.html) specifies a 15-minute period measured from the latest activation. The simulation treats these circuits as one group. It does not infer the behaviour of the rotating beacon or individual runway end identifier lights, which have exceptions in the AIM.

## Demand estimate

The input populations cover different time periods and types of traffic. The following calculation gives plausible variation for the scene. The archived LAS summaries retained daily totals by type and distance, with no hourly or location-specific records for VGT. No LAS activity was substituted for VGT.

* [Clark County Aviation, September 2026 summary, flight activity row and note 3](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A882a0b33-f330-4419-a245-9c117d13a05a/original/as/2025-Aviation-PM.pdf#page=1) reports 226,518 operations for calendar 2025 including transient, based and training activity. The 2026 number in the same table is a projection.
* [VGT Airport Master Plan, draft chapter 2, tables 2.16–17](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-2-Forecast-v5-EX-reduced-size.pdf#page=27) reports a 52% local share and assigns 6.9% to 22:00–07:00, with 93.1% in the other 15 hours. The rounded night share comes from FAA messages in 2022 and January–July 2023. The table’s 11,293 night and 153,488 day operations are estimates applied to the 164,781-operation baseline for the 12 months ending July 2023.
* [The plan’s source comparison](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-2-Forecast-v5-EX-reduced-size.pdf#page=4) warns that OPSNET excludes activity outside tower hours. [FAA TFMSC](https://www.aspm.faa.gov/aspmhelp/index/TFMSC.html) excludes most visual-rule traffic. The plan’s [tables 2.18–19](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-2-Forecast-v5-EX-reduced-size.pdf#page=28) put the visual share at 96.3% for the baseline year and **assume** 75% of local operations are touch-and-go activity. The night split has substantial uncertainty for a training airport.

The model excludes repeated training circuits from new independent requests. The remaining fraction is `1 − 0.52 × 0.75 = 0.61`. This is a modelling convention. An actual movement can prompt zero, one or multiple activations.

| Local time | Calculation per minute | Chance per million |
| --- | --- | --- |
| 22:00–06:00 | 226,518 × 0.61 × 0.069 ÷ (365 × 9 × 60) | 48,372 |
| Tower handoff to 22:00 | 226,518 × 0.61 × 0.931 ÷ (365 × 15 × 60) | 391,604 |

The 06:00–07:00 hour belongs to the nine-hour demand band but already falls in the simulated staffed period. After the handoff the model uses a broad daytime average until 22:00, then a much lower night average. The actual transition could be more gradual. The averages imply about 23.5 and 2.90 simulated requests per hour respectively. The precise probabilities are reproducible parameters and convey no additional measurement precision.

Each UTC minute has one deterministic draw. A successful draw sets a sub-minute request time. The last 17 minute slots include every possible active timer, even if it started at the end of a minute. Each request restarts the full hold and the model fades for two seconds after expiry. The same release at handoff prevents an abrupt switch and does not assume that a new request occurred. Seeking and restarting need no stored state. Both Pacific clock changes stay inside the quiet band, and UTC slots keep the repeated hour distinct.

## Checks

Run `blood test --release --guard -k 'VGT lighting'`. The [tests](../src/vgtcycletests.blood) cover both seasonal closing times, request renewals, handoff fades, midnight, time skips and both Pacific clock changes. A forward timer checks the seekable calculation at the end of every unstaffed minute in calendar 2025. It also checks the start of each staffed hour.

| Local time | Simulated requests | Samples at level 128 or above |
| --- | ---: | ---: |
| 22:00–06:00 | 8,584 | 95,125 of 175,200 (54.3%) |
| Tower handoff to 22:00 | 12,721 | 32,171 of 32,820 (98.0%) |

These results describe the simulated timer before the renderer applies visibility. Public hourly counts covering VGT outside tower hours would allow a better estimate of evening demand.
