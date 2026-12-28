# Aircraft type, shape and scale

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1" alt="A simulated Boeing 747-400 with broad swept wings rolls down runway 26R" width="750"></picture></a>

[Open the simulated 747-400](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1) · Compare the wings with the width of the runway. This offline capture uses a synthetic B744 report.

An exact ICAO designator selects a representative length, wingspan and outline. Both Embraer 175 configurations are 31.68 m long. The E75L spans 28.65 m with extended tips and the E75S spans 26.00 m with the original winglets. Taxi speed, altitude, category and camera position have no effect on the selected dimensions.

The [FAA Aircraft Characteristics Database](https://www.faa.gov/airports/engineering/aircraft_char_database) supplies the October 2024 reference. Of its 388 designators, 22 already had representative models. The table in `jettypes.blood` adds 364. B3XM, [25 helicopter designs and one gyroplane](ROTORCRAFT.md) and [76 additional fixed-wing designators](LIGHTTYPES.md) bring the total to 489. The [B2 flying wing](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/195832/USAFmuseum/northrop-b-2-spirit/) and [V22 tiltrotor](https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2417719/v-22b-osprey-tilt-rotor-aircraft/v-22b-osprey-tilt-rotor-aircraft/) lack matching outlines. They follow the same category fallback as unknown types.

## Gaps in the feed

For up to 96 public ICAO addresses the renderer remembers the most recent confirmed shape for 30 minutes. Entries contain only the address key, time and shape parameters. Category guesses, non-ICAO addresses and restricted reports cannot populate the table. Closing the session discards it.

Two usable observations start a segment. A missing designator can use the remembered shape. An exact type in either opening observation takes priority over that memory. If both observations specify different exact types, the first sets the outline. The [paint check](airpaint.md) reviews both original observations before the renderer settles the shape. A type correction cannot erase a paint conflict. Once visible, the shape remains stable for the segment. Later accepted types can correct the next segment's memory.

[ADS-B emitter categories](https://support.adsbexchange.com/hc/en-us/articles/44705224053517-Emitter-Category-ADS-B-DO-260B-2-2-3-2-5-2) distinguish airplanes (A1–A6) from rotorcraft (A7). When a missing designator leaves only an explicit category, that distinction takes priority over incompatible memory. Surface vehicles (C1–C2) and obstacles (C3–C5) are excluded even when the report has a numeric altitude.

The opening fix can carry both course over ground and true heading. The renderer keeps the alternate angle only until the pair settles. It prefers true heading for ground movement and rotorcraft, and course for airborne airplanes. When a heading-only hover is corrected to an airborne airplane, the renderer waits for two fixes with valid courses.

When the first position borrows a remembered shape and the second supplies an unrecognized nonempty type, the pair uses the second report's category or the generic shape. An opening shape supplied directly by the first report keeps priority. An absent type alone does not invalidate memory.

## Reading the table

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1" alt="A simulated Boeing 727-200 on the same stretch of runway, shown at the same scale" width="750"></picture></a>

[Open the simulated 727-200](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-engines.gif?v=vegas1) · Same camera, speed and time of day as the 747 above. This synthetic B722 report produces a much shorter wingspan.

Match column A exactly. Use length R and span Q with tip devices when given, otherwise span P. Multiply feet by 30.48 and round once to whole centimetres. The original measurements are often rounded to tenths of a foot. Individual variants and retrofits can differ. Existing manufacturer selections in `airframes.blood` take precedence.

| Code | Length (m) | Span (m) | Reference for the exception |
| --- | ---: | ---: | --- |
| A359 | 66.80 | 64.75 | [Airbus A350 family figures, November 2026, p. 3](https://mediaassets.airbus.com/pm_38_946_946452-tvys5u2r1r.pdf?fileName=airbus-a350-family-facts-and-figures-november-2026.pdf#page=3) give overall length and span for the A350-900. |
| AT75 | 27.17 | 27.05 | [ATR 72-500 drawing](https://www.atr-aircraft.com/wp-content/uploads/2020/07/72-500.pdf#page=1) gives the full span. |
| B744 | 70.67 | 64.44 | [Boeing 747-400](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-400_Rev_F.pdf#page=32) shows the winglet configuration. |
| B773 | 73.86 | 60.93 | [Boeing 777-300](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/airports/faqs/arcandapproachspeeds.pdf#page=3) distinguishes the long body and original wing from the ER wing. |
| E75L | 31.68 | 28.65 | [Embraer 175 APM 2259, section 2.2.2](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=DCA20IA014+Attachment+2+-+Embraer+175+Airport+Planning+Manual-Rel.pdf&ID=13691419#page=30) specifies the extended wingtip. |
| E75S | 31.68 | 26.00 | The same manual, section 2.2.1, specifies the original winglet. [FAA type designators, p. 50](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_JO_7360.1K_Aircraft_Type_Designators.pdf#page=50) distinguish the two wings. |

[Five additional manufacturer measurements](AIRPORT.md#reported-shapes) refine AT46, AT76, BCS1, BCS3 and GLEX. The other designators keep their existing dimensions.

Aircraft and shadows share approximate fixed-wing silhouettes. The supplemental table separates four-engine jets, two radar aircraft layouts and a swept variable-geometry bomber. Four canard designs share a foreplane and rear propeller layout. The L-39 has a separate trainer outline with wingtip tanks. The Cessnas, PC12, Diamonds, Warrior, Cirrus, EuroStar and Extra 300L in the [small aircraft table](LIGHTPROFILES.md) use manufacturer drawings to position wings and propellers. Additional [engine layouts](ENGINELAYOUTS.md) distinguish the dorsal, three-engine and twin-boom examples. Twin nacelles distinguish the B350 and [Saab 2000](https://www.saab.com/newsroom/stories/2022/march/saab-2000-30-year-anniversary-happy-first-flight-day). ATR and Dash 8 types use a longer regional turboprop body and propeller discs. Separate aft-engine shapes distinguish the compact business jet, the long swept-wing jet and the CRJ and ERJ families. E-Jets and larger transports use the swept airliner wing. Eleven types have [four underwing engines](jetdetail.md). Vertical profiles remain simplified.

The map projects length along the heading and span across it. A124, A346, A388, B748, B778 and B779 exceed the 74 m by 65 m redraw area. These six keep their nominal measurements in the table and use one uniform reduction for the body, lights and shadow. All other named types use their nominal sizes.

## Reproducible checks

The [offline gallery examples](../tools/galleryflight.blood.in) feed two invented positions into the usual playback buffer on each frame. A cyan tail in these clips shows how a report would look. The clips contain no real flight, registration or operator data. The [North Las Vegas lesson](VGTTRAINING.md) instead samples the simulated circuit directly.

The [opening-pair fixtures](../src/airopeningtests.blood) use synthetic reports. They check an exact replacement after a long gap, both orders of a category conflict, later corrections, rejected headings and stationary aircraft. They also exercise C1 through C5 with ground and numeric altitude fields. All 45 focused release checks passed on Apple silicon, including paint vetoes, the six flight-light checks and the delayed replay cases.

Run `blood test --release --guard -k 'Air opening' -k 'KLAS types'` and the existing `One reported aircraft` test. The latter uses synthetic observations with a designator only at touchdown. Check the `Heavy aircraft`, `KLAS solar` and `Valley flights` cases for clipping and redraws.

For a visual comparison use the synthetic positions in `jettypescheck.blood` at 1798315200000 ms. Compare camera offsets (4000, 720) and (4001, 721). The aircraft and shadows should shift together by one display pixel. Check the PC12, B350, CRJ9, E75L, B763 and A388 at the same heading, then turn through 90 degrees and inspect both tips. Repeat after dark and let the reports expire to check for leftover lights. Run `--ascii-check` on the prepared valley as a separate full-frame check. The offline gate fleet alone does not exercise the type lookup.
