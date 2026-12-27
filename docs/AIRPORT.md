# Harry Reid International Airport

## What moves

The extended map shows KLAS at its registered scale. **Amber tails** mark simulated aircraft. In the offline city and time previews, four aircraft take turns landing on 26R, taxiing to the D gates, holding at the stand, pushing back and leaving again. It schedules fewer turns early in the morning. Flight assignments, speeds, taxi choices, occupancy and timing are simulated.

**Cyan tails** mark reported aircraft on the airport view. Live mode uses a short playback buffer to interpolate positions. A missing report never turns into a simulated flight. On startup the runway can be empty until two usable observations bracket the display time. Stale tracks fade out. No callsigns, registrations or raw reports go into city history.

This is an illustrative desktop scene. It cannot establish current runway use, air traffic clearances or flight status.

## Gates and service vehicles

Mapped parking positions are independent of radio coverage. Many stopped aircraft have no useful position report. Even in the live view, the airport uses amber aircraft and occasional service carts at surveyed stands. When a reported aircraft gets close, the simulated one fades out. The observed count only includes actual reports.

The builder pairs lead-ins with jet bridges, checks the swept area against adjacent stands, service roads, taxiways and structures, and leaves the four complete turns clear. The December 26 extract yielded 57 usable stands. That number describes a subset of the model. It is neither the airport capacity nor a current gate count.

