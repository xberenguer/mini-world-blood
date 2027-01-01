# Harry Reid International Airport

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798402811600,2682,1533"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/landing.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/landing.gif?v=75324cd" alt="A white jet descends from the upper right onto a sunlit diagonal runway at Harry Reid" width="740"></picture></a>

[Replay the landing](https://xberenguer.github.io/mini-world-blood/#view=1798402811600,2682,1533) · Watch the gap between the wings and their shadow close over the runway.

From [Mandalay Bay](SOUTH-DISTRICT.md#walk-the-new-area), follow the west
hangars to the [paired runways](KLASWEST.md), [terminal](TERMINAL.md) and
[east cargo apron](LAS-EAST-SLAB.md). The new roof profiles, garage links
and pavement preserve the existing flight and gate simulation. The linked
gallery shows an earlier edition.

## What moves

The extended map shows KLAS at its registered scale. **Amber tails** mark simulated aircraft. In the offline city and time previews, aircraft land on 26L, 26R, 01L or 19R, taxi to four D gates, hold at the stand, push back and leave on 26R or 01R. Fewer of these trips run overnight. Flight assignments, speeds, taxi choices, occupancy and timing are simulated.

A valid barometric reading can be lower than the mapped runway elevation. The renderer clamps the drawing’s height at the pavement and continues to follow the reported positions through approach, touchdown and departure. Only a surface report marks the plane as on the ground.

**Cyan tails** mark reported aircraft on the airport view. Live mode uses a short playback buffer to interpolate positions. Cyan motion ends at the last measured position. An arrival that fits a [mapped taxi route](#when-ground-reports-stop) can continue with an amber tail. On startup the runway can be empty until two usable observations bracket the display time. Stale tracks fade out. No callsigns, registrations or raw reports go into city history.

**MODELED during an outage.** On the subscribed Vegas desktop, 30 seconds after the first failed aircraft update, the existing amber airport schedule can take over once the entire regional playback and gate release have expired. This delay is a display policy. Waiting for the first poll, a fresh empty response, a quiet camera and isolated missing positions never qualify. The next accepted advancing packet restores the normal playback buffer. The schedule follows the city clock independently of any observed aircraft. Modeled movement contributes zero to reported counts. Time previews retain the offline model.

The renderer recognizes [489 aircraft designators](jettypes.md), including [eleven four-engine variants](jetdetail.md) and [25 helicopter families and a gyroplane](ROTORCRAFT.md). Length and span follow representative models. [Engine layouts](ENGINELAYOUTS.md), [light aircraft](LIGHTPROFILES.md) and [jet lighting](FLIGHT-LIGHTS.md) use the same profiles when drawing a flight and its shadow. The [paint lookup](airpaint.md) distinguishes 22 dated commercial aircraft assignments from 15 estimated operator palettes. It uses neutral colors when there is no match. Logos and fine lettering fall below the character grid. Modeled turns can carry the [standard operator colors](airpaint.md#simulated-arrivals-and-stays) on approach and departure. The source marker stays amber.

This is an illustrative desktop scene. It cannot establish current runway use, air traffic clearances or flight status.

## Aircraft sizes in the offline fleet

The four moving D-gate flights draw from [monthly airline counts](GATE-TURNS.md#aircraft-sizes-by-operator). The airport-wide reference has eight [narrowbody sizes](../src/turnfleet.blood). Each booking keeps its length and span from the first approach sample through the last climb, even when the Pacific clock changes. The body, lamps and shadow use those dimensions. Speed, turn time and paint remain illustrative. The [57 other stands](#aircraft-at-the-surveyed-stands) have their own size limits. [Reported aircraft](#scale-and-pavement) retain their separate type and category rules.

<details>
<summary>Airline counts, dimensions and size checks</summary>

The [Bureau of Transportation Statistics T-100 Segment table, all carriers](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=Nv4+Pn44vr45&gnoyr_VQ=FMG) provides monthly traffic by aircraft type. For Nevada, October 2025 through September 2026, select destination LAS, [scheduled passenger/cargo service F](https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_fReiVPR_PYNff) and [passenger configuration 1](https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVePeNSg_PbaSVT). Sum `DEPARTURES_PERFORMED` for each [type code](https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVePeNSg_glcR). Each performed segment into LAS counts once. The selected families account for 168,287 of 184,706 arrivals in this sample, or 91.1%. These airport-wide totals do not specify individual gates or assignments.

| Representative size | BTS codes | Length × span, m | Share within the eight groups |
| --- | --- | ---: | ---: |
| 737-700 | 612 | 33.60 × 35.80 | 18.77% |
| A319 | 698, 719 | 33.84 × 35.80 | 3.21% |
| A320 | 694, 722 | 37.57 × 35.80 | 7.20% |
| 737-800 | 614 | 39.50 × 35.80 | 18.91% |
| 737 MAX 8 | 838 | 39.50 × 35.90 | 24.08% |
| 737-900 | 634, 888 | 42.10 × 35.80 | 6.38% |
| 737 MAX 9 | 839 | 42.10 × 35.90 | 3.35% |
| A321 | 699, 721 | 44.51 × 35.80 | 18.09% |

Some type codes cover several variants. Dimensions use nominal examples from [Airbus and Boeing](#sources). The airport-wide fallback rounds each month’s cumulative shares to 0.01 percentage point. At D41, D40 and D42 the simulation uses Delta’s represented arrivals into LAS. D14 uses American’s. Each operator samples 73 equal intervals in shuffled blocks of 73 opportunities. Skipped overnight bookings leave the other draws intact. The counts run offline.

Run `blood test --release --guard -k 'KLAS fleet' -k 'KLAS operator'`. At camera (4803, 372) on the valley map compare the 737-800 at `1782928817000` ms and the A321 at `1782938417000` ms. Both are modeled 26R touchdowns on July 1, 2026. Add 203,000 ms and use (4062, 593) to see the same aircraft docked at D41.

</details>

## Parallel arrivals

The airport’s [Q3 2026 runway chart, page 14](https://assets.ctfassets.net/2pnrhs9eukyp/72fAkrHm4REz16qkpQOEcw/3a03c79e2e2f6e439b62a7c9b0c83357/2026_3rd_Quarter_Noise_Complaint_and_Land_Use_Review_Report.pdf#page=14) groups 26L and 26R together. The pair handled 78%, 81% and 82% of arrivals over 75,000 pounds in July, August and September. The [FAA overview](https://www.fly.faa.gov/ois/static/html/Information/west/zla/las/las_tm.htm) describes 26L arrivals and 26R departures among several configurations. The public totals do not tell us how to split arrivals between the two.

All arrivals on the shorter map approach from the east. In a full 40-minute cycle the D41 arrival uses 26R and the other three use 26L. The valley map also uses this arrangement during westbound departure periods, with some flights arriving from the north as described below. That choice preserves the original flight and shows the longer trip from the southern runway. Weather and live reports never select or redirect an offline route.

The [26L path](../src/parallelarrival.blood) follows the curved A5 exit. The aircraft stops for ten seconds with its nose roughly 12–17 m short of the mapped holding position. It crosses the empty 26R pavement and joins the D-gate path 58 seconds later than a 26R arrival. The extra taxi time comes out of the stay at the stand. Service lasts 22 minutes 48 seconds to 24 minutes. Each aircraft keeps its original pushback time.

## Arrivals from the south

With the [valley map](VALLEYROADS.md#prepare-and-check), a jet can approach from south of the airport and land on 01L. The [FAA overview of LAS](https://www.fly.faa.gov/ois/static/html/Information/west/zla/las/las_tm.htm) describes a 1/26 pattern with arrivals on 01L and 26L. The simulation uses those two approaches during the northbound departure periods described below. It chooses the approach at the scheduled touchdown, so a later change of period never redirects an aircraft already en route.

<details>
<summary>Quarterly arrival shares for the northbound pair</summary>

Clark County reports monthly shares of arrivals over 75,000 pounds for **01L and 01R combined**. The simulation represents the pair with 01L. This is a sample of a historical year. The airport can also receive aircraft on other runways.

| Report | First month | Second month | Third month |
| --- | --- | --- | --- |
| [Q4 2025, p. 13](https://assets.ctfassets.net/2pnrhs9eukyp/3JMfY9T4nEOeoMktd2Krsn/6b7d994872d889990cdf71dcd462b609/4th_Quarter_and_Annual_Noise_Complaint_and_Land_Use_Report.pdf#page=13) | Oct 20% | Nov 31% | Dec 32% |
| [Q1 2026, p. 14](https://assets.ctfassets.net/2pnrhs9eukyp/1oFHDOynT58tbmp61bSjQj/d4cef3d70770081d1f9eff67ff9b6f6e/1st_Quarter_Noise_Report_26.pdf#page=14) | Jan 32% | Feb 26% | Mar 22% |
| [Q2 2026, p. 14](https://assets.ctfassets.net/2pnrhs9eukyp/5nd3dPYdwSLvLKzQ4Np2DW/7c710b381c490066639ba4bd3dc070c2/2nd_Quarter_Noise_Report_26.pdf#page=14) | Apr 12% | May 10% | Jun 2% |
| [Q3 2026, p. 14](https://assets.ctfassets.net/2pnrhs9eukyp/72fAkrHm4REz16qkpQOEcw/3a03c79e2e2f6e439b62a7c9b0c83357/2026_3rd_Quarter_Noise_Complaint_and_Land_Use_Review_Report.pdf#page=14) | Jul 1% | Aug 1% | Sep 6% |

</details>

The [runway model](../src/runwayuse.blood) uses the separate [daylight and civil-night shares](#overnight-activity). During a northbound period a second rotation samples the ratio of 01 arrivals to 01 departures. If that ratio exceeds one, every arrival in that period takes 01L. This leaves out the rare August daytime 01 arrivals because the county recorded no daytime north departures at the reported precision.

The [southern path](../src/southflight.blood) extends the surveyed runway axis. As a check, the county’s [Figure 3, October 27–28, 2022](https://assets.ctfassets.net/2pnrhs9eukyp/30DD6ZnoDyKXBEwyMrQdbF/1195317251f185e5c34e06b633a02e44/Figure_3.pdf) had 1,179 arrival lines. Of those, 165 passed within 45 horizontal map samples of that axis at ground rows 1,270 and 1,316. All 165 extended to the southern edge. Across 62 evenly spaced rows from 1,270 to 3,199, the group’s median offset varied by at most 1.4 samples from its value near the threshold. The offset itself was roughly nine samples, so this comparison checks the shape of the approach only.

The jet crosses the [586 ft displaced threshold](https://www.airnav.com/airport/KLAS) airborne. It rolls onto M, stops with its nose roughly 14–19.5 m short of the mapped hold, crosses the empty 01R pavement and follows D, G and C to C5. The survey geometry comes from © OpenStreetMap contributors under [ODbL 1.0](https://www.openstreetmap.org/copyright). The illustrated route reaches the shared gate path 221 seconds later than a 26R arrival. The jet spends 20 minutes 5 seconds to 20 minutes 29 seconds at the stand, keeping the original gate and pushback time.

<details>
<summary>Replay points and checks for 01L</summary>

Run `blood test --release --guard -k 'KLAS 01L'` and the mixed test under `-k 'KLAS 01R'`. These offline camera offsets follow one flight on December 27, 2026. Add 36,000,000 ms to repeat the same modeled route at night.

| Camera | Unix milliseconds | Visible action |
| --- | ---: | --- |
| (3952, 4021) | 1798402750000 | Approach over the south valley |
| (3053, 2248) | 1798402796500 | Crossing the old map edge |
| (2769, 1699) | 1798402811840 | Crossing the displaced threshold |
| (2682, 1533) | 1798402817000 | Touchdown |
| (2285, 468) | 1798402903000 | Holding on M |
| (2374, 439) | 1798402925750 | Crossing 01R |
| (2740, 874) | 1798403014000 | Turning toward G |
| (4048, 688) | 1798403177000 | Joining the gate path |
| (4035, 592) | 1798403239000 | At the stand |

</details>

## Arrivals from the north

On the valley map, the [19R approach](../src/arrival19.blood) sweeps west across the northern edge, then south to the runway. The [FAA overview](https://www.fly.faa.gov/ois/static/html/Information/west/zla/las/las_tm.htm) describes 19R arrivals in the 19/26 configuration. The model uses 19R to represent **19L and 19R combined**. The [four quarterly charts](#arrivals-from-the-south) give the pair’s shares of large arrivals as 2%, 5%, 6%, 8%, 9%, 12%, 15%, 13% and 9% for January through September 2026, then 6%, 2% and 2% for October through December 2025.

The model samples the [daylight or civil-night share](#overnight-activity) at the scheduled touchdown. It divides that share by the target fraction of periods with westbound departures, where this approach is available. If the prior flight in the same slot could still be climbing north, the new booking stays on 26L or 26R. This avoids an opposing jet at a change of pattern.

Clark County’s [Figure 1, December 25–27, 2022](https://assets.ctfassets.net/2pnrhs9eukyp/5HUOEN2b2STqkWCTrTbKc0/1f435086dde426feb408331f5abe1ab2/Figure_1.pdf) shows the historical bend. The fit uses a common perimeter to align this map with the georeferenced [Figure 3](#northbound-climb). At both ground rows 544 and 640, 68 lines passed within 35 horizontal map samples of the 19R axis. Of these, 52 entered from east of column 1800 at the northern edge. Their median crossed the runway area about seven samples to the right of the mapped axis. After removing that constant offset, the modeled path was within 2.5 samples of the median across 148 rows spaced 16 samples apart from −1664 to 688. This measures the shape of one group on a three-day planning map. The simulation supplies speed, altitude and timing.

The jet flies over the [783 ft displaced threshold](https://www.airnav.com/airport/KLAS), touches down about 340 m beyond it and rolls onto [Y](https://www.openstreetmap.org/way/183146309). It waits nine seconds with roughly 12–18 m between its nose and the surveyed marking, crosses 19L and follows [B](https://www.openstreetmap.org/way/183141449) to the original C5 turn. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The longer taxi leaves 21 minutes 11 seconds to 21 minutes 35 seconds at the same stand.

<details>
<summary>Replay points and checks for 19R</summary>

Run `blood test --release --guard -k 'KLAS 19R'` and the mixed test under `-k 'KLAS 01R'`. Use these offline camera offsets on July 5, 2026. Subtract 230,400,000 ms for the same approach at night on July 2.

| Camera | Unix milliseconds | Visible action |
| --- | ---: | --- |
| (3144, −3328) | 1783286290000 | Entering the northern edge |
| (0, −1800) | 1783286350000 | Turning south on the right side of the view |
| (2121, 390) | 1783286411840 | Flying over the displaced threshold |
| (2207, 573) | 1783286417000 | Touchdown |
| (2812, 1535) | 1783286503000 | Holding on Y |
| (2904, 1513) | 1783286524800 | Crossing 19L |
| (3883, 882) | 1783286643000 | Joining the gate path |
| (4061, 592) | 1783286775000 | At D41 |

</details>

## Seasonal departures

<details>
<summary>Quarterly departure shares</summary>

Clark County groups 01L and 01R together in its charts for departing aircraft over 75,000 pounds. The [departure model](../src/runwayuse.blood) is checked against the following monthly shares. Each percentage covers the runway pair.

| Reporting period | First month | Second month | Third month |
| --- | --- | --- | --- |
| [Q4 2025, p. 12](https://assets.ctfassets.net/2pnrhs9eukyp/3JMfY9T4nEOeoMktd2Krsn/6b7d994872d889990cdf71dcd462b609/4th_Quarter_and_Annual_Noise_Complaint_and_Land_Use_Report.pdf#page=12) | Oct 51% | Nov 84% | Dec 84% |
| [Q1 2026, p. 13](https://assets.ctfassets.net/2pnrhs9eukyp/1oFHDOynT58tbmp61bSjQj/d4cef3d70770081d1f9eff67ff9b6f6e/1st_Quarter_Noise_Report_26.pdf#page=13) | Jan 76% | Feb 55% | Mar 44% |
| [Q2 2026, p. 13](https://assets.ctfassets.net/2pnrhs9eukyp/5nd3dPYdwSLvLKzQ4Np2DW/7c710b381c490066639ba4bd3dc070c2/2nd_Quarter_Noise_Report_26.pdf#page=13) | Apr 17% | May 13% | Jun 2% |
| [Q3 2026, p. 13](https://assets.ctfassets.net/2pnrhs9eukyp/72fAkrHm4REz16qkpQOEcw/3a03c79e2e2f6e439b62a7c9b0c83357/2026_3rd_Quarter_Noise_Complaint_and_Land_Use_Review_Report.pdf#page=13) | Jul 0% | Aug 0% | Sep 15% |

</details>

The simulation repeats this historical year. It represents the northbound share with 01R and all remaining departures with 26R. The figures cannot establish individual runway use or conditions on any given day. No wind rule, real flight assignment or operational prediction is implied.

Midnight, civil dawn, noon and civil dusk divide the Pacific day into four periods. All flights due to lift off in one period share a pattern. The model spreads northbound periods across the month, rounding daylight and night counts separately. A longer taxi can carry a flight past twilight. It keeps the route selected for the nominal liftoff, so it never changes course halfway to the runway.

In the [northbound animation](../src/northflight.blood) three tugs face the jets west. The easternmost aircraft goes around the end of the concourse. They follow the mapped bend in taxiway C, wait on D before crossing the vacant westbound pavement and pause again before lining up. The longer trip adds 28 seconds from each of the three near stands and 138 seconds from the eastern stand. On maps without the northern survey the departing aircraft fades beyond the original frame.

## Northbound climb

With the northern map loaded, the amber jet continues on a broad curve east and leaves through the top of the map. This is one illustrated path. The FAA’s December 2026 [NIITZ Four](https://aeronav.faa.gov/d-tpp/2613/00662niitz_c2.pdf) and [RADYR Two](https://aeronav.faa.gov/d-tpp/2613/00662radyr_c2.pdf) show that departures can turn in different directions after the same runway. The scene never assigns either procedure to a reported aircraft.

The curve uses the Clark County Department of Aviation’s [planning figures](https://www.harryreidairport.com/business/planning/realtor-information). [Figure 3](https://assets.ctfassets.net/2pnrhs9eukyp/30DD6ZnoDyKXBEwyMrQdbF/1195317251f185e5c34e06b633a02e44/Figure_3.pdf) shows the 01/26 configuration over October 27–28, 2022. Of the 474 departure lines, 290 crossed map row zero and then reached the northern edge farther east. This comparison uses the original northern survey width, from column −867 through 3356. These counts describe lines on a two-day planning map. They do not measure today’s traffic or the odds of a particular turn.

<details>
<summary>Track comparison and replay points for the climb</summary>

At 53 ground rows, spaced 32 samples apart from 0 to −1664, the model follows the median crossing position of that group. Every modeled crossing lay within the middle half of the corresponding sample. The largest horizontal difference from the median was 10.2 map samples. Only the horizontal shape comes from that comparison. Speed, height and timing are illustrative. The continuation starts at the existing jet’s position and velocity and clears the full drawing margin before the next booking, even after the longest taxi.

For a separate check, the same 53 positions were compared with [Figure 2](https://assets.ctfassets.net/2pnrhs9eukyp/1VZsQYfDYUmBCC90EVTWiN/44a9d75a2f4005b36bf56906abd934f5/Figure_2.pdf), which shows departures on January 9–11, 2023. That PDF lacks the geographic reference of Figure 3. After aligning three fixed contour points, all 53 positions fell on red departure ink without adjusting the curve. Overlapping strokes and the approximate registration limit this to a check of the broad path.

Run `blood test --release --guard -k 'KLAS 01R'` for the route, clock, clearance and report checks. Local Apple silicon comparisons matched 864 forced redraws, including 240 time-shift blends and 180 frames with synthetic reports. On December 27, 2026, the following offline camera positions show the same departure.

| Camera | Unix milliseconds | Visible action |
| --- | ---: | --- |
| (1770, −1470) | 1798405744000 | Jet turning beyond the older fade |
| (2191, −2181) | 1798405761000 | Jet reaching the eastward leg |
| (3151, −3211) | 1798405779000 | Climb across the northern survey |
| (4140, −3328) | 1798405797000 | Last visible seconds near the upper edge |

</details>

## Flights over the extended valley

On a [valley map](VALLEYROADS.md#prepare-and-check), both westbound approaches start beyond the eastern edge. The 01L and 19R approaches start beyond the southern and northern edges respectively. A westbound departure keeps climbing past the old southern boundary and clears the southwest corner. Its fine outline and amber tail stay visible as it passes west of the original airport camera. A morning shadow may enter the crop ahead of the nose. The shorter map retains its original treatment.

The [extra legs](../src/valleyflight.blood) continue the illustrated endpoint velocities and existing height curves for up to 78 seconds before a westbound arrival and 90 seconds after a westbound departure. The southern approach begins 94 seconds before its regular slot and the northern one begins 123 seconds early. Each inbound leg checks its own booking. A northern approach can overlap the last 22 seconds of a previous westbound departure in the southwest corner. Both aircraft keep their own positions. The paths are fictional and provide no operational guidance.

The [adsb.fi search radius](https://github.com/adsbfi/opendata) of 14 nautical miles around the fixed airport point contains all four original projected corners, the full [North Las Vegas airfield](VGTAPRON.md#coverage-and-capacity) and the surveyed portions of [Henderson and Nellis](REGIONAL-AIRPORTS.md). Actual reception varies. [Reported flights](OBSERVATIONS.md) still use pairs of observations with an 18-second display delay. The normal maximum interval between fixes is 11 seconds. An established fixed-wing track may bridge up to 18 seconds on one surveyed KLAS runway axis in either direction, including low approaches, touchdown, runway rolls and departure. Both observations must agree on course, speed and plausible travel. The second must arrive before playback passes the first. Surface fixes must be on pavement. Low pressure altitude can fall below mapped pavement elevation on either side of a transition. An established public KLAS surface track can also span 11 to 18 seconds at taxi speed when the positions, speed and headings agree. A fresh ground position with no angle can retain its orientation at a stop or use the direction of a short, consistent movement. Missing angles cannot start a track. Longer gaps still need a fresh pair to restore cyan motion.

### When ground reports stop

Watch the tail as a jet turns off a runway. If a qualifying ground track runs out while the regional feed is still fresh, the [taxi model](../src/klastaxipath.blood) can take over at the last observed position. The tail turns amber. This shows a possible trip to a D gate. The actual gate, taxi clearance and route are unknown.

The model checks the measured direction, speed, location and aircraft dimensions against the existing 26R, 26L, 01L and 19R paths. It uses at most one jet per modeled stand. It keeps the size, drops individual paint, follows the mapped holds and parks for up to 22 minutes 48 seconds. A returning pair takes priority. A nearby match eases back onto the measured track. A large disagreement goes directly to the reported position. Measured ground traffic has priority over a conflicting model.

A lone fix, an unsupported path, a restricted report or an occupied set of four stands cannot start a simulated arrival. A stale regional feed clears this layer. A temporary matching key stays in memory for the handoff. The model adds no network requests, stored reports or live aircraft counts. [North Las Vegas](VGTAPRON.md) keeps its separate pavement checks.

The regional camera draws the moving airport jets at the current clock after resampling the terrain. This keeps them visible through the detail transition at twice the usual field width. The normal view and the regional view use the same aircraft shape, lamps and sunlight. At very large distances a jet can still be smaller than one character.

Run `blood test --release --guard -k 'KLAS taxi' -k 'KLAS handoff' -k 'Landing window'` to exercise synthetic touchdown, stops, missed reports, reappearance, stand occupation and regional zoom without a network connection.

The original Strip has a simpler drawing for reported airliners. On the valley map, the extra outline, tail markings, engines and shadow appear gradually over 64 map samples east or south of that drawing. Aircraft position, heading and report opacity remain tied to the observations. Compact aircraft keep their fine outlines, and helicopter rotors retain their own shading.

<details>
<summary>Extended valley replay and redraw checks</summary>

Run `blood test --release --guard -k 'Valley flights'` without maps or network access. For a visual check on December 26, 2026, use these offline camera offsets and Unix milliseconds.

| Camera | Time | Visible action |
| --- | ---: | --- |
| (7226, −1400) | 1798315150000 | Incoming jet over the eastern valley |
| (5601, 1) | 1798315197750 | The same jet approaches the old eastern boundary with its shadow |
| (5601, 1) | 1798315796800 | The next arrival lines up with the parallel runway |
| (1591, 2401) | 1798317415000 | The first jet climbs beyond the former southern edge |
| (−1734, 4736) | 1798317484000 | The climb continues through the far southwest corner |

A local Apple silicon comparison with Blood 0.0.22 matched 864 forced redraws, including 240 time-shift blends, 328 visible synthetic reports and four detached shadows with the aircraft outside the crop. A synthetic low pass sampled 0.0002 map units to either side of each detail boundary had previously changed 671 and 685 display pixels. With the transition, the largest change in any colour channel was one step out of 255. A future model could add the westward branch after checking its turns against another georeferenced sample.

</details>

## Gates and service vehicles

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798443611500,4160,789"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/pushback.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/pushback.gif?v=75324cd" alt="An airliner backs away from a lit bridge at the D gates after dark" width="720"></picture></a>

[Replay the pushback](https://xberenguer.github.io/mini-world-blood/#view=1798443611500,4160,789) · Follow the tail to the left as the nose turns away from the bridge.

Mapped parking positions are independent of radio coverage. Many stopped aircraft have no useful position report. Even in the live view, the airport uses amber aircraft and occasional service carts at surveyed stands. When a reported aircraft gets close, the simulated one fades out. The observed count only includes actual reports.

The builder pairs lead-ins with jet bridges, checks the swept area against adjacent stands, service roads, taxiways and structures, and leaves the four complete turns clear. The December 26 extract yielded 57 usable stands. They cover a subset of the airport.

When a small or medium swept-wing jet on the ground has a known airframe, the [stand model](../src/gatescene.blood) uses the space occupied by both aircraft to decide which nearby parked jets remain visible. An estimate based on the length and span encloses each drawn silhouette during a turn. The two-metre buffer is a rendering allowance. Unknown, airborne and oversized reports keep the wider exclusion. Service carts keep their original clearance.

A report that expires can leave a stand empty. After the observed segment has faded, the model restores the eligible simulated visit over 800 ms. Its position comes from the existing gate schedule. Expiry never creates a new observed track. A missing feed, a time jump or clearing the observation pool can end the handoff early.

### Aircraft at the surveyed stands

The [parked fleet](../src/gatefleet.blood) adds a regional size to the [eight moving sizes](#aircraft-sizes-in-the-offline-fleet). BTS type 673 contributes 5,208 arrivals, bringing the nine groups to 173,495 of 184,706 scheduled passenger arrivals into LAS in the same sample. For this size the drawing uses the [Embraer 175 with extended tips, §2.2.2](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=DCA20IA014+Attachment+2+-+Embraer+175+Airport+Planning+Manual-Rel.pdf&ID=13691419#page=31), 31.68 × 28.65 m. The records group different wingtip versions together.

The model fits the shortest positions first. [E9](https://www.openstreetmap.org/way/218427184) has room for the regional jet. Four more positions can also take a 737-700 or A319. Eleven can fit the five narrowbody sizes up to 39.5 m, and 41 can fit all eight. At 39 positions, the [operator sample](GATE-TURNS.md#aircraft-sizes-by-operator) sets the mix of sizes that fit. The other 18 retain their original monthly draw from the airport-wide mix, adjusted for the tighter stands. These limits describe the illustration. Actual gate assignments and operating restrictions can vary.

The size stays fixed for a visit. The local arrival month sets the size distribution. Length determines how far back to place the center so the nose stays by the same bridge. The last 3–9 m of docking and pushback stay on the lead-in. A baggage cart approaches from the opposite side of the bridge. It keeps the same position relative to the nose as the body length changes. Reports can fade the entire visit, including the cart and shadow.

The original compact outlines overlapped 11 mapped jet bridge centerlines. Measurements from the December 26 Nevada extract moved 22 reference stops back, by up to 13.5 m. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [loader](../src/gatecache.blood) checks a signature of the existing survey date, order, stand identifiers and poses. A layout it cannot match keeps the compact jet and original stop geometry. The file format and stored locations are unchanged.

Run `blood test --release --guard -k 'KLAS parked'`. At camera (3848, 288) and `1798653900000` ms, the smaller E9 jet sits near the center. Compare it with the 42.1 m 737 at D35, about 130 display pixels to the right and 230 down.

### Clearance at the four active stands

D41, D40, D42 and D14 handle the four complete turns. In the December 26 [OpenStreetMap survey](#sources), the fixed [D42](https://www.openstreetmap.org/way/1104932020) and [D14](https://www.openstreetmap.org/way/1104932008) bridge lines extended under the old aircraft. The new stops sit about 28 m and 17 m farther back on their respective lead-ins. Both push directions start at those same points. Dock and push times stay fixed.

The [geometry checks](../src/standtests.blood) project the body, swept wing, engines and tail of the largest allowed envelope onto the line between each pair of jets. They check the last two links of each bridge during docking and both pushes. In 48,340 samples at 20 Hz around the stands, the modeled aircraft outlines stayed at least 3.3 m from the four bridge centerlines. Jet centers stayed at least 67.7 m from the swept baggage-cart positions of parked aircraft and 157 m from the three service routes. This measures a drawing against open map geometry. Actual bridge movement, docking instructions and ground crew positions are outside the model.

The builder reserves both fixed bridge tips so the shorter motion cannot claim neighboring stands for static visits. Clean builds on Apple silicon with and without the people mover metadata each preserved their own `south.bin` byte for byte. The gate count remained 57 in both layouts. Run `blood test --release --guard -k 'KLAS stands'` followed by `-k 'KLAS 01R'` for the mixed turns.

### Baggage carts and vans

Between the parked aircraft, a tug pulls one to three carts along either of two short service roads at Concourse D. A van uses a third road by Terminal 3. The carts follow the bend in sequence. A few fine roof pixels keep the drawbars visible at desktop scale. A reported aircraft nearby fades the entire vehicle and its trailers together.

| Road | Traced length | Motion |
| --- | ---: | --- |
| [D west](https://www.openstreetmap.org/way/28573706) | 109 m | Tug with carts |
| [D north](https://www.openstreetmap.org/way/183285259) | 67 m | Tug and articulated turn |
| [Terminal 3](https://www.openstreetmap.org/way/1305751820) | 116 m | Van |

The geometry comes from the same Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Service vehicles are independent of the flight data. Their colors, headways and loads are simulated. Each departure uses the local activity curve below. For a daylight check, look near camera (3900,538) at 1798406339689 ms UTC. The evening sample is 1798426427968 ms. The [tests](../src/serviceroadtests.blood) cover daytime and overnight demand, tow spacing, camera clipping, damage and rewind.

## Overnight activity

The county reports separate daylight and civil-night figures for aircraft over 75,000 pounds in [Q4 2025, p. 10](https://assets.ctfassets.net/2pnrhs9eukyp/3JMfY9T4nEOeoMktd2Krsn/6b7d994872d889990cdf71dcd462b609/4th_Quarter_and_Annual_Noise_Complaint_and_Land_Use_Report.pdf#page=10), [Q1 2026, p. 11](https://assets.ctfassets.net/2pnrhs9eukyp/1oFHDOynT58tbmp61bSjQj/d4cef3d70770081d1f9eff67ff9b6f6e/1st_Quarter_Noise_Report_26.pdf#page=11), [Q2 2026, p. 11](https://assets.ctfassets.net/2pnrhs9eukyp/5nd3dPYdwSLvLKzQ4Np2DW/7c710b381c490066639ba4bd3dc070c2/2nd_Quarter_Noise_Report_26.pdf#page=11) and [Q3 2026, p. 11](https://assets.ctfassets.net/2pnrhs9eukyp/72fAkrHm4REz16qkpQOEcw/3a03c79e2e2f6e439b62a7c9b0c83357/2026_3rd_Quarter_Noise_Complaint_and_Land_Use_Review_Report.pdf#page=11). The monthly daily averages sum to 9,906 movements by day and 2,222 by night. Weighting those averages by days per month gives 18.3% of movements at civil night. The model uses roughly 18%. Its counts and [hourly curve](../src/klasrhythm.blood) illustrate a small sample.

The airport’s [Fly Quietly brochure, p. 2](https://assets.ctfassets.net/2pnrhs9eukyp/Go8lbYOuJnxdyTI1ZYmqb/8b8e9f3a578c59ba6a208873c6e4b6b8/LAS_Fly_Quietly_-_Pilot_Brochure.pdf#page=2) discourages heavy jet use of the north–south runways from 20:00 to 08:00 local time and describes several exceptions. The reports measure a different interval between evening and morning civil twilight. They support a seasonal change in runway use. They cannot establish an hourly restriction in the simulation.

The [illustrated runway choices](../src/runwayuse.blood) use each report’s north percentages for departures and arrivals separately, plus its south percentages for arrivals. Weighting each share by its day or night count gives a monthly share within one percentage point of the corresponding 01 or 19 pair chart. October 2025 had 56% north departures by day and 30% at civil night. April 2026 went the other way, with 15% by day and 25% at night. The July and August 2026 departure charts show 0% overall, while their more detailed nighttime figures are 3% and 1%. The model allows those occasional departures.

Each ten-minute opportunity either admits or skips a complete turn. We sample the city’s sky halfway between touchdown and liftoff, using [civil twilight](https://aa.usno.navy.mil/faq/RST_defs) at a solar altitude of −6°. All daylight slots run. The overnight fraction varies with day length, allowing about 27 minutes of twilight at each end and accounting for trips that straddle a boundary. A sequence indexed by elapsed time spreads those trips across the night. A restart, a seek or a repeated Pacific hour gives the same aircraft at the same instant.

Run `blood test --release --guard -k 'KLAS civil-night'` for the period and split checks. The [tests](../src/runwayusetests.blood) cover 28, 29, 30 and 31-day months, both Pacific clock changes and two trips that cross twilight between nominal and actual liftoff. At camera (2565, 826), Unix times `1767488897000` and `1808656097000` ms show 01R liftoffs just after a winter dusk and a spring dawn. The same camera at `1783395387000` ms shows a less common July evening departure.

The [parked aircraft schedule](GATE-TURNS.md) uses 166,146 historical domestic stays to estimate the arrival rush, visit duration and departures at the 57 mapped positions. Bookings can cross midnight and both Pacific clock changes. Pushback, service visits and gate assignments remain estimates.

More aircraft can stay on the ground overnight even when fewer are flying. For October 2025 through September 2026 the [BTS reporting carrier on-time table](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ) provided 169,217 LAS domestic gate arrivals and 168,969 departures after discarding cancellations and diversions. Group the [actual gate times](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) by local minute and count 24:00 as midnight. Accumulate arrivals minus departures over an average day and compare 01:00–03:00 with 11:00–13:00. The implied nighttime excess averaged 43.2 aircraft. Subtracting each month's daily imbalance uniformly gave 43.5. All twelve months had a positive difference.

These figures show a relative change across reporting carriers. They cannot tell us how many aircraft sit at these specific stands. Some can [park away from the terminal](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5360-13A-Airport-Terminal-Planning.pdf#page=61).

## Approach lighting

[Replay Harry Reid at 22:00 PST on December 27, 2026](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,3000,1000) with camera `3000 1000`. Let the clock run. The replay opens between flashes. Look for **two white lights blinking together across a runway threshold**. These runway end identifier lights (REIL) stay in place. The four pairs take turns in the model, repeating every half second.

| Runway | Where to look in the full view | First pulse peak after the start |
| --- | --- | --- |
| 19L | Upper left, the pair on the right | +86 ms |
| 01R | Near the bottom center, left of 08R | +218 ms |
| 19R | Upper left, the pair on the left | +366 ms |
| 08R | Lower right, slightly higher than 01R | +475 ms |

For a still, add the offset to `1798437600000` UTC milliseconds. At +500 ms the identifiers are dark again. The two upper pairs appear fainter from the southwest viewpoint.

**Follow the approach lights separately.** On 01L and 26L three white flashes travel inward toward the threshold. These are the sequenced flashers of a medium intensity approach lighting system (MALSF). At the same start time, use camera `3000 1408` for 01L at +50, +100 and +150 ms, or `4154 0` for 26L at +300, +350 and +400 ms. The 26R approach lights and runway edges stay steady. A [red beacon and white wingtip strobes](FLIGHT-LIGHTS.md) belong to the aircraft and move with it.

The [FAA KLAS chart, cycle 2613](https://aeronav.faa.gov/d-tpp/2613/00662RR8R.PDF#page=1) identifies the four REIL ends. The [FAA lighting guide](https://www.faa.gov/air_traffic/publications/atpubs/AIM_html/chap2_section_1.html) describes the systems. Following [FAA Order 6850.2C](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_6850.2C.pdf#page=38), the [model](../src/reil.blood) places the lights at the landing threshold, accounting for displacement, nominally 40 ft beyond each pavement edge. The model sets the flash rate, relative timing, brightness and daylight fade. [Actual operation](https://www.faa.gov/air_traffic/publications/atpubs/atc_html/chap3_section_4.html) depends on conditions and operating decisions.

## Aircraft shadows

The [aircraft renderer](../src/airshadow.blood) projects the swept wings, engines, fuselage and stabilizers onto the ground opposite the Las Vegas sun. It uses the selected sky on both sides of a time shift. The aircraft can approach more slowly while the sky advances. Morning and afternoon shadows change direction, and overcast conditions reduce their contrast. The original Strip camera keeps its own aircraft treatment.

The surface reference is 3.85 m above the wheels. In the [Airbus A320 ground clearance table](https://www.airbus.com/sites/g/files/jlcbta136/files/2023-05/Airbus-techdata-AC-A320_0523.pdf), section 2-3-0, page 3, the 78,400 kg aft configuration gives 1.792 m and 5.904 m at F2 and F4. Their midpoint rounds to 3.85 m. Rotorcraft use an estimated 1.65 m body height, rising to 3.2 m for the S-64’s high beam. Other categories can override the narrowbody reference.

The shadow starts at the ground fix, before the camera compresses altitude. Airborne height uses the estimated runway grade. The shadow softens and fades between 25 and 140 m above the surface or when its horizontal reach grows from 125 to 240 m. The renderer caps grazing rays near four degrees and fades them out at the horizon. These are visual estimates. The model has no building occlusion, cloud positions or detailed terrain beyond the runway. A future survey could add a separate body height for the heaviest aircraft.

Run `blood test --release -k 'KLAS solar'` to check the ground projection, cloud transitions, every crop edge, an offscreen report and a time-shift release. For a daytime comparison use the offline camera at (4153, 721) on December 26, 2026. Compare the 26R arrival at `1798315208500` ms and `1798315217000` ms. The shadow starts clear of the wings and draws underneath the aircraft at touchdown.

On Apple silicon the shadow checks matched every pixel across 296 full redraw comparisons, 80 fresh map loads and 60 time-shift release frames. The release frames included 24 intermediate blends. The cases covered half-sample pans, seeks in both directions, day, night, cloud changes and the arrival or loss of a synthetic report.

## Scale and pavement

When a report carries a supported ICAO aircraft type, wings and fuselage use separate dimensions. The camera projects them along the heading and across it. A weight class alone gives only a rough size. Without either, the drawing uses a representative narrowbody. Aircraft stay visible through a slow ground transition even if the last airborne sample is below the usual speed cutoff. The airborne or ground flag still comes from the report.

#### Reported shapes

The [shared catalog](jettypes.md) covers 489 ICAO designators. The table below lists the 54 examples in the heading replay. It reads only the optional aircraft model field `t` for these dimensions. The `type` field describes the message source. A category fallback never picks a particular model by chance. The [first two usable reports](jettypes.md#gaps-in-the-feed) settle the outline. Fresh types take priority over remembered sizes. Later reports cannot change the outline mid-segment.

<details>
<summary>Designators checked against plan views</summary>

| Plan view | Designators checked |
| --- | --- |
| Swept wing, underwing engines | BCS1, BCS3, E170, E75S, E75L, E190, E195, E290, E295, B752, B753, B762, B763, B764, A332, A333, A339, A359, A35K |
| [Regional jet, aft engines](REGIONALJETS.md) | E135, E145, CRJ1, CRJ2, CRJ7, CRJ9 |
| Regional turboprop | AT43, AT44, AT45, AT46, AT72, AT73, AT75, AT76, DH8A, DH8B, DH8C, DH8D |
| [Small business jet](BUSINESSJETS.md) | BE40, C56X, C680, C700, H25B, E55P, CL30, CL35 |
| Long, swept business jet | C750, GLEX, GL5T, GL7T, GLF4, GLF5, GLF6, GA5C, GA6C |

</details>

Most dimensions come from the October 2024 [FAA Aircraft Characteristics Database](https://www.faa.gov/airports/engineering/aircraft_char_database). In the [spreadsheet](https://www.faa.gov/airports/engineering/aircraft_char_database/aircraft_data), join `ACD_Data` on `ICAO_Code`. Use `Length_ft` and the wingspan with winglets or sharklets when given, otherwise the plain span. Multiply feet by 30.48 and round to centimetres. A shared code such as E135 represents a family. Its FAA row gives 28.47 × 20.06 m, which can differ from the individual aircraft.

Five of these rows use published manufacturer dimensions, in metres, length first. The [A220](https://www.airbus.com/sites/default/files/2021-11/EN-Airbus-A220-Facts-and-Figures-Nov2021.pdf#page=3) uses 35.00 × 35.10 for BCS1 and 38.70 × 35.10 for BCS3. The [ATR 42](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_42-600.pdf#page=1) uses 22.67 × 24.57 for AT46 and the [ATR 72](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/) uses 27.17 × 27.05 for AT76. GLEX uses a representative [Bombardier Global](https://bombardier.com/en/media/2516/download#page=2) at 30.30 × 28.70.

The [outlines](../src/lightcraft.blood) estimate sweep, engine position, propeller width and fuselage taper at this scale. Foreground and shadow use the same footprint. The display resolves only a few glyphs across a jet. Run `blood test --release --guard -k 'Reported airframes'` for synthetic updates, engine placement, all 54 models at eight headings after the final ASCII pass, and clipped damage at a half-sample pan.

The map builder checks all four runway axes against the survey, including split ways. Each matched pavement gets its own displaced thresholds, painted numbers, crossing treatment and touchdown markings. At night the southwest view shows subdued blue taxiway lamps, three high-intensity runway systems and a quieter 01R/19L. The 26R, 26L and 01L approaches include seven light bars and a wider bank 1,000 feet from the threshold. Nearby lamps are grouped at this scale. Brightness is an artistic estimate. The view cannot tell which circuits the tower has selected.

For existing maps, build a new cache with `--south-prepare` in a separate directory. Preserve the old one until the replacement passes `--south-check`. A log mask of 15 means the survey covered all four runways.

## Taxiway paint and lights

A complete four-runway survey also traces the taxiways in both exposures. The [paving pass](../src/taxipaint.blood) keeps the strongest coverage at each join so one segment cannot erase another’s centerline. Narrow lanes to the stands have darker pavement and a finer stripe. The builder suppresses inferred city window lights on the taxi pavement. All of this happens during preparation. Existing caches and runtime memory requirements stay the same.

The [reader](../src/taxisurvey.blood) selects runway holds and explicitly green or yellow taxiway centerline lights from the same local OpenStreetMap extract. The [fixture pass](../src/taxifixtures.blood) requires a full-width taxiway within three meters and skips runway crossings, roofs and overlapping symbols. The nearest runway and taxiway tangent give an estimated hold direction. At this scale the two pairs of [FAA holding lines](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html) become a solid yellow band facing the approaching aircraft and a broken band toward the runway. Paint widths and [lamp brightness](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html) are illustrative.

For the December 26, 2026 extract, the builder classified 346 of 376 OpenStreetMap ways as full-width and 30 as narrow. After grouping nearby symbols and excluding crossings, the bake retained 60 runway holds, 59 green center lights and six yellow ones. These are counts of visible symbols in a partial survey. They do not indicate runway status or clearance. Never use this scene for navigation.

Westbound departures on taxiway C brake before the turn onto 26R. The modeled jet waits nine seconds with its nose roughly 10–15 m behind the hold marking. Its position lights and beacon remain active as the forward taxi light fades. [FAA AIM 4-3-24](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html) informs this visual distinction. Timing and clearance are illustrative. The hold applies only to simulated flights.

## Sources

- Airport ground geometry and the simplified coordinates in the model come from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated December 26, 2026. The derived coordinates are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract, raster and rendered frames stay local.
- The [FAA NASR airport data for December 24, 2026](https://www.faa.gov/air_traffic/flight_info/aeronav/Aero_Data/NASR_Subscription/2026-12-24/) lists a 1,399 ft displacement at 26R and no displacement at 26L. The model interpolates elevation between both ends and both displaced thresholds of 08L/26R (`APT_RWY_END`, LAS). The drawing compresses altitude and uses that slope across the whole airport.
- The model aims for touchdown about 305–340 m past the usable threshold, near the [FAA aiming point markings](https://www.faa.gov/air_traffic/publications/aim_html/chap2_section_3.html).
- [adsb.fi](https://adsb.fi/) provides optional live positions for personal, noncommercial use under its [terms](https://github.com/adsbfi/opendata#terms). The [readsb field definitions](https://github.com/wiedehopf/readsb/blob/dev/README-json.md) distinguish surface reports, true heading, track and the age of a position.
- [FAA airport supplement](https://aeronav.faa.gov/afd/19MAR2026/SW_399_19MAR2026.pdf#page=1), [pavement endpoints](https://www.airnav.com/airport/KLAS), [FAA lighting guidance](https://www.faa.gov/air_traffic/publications/aim_html/chap2_section_1.html) and [FAA lighting systems](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_6850.2C.pdf) guide the layout.
- Aircraft dimensions use nominal variants from [Airbus](https://www.airbus.com/sites/default/files/2025-04/Airbus-A320-Family-Facts-and-Figures-April-2025.pdf#page=5) and Boeing's [737 NG](https://www.boeing.com/commercial/737ng), [737 MAX](https://www.boeing.com/commercial/737max.html), [787](https://www.boeing.com/Commercial/787) and [777](https://www.boeing.com/commercial/777) families.

## Verification

Run `blood test --release -k KLAS` without artwork or a network connection. The suite checks six location anchors, 88,356 samples across four gate turns, separation of simultaneous turns, mixed airborne and ground reports, stale data, camera clipping and removal of old pixels.

Run `blood test --release -k 'KLAS taxi'` to isolate tag decoding, overlap, heading, light coverage and paint contrast across 65,537 sky levels. In a new `--south-check` proof, look west of 01L in `south-klas-night.ppm` for green and yellow lights. Compare the narrow lanes southwest of the runway with their noon and sunset views.

<details>
<summary>Three timed sequences for the gate, runway and climb checks</summary>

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

Run `blood test --release -k 'KLAS 26L'` for the second approach, airframe size, shadow, stop, runway occupancy, civil-night share, Pacific clock changes and separation from live reports. At the same camera use December 26, 2026 at 12:10 or 18:50 local time, Unix time `1798315800000` or `1798339800000` ms. Add these offsets to either start.

| Elapsed seconds | 26L arrival |
| --- | --- |
| 12.45 | Over the threshold about 47 ft above the modeled surface |
| 17 | Touch down near the aiming marks |
| 42 | Enter the A5 exit |
| 93–103 | Wait between the parallel runways |
| 122.53 | Cross the 26R centerline |
| 133 | Join the original inbound taxi path |
| 214 | Enter the apron |
| 292 | Park at the stand |
| 1,660 | Begin pushback |

Run `blood test --release -k 'KLAS 01R'` for the alternate departures and the mixed crossing test. For the northbound example use camera (2960, 1100) at 12:10 on December 27, 2026 or 18:50 on December 26, 2026, Unix time `1798402200000` or `1798339800000` ms respectively.

| Elapsed seconds | 01R departure |
| --- | --- |
| 2,027–2,036 | First pause on D |
| 2,053.84 | Cross 26R |
| 2,098–2,106 | Second pause |
| 2,145 | Start takeoff roll |
| 2,187 | Lift off |
| 2,197 | Climb above the runway |

</details>

## Progress and next steps

<details>
<summary>Clearance, timing and cross-platform results</summary>

The 396 allowed combinations of parked size and stand were swept against 114 bridge centerlines, neighboring aircraft, mapped lanes and projected roofs. The closest modeled gap was 2.51 m to a bridge centerline, 2.57 m between aircraft, 3.05 m to a surface service lane centerline and 21.64 m to a taxiway centerline. Every center stayed within 1.12 m of its mapped lead-in. This comparison covers the drawing geometry before antialiasing. The original timing produced about 235,500 visits at these positions alone, exceeding the airport-wide sample. A [replay of the revised schedule](GATE-TURNS.md#check-the-fit) counted 96,554 visits in local calendar year 2026. Before introducing operator hints, monthly size shares were within one percentage point of the airport-wide nine-group mix. See the [updated replay](GATE-TURNS.md#aircraft-sizes-by-operator) for the fit to the represented operators.

In the baseline without operator hints, all 34,369 turns in the UTC 2026 replay with the instantaneous sun kept the same bookings when varying aircraft size. The largest difference from a monthly type share was 0.82 percentage points. Each annual share was within 0.34 points. A local Apple silicon check matched 1,944 held frames against fresh redraws, including 540 clock blends and 316 frames with visible synthetic reports. In a separate size-only comparison, 32 of 36 standard views stayed identical. Every changed pixel in the other four fell within the aircraft’s projected text cells or fine detail and shadow masks. The separate parked fleet includes the E175.

The taxiway bake preserved all 57 surveyed stand positions, both I-15 routes and every original plate sample in the December 26 extract. Between 2,002 and 2,094 seconds, the revised departure path stayed within one meter of the mapped C centerline at all 9,201 samples. This measures model fit to the extract. The [hold tests](../src/holdtests.blood) also check other simulated turns, wing clearance and the separation of reports from modeled aircraft.

The 26L path stayed within 0.82 m of the mapped centerlines in 11,601 samples from touchdown through the A5 merge. The [crossing test](../src/paralleltests.blood) checks both expanded runway footprints together every tenth of a second, including the cycle boundary. All three simulated crossings cleared, with more than 90 seconds between different aircraft using the pavements. For slots starting in UTC year 2026 the model put 12,353 of 68,738 touchdowns and liftoffs in civil night (17.97%). Each month's simulated share of northbound departures was within two percentage points of the corresponding historical share.

From tug release through liftoff, all 166,104 samples of the four northbound trips were within 0.95 m of the December 26 survey lines. The [mixed test](../src/northflighttests.blood) examines both departure choices for every slot against all four runway footprints. Changing the departure pattern or skipping overnight turns still leaves more than 90 seconds between different aircraft using those footprints. The two modeled stops leave roughly 10–16 m and 13–18 m between the nose and the surveyed markings, depending on aircraft length.

The 01L trajectory stayed within 0.95 m of the mapped lines from touchdown to C5 when sampled every 2.5 ms. The mixed test checked all four approaches with both departures across a full cycle at 100 ms intervals. Different aircraft used the expanded runway footprints at least 119.7 seconds apart. Of 34,369 simulated bookings starting in UTC year 2026, 4,999 used 01L. Each month was within 1.4 percentage points of the historical pair share. On Apple silicon, 1,512 cached frames matched fresh redraws, including 420 motion blends, 292 frames with synthetic reports and two with a detached shadow at the edge.

The new 19R route stayed within 0.92 m of the mapped lines from touchdown to the merge on B at 2.5 ms intervals. Of the same 34,369 simulated bookings, 2,706 used 19R. All 18 day and night 01L examples remained pixel-identical during that change. The largest difference from the historical 19 pair was 0.73 percentage points by month and 1.94 points after splitting each month into day and night. On Apple silicon, 1,296 held frames matched fresh redraws including 360 motion blends and 180 frames with visible synthetic reports. A repeatable [edge test](../src/arrival19tests.blood) keeps a morning shadow in view as the jet leaves a half-sample pan. A future study could measure how often flights from the west would use the 08 pair and whether their taxi paths would fit around these crossings.

Across the 48 monthly percentages for day and night northbound departures and arrivals in a UTC 2026 replay, the mean absolute error fell from 2.64 to 0.44 percentage points. The largest difference fell from 20.61 to 1.25 points. These are checks against the historical inputs, with equal weight for each month, movement and light period. They measure the simulation’s fit to those averages. The model cannot reproduce a particular day’s traffic. On Apple silicon 1,116 cached frames matched fresh redraws around the changed bookings, including 310 motion blends and 248 frames with synthetic reports. All 18 daylight and night 01L example frames stayed unchanged during the civil-night adjustment.

On Apple silicon, 92 redraws and 48 fresh loads matched pixel for pixel across day, night, reverse seeks, partial pans and feed changes. Releasing a time shift in either direction also matched the expected frames at 36 points before and after the transition. An earlier four-packet check against adsb.fi reached 12 interpolated tracks, including seven surface aircraft. Counts vary with receiver coverage.

The northbound path left the prepared `south.bin` byte-identical, including all 57 stands. Across its two stops and its climb, 104 redraws, 48 fresh loads and 36 time-shift endpoints matched the reference frames on Apple silicon. The optional northern map also passed 256 comparisons during the climb and fade. A next step is to compare the daytime shadows at sunrise, noon and sunset with the city’s solar model while keeping the flight and its shadow together at camera edges.

</details>

## Helicopters

An exact [rotorcraft designator](ROTORCRAFT.md) selects the body, landing gear, tail and main rotor. Emitter category A7 alone uses a generic 11 m helicopter. Fresh positions can remain visible below 15 knots, including a helicopter hover. KMAX has two intermeshing rotors. CLON selects a gyroplane with a rear propeller and fixed wheels. The renderer prefers true heading to ground track when available and keeps the airframe through an interpolated segment. A moving disc is translucent. A stopped surface report shows separate blades.

The gear, lights and rotor state are illustrative. Shared aircraft types never identify an operator, paint scheme or mission. The same track buffer and expiry rules apply. No scheduled helicopter is added to the offline airport.

## Light aircraft and business jets

A reported [aircraft type](https://www.faa.gov/media/70716) can identify an airframe much smaller than an airliner. Four more types now use the same ground projection as the larger jets. Each row gives a representative length and wingspan in metres. The BE20 designator covers several King Air variants.

| Designator | Reference | Length | Span | Visible feature |
| --- | --- | ---: | ---: | --- |
| C172 | [Cessna Skyhawk](https://cessna.txtav.com/en/piston/cessna-skyhawk) | 8.30 | 11.00 | Straight wing and single nose engine |
| BE20 | [King Air 260](https://beechcraft.txtav.com/en/king-air-260) | 13.40 | 17.65 | Two nacelles ahead of the wing |
| C25C | [Citation CJ4](https://cessna.txtav.com/en/citation/cj4-gen2) | 16.30 | 15.77 | Swept wing and aft engines |
| C68A | [Citation Latitude](https://cessna.txtav.com/en/citation/latitude) | 19.00 | 22.05 | Wider span and aft engines |

The outlines, colours and body heights are approximations. The shadow and foreground share one outline. The detail pass samples four positions per pixel because a wing can be narrower than a pixel. A smaller lighting footprint keeps the nose and tail from blending together. An unknown type keeps the existing size fallback. A report must be fresh to add a light aircraft, just as for the other reported traffic.
