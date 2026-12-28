# Helicopter and gyroplane profiles

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-rotor.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-rotor.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-rotor.gif?v=vegas1" alt="A small simulated H130 helicopter moving above a diagonal runway at dusk" width="750"></picture></a>

[Open the simulated H130](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-rotor.gif?v=vegas1) · Follow the cyan speck above the runway. This offline EC30 example uses a synthetic track 90 feet above the pavement.

[FAA JO 7360.1K](https://www.faa.gov/documentLibrary/media/Order/FAA_Order_JO_7360.1K_Aircraft_Type_Designators.pdf), PDF pp. 10–11, 18, 21, 23, 39, 51, 63–65, 72, 95, 99–100, maps the designators. The [shape table](../src/airframes.blood) uses one representative variant per code. Length includes the tail boom and excludes turning main blades. Disc is main rotor diameter. Both measurements are in metres. The family does not identify an owner, livery or mission.

<details>
<summary>Rotor diameters, blade counts, drawings and variant choices</summary>

| Code | Representative and drawing | Length | Disc | Main blades | Recognition |
|---|---|---:|---:|---:|---|
| KMAX | [Kaman K-1200](https://www.easa.europa.eu/en/downloads/18034/en#page=4) | 12.70 | 14.70 each | 2 per rotor | [Intermeshing pair, fixed wheels, no tail rotor](https://maunaloahelicopters.edu/library/Rotorcraft_Flight_Manuals/Kaman_K-Max/K-MAX_K-1200.pdf#page=9) |
| CLON | [AutoGyro Cavalon, standard rotor](https://auto-gyro.com/wp-content/uploads/2023/03/POH_CV_3.1_EN.pdf#page=17) | 4.73 | 8.40 | 2 | Fixed tricycle gear, rear propeller, endplates |
| AS50 | [H125](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master-ground-rescue-booklet-h125.pdf#page=3) | 10.93 | 10.69 | 3 | Skids, exposed tail rotor |
| EC25 | [EC225](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/225_grb_e_mc00_a4_vol01-1.pdf#page=3) | 16.79 | 16.20 | 5 | [Retractable wheels](https://vertipedia.vtol.org/aircraft/getAircraft/aircraftID/89), wide twin-engine body |
| EC30 | [H130](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master-ground-rescue-booklet-h130.pdf#page=4) | 10.68 | 10.69 | 3 | Wide tour cabin, skids, shrouded tail fan |
| EC35 | [EC135 T2](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/2868-s-00_en-1.pdf#page=4) | 10.20 | 10.20 | 4 | Skids, [Fenestron](https://www.easa.europa.eu/en/downloads/7943/en#page=58) |
| EC45 | [H145 D-2](https://www.easa.europa.eu/en/downloads/7941/en#page=38) | 11.69 | 11.00 | 4 | Skids, broad cabin, Fenestron |
| H269 | [Schweizer S300C](https://www.helix-av.co.uk/wp-content/uploads/2024/12/Schweizer_Brochure.pdf#page=2) | 6.76 | 8.18 | 3 | Round cockpit, skids, exposed boom |
| H500 | [MD 530F](https://www.mdhelicopters.com/wp-content/uploads/2023/04/530F-LE.pdf#page=4) | 7.28 | 8.38 | 5 | Teardrop cabin, extended skids, high stabilizer |
| B06 | [Bell 206B III](https://rosap.ntl.bts.gov/view/dot/94491/dot_94491_DS1.pdf#page=11) | 9.50 | 10.16 | 2 | [Skids, slim cabin, exposed tail rotor](https://www.bsee.gov/sites/bsee.gov/files/tap-technical-assessment-program/200ad.pdf#page=76) |
| B105 | [Bo 105 CBS](https://repository.tudelft.nl/file/File_b2381d33-7dd3-458e-a9e0-e7e133a83d93#page=179) | 8.81 | 9.84 | 4 | [Skids, conventional tail](https://www.easa.europa.eu/en/downloads/7939/en#page=14) |
| BK17 | [MBB/Kawasaki BK117 B-2](https://www.easa.europa.eu/en/downloads/7941/en#page=21) | 9.98 | 11.00 | 4 | Skids, endplates, exposed tail rotor |
| B407 | [Bell 407GXi](https://www.bellflight.com/-/media/site-specific/bell-flight/documents/products/407-gxi/bell-407gxi-product-specifications.pdf?hash=D51F2D33A9C42618354EE89506B5BB89&la=en#page=10) | 10.57 | 11.19 | 4 | Skids, exposed tail rotor |
| B429 | [Bell 429](https://www.easa.europa.eu/en/downloads/7913/en#page=4) | 11.68 | 10.97 | 4 | Standard skids, endplates, exposed tail rotor |
| B505 | [Bell 505](https://www.easa.europa.eu/en/downloads/43927/en#page=4) | 10.53 | 11.28 | 2 | Skids, slim glazed cabin |
| B47G | [Bell 47G](https://www.adamscountymuseum.com/main-office/bell-47g) | 9.63 | 11.33 | 2 | Bubble canopy, skids, open truss |
| R22 | [R22 Beta II](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r22_poh_1_f2700c9508.pdf#page=5) | 6.58 | 7.67 | 2 | Compact two-seat cabin, skids, slim boom |
| R44 | [R44 Raven II](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r44ii_poh_1_b4fce9d9be.pdf#page=5) | 8.97 | 10.06 | 2 | Four-seat cabin, skids, slim boom |
| R66 | [R66](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r66_poh_1_79d95f8b27.pdf#page=5) | 8.99 | 10.06 | 2 | Wider turbine cabin, skids |
| A109 | [A109E Power](https://www.easa.europa.eu/en/downloads/7951/en#page=28) | 11.45 | 11.00 | 4 | Streamlined cabin, retractable wheels |
| A139 | [AW139](https://www.easa.europa.eu/en/downloads/7949/en#page=5) | 13.53 | 13.80 | 5 | Retractable wheels, conventional tail |
| A169 | [AW169, short radome](https://www.easa.europa.eu/en/downloads/18869/en#page=6) | 12.19 | 12.12 | 5 | Retractable wheels, exposed tail rotor |
| S58T | [Sikorsky S-58T](https://aeropedia.com.au/content/sikorsky-s-58t/) | 14.40 | 17.07 | 4 | [Fixed tailwheel and forward main gear](https://sikorskyarchives.com/home/sikorsky-product-history/helicopter-innovation-era/sikorsky-s-58/) |
| S64 | [S-64F Air Crane](https://ericksoninc.com/wp-content/uploads/2023/02/2023_S64F-Spec_Single-Flyer.pdf) | 21.20 | 21.95 | 6 | [Fixed tricycle wheels](https://www.easa.europa.eu/en/downloads/7953/en#page=8), exposed beam, separate pod |
| S76 | [S-76D](https://www.lockheedmartin.com/content/dam/lockheed-martin/rms/documents/s-76/Sikorsky-S76D-VIP-Brochure.pdf#page=19) | 13.22 | 13.41 | 4 | Long cabin, retractable wheels |
| H60 | [UH-60M](https://www.lockheedmartin.com/content/dam/lockheed-martin/rms/documents/black-hawk/26-09010_UH-60M_Brochure_10.6.26.pdf#page=8) | 15.24 | 16.36 | 4 | Wide body, large stabilizer, fixed tailwheel |

The [FAA designator table](https://www.faa.gov/air_traffic/publications/atpubs/cnt/5-2-B.htm) distinguishes BK17 from EC45. For the shorter BK17 the [New Zealand CAA three-view](https://www.aviation.govt.nz/assets/aircraft/type-acceptance-reports/Airbus-Heli-MBB-BK117.pdf#page=25) suggests a 3.23 m nose-to-mast distance, a 2.50 m skid width and 2.71 m across the five-degree endplates. The eight-degree fit spans 2.76 m. For [B429](https://www.faa.gov/sites/faa.gov/files/2023-03-24_Order_JO_7360.1H_Aircraft_Type_Designators_FINAL_SIGNED.pdf#page=26) the [EASA drawing](https://www.easa.europa.eu/sites/default/files/dfu/EASA-OEB-Bell_429-00-05072012.pdf#page=15) shows 2.67 m across the skids and a 3.00 m tail. Its plan and side views mark different lengths. The model follows the type sheet for fuselage length and assumes the standard gear. The feed does not resolve the wheeled version.

Earlier EC145 C-2s have an open tail rotor. H145 D-3s have five blades on a 10.80 m disc. Both share EC45 with the D-2. Later H135s have a 10.40 m disc. The H500 code includes multiple MD variants. H60 covers civil and military derivatives. Bell 47 dimensions vary by variant. Other AW169s have a longer nose or skids. Use [emitter category A7](https://support.adsbexchange.com/hc/en-us/articles/44705224053517-Emitter-Category-ADS-B-DO-260B-2-2-3-2-5-2) only as an 11 m generic fallback.

The Bo 105 drawing measures to the tail rotor axis. For EC25 the Airbus external drawing shows 16.79 m, while the [EASA type sheet](https://www.easa.europa.eu/en/downloads/7955/en#page=22) lists 16.49 m for the fuselage. The model follows the drawing and uses the type sheet’s five-blade disc.

For S64, the manufacturer’s drawing gives an external fuselage length of 21.20 m. The [EASA sheet](https://www.easa.europa.eu/en/downloads/7953/en#page=8) gives a much longer 27.23 m dimension, close to the full turning envelope. Its 21.95 m rotor diameter agrees with the [Vertical Flight Society](https://vertipedia.vtol.org/aircraft/getAircraft/aircraftID/206) and the nominal 72 ft rotor. We use that value because the metric and imperial rotor diameters on the manufacturer’s sheet disagree. The [air crane](../src/aircrane.blood) has fixed outriggers and an estimated beam centre at 3.2 m above the pavement. No load or mission equipment is assumed.

</details>

## Appearance on the map

The K-MAX has two intermeshing main rotors. The [flight manual, pp. 1-3 to 1-5](https://maunaloahelicopters.edu/library/Rotorcraft_Flight_Manuals/Kaman_K-Max/K-MAX_K-1200.pdf#page=9) gives 15.8 × 15.7 m in operation and 13.7 × 11.4 m parked. The [drawing code](../src/kmax.blood) flattens the inclined masts into a pair of discs offset 0.50 m to either side. Perpendicular blades at 45° to the nose approximate the parked footprint. A slim cabin, two stabilizer endplates and fixed tricycle gear replace the usual tail rotor and skids. No suspended load is inferred.

The [Cavalon drawing](https://auto-gyro.com/wp-content/uploads/2023/03/POH_CV_3.1_EN.pdf#page=16) puts the free-turning main rotor just ahead of the body centre and the propeller behind the cabin. The gyroplane has a low keel under the propeller and no tail rotor. Its fixed wheels remain visible in flight. The drawing suggests a 1 m cabin centre height. A 4.73 m body needs its own lower bound to keep the projected rotor circular in ground coordinates.

The [profiles](../src/rotortypes.blood) place the rotor hub ahead of the body centre. Hub position, cabin taper, skid spacing and stabilizer width approximate the drawings. The main disc is circular in ground coordinates. Heading and map projection foreshorten it on screen. The body and stabilizer cast a shadow in the airport daylight pass. A spinning rotor contributes no solid shadow.

## Simulated lighting

The feed cannot tell whether an engine is running. A surface report at or below 0.5 knots gets separate blades at a fixed angle. All other reports, including a helicopter hover, show a faint disc, red port and green starboard lights and a simulated red beacon. The white forward light depends on the equipment and motion described below. Retractable wheels appear only on the ground. A cyan tail marks a report. None of these details assigns agency colours or creates a route.

The [light positions](../src/rotorlights.blood) follow [14 CFR 27.1385](https://www.law.cornell.edu/cfr/text/14/27.1385) and [29.1385](https://www.law.cornell.edu/cfr/text/14/29.1385) for colours. Conventional helicopter profiles also have an aft white point. The generic silhouette, K-MAX and Cavalon keep their simplified forward and side lights. Mounts represent one common fit and can vary by model or equipment.

* [EC130 B4](https://www.atsb.gov.au/investigations/2023-001) and [AS350](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/3093/pdf#page=6) installations place the side lights at the tips of the horizontal stabilizer. The H130 and H125 drawings above give spans of 2.73 and 2.53 m. The two independently switched underbody lights are represented one at a time. The H130 mast sits about 3.39 m behind the nose, estimated from the 12.64 m turning envelope and 10.68 m body.
* [H145](https://techpub.airbus-helicopters.info/techpub/doc_upl/AirbusHelicopters%20Upgrades%20catalogue%202023%20-%20H145%20family.pdf#page=141) and [AW139](https://www.sterlinghelicopter.com/wp-content/uploads/2021/12/ST-19-500-008-Rev.-A-ICA.pdf#page=10) installations also use the horizontal stabilizer. The [BK117 C-1 manual, §7.15](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Excerpts+from+BK-117+Flight+Manual-Redacted.PDF&ID=40425815#page=44) places them on the endplates. We assume the same arrangement on the B-2 and approximate the [Bell 429's three position lights](https://de.bellflight.com/products/-/media/site-specific/bell-flight/documents/products/429/bell-429-product-specifications.pdf?hash=B4C85562BDA4F57876F7060C497754ED&la=en#page=36) at the endplates and tail.
* The [MD 500 family](https://pscorp.ph/wp-content/uploads/2019/06/csp-hmi-3_i0r11-10.17.2006.pdf#page=153) has lights at the forward skid ends and a white point on the horizontal stabilizer. The [R22](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r22_poh_7_6581e57af0.pdf#page=19) and [R44](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r44ii_poh_7_e5154ae439.pdf#page=19) carry the side lights on the cabin. Other types keep approximate side points near the mast.

The EC30 uses the one-per-second tail beacon described for the EC130 B4 above. Other profiles use a representative 50 pulses per minute, inside the [40–100 range](https://www.law.cornell.edu/cfr/text/14/27.1401). The scene staggers pulses by temporary pool slot. The red colour, 60 ms hold, 80 ms fade and daylight dimming are visual choices. Switch states and exact flash phases are unknown.

### Forward lights on moving helicopters

The [AS350 B3 manual, §7.12](https://maunaloahelicopters.edu/library/Rotorcraft_Flight_Manuals/Airbus_Eurocopter_Helicopter/AS_350_B3.pdf#page=276) describes the usual port taxi and starboard landing lamps below the cabin. A nose installation is also possible. [ATSB figure 4 and lighting analysis](https://www.atsb.gov.au/investigations/2023-001) describe one EC130 B4 installation with a broad 40° taxi beam rated at 15,000 cd and a narrower 15° by 10° landing beam rated at 310,000 cd. [Replacement options](https://www.aveoengineering.com/downloads/AVE-MOD-014-INS_I02.pdf#page=6) also distinguish these two functions.

For AS50 and EC30 the scene uses the left lamp on a moving surface report. It fades with speed below 2 kt. The right lamp replaces it aloft, including in a hover. The quarter-strength taxi point approximates the brightness ratio after compressing it for display. The positions lie about halfway from the centreline to the cabin edges. Lamp spacing, exposure, two-sample glow radius and switch timing are visual estimates. The scene does not project a beam onto terrain or assume that skids are rolling on a runway.

The [R22](https://www.robinsonheli.com/helicopters/r22-beta-ii) and [R44](https://www.robinsonheli.com/helicopters/r44-raven-ii-clipper-ii) use paired nose lights aimed at different vertical angles and controlled together. We combine them into one point. The [MD 530F](https://www.mdhelicopters.com/models/md-530f/) uses a nose lamp. For these three profiles only airborne reports get the steady landing light. A moving surface report retains the side lights, aft light and beacon. Other profiles keep a simplified steady forward point while active. We assume no extra white strobes or optional searchlights. The source image and final detail pass use the same settings on the five profiles.

The [renderer](../src/rotor.blood) draws these strokes into the existing printable character grid. At valley scale an entire small cabin can fit inside a single 5 × 7 cell. Features such as truss openings or individual blade tips can merge, especially against a bright roof.

## Evidence and checks

We sampled 712 UTC hours from November 27, 2026, at 08:00 through December 26 at 23:59, using hourly [world-flights replay](https://huggingface.co/datasets/milleleaf/world-flights) files. Data from [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The replay keeps the first position per aircraft in each 30-second interval. We counted observations at or below 12,000 ft within 25 nautical miles of KLAS. These counts depend on receiver coverage and dwell time. They cannot measure unique flights or the local fleet.

Twenty-three supported rotorcraft designators appeared in that sample, accounting for 162,383 of 1,051,796 observations. The smaller area within 8 nautical miles contained 93,032 such observations out of 425,851. These totals include the gyroplane alongside helicopters. Only aggregate counts informed this check. No flight or operator data is needed to run the renderer.

The seven designators EC30, AS50, H500, R44, EC45, R22 and A139 accounted for 147,582 of the 162,383 rotorcraft rows. They informed the lighting work. Removing the altitude filter revealed two additional codes with 28 BK17 and 12 B429 observations within 25 nautical miles. Neither appeared in the 0–12,000 ft or surface subsets. These counts support recognizing the designators without assigning local traffic, operators or routes.

<details>
<summary>Lighting checks and visibility results</summary>

Run `blood test --release --guard -k Rotorcraft`. The [tests](../src/rotortests.blood) cover exact size and disc projection, hover heading, protected fields, expiry, clipping at all four edges, damage masks, a repeatable beacon, shadows and printable output for both active and stopped aircraft.

The [lighting checks](../src/rotorlighttests.blood) cover mount dimensions, port and starboard colours, pulse timing and time seeks. Seven types at eight headings and two offsets over solid day and night backgrounds produce 672 pairs of projected, detailed ASCII samples. The beacon changed all 448 hover and moving pairs and none of the 224 stopped pairs. These comparisons check a visible pulse anywhere on the aircraft. Adjacent coloured points can still merge.

These five forward-light profiles account for 28,267 of the 30,892 supported rotorcraft surface rows in the same 25 nautical mile replay. A separate synthetic comparison held the blade state, heading and exposure fixed. All 160 surface-to-hover and 64 taxi-to-crawl pairs changed the ASCII image. All 160 controls stayed equal. In 200 of the 224 changed pairs one pixel reached a summed absolute RGB difference of at least 24. The weaker changes mainly involved the dim taxi point on bright pavement.

For the earlier 24 profiles on Apple silicon, all 2,880 cached frames matched fresh ASCII redraws of synthetic reports over the prepared map. These included 720 motion blends and 168 frames with the rotorcraft centre offscreen and its shadow centre inside the view. The test covered seeks in both directions, daylight, night, hover, stopped rotors, clipped pans and report expiry. In 9,216 separate draws across 16 headings, four offsets, two rotor states and three flat backgrounds, every profile changed the printable output. This checks visibility against flat colours. It cannot guarantee that every detail remains distinct over textured terrain.

</details>

Next, compare shadow placement over surveyed elevations away from the airport. Until a reliable elevation is available, keep the existing fade above the runway datum.