The airport’s [Q3 2026 report, page 11](https://assets.ctfassets.net/2pnrhs9eukyp/72fAkrHm4REz16qkpQOEcw/3a03c79e2e2f6e439b62a7c9b0c83357/2026_3rd_Quarter_Noise_Complaint_and_Land_Use_Review_Report.pdf#page=11) and [Q4 2025 report, page 10](https://assets.ctfassets.net/2pnrhs9eukyp/3JMfY9T4nEOeoMktd2Krsn/6b7d994872d889990cdf71dcd462b609/4th_Quarter_and_Annual_Noise_Complaint_and_Land_Use_Report.pdf#page=10) give monthly average operations for aircraft over 75,000 pounds. Night runs between evening and morning civil twilight.

The two quarters suggest a civil-night share of about 18% for those movements. We used that broad split to shape an illustrative [hourly curve](../src/klasrhythm.blood). Parked occupancy has its own curve. Stays can span the clock change overnight. The 90-minute daytime windows are staggered by stand. Pushback, service visits, aircraft type at a stand and occupancy are estimates.

## Approach lighting

The [FAA approach system description](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_6850.2C.pdf#page=16) distinguishes steady 26R from the two sequenced installations. The three outer stations on 01L and 26L sweep inward twice per second. Edge lamps stay steady. Dusk activation, phase and pulse shaping are illustrative. [Actual use](https://www.faa.gov/air_traffic/publications/atpubs/atc_html/chap3_section_4.html) depends on weather and operational decisions.

## Scale and pavement

When a report carries a supported ICAO aircraft type, wings and fuselage use separate dimensions. The camera projects them along the heading and across it. A weight class alone gives only a rough size. Without either, the drawing uses a representative narrowbody. Aircraft stay visible through a slow ground transition even if the last airborne sample is below the usual speed cutoff. The airborne or ground flag still comes from the report.

The map builder checks all four runway axes against the survey, including split ways. Each matched pavement gets its own displaced thresholds, painted numbers, crossing treatment and touchdown markings. At night the southwest view shows subdued blue taxiway lamps, three high-intensity runway systems and a quieter 01R/19L. The 26R, 26L and 01L approaches include seven light bars and a wider bank 1,000 feet from the threshold. Nearby lamps are grouped at this scale. Brightness is an artistic estimate. The view cannot tell which circuits the tower has selected.

For existing maps, build a new cache with `--south-prepare` in a separate directory. Preserve the old one until the replacement passes `--south-check`. A log mask of 15 means the survey covered all four runways.

## Taxiway paint and lights

A complete four-runway survey also traces the taxiways in both exposures. The [paving pass](../src/taxipaint.blood) keeps the strongest coverage at each join so one segment cannot erase another’s centerline. Narrow lanes to the stands have darker pavement and a finer stripe. The builder suppresses inferred city window lights on the taxi pavement. All of this happens during preparation. Existing caches and runtime memory requirements stay the same.

The [reader](../src/taxisurvey.blood) selects runway holds and explicitly green or yellow taxiway centerline lights from the same local OpenStreetMap extract. The [fixture pass](../src/taxifixtures.blood) requires a full-width taxiway within three meters and skips runway crossings, roofs and overlapping symbols. The nearest runway and taxiway tangent give an estimated hold direction. At this scale the two pairs of [FAA holding lines](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html) become a solid yellow band facing the approaching aircraft and a broken band toward the runway. Paint widths and [lamp brightness](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html) are illustrative.

For the December 26, 2026 extract, the builder classified 346 of 376 OpenStreetMap ways as full-width and 30 as narrow. After grouping nearby symbols and excluding crossings, the bake retained 60 runway holds, 59 green center lights and six yellow ones. These are counts of visible symbols in a partial survey. They do not indicate runway status or clearance. Never use this scene for navigation.

Departures on taxiway C brake before the turn onto 26R. The modeled jet waits nine seconds with its nose about 13 m behind the hold marking. Its position lights and beacon remain active as the forward taxi light fades. [FAA AIM 4-3-24](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html) informs this visual distinction. Timing and clearance are illustrative. The hold applies only to simulated flights.

## Sources

- Airport ground geometry and the simplified coordinates in the model come from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated December 26, 2026. The derived coordinates are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract, raster and rendered frames stay local.
- The [FAA NASR airport data for December 24, 2026](https://www.faa.gov/air_traffic/flight_info/aeronav/Aero_Data/NASR_Subscription/2026-12-24/) lists the 26R landing threshold 1,399 ft west of the pavement end. The model interpolates elevation between both ends and both displaced thresholds of 08L/26R (`APT_RWY_END`, LAS). The drawing compresses altitude and uses that slope across the whole airport.
- The model aims for touchdown 305 m past the usable threshold, near the [FAA aiming point markings](https://www.faa.gov/air_traffic/publications/aim_html/chap2_section_3.html).
- [adsb.fi](https://adsb.fi/) provides optional live positions for personal, noncommercial use under its [terms](https://github.com/adsbfi/opendata#terms). The [readsb field definitions](https://github.com/wiedehopf/readsb/blob/dev/README-json.md) distinguish surface reports, true heading, track and the age of a position.
- [FAA airport supplement](https://aeronav.faa.gov/afd/19MAR2026/SW_399_19MAR2026.pdf#page=1), [pavement endpoints](https://www.airnav.com/airport/KLAS), [FAA lighting guidance](https://www.faa.gov/air_traffic/publications/aim_html/chap2_section_1.html) and [FAA lighting systems](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_6850.2C.pdf) guide the layout.
- Aircraft dimensions use nominal variants from [Airbus](https://www.airbus.com/sites/default/files/2025-04/Airbus-A320-Family-Facts-and-Figures-April-2025.pdf#page=5) and Boeing's [737 NG](https://www.boeing.com/commercial/737ng), [737 MAX](https://www.boeing.com/commercial/737max.html), [787](https://www.boeing.com/Commercial/787) and [777](https://www.boeing.com/commercial/777) families.

## Verification

Run `blood test --release -k KLAS` without artwork or a network connection. The suite checks six location anchors, 88,356 samples across four gate turns, separation of simultaneous turns, mixed airborne and ground reports, stale data, camera clipping and removal of old pixels.

Run `blood test --release -k 'KLAS taxi'` to isolate tag decoding, overlap, heading, light coverage and paint contrast across 65,537 sky levels. In a new `--south-check` proof, look west of 01L in `south-klas-night.ppm` for green and yellow lights. Compare the narrow lanes southwest of the runway with their noon and sunset views.

For a repeatable visual inspection, use the offline airport camera at screen offset (4000, 720). The first turn starts at noon in Las Vegas on December 26, 2026, Unix time `1798315200000` ms.

| Seconds after noon | Expected action |
| --- | --- |
| 3 | Approach from the right |
| 12.6 | Cross the displaced 26R threshold about 45 ft above the pavement |
| 17 | Touchdown |
| 67 | Turn off the runway |
| 156 | Enter the apron |
| 220 | At D41 |
| 1,690 | Pushback |
| 2,059–2,068 | Hold on taxiway C |
| 2,074 | Nose crosses the marking |
| 2,140 | Takeoff roll |
| 2,180 | Climb |

## Progress and next steps

The taxiway bake preserved all 57 surveyed stand positions, both I-15 routes and every original plate sample in the December 26 extract. Between 2,002 and 2,094 seconds, the revised departure path stayed within one meter of the mapped C centerline at all 9,201 samples. This measures model fit to the extract. The [hold tests](../src/holdtests.blood) also check other simulated turns, wing clearance and the separation of reports from modeled aircraft.

The offline path, gate clearance and stale-frame restoration passed on Apple silicon. A separate four-packet check against adsb.fi reached 12 interpolated tracks, including seven surface aircraft. Counts vary with receiver coverage. The demonstration covers one runway and four stands. The next extension should add a second runway flow and check crossing movements against the first one.
