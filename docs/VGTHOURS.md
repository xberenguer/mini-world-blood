# North Las Vegas airport lighting

<a href="https://xberenguer.github.io/mini-world-blood/#view=1799589588000,-6080,-2912"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/vgt-opening.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/vgt-opening.gif?v=vegas1" alt="Rows of runway and taxiway lights appear on the dark North Las Vegas airfield" width="740"></picture></a>

[Replay the 6 a.m. change](https://xberenguer.github.io/mini-world-blood/#view=1799589588000,-6080,-2912) · Watch the diagonal runway edges appear as the simulated winter lighting window opens.

## Runway lights

The wallpaper dims the runway lights in daylight and limits them to published tower hours. This approximates likely visibility. It does not report actual light switches or pilot requests. After-hours calls appear only in tests and the seven expiry frames of `--west-check`.

## Field geometry

The [airport record](https://www.airnav.com/airport/vgt/) gives nominal lengths of 5,005 ft for 7/25, 5,000 ft for 12R/30L and 4,199 ft for 12L/30R. All three are 75 ft wide. The [Blood pavement pass](../src/vgtfield.blood) matches the three full [OpenStreetMap](https://www.openstreetmap.org/copyright) ways in either direction. It accepts the 199 ft threshold displacement at 30R. A missing, duplicate, shortened or off-axis way leaves the generic field in place.

The painted numbers, side stripes, instrument threshold keys and aiming points follow the published marking categories and the [FAA marking guide](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html). Strokes are slightly widened for the ASCII cells. A pavement edge no longer triggers a row of artificial window lights.

The [lighting pass](../src/vgtlights.blood) uses the faces seen from the 7, 12R and 12L approaches throughout the scene. It shows green at the near thresholds, red at the far physical ends and amber along the last 2,000 ft of the instrument runways. The edge rows use intervals of at most 200 ft before omitting fixtures at runway crossings. See the [FAA lighting guide](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html) and [FAA AC 150/5340-30J](https://www.faa.gov/documentLibrary/media/Advisory_Circular/150-5340-30J.pdf). End clusters, taxiway spacings, falloff, brightness and twilight response are visual approximations. This view omits directional approach cues and individual strobes.

The December 26 survey yielded 449 blue taxiway fixtures and 171 runway lamps. The western cache packs four taxiway flags above each four-bit open-ground mask. Loading drops those flags from the solar grid. An older file keeps its baked lights until regenerated. The new file needs the corresponding renderer for the moving lights.

## Published timing

[North Las Vegas Airport](https://vgt.aero/pilot-information) lists tower hours of 06:00–21:00 local from April through September and 06:00–20:00 from October through March. The timer returns 256 during those hours. A staffed window permits illumination even when the sun is up, so the renderer can still respond to limited visibility. Actual lighting decisions may vary.

The [FAA Chart Supplement entry for VGT](https://aeronav.faa.gov/afd/02OCT2025/sw_408_02OCT2025.pdf#page=1) and [airport lighting record](https://www.airnav.com/airport/vgt/) describe pilot control after tower hours, including medium-intensity runway edge lights on all three runways and taxiway lighting. [FAA AIM §2-1-8](https://www.faa.gov/Air_traffic/publications/aim_html/chap2_section_1.html) specifies a 15-minute period measured from the latest activation. The simulation treats these circuits as one group. It does not infer the behaviour of the rotating beacon or individual runway end identifier lights, which have exceptions in the AIM.

## Offline pilot request test

The input populations cover different time periods and types of traffic. The following calculation varies demand in the offline test. The ordinary renderer never uses that estimate. The archived LAS summaries retained daily totals by type and distance, with no hourly or location-specific records for VGT. No LAS activity was substituted for VGT.

<details>
<summary>How the offline test estimates after-hours requests</summary>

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

</details>

## Checks

Run `blood test --release --guard -k 'VGT lighting'`. The [tests](../src/vgtcycletests.blood) cover both seasonal closing times, request renewals, handoff fades, midnight, time skips and both Pacific clock changes. A forward timer checks the seekable calculation at the end of every unstaffed minute in calendar 2025. It also checks the start of each staffed hour.

| Local time | Simulated requests | Samples at level 128 or above |
| --- | ---: | ---: |
| 22:00–06:00 | 8,584 | 95,125 of 175,200 (54.3%) |
| Tower handoff to 22:00 | 12,721 | 32,171 of 32,820 (98.0%) |

These results describe the simulated timer before the renderer applies visibility. Public hourly counts covering VGT outside tower hours would allow a better estimate of evening demand.

## Earlier field tests

Run `blood test --release --guard -k VGT -k west -k West -k KLAS -k taxiway -k runway` and [build the western survey](WEST.md). The focused run passed all 148 tests. Native macOS and Linux ARM64 builds produced the same 84,983,844 bytes and 13 full frames. The 151 comparisons with cold redraws include a two-second expiry at an odd camera position, a repeated dark frame and a rewind. Rebuilding in six strips with cuts through the field at world rows −1,216 and −1,104 reproduced the four-strip file byte for byte.

In the original isolated airport patch, compared with its previous western survey, 28,960 daytime and 86,769 night samples changed, all in the airport area. Every height and open-ground bit matched. The dynamic lamps use no per-frame allocation or file access.

The current `--west-check` also checks the two traffic signatures and the 449 taxiway and 171 runway fixtures on the December 26, 2026 survey. Other extracts run the general camera and redraw checks without that fixed count.
