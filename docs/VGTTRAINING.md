# North Las Vegas training traffic

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-training.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-training.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-training.gif?v=vegas1" alt="A small simulated training aircraft touches down from the left on runway 12L" width="735"></picture></a>

[Open the simulated lesson](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-training.gif?v=vegas1) · Follow the trainer from left to right. The offline exercise covers three seconds on each side of touchdown.

The training circuit runs in offline camera exercises, gallery examples and tests. The wallpaper and saved public map views omit these hypothetical flights. A Cessna 152 identified in a real report uses its measured profile independently.

The [Blood sampler](../src/vgttraining.blood) illustrates small aircraft practising repeated touch-and-goes on 12L/30R. Every arrival, departure and time is simulated. There are no individual tracks, identifiers, live weather inputs, traffic clearances or connections to KLAS aircraft. This is a scene model. Do not use it for flight planning or navigation.

## Why this runway

* The [VGT draft master plan, §1.4.5.2](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-1-v6-EX-reduced-size.pdf#page=42) estimates roughly one third of all movements involve pattern work. About 90% of that activity uses 12L/30R. The plan also gives a distribution for single-engine aircraft across the field. That broader population includes traffic outside the pattern. The sampler leaves the remaining practice on 12R/30L and 7/25 unmodelled because the pattern split between those runways is unclear.
* The [airport noise guide](https://fsweb.harryreidairport.com/fswebfile/810e157b-8680-422e-bd0f-c30354a14a42/402750/FlyQuiet08_Web.pdf#page=1) names 12L for calm-weather practice and gives 800 ft above field level. The [FAA airport record via AirNav](https://www.airnav.com/airport/vgt/) gives a 4,199 ft strip and a 199 ft displacement at 30R. Its general traffic table lists left turns. A [historical tower interview](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=5+-+ERA22FA318+-+ATC+Attachment+5+-+Interview+Summaries+-+FINAL-Rel.pdf&ID=17592842#page=5) describes a preference for right turns at 30R. The model uses left turns on 12L and right turns on 30R during staffed hours, keeping both circuits away from the adjacent parallel runway.
* [Chapter 3 of the master plan](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-3-v10-EX-reduced-size.pdf#page=4) assumes 60% south and 40% north flow in its capacity analysis. A single draw per Pacific date uses those weights. This keeps a pair together through all turns and omits actual wind shifts and runway changes.
* [FAA local information](https://www.faa.gov/flight_deck/vgt) describes typical pattern speeds up to 100 knots. The [West Air fleet](https://www.westairflighttraining.com/faqs) includes six Cessna 172s and one 152 among other aircraft. The two training silhouettes use a representative 6 to 1 ratio. One school’s fleet cannot establish a field-wide mix or usage rate.

## How busy it gets

The [lighting notes](VGTHOURS.md) trace the [county’s 226,518 operations in 2025](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A882a0b33-f330-4419-a245-9c117d13a05a/original/as/2025-Aviation-PM.pdf#page=1) and the [plan’s 93.1% daytime estimate](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-2-Forecast-v5-EX-reduced-size.pdf#page=27). The latter covers 07:00–22:00 and relies on earlier flight-plan data that miss much visual traffic. Neither source measures hourly practice arrivals. The plan’s pattern fraction directly describes the activity shown here. The lighting model instead estimates independent after-hours requests, so its adjustment for training circuits does not apply again.

[FAA counting conventions](https://www.faa.gov/documentLibrary/media/Order/6480.7D.pdf#page=199) pair a landing with a takeoff for each touch-and-go. Treating the selected pattern movements as pairs gives a rough rate of `226,518 × ⅓ × 0.90 × 0.931 ÷ (365 × 15 × 2) ≈ 5.78` contacts per hour. The 2025 scene has 8,628 complete half-hours of daylight within [tower hours](https://vgt.aero/pilot-information), or 4,314 hours in total and 11.82 available hours per day. At three contacts per lesson this suggests about 23 lessons per day.

* Only complete half-hours between the later of sunrise or opening and the earlier of sunset or closing can host a lesson. The spare minutes are divided between the two ends of the day. All dates follow the shared Pacific solar calendar, including daylight saving time.
* The [plan’s seasonal discussion](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-2-Forecast-v5-EX-reduced-size.pdf#page=30) suggests a modest peak in March, May and October. Model targets are 24 lessons on those dates, 22 in July, August and December, and 23 otherwise. Blocks centred during [one local school’s 08:00–17:00 office hours](https://www.westairflighttraining.com/contactus) get weight 4, others 3. These weights and seasonal adjustments are assumptions. Two independent draws per block divide the daily target in proportion to the weights, allowing quiet periods and occasional pairs.
* Each lesson repeats two to four contacts. Both members of a pair use the same speed scale and direction with a stagger of 148–192 model seconds. Start times vary within the block, with at least 45 model seconds clear at each end. The timer needs no history, and changing the camera cannot create another flight.

## Sampling and checks

<details>
<summary>Sampling the circuit and checking a year of lessons</summary>

Call `vgt_training(t,ms)` with a matching `VegasTime` and Unix timestamp in milliseconds. Each of the two slots is independent. Draw only active slots. Use runway axis 2 from the 12L pavement end for both directions. `along` and `side` are feet, with positive side to the right looking down 12L. `da` and `ds` form the unit tangent in those same coordinates. `north` selects 30R, `small` selects the 152, `agl` is feet above a flat field, `knots` is ground speed and `opacity` runs from 0 to 256. Wheels touch when `agl == 0`.

The geometry, speeds, 340-second nominal lap and four-second boundary fades are illustrative. Each entry joins downwind, each landing rolls briefly before climbing again and the last crosswind leg carries the trainer beyond the northern map edge. The straight segments and quarter-turns meet at matching speeds and positions. The model omits taxiing, actual terrain clearance, airspace, weather and controller decisions.

Run `blood test --release --guard -k 'VGT training' -k 'VGT lighting'`. The [tests](../src/vgttrainingtests.blood) cover both directions, altitude and speed continuity, repeated seeks, 606,330 paired positions at one-second steps across the gap range, and a 2025 replay every 12 seconds. The spacing check allows for both aiming offsets and the motion between samples. Simulated pairs stay over 4,000 ft apart with one trainer at most rolling on the runway. This is a visual separation check only.

The 2,628,000 replay samples yielded 8,351 simulated lessons and 24,954 contacts (5.78 per available hour). Of those contacts 14,357 ran south and 10,597 north. Every active sample fell inside staffed daylight. A future public hourly series of VGT training counts could replace the broad time weights.

</details>

## Rendering the circuit

The [flight layer](../src/vgtflight.blood) projects the app’s published-length 12L/30R axis and uses the ground-track tangent for both wing and fuselage direction. It interpolates the 2,188.6 and 2,145.1 ft physical end elevations from the [airport record](https://www.airnav.com/airport/vgt/). Lift and shadow use the modeled height above the local field. The compact view compresses height for legibility. The two passes share vehicle movement, sunlight and the existing amber simulation marker.

Training requires the registered field, an intersecting western camera and simulation mode. Waiting, live and stale observation feeds never add school aircraft. Turning the time dial samples the same lessons in either direction. A release blends the two motion clocks under the same sky.

The [152 handbook, page 118](https://aacit.org/wp-content/uploads/2021/11/1978-Pilots-Operating-Handbook-Cessna-152.pdf#page=118) places the landing light in the nose cap. The [172S handbook, page 211](https://www.flygoodyear.com/images/downloads/Cessna%20CE-172SP%20POH.pdf#page=211) describes the left leading-edge cluster. Both models get tip lights and a red fin beacon. The 172S also gets white strobes. This example 152 lacks the optional strobes. The landing light stays on in the traffic pattern, following the general idea of [FAA Operation Lights On](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html). Pulse rates, installation detail and switch choices are illustrative. They are unrelated to any particular registration.

For offline touch-and-go checks use UTC milliseconds `1735743822544` (30R) and `1746731933867` (12L) at camera `-6388 -3316`. Inspect the second before contact, wheel roll and climb. Reverse the sequence and try the odd camera offset `-6387 -3315`. No observation feed is required.

On a matching western survey, `--west-check` now compares 32 more full images across approach, touchdown, roll, climb, empty nighttime views and rewind. At `3ce64cf`, macOS and Linux ARM64 each passed 173 focused release tests, 120 independent crops and 213 cold redraw comparisons. All 13 exported western frames matched across platforms. The circuit uses the shared aircraft catalog. The more detailed [Cessna 152 profile](https://github.com/xberenguer/mini-world-blood/pull/83) can land independently.

The [pavement checks](VGTAPRON.md) for live surface reports are independent of the training schedule.
