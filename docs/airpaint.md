# Aircraft colors at Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798653900000,3848,288"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/gate-stays.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gate-stays.gif?v=vegas1" alt="Daylight fades over a row of aircraft with amber markings at the terminal" width="740"></picture></a>

[Open the simulated stands](https://xberenguer.github.io/mini-world-blood/#view=1798653900000,3848,288) · The amber marks identify modeled stays. Each frame skips ten minutes, so watch one stand change occupants.

A cyan tail means a reported aircraft in the detailed airport view. Body and engine colors are estimates. A known aircraft type gives dimensions, but the report does not establish which paint is on the aircraft today. The examples below reduce broad color areas to a few printable cells. Designs omit lettering, logos and detailed artwork.

## Simulated arrivals and stays

Amber marks a modeled aircraft. [Fitted stays](GATE-TURNS.md) use the operator assigned to the surveyed stand and its monthly aircraft mix. The four moving turns keep the same assignment on the way in, parked and leaving. The [model](../src/airline.blood) can use the standard Southwest, American, Delta, United, Frontier, Allegiant, Alaska, JetBlue and Viva colors. A shared or unsupported gate, unavailable size or incompatible aircraft keeps neutral paint. No simulated booking can receive a dated special scheme. A real report never borrows a gate estimate.

In the shared `--data-check` output, the count at the busiest sampled instant covers the eight-nautical-mile reporting region. Only aircraft still visible in the delayed playback buffer count. Type, category and generic counts are disjoint. A color match is a subset of type matches. The **LV** menu on macOS shows the current counts in live mode, and hides the row when reports are unavailable or time is shifted. Moving the camera can hide an aircraft without changing the regional total.

## How a reported color is selected

The [adsb.fi area response](https://github.com/adsbfi/opendata) uses the [aircraft fields](https://www.adsbexchange.com/version-2-api/) `t` (type), `r` (database registration), `flight` (aircraft identification) and `dbFlags`. Paint selection uses a valid position's observation time.

1. An individual match requires a listed commercial registration, its exact type and a date within the review window. A present operator must agree. A missing operator can still allow this match.
2. Otherwise a recognized three-letter operator with one to four digits and one of its listed type codes can suggest its standard colors. A remembered size cannot substitute for a missing type. The numeric part must contain a nonzero digit. Spaces may pad the end of the eight-byte field. No inference uses the airport, route, owner, airframe size or flight number.
3. Reject paint for unrecognized operators, incompatible types and malformed flight fields. The [public address check](../src/airmemory.blood) also excludes non-ICAO, all-zero and all-one addresses. If present, [`dbFlags`](https://www.adsbexchange.com/version-2-api/) must be the integer 0 or 2. Military, PIA, LADD, unknown bits and malformed flags block paint. These checks preserve usable positions. Compact aircraft and helicopters keep their existing rendering.

The first two accepted positions settle the paint. One can supply missing details for the other. Conflicting colors or incompatible supplied types leave the pair neutral. A documented special can refine the same operator's standard color. The A321 and A21N share the same outline, but the Delta centennial scheme on an A21N cannot cross an explicit A321 report. That pair uses standard Delta colors only if a complete report independently established the operator and a compatible type. Otherwise it stays neutral. The distinction uses two temporary bits in the existing operator mask. Both clear as soon as the pair settles. Later omissions and color changes leave that choice in place. A newly restricted report clears all buffered color for that track, including earlier positions still fading on screen. A new public segment can acquire color independently.

Each plane has two separate one-byte fields for reported and scheduled colors. The code compares a temporary FNV-1a value against constants derived from published commercial fleet assignments. These constants are reproducible from public sources. Neither the received text nor its lookup value enters the playback buffer, logs, files or history. No additional network request is made.

## Individual aircraft evidence

Dates are conservative UTC start days for the lookup. They can reflect a dated sighting, announcement or fleet listing. They do not establish exact repaint times. Recheck transfers, retirements and repaints before **2028-01-01**. From that day the current catalog falls back to operator or neutral paint until reviewed.

<details>
<summary>Individual schemes, earliest dates and references</summary>

| Scheme | Type | From | Color reference |
| --- | --- | --- | --- |
| [Southwest Nevada One](https://www.jetphotos.com/photo/10962652) | B738 | 2023-05-26 | [Blue fuselage and state flag](https://www.reviewjournal.com/business/tourism/southwests-independence-one-arriving-in-las-vegas-wednesday-night-3794405/) with [silver and gold accents](https://www.leg.state.nv.us/NRS/NRS-235.html) |
| [Southwest New Mexico One](https://www.jetphotos.com/photo/11119161) | B738 | 2023-10-10 | Yellow and red |
| [Southwest Lone Star One](https://www.jetphotos.com/photo/11260454) | B738 | 2024-02-23 | Blue nose, white and red body |
| [Southwest Colorado One](https://www.jetphotos.com/photo/11888486) | B738 | 2025-11-15 | Blue, white, red and gold |
| [Southwest Herbert D. Kelleher](https://newsroom.southwest.com/southwest-stories/flying-southwest-s-brand-new-retrojet-the-herbert-d-kelleher-MCIU65J2BEUBB5VGPLNLIHRPVULY) | B38M | 2022-11-16 | Desert Gold |
| [Southwest Canyon Blue retrojet](https://www.jetphotos.com/photo/10776119) | B38M | 2022-11-23 | [Blue upper body and red underside](https://history.southwest.com/our-stories/our-heart-livery/) with the red reduced to the shaded edge. [Photographed again on 2026-01-19](https://www.jetphotos.com/photo/12020295). |
| [Southwest Imua One](https://investors.southwest.com/news-events/press-releases/detail/159/southwest-airlines-unveils-imua-one-a-high-flying-tribute-with-gratitude-to-southwest-employees-and-the-people-in-hawaii-they-serve) | B38M | 2023-04-28 | Blue through red to yellow |
| [Southwest Freedom One](https://investors.southwest.com/news-events/press-releases/detail/299/southwest-airlines-celebrates-50-years-of-giving-people-the-freedom-to-fly-by-unveiling-freedom-one-a-high-flying-tribute-to-the-nation-military-and-the-airlines-more-than-50000-employees) | B738 | 2021-06-18 | Blue forward, white and red aft |
| [Southwest Liberty One and Independence One](https://investors.southwest.com/news-events/press-releases/detail/1924/southwest-airlines-announces-partnership-with-america250-and-unveils-independence-one-in-celebration-of-giving-people-the-freedom-to-fly-for-55-years) | B38M each | 2026-04-27 | Flag colors and a separate tricolor treatment |
| [United Stars and Stripes](https://united.mediaroom.com/2026-06-15-United-Celebrates-America-with-Custom-250th-Anniversary-Livery-and-Military-Pilot-Hiring-Program-Milestone) | B738 and B78X | 2026-06-15 | Blue body with red and white accents |
| [Delta Centennial A321neo](https://www.jetphotos.com/photo/11706834) | A21N | 2025-04-02 | [Silver over white and blue](https://news.delta.com/media/gallery/63441) |
| [Delta Centennial A350-900](https://www.jetphotos.com/photo/11724869) | A359 | 2025-05-13 | Same colors on the widebody |
| [American Centennial](https://news.aa.com/centennial/our-stories/launch-of-centennial-livery/default.aspx) | B738 | 2026-02-06 | Multiple silver grays |
| [American Flagship DFW](https://news.aa.com/centennial/our-stories/flagship-livery/) | B77W | 2025-12-01 | Silver with an orange side accent |
| [Southwest Florida One](https://commons.wikimedia.org/wiki/Special:PermanentLink/1317683788) | B38M | 2026-10-15 | [White field with red accent](https://dos.fl.gov/florida-facts/florida-state-symbols/state-flag/) |
| [Southwest Louisiana One](https://commons.wikimedia.org/wiki/Special:PermanentLink/1317682338) | B38M | 2026-09-27 | [Dark blue field and white accent](https://www.sos.la.gov/archives/state-flag-and-seal) |
| [Southwest Illinois One](https://www.jetphotos.com/photo/12251155) | B738 | 2026-06-13 | [White field](https://dnr.illinois.gov/content/dam/soi/en/web/dnr/education/documents/statesymbolimages.pdf#page=7) with a [dark blue graphic accent](https://www.cavalcadeofwings.com/wp-content/uploads/2024/05/Instagram-Posts-2022.pdf#page=9) |
| [Alaska Xáat Kwáani](https://www.jetphotos.com/photo/12232772) | B738 | 2026-08-28 | [Midnight and Atlas blues with a pink accent](https://news.alaskaair.com/alaska-airlines/alaska-airlines-unveils-salmon-livery-designed-by-alaska-native-artist-to-celebrate-indigenous-culture-language/) |
| [American Astrojet](https://www.jetphotos.com/photo/12065746) | B738 | 2026-03-23 | [Polished metal with a red stripe](https://airlinegeeks.com/2017/06/05/photos-american-rolls-out-new-astrojet-themed-boeing-737-800/) |
| [American AirCal](https://www.jetphotos.com/photo/12019725) | B738 | 2026-02-17 | [Light body with a warm stripe](https://50skyshades.com/pdf/news/airlines/american-rolls-out-final-heritage-jet?action=download#page=1) |

</details>

The two Delta Centennial entries and the six entries from Florida One through AirCal link to dated photographs. Each threshold uses the calendar date after the listed photo date, at 00:00 UTC. The date is a conservative lookup convention. It does not establish a repaint time. Color samples simplify the main design and retain neutral engine shading. The source marker stays visible.

The [U.S. anniversary fleet survey](https://www.flightradar24.com/blog/flight-tracking-news/special-aircraft-tracking/airlines-celebrate-united-states-semiquincentennial-with-special-liveries/) identifies the three Southwest flag aircraft and both United aircraft. The [milestone fleet table](https://www.flightradar24.com/blog/flight-tracking-news/special-aircraft-tracking/tracking-special-milestone-liveries/) pairs the Delta and American centennial schemes with their aircraft types. Former holders of transferred schemes are excluded.

## Standard colors

The [FAA operator directory, chapter 3](https://www.faa.gov/documentLibrary/media/Order/7340.2P_Bsc_w_Chg_1_and_2_dtd_3-19-26.pdf#page=1) supplies the three-letter designators. RGB values are artistic approximations under the scene's daylight and night lighting.

The linked fleet tables cover the represented mainline types. The model colors swept-wing transport outlines only. For example, Delta's 717 uses the aft-engine silhouette and remains neutral. A code match does not confirm a flight to Las Vegas.

<details>
<summary>Fleet types and colors for the seven initial operators</summary>

| Operator | Treatment | Supported types and fleet source |
| --- | --- | --- |
| SWA | [Southwest Heart](https://history.southwest.com/our-stories/our-heart-livery/) blue with red aft | [B737, B738, B38M](https://investors.southwest.com/sec-filings/all-sec-filings/content/0000092380-26-000107/luv-20260930.htm) |
| UAL | [United](https://united.mediaroom.com/2019-04-24-Out-with-the-Gold-in-with-the-Blue-United-Airlines-Unveils-its-Next-Fleet-Paint-Design) white, gray and blue engines | [A319, A320, A21N, B737, B738, B739, B38M, B39M, B752, B753, B763, B764, B772, B77W, B788, B789, B78X](https://www.sec.gov/Archives/edgar/data/100517/000010051726000023/ual-20251231.htm) |
| DAL | [Delta](https://esghub.delta.com/content/dam/esg/2025/pdf/Delta-Difference-2025-Report.pdf#page=24) white with navy engines | [BCS1, BCS3, A319, A320, A321, A21N, A332, A333, A339, A359, B738, B739, B752, B753, B763, B764](https://www.sec.gov/Archives/edgar/data/27904/000002790426000038/dal-20260930.htm) |
| AAL | [American Silver Eagle](https://news.aa.com/news/news-details/2021/Going-Green-with-Silver-Eagle-FLT-01/default.aspx) light gray | [A319, A320, A321, A21N, B738, B38M, B772, B77W, B788, B789](https://www.aa.com/web/i18n/travel-info/experience/planes/planes.html) |
| JBU | [JetBlue](https://www.news.jetblue.com/latest-news/press-release-details/2023/JetBlue-Introduces-Its-Boldest-Bluest-Plane--Ever--With-Livery-Refresh-Reflecting-Its-Role-as-Industry-Disruptor/) all blue | [BCS3, A320, A321, A21N](https://www.sec.gov/Archives/edgar/data/1158463/000115846326000097/jblu-20260930.htm) |
| FFT | [Frontier](https://ir.flyfrontier.com/static-files/74d875d5-d6d1-4a66-9e42-182a443159b9#page=114) green over [white](https://www.flyfrontier.com/media/2940/frontier_flightcertificate.pdf#page=1) | [A320, A20N, A321, A21N](https://www.sec.gov/Archives/edgar/data/1670076/000167007626000103/fron-20260930.htm) |
| AAY | [Allegiant](https://s203.q4cdn.com/206970327/files/doc_presentations/2024/Oct/30/3Q24-EC-Presentation-Final.pdf#page=6) white, blue and orange | [A319, A320, B38M](https://ir.allegiantair.com/news/news-details/2026/ALLEGIANT-TRAVEL-COMPANY-THIRD-QUARTER-2026-FINANCIAL-RESULTS/default.aspx) |

</details>

Use the whole designator. [BCS3 is the Airbus A220-300](https://www.faa.gov/rvsm/documentation/media/NAARMO_Monitoring_Groups_Minimum_Monitoring_Requirements#page=6). [JetBlue retired its E190 fleet](https://news.jetblue.com/latest-news/press-release-details/2025/JetBlue-Retires-Embraer-E190-Completes-Transition-to-Next-Generation-Airbus-A220-300/default.aspx) in 2025. [B38M includes the 737-8200](https://www.faa.gov/media/70716#page=26). The September 2026 Allegiant fleet table lists the conventional 737-800s and 737-900ERs under Sun Country.

### Additional Las Vegas operators

These eight carriers appear in [Harry Reid International's October 2026 passenger report, pages 1–3](https://assets.ctfassets.net/2pnrhs9eukyp/4fMwU4qQmzxhqcoAeovlKU/3bcbc11338ea3510ba1f4d82666f3129/Traffic_Summary_Report_-_OCT_2026__Passengers_.pdf). The report guided the choice of operators. It cannot identify a plane in flight. For each [FAA designator](https://www.faa.gov/air_traffic/publications/atpubs/cnt_html/chap3_section_3.html) below, the report from the aircraft must also supply a listed type. Missing and unlisted types stay neutral. The lists cover selected fleet models and make no claim about their scheduled routes.

<details>
<summary>Eight additional fleet color references</summary>

| Operator | Standard color reference | Accepted types |
| --- | --- | --- |
| ASA | [Alaska Airlines](https://news.alaskaair.com/investor-relations/events-presentations/wp-content/uploads/2024/08/Alaska-Airlines-Sustainability-Report-2023.pdf#page=1) white with turquoise, green and navy accents | [B737, B738, B739, B38M, B39M](https://news.alaskaair.com/current-fleet/) |
| MXY | [Breeze Airways](https://www.airbus.com/sites/g/files/jlcbta136/files/8ba02f916bca41175e7fa91f6bea42b4_EN-Breeze-A220-livery.pdf#page=1) sky blue with darker blue aft | BCS3 (A220-300) |
| SCX | [Sun Country](https://ir.suncountry.com/static-files/f36a4624-019d-4622-9e3d-a9dc3cbc06a9#page=3) orange nose, white center and navy rear | B738 |
| WJA | [WestJet](https://www.westjet.com/en-ca/news/2026/one-fleet--one-experience--westjet-repaints-33-aircraft) white with teal and navy accents | [B737, B738, B38M, B789](https://www.westjet.com/en-us/aircraft) |
| ACA | [Air Canada](https://www.aircanada.com/content/dam/aircanada/portal/documents/PDF/media/livery/illustrative_guide_en.pdf#page=7) white with black underside and engines | [BCS3, A320, A321](https://www.aircanada.com/ca/en/aco/home/fly/onboard/fleet.html), [A21N, A333, B77L, B77W, B788, B789](https://www.aircanada.com/ca/en/aco/home/about/corporate-profile.html) |
| VOI | [Volaris](https://www.airbus.com/sites/g/files/jlcbta136/files/2023-06/en_volaris_discloses_25_a321neos.pdf#page=2) white, dark aft and magenta engines | [A320, A20N, A321, A21N](https://ir.volaris.com/about-volaris/fleet-plan/) |
| VIV | [Viva Aerobus](https://content.vivaaerobus.com/Upload-VB/acerca/Cultura-viva-2020.pdf#page=70) white, lime engines and a red accent | [A320, A20N, A321, A21N](https://content.vivaaerobus.com/Upload-VB/acerca/Cultura-viva-2020.pdf#page=22) |
| BAW | [British Airways](https://mediacentre.britishairways.com/image/details/187029) white, [navy belly and engines](https://www.britishairways.com/cms/global/pdfs/csr/sustainable_aviation.pdf#page=1), red accent aft | [B772, B77W, B788, B789, B78X, A35K, A388](https://www.britishairways.com/content/en/gb/information/about-ba/fleet-facts) |

</details>

Reviewed **2026-12-28**. Standard colors have no date cutoff. Recheck them as fleets change. The Alaska selection covers only 737s. Recheck B738 before the [planned Hawaiian 737-800 transition in 2028](https://news.alaskaair.com/company/alaska-airlines-inc-selects-737-800s-to-strengthen-hawaiian-airlines-neighbor-island-service/). The [Air Canada MAX 8 transition to Rouge](https://www.aircanada.com/ca/en/aco/home/about/corporate-profile.html) makes B38M ambiguous, so it is excluded for ACA. [Allegiant's May 2026 acquisition announcement](https://newsroom.allegiantair.com/press-releases/press-release-details/2026/Allegiant-Completes-Acquisition-of-Sun-Country-Airlines-Creating-the-Leading-Leisure-Focused-U-S--Airline/) described separate operations in the near term. SCX and AAY remain distinct here. A passenger palette can still be wrong on a freighter, leased aircraft, older paint scheme or special edition. No regional or partner callsign inherits these colors.

## Reproduction checks

The [variant tests](../src/airpainttests.blood) inject the palette directly, without a registration. They cover both orders, matching types, an omitted type, an unsupported type, a blocked report and conflicting operators. All 47 focused release checks passed on Apple silicon.

Run `blood test --release --guard -k 'Air paint' -k 'Air size'` with synthetic data. The checks include all 57 operator and type combinations in the first table, incompatible types, each ordering of a restricted opening pair, a later restriction, fading positions and a fresh public segment. For a visual comparison, pass matching B738 samples with neutral, Heart and Nevada paint through the reported detail pass. Compare the same heading and position at noon, dusk and night. Pan by one physical pixel on each axis and cross the airport detail boundary. The color samples should move with the body, preserving the cyan marker, wing lights, silhouette, shadow and fade. The simplified Strip pass carries the same palette across the detail boundary. Check the finished cells with `ascii_frame`. An offline airport scene alone exercises simulated paint.
