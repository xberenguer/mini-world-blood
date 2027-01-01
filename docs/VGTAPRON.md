# North Las Vegas surface reports

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1" alt="A simulated Cessna 172 follows the center of runway 12L at North Las Vegas" width="750"></picture></a>

[Open the simulated surface report](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-cessna.gif?v=vegas1) · Two synthetic positions keep this C172 on the pavement. The offline example shows interpolation between them.

The [Blood helpers](../src/vgtapron.blood) define a deliberately small area for aircraft ground reports at VGT. A report needs both compatible metadata and a point on selected pavement. This is a visual estimate with gaps. Do not use it for navigation.

## Mapped area

The [FAA diagram](https://www.faa.gov/aero_docs/dtpp/2612/06970AD.PDF#page=1) and [airport record effective 24 December 2026](https://www.airnav.com/airport/vgt/) give three 75 ft wide runways. The [map projection](../src/mapdata.blood) uses metres east and north. Each runway rectangle joins its physical ends, including the 199 ft before the displaced 30R landing threshold.

[Geofabrik’s Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated 26 December 2026 supplies the remaining geometry. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The outer airport polygon intersects 29 mapped highway ways and three car parks. Two apron edges meet a service route or a building.

* The [draft airport plan, §§1.4.3–4](https://vgt.airportstudy.net/wp-content/uploads/sites/49/2025/08/VGT-Ch-1-v6-EX-reduced-size.pdf#page=39) gives 35 ft taxiways. The 19 straight sections in `vgt_apron` are 8 m wide. Each fits inside a 5.334 m buffer around its mapped centreline. The unnamed parallel to 12R matches B in table 1.12.
* Eleven regions sit at least 5 m inside the eight mapped apron outlines. They cover about 85,000 m² of the mapped 127,000 m². The plan estimates 4.4 million square feet (409,000 m²) of apron pavement. Missing polygons, bends, hangars and uncertain joins stay empty.

The combined area of about 240,000 m² lies within the airport. In this snapshot it stays over 8 m from the boundary, 11 m from buildings and barriers, 16 m from highway centrelines and 25 m from car parks. These checks use mapped ways. Unmapped features, position errors and later changes remain possible.

## Which reports qualify

`vgt_surface_report` requires [explicit ground status and a direct ADS-B transponder](https://www.adsbexchange.com/version-2-api/) with a valid [public address and flags](../src/airmemory.blood). The [adsb.fi serializer](https://github.com/adsbfi/readsb/blob/dev/json_out.c#L607-L611) can omit zero flags. Military, PIA, LADD, unknown or malformed flags fail the public check.

A fresh [type designator](https://www.faa.gov/documentLibrary/media/Order/2024-04-29_FAA_Order_JO_7360.1J_Aircraft_Type_Designators--post.pdf) must match the [emitter category](https://www.faa.gov/sites/faa.gov/files/aircraft/air_cert/design_approvals/transport/FAA-003_CNS_Guidance_Harmonization.pdf#page=37). Local school fleet pages support this narrow list.

* A1 light aircraft include [C152, C172 and C82R](https://www.westairflighttraining.com/faqs), [C182 and SR22](https://702aviation.com/), [P28A and PA23](https://pilottraininglv.com/fleet), [PA44](https://atpflightschool.com/locations/nevada/las-vegas-flight-school-vgt.html) and [BE76](https://vegasaviation.com/about-us/fleet/).
* A7 rotorcraft include [R22 and R44](https://702aviation.com/).

The designator is evidence for an aircraft family only. It cannot establish operator, mission or civil status. Missing, ambiguous and remembered types do not qualify.

## Live playback

The [shared parser](../src/flights.blood) keeps the existing age, speed, heading, displacement and timing limits. A single observation never draws an aircraft. If either end of a pair is on the VGT pavement, both observations need fresh compatible public reports agreeing with the displayed model. An incompatible arrival or departure starts a new segment. A numeric altitude remains airborne. The model never infers a landing from proximity or a stalled speed.

Ground pairs follow the same straight interpolation as KLAS. Every intermediate VGT ground position must still pass the pavement check. Two accepted points 71 m apart on taxiway A and runway 7 leave a gap across the grass. During that gap the aircraft is hidden. The scene supplies no taxi route, turn or takeoff. Delayed reports still fade out on the shared clock.

## Coverage and capacity

<details>
<summary>Feed radius, capacity and replay checks</summary>

Both hosts [request one circle](../src/airarea.blood) centred on 36.08° N, 115.15° W. A great-circle calculation using a 6,371 km sphere puts the farthest selected pavement at 8.54 nautical miles or less and the entire mapped airfield within 8.70. The former 8 nautical mile search included about 54% of the selected pavement by area. The previous nine-mile search covered VGT. The [14 nautical mile search](REGIONAL-AIRPORTS.md) adds the outer fields. Reception, filtering and capacity can still leave gaps.

The [adsb.fi public API](https://github.com/adsbfi/opendata#limits) permits up to 250 nautical miles and one public request per second. The existing cadence stays at five seconds after success. Flight data by [adsb.fi](https://adsb.fi/) for personal, noncommercial use under [its terms](https://github.com/adsbfi/opendata#terms).

The [712-hour replay](LIGHTTYPES.md#coverage-check) averaged about 23 and 34 observations per 30-second interval across all heights and surface reports within 8 and 25 nautical miles respectively. [World Flights](https://huggingface.co/datasets/milleleaf/world-flights) samples [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). This separate archive cannot establish peak traffic or actual adsb.fi response sizes at nine miles.

Run `blood test --release --guard -k 'Aircraft area' -k 'Mac feed'` offline. Two synthetic responses each contain 255 padded rows of 1,024 bytes plus framing and whitespace, totalling 262,142 bytes. The Mac accepts 262,143 bytes. The 262,144-byte Linux buffer reserves a terminator and rejects a full buffer, leaving 262,142 usable bytes. The common parser retained its first 48 eligible tracks, split evenly between the two airports in this test. A full pool skips additional new tracks. A body above the [Mac](../src/macfeed.blood) or [Linux](../src/updates.blood) limit is discarded.

</details>

## Height and checks

`vgt_elevation` estimates feet above mean sea level from the three linear runway grades. Each grade stops at its end elevations and receives weight `1 / (100 + d²)` for distance `d` in metres to its centreline segment. This smooths the crossing. For airborne drawing only, `vgt_air_level` blends back to the KLAS estimate with a cubic smoothstep from 1.5 to 3.5 km around 36.2107° N, 115.1944° W. Height cannot establish ground status.

Run `blood test --release --guard -k 'VGT apron'`. The [tests](../src/vgtaprontests.blood) check map alignment, admission and exclusions, the 71 m span from A to runway 7 with a gap in between, and both blend edges. End heights agree within 0.03 ft. Across 1,001 points per runway the estimate stays within 0.30 ft of each linear grade. These errors describe interpolation. Actual terrain may differ. A separate 2 m grid comparison against a polygon union agreed on all 675,000 points including 59,806 inside.

Run `blood test --release --guard -k 'VGT reports' -k 'VGT apron'` without a network connection. The [synthetic playback tests](../src/vgtapronreports.blood) exercise rejected rows, stale feeds, the gap in both directions, a stationary helicopter, mixed pairs, a conflicting earlier model, original KLAS eligibility, shadows and half-sample pans. No live reports are test inputs.
