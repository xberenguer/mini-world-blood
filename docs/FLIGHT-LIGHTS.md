# Lights on moving jets at Harry Reid

Both aircraft passes read one [Blood snapshot](../src/flightlights.blood) at the motion clock for each swept-wing jet. It follows the simulated [D-gate turn](../src/airportpaths.blood), including the longer valley approaches and climbs. Parked stands stay dark. Compact aircraft and helicopters keep their own rendering.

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
