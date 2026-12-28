# Regional jets with rear-mounted engines

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-regional.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-regional.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-regional.gif?v=vegas1" alt="A slender simulated Embraer ERJ-145 moves from upper right to lower left at dusk" width="750"></picture></a>

[Open the simulated ERJ-145](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-regional.gif?v=vegas1) · Look for the narrow body ahead of the wings. A synthetic E145 report drives this offline example.

Six reported designators use five [Blood profiles](../src/regionaljets.blood). The lengths and spans in the [FAA-based catalog](AIRPORT.md#reported-shapes) stay fixed. The manufacturers’ drawings locate the cockpit, main wing, engine pods and tailplane within each footprint. The E-Jets, including the E175 used in simulated gate stays, have underwing engines and keep their existing shapes.

<details>
<summary>Six designators, dimensions and drawings</summary>

| Code | Catalog length × span in metres | Reference and model choice |
| --- | --- | --- |
| E135 | 28.47 × 20.06 | [ICAO Doc 8643](https://cfapps.icao.int/doc8643/reports/Part3-By%20Model%20Number_Name.pdf#page=41) groups the ERJ-135 and ERJ-140 under E135. The existing dimensions most closely match the [ERJ-140](https://www.embraer.com/media-center?detail=31765&mediatype=NEWS) at 28.45 × 20.04 m. Shorter ERJ-135s will appear too long. |
| E145 | 29.87 × 20.06 | [Embraer APM 145/1100, figure 2.2.1](https://www.embraer.com/media/2q1d040a/erj-emb-145_apm_140.pdf#page=20) gives 29.87 × 20.04 m and a 7.55 m tailplane. The [XR](https://www.embraer.com/media/2q1d040a/erj-emb-145_apm_140.pdf#page=21) spans 21 m and cannot be separated from the common version here. |
| CRJ1, CRJ2 | 26.76 × 21.21 and 26.76 × 20.94 | [Bombardier CSP A-020, figure 2](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATT1ES4H.pdf/CRJ200APMR8.pdf#page=25) shows one plan for the CRJ100 and CRJ200, 26.77 × 21.23 m. They share the same profile with a 6.20 m tailplane and comparatively forward nacelles. Each retains its catalog span. |
| CRJ7 | 32.49 × 23.26 | [Bombardier CSP B-020, figure 1](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTE8Q23.pdf/CRJ700APMR15.pdf#page=31) gives 32.48 × 23.25 m. The [plan view](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTE8Q23.pdf/CRJ700APMR15.pdf#page=32) shows the wider 8.54 m tailplane and 4.85 m wing root chord. |
| CRJ9 | 36.21 × 24.84 | [Bombardier CSP C-020, figure 4](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTQF1EY.pdf/CRJ900APMR11.pdf#page=38) gives 36.24 × 24.85 m. This wider-wing version has a [1.89 m tip chord](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTQF1EY.pdf/CRJ900APMR11.pdf#page=39). The [earlier version](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTQF1EY.pdf/CRJ900APMR11.pdf#page=31) has a 23.25 m span. |

</details>

## How the shapes were estimated

Measure from the nose back to each station in the plan view. Convert that fraction of the full length to a coordinate between +16 at the nose and −16 at the tail. Scale sideways distance from the centreline to 14 at the tip. At the fuselage, flap break and tip, take the midpoint and half the distance between the leading and trailing edges. Interpolate those values between stations. For example, the ERJ-145 wing angles back from −0.43 at the root through −1.02 at 5.32 units off centre to −3.33 at the tip. The CRJ100/200 root sits farther forward at +1.33.

For E135, the [ERJ-140 manual, figure 2.2.1](https://studylib.net/doc/25866849/apm-140) gives a 13.53 m wheelbase, compared with 14.44 m on the ERJ-145. The profile approximates the shorter model by moving the common wing forward 0.91 m from its ERJ-145 position measured from the nose. It keeps the cockpit the same distance from the nose and the engines and stabilizer the same distances from the tail. This assumes the same nose gear and main gear offsets.

The [compact map](../src/lightcraft.blood) draws the wing centreline, tailplane and two rear engine strokes. The [fine pass](../src/airportdetail.blood) and [shadow](../src/airshadow.blood) share the tapered shapes. The windscreen, pylons, taper and intakes are simplified for the character grid. Estimated mid-body heights from the side views are 2.10 m for both ERJs and 2.25, 2.75 and 3.10 m for the three CRJ profiles. They approximate the ground offset of each shadow. A report does not establish exact trim, gear compression, winglet fit or paint.

## Local sample and checks

In 712 hours of the [World Flights replay](https://huggingface.co/datasets/milleleaf/world-flights), from 27 November 2026 at 08:00 UTC through 26 December at 23:59 UTC, these types accounted for 23,181 of 1,051,796 observations within 25 nautical miles of KLAS at or below 12,000 feet. Within 8 nautical miles they accounted for 13,238 of 425,851. The 25-mile sample included 12,958 E135, 7,516 E145, 1,472 CRJ2, 732 CRJ7 and 503 CRJ9 observations. CRJ1 shares the CRJ2 drawing but had no observations in this interval. These are 30-second samples and may count the same aircraft many times. Data from [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

<details>
<summary>Outline checks and measured drawing cost</summary>

The [regional tests](../src/regionaljettests.blood) check each designator and the boundaries of its wings, engine pods and tail. They also draw 192 paired synthetic views at matching sizes, changing only the profile in the second view. Run them with `blood test --release --guard -k "Regional jets"`. All 77 focused aircraft checks passed on Apple silicon.

A separate local test compared the former shared outline against the new profiles on the same pavement, using eight headings in each of four conditions, parked and airborne in daylight and at night. The final 5 × 7 character masks changed in all 192 regional comparisons. All 64 C150 and C152 controls stayed identical. Daylight over bright pavement still makes the small differences harder to see. The cached and fresh map renders agreed in all 720 comparisons, including 180 blended frames and 44 with the aircraft centre outside the view but the shadow centre inside.

The fine pass skips empty regions beyond the possible wing and tail outline, allowing for the soft edge and rotated subpixel samples. With this shortcut disabled, all 864 comparisons across six fractional positions and 24 headings gave identical raw pixels, damage marks, tile masks and final ASCII pixels.

A private release build alternated the old and new shapes, drawing 1,440 synthetic aircraft per pass with varying headings and fractional positions. Half were parked and half used daylight with shadows. After one warm-up pair, the median thread CPU time across seven pairs was 101.42 µs per aircraft for the previous shape and 63.50 µs for the new profiles. These figures cover the compact, fine and shadow drawing calls. They do not predict whole-frame rates.

</details>

A useful next check is to compare the same aircraft against pale apron, dark taxiway and runway markings through a full daylight cycle.

## Reported lights

In the same 712-hour replay, the separate surface subset within 25 nautical miles of KLAS contained 38,236 E135 and 20,078 E145 rows. The sample includes airports and positions outside the live scene. It informs which profiles to draw in detail. Neither lamp states nor gear extension come from the feed.

The [ERJ lighting description](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LIGHTING_1_1.pdf#page=14) places two taxi lamps and one landing lamp on the nose strut. Two more landing lamps sit on the leading edges near the fuselage. [ATSB bulletin 56, p. 11](https://www.atsb.gov.au/sites/default/files/media/5772282/ab-2016-176_bulletin_issue-56-final.pdf#page=11) corroborates the counts and the relative brightness. From [Embraer figure 2.2.1](https://www.embraer.com/media/2q1d040a/erj-emb-145_apm_140.pdf#page=20), the nose-to-strut distance is about 15.2% of the 14.44 m wheelbase, or 2.20 m. Both profiles use that offset. The wing lamps follow the profile's leading edge about 0.57 m outside the body. That offset is an estimate for readability.

The [renderer](../src/erjlights.blood) uses the existing [reported jet rules](FLIGHT-LIGHTS.md#timing-and-position) with the compact aircraft's stopped threshold of 0.5 kt or less. Moving ground reports show a warm taxi point on the strut, navigation lights and a red beacon. A fast, aligned runway roll adds the landing lamps and white strobes. One brighter point covers the strut cluster. In flight we omit the hidden strut and show only the two wing landing lamps below 10,000 ft. The strut could actually be exposed on approach or climb.

The [standard installation](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LIGHTING_1_1.pdf#page=15) includes upper and lower fuselage beacons, tip strobes and a high tail strobe. One red pulse represents the overlapping beacons from above. White flashes share the established 50-per-minute pattern. Both wing tips retain their side colours between pulses, with a steady white tail point. The 145XR has a different arrangement with just two strobes. The feed designator cannot resolve that variant. These choices leave the CRJs, larger E-Jets, business jets and simulated bookings alone.

Run `blood test --release --guard -k 'ERJ lights' -k 'Regional jets'`. The [fixture checks](../src/erjlighttests.blood) cover matching, position, switch timing, drawing bounds and the direct Strip view. The [shared comparison](../src/reportlighttests.blood) toggles one lamp group at a time on solid day and night backgrounds. All 512 active comparisons changed the projected ASCII cells across 16 headings and two offsets. In 511 pairs a pixel reached a summed RGB difference of 24 or greater. All 128 parked controls matched. This checks visibility over solid colours. Individual points may merge over real pavement.
