# Aircraft type, shape and scale

An exact ICAO designator selects a representative length, wingspan and outline. The model gives the E75L a 31.00 m span and the CRJ9 a 24.84 m span with the engines aft. Taxi speed, altitude, category and camera position have no effect on the selected dimensions.

The [FAA Aircraft Characteristics Database](https://www.faa.gov/airports/engineering/aircraft_char_database) supplies the October 2024 reference. Of its 388 designators, 22 already had representative models. The table in `jettypes.blood` adds 364. B3XM, [23 helicopter designs and one gyroplane](ROTORCRAFT.md) and [76 additional fixed-wing designators](LIGHTTYPES.md) bring the total to 487. The [B2 flying wing](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/195832/USAFmuseum/northrop-b-2-spirit/) and [V22 tiltrotor](https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2417719/v-22b-osprey-tilt-rotor-aircraft/v-22b-osprey-tilt-rotor-aircraft/) lack matching outlines. They follow the same category fallback as unknown types.

## Gaps in the feed

A bounded table in memory remembers the most recent confirmed dimensions for up to 96 ICAO addresses for 30 minutes after an accepted type report. Entries hold only the address key, time and shape parameters. A new segment still requires two fresh fixes to appear. Its paint is evaluated separately. Missing types can reuse the size. An explicit replacement type supersedes it for the next segment. Category guesses, non-ICAO and restricted reports do not populate the table. Closing the session discards the table.

## Reading the table

Match column A exactly. Use length R and span Q with tip devices when given, otherwise span P. Multiply feet by 30.48 and round once to whole centimetres. The original measurements are often rounded to tenths of a foot. Individual variants and retrofits can differ. Existing manufacturer selections in `airframes.blood` take precedence.

| Code | Length (m) | Span (m) | Reference for the exception |
| --- | ---: | ---: | --- |
| AT75 | 27.17 | 27.05 | [ATR 72-500 drawing](https://www.atr-aircraft.com/wp-content/uploads/2020/07/72-500.pdf#page=1) gives the full span. |
| B744 | 70.67 | 64.44 | [Boeing 747-400](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-400_Rev_F.pdf#page=32) shows the winglet configuration. |
| B773 | 73.86 | 60.93 | [Boeing 777-300](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/airports/faqs/arcandapproachspeeds.pdf#page=3) distinguishes the long body and original wing from the ER wing. |

[Five additional manufacturer measurements](AIRPORT.md#reported-shapes) refine AT46, AT76, BCS1, BCS3 and GLEX. The other designators keep their existing dimensions.

Aircraft and shadows share approximate fixed-wing silhouettes. The supplemental table separates four-engine jets, two radar aircraft layouts and a swept variable-geometry bomber. Four canard designs share a foreplane and rear propeller layout. The L-39 has a separate trainer outline with wingtip tanks. The Cessnas, PC12, Diamonds, Warrior, Cirrus, EuroStar and Extra 300L in the [small aircraft table](LIGHTPROFILES.md) use manufacturer drawings to position wings and propellers. Additional [engine layouts](ENGINELAYOUTS.md) distinguish the dorsal, three-engine and twin-boom examples. Twin nacelles distinguish the B350 and [Saab 2000](https://www.saab.com/newsroom/stories/2022/march/saab-2000-30-year-anniversary-happy-first-flight-day). ATR and Dash 8 types use a longer regional turboprop body and propeller discs. Separate aft-engine shapes distinguish the compact business jet, the long swept-wing jet and the CRJ and ERJ families. E-Jets and larger transports use the swept airliner wing. Eleven types have [four underwing engines](jetdetail.md). Vertical profiles remain simplified.

The map projects length along the heading and span across it. A124, A346, A388, B748, B778 and B779 exceed the 74 m by 65 m redraw area. These six keep their nominal measurements in the table and use one uniform reduction for the body, lights and shadow. All other named types use their nominal sizes.

## Reproducible checks

Run `blood test --release --guard -k 'KLAS types'` and the existing `One reported aircraft` test. The latter uses synthetic observations with a designator only at touchdown. Check the `Heavy aircraft`, `KLAS solar` and `Valley flights` cases for clipping and redraws.

For a visual comparison use the synthetic positions in `jettypescheck.blood` at 1798315200000 ms. Compare camera offsets (4000, 720) and (4001, 721). The aircraft and shadows should shift together by one display pixel. Check the PC12, B350, CRJ9, E75L, B763 and A388 at the same heading, then turn through 90 degrees and inspect both tips. Repeat after dark and let the reports expire to check for leftover lights. Run `--ascii-check` on the prepared valley as a separate full-frame check. The offline gate fleet alone does not exercise the type lookup.
