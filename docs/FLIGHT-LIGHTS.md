# Aircraft lights at Harry Reid and North Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798467050000,4160,789"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/a5-exit.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/a5-exit.gif?v=75324cd" alt="A simulated jet turns off runway 26L with red and green lights visible before sunrise" width="735"></picture></a>

[Replay the A5 exit](https://xberenguer.github.io/mini-world-blood/#view=1798467050000,4160,789) · Follow the wingtip lights around the curve as the aircraft slows.

Both aircraft passes read one [Blood snapshot](../src/flightlights.blood) at the motion clock for each swept-wing jet. It follows the simulated [D-gate turn](../src/airportpaths.blood), including the longer valley approaches and climbs. Parked stands stay dark. [ERJ-140 and ERJ-145 profiles](REGIONALJETS.md#reported-lights), [reported Cessnas](#reported-high-wing-cessnas) and [helicopters](ROTORCRAFT.md#simulated-lighting) use their own lamp positions.

## Operating assumptions

[FAA AIM 4-3-24](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html) describes normal lighting practice, pilot discretion and exceptions for glare or other hazards. The scene assumes an equipped airliner in normal visibility. Lights are illustrative. ADS-B positions do not supply switch states, engine state or clearances.

| Model phase | Visible lights |
| --- | --- |
| Parked at a gate | Off |
| Tug pushback | Steady position lights and pulsing red beacon |
| Ordinary taxi | Same, plus a warm forward lamp that fades to zero over the last two knots |
| Stopped short | Position lights and red beacon only |
| Runway crossing | Both white wingtip strobes and a steady white landing beam join the position lights and beacon |
| Entering the departure runway and lining up | Strobes on, taxi lamp steady, landing beam off |
| Takeoff roll, landing and runway exit | Strobes and steady landing beam through the runway portion |
| Airborne | Position lights, red beacon and strobes. The landing beam remains on below 10,000 ft |

The model starts its beacon with pushback and assumes power through a hold. It keeps position lights on by day as well as at night. The takeoff roll substitutes for an unknown clearance time. The airborne threshold follows the voluntary Operation Lights On guidance using the scene's altitude in feet. Brightness, flash lengths and the compressed forward beam are visual choices. No fixture-specific optical model, pilot overrides or visibility exceptions are simulated.

## Timing and position

[14 CFR Part 25, §§25.1385 and 25.1401(c)](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol1/xhtml/CFR-2025-title14-vol1-part25-subpartF.html) describe left red, right green and rear white position lights, and an effective anticollision frequency of 40–100 cycles per minute with provisions for overlapping fields. The scene uses a 1,200 ms cycle. A red beacon lasts 65 ms with a 95 ms fade. A paired white flash starts 600 ms later, lasts 40 ms and fades for 60 ms. That gives 50 red and, when enabled, 50 white pulses per minute. The simulation staggers aircraft by 317 ms per stand or temporary feed slot. The landing light stays steady throughout a flash. No airline-specific pulse schedule is assumed.

The [six surveyed holds](../src/turnfleettests.blood) lie about 89–99 m from their [KLAS runway axes](../src/klas.blood). For modeled movements, the nearest axis within the physical runway ends gets an approximate 92 m band on either side. Project half the jet length across that axis so the nose can enter first and the tail clear last. This separates an A5, M, Y or D crossing from final lineup on the booked runway. In particular a jet lining up on 01R can also be near 26R. Choosing the closer axis avoids an early landing light. The band is a drawing approximation. [Airport geometry and credits](AIRPORT.md) include © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

Reported flights never inherit a modeled booking. A surface fix below 0.5 kt stays dark. Moving ground reports use taxi lighting unless the plane is within the [150 ft runway width](../src/runways.blood), tracking within about 11.5° of either runway direction and moving at least 50 kt. These conservative thresholds are inference rules. The aircraft's existing airborne flag and altitude govern airborne lights. Feed expiry and interpolation are unchanged.

## Reported high-wing Cessnas

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1" alt="A simulated Cessna 172 rolls to the right between two rows of runway lights at North Las Vegas" width="750"></picture></a>

[Open the simulated Cessna](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1) · The moving speck between the two light rows is a C172. A synthetic ground report drives this offline example.

The [shared model](../src/cessnalights.blood) derives the visible lamps from existing motion and aircraft shape. The [712-hour sample](LIGHTTYPES.md#coverage-check) contains 19,574 surface observations of C152, C172, C182 and C82S within 25 nautical miles of KLAS. The C172 alone accounts for 18,178. These are replay rows across the whole area, including points outside the current feed radius. They measure neither flights nor switch states. The [VGT admission list](VGTAPRON.md) stays unchanged. C82S is outside that list.

<details>
<summary>Landing light locations in three Cessna handbooks</summary>

* The [1978 152 handbook, p. 118](https://aacit.org/wp-content/uploads/2021/11/1978-Pilots-Operating-Handbook-Cessna-152.pdf#page=118) places one landing light in the nose cap. We omit the optional second bulb and strobes, as in the [training circuit](VGTTRAINING.md#rendering-the-circuit).
* The [172S handbook, p. 211](https://www.flygoodyear.com/images/downloads/Cessna%20CE-172SP%20POH.pdf#page=211) locates landing and taxi lights in the left leading edge. The [maintenance manual](https://pdfcoffee.com/cessna-172-amm-2-pdf-free.html) puts them between wing stations 100 and 118. The [station diagram](https://www.aeroelectric.com/Reference_Docs/Cessna/cessna-misc/C172_Training_Manual-SAMPLE-1Jul2011.pdf#page=23) shows that bay. One point represents both lamps about 109 inches (2.77 m) left of centre.
* The [182T handbook, p. 289](https://spartanflightacademy.com/wp-content/uploads/2025/10/182T-poh.pdf#page=289) describes both a left cluster and an LED installation in both wings. We use the left cluster and approximate the same spanwise position as the 172S for both [Skylane profiles](LIGHTPROFILES.md).

</details>

After the existing position filters, the [renderer](../src/trainerlights.blood) treats a ground speed of 0.5 kt or less as stopped and dark. This can hide a powered aircraft waiting in place. Moving ground reports have navigation lights, a tail beacon and, when fitted, a warm taxi light. Its intensity reaches full strength at 2 kt. Ordinary taxi omits landing lights and white flashes. A roll needs at least 50 kt within the physical runway ends and width, tracking within about 11.5° of the axis in either direction. [North Las Vegas](../src/vgtfield.blood) uses its own 75 ft width. A fast but misaligned crossing still reads as taxi.

A roll activates the landing light and any wingtip strobes. Airborne reports keep the strobes and use a steady landing light below 10,000 ft, even in daylight. This follows the visibility principle in [FAA AIM 4-3-24](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html). The existing simulated circuit has a known touch-and-go and keeps landing lights throughout. Only the drawing and pulse model are shared. A temporary slot sets the phase. Daylight reduces the glow of the lamps. No intensity, aircraft fit, engine state or clearance can be measured from a position report.

Run `blood test --release --guard -k Cessna`. The [Cessna checks](../src/cessnalighttests.blood) and [shared raster test](../src/reportlighttests.blood) compare each lamp group independently at eight headings and two offsets on solid dark and pale backgrounds. All 448 active pairs differed after ASCII projection. All 192 stopped or unequipped controls matched. In 431 active pairs at least one pixel reached a summed absolute red, green and blue difference of 24. The taxi lamp reached that threshold in 94 of 96 pairs. These checks measure visibility over flat backgrounds. Nearby lights can merge over textured ground.

## Checks

Run `blood test --release --guard -k 'KLAS flight lights'`. The [guards](../src/flightlighttests.blood) cover all six routes across eight fleet sizes, the complete turn, two independent flash trains over a minute, steady forward lighting, pulse locations in both raster passes, stationary reports and release from a held clock. The macOS guarded release run passed 1,024 tests with two Linux-only skips.

For a visual check, center the valley camera at the following pixel offsets and render the given UTC milliseconds. These public-map views use the regular window compositor.

| Offset | Unix ms | What to look for |
| --- | --- | --- |
| 4062, 593 | 1798537200000 | Gate with no jet lamps |
| 5126, 67 | 1798538064000 | 26R hold with beacon pulse |
| 5126, 67 | 1798538064210 | Same hold between pulses |
| 5185, 97 | 1798538094600 | Entering 26R with strobes and taxi lamp |
| 5176, 120 | 1798538118480 | Takeoff roll with steady landing beam |
| 2996, 1700 | 1798337131483 | Lining up on 01R |
| 2904, 1513 | 1798520524766 | Crossing 19L after a hold on Y |

A local comparison against `7393aa7` at 25 fixed instants kept the gate crop identical. The other 24 changed within 24 output pixels of the aircraft centers. Follow-up work could compare the rendered pulses with a documented aircraft-specific lighting controller before assigning any type-specific patterns.
