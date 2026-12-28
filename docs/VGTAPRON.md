# North Las Vegas surface reports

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

## Height and checks

`vgt_elevation` estimates feet above mean sea level from the three linear runway grades. Each grade stops at its end elevations and receives weight `1 / (100 + d²)` for distance `d` in metres to its centreline segment. This smooths the crossing. For airborne drawing only, `vgt_air_level` blends back to the KLAS estimate with a cubic smoothstep from 1.5 to 3.5 km around 36.2107° N, 115.1944° W. Height cannot establish ground status.

Run `blood test --release --guard -k 'VGT apron'`. The [tests](../src/vgtaprontests.blood) check map alignment, admission and exclusions, the 71 m span from A to runway 7 with a gap in between, and both blend edges. End heights agree within 0.03 ft. Across 1,001 points per runway the estimate stays within 0.30 ft of each linear grade. These errors measure interpolation, not terrain accuracy. A separate 2 m grid comparison against a polygon union agreed on all 675,000 points including 59,806 inside.
