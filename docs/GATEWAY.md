# Gateway Arches beside the STRAT

A pair of walkers stops for a photo as light sweeps over the arches.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798432289000,-730,-1824"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/gateway-arches.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gateway-arches.gif?v=vegas1" alt="Blue and white light travels across two curved beams above a pink sign on Las Vegas Boulevard." width="680"></picture></a>

[Follow the pair](https://xberenguer.github.io/mini-world-blood/#view=1798432289000,-730,-1824) · Start at the crossing south of the sign and watch for the turn toward the STRAT.

Look just right of the STRAT tower, near the centre of `north_pan(-730,-1824)`. The two blue ribs cross over Las Vegas Boulevard between Bob Stupak and St. Louis. The southwest rib passes in front of the suspended pink sign. [Existing photographers](NORTHWALK.md) still pause on the [hotel approach](https://www.openstreetmap.org/way/1517444867). Others turn toward the arches from the Bob Stupak crossing.

## Scale and registration

[YESCO’s November 18, 2020 fabrication notice](https://www.yesco.com/yesco-completes-city-of-las-vegas-gateway-arches/) gives an 80 ft height, 140 ft nominal span, four footings and a 20 × 40 ft suspended cabinet. [GLLS](https://www.glls.com/showcase-projects/las-vegas-arches) describes blue steel in daylight and changing colours at night. The 13,016 programmable lights are far smaller than one screen pixel. A slow 30-second blue and white wave approximates their combined light. The two beams start three seconds apart. The lighting program, fades, pedestals and tiny block LV lettering are original approximations. The scene uses current geography at every selected date.

The [first](https://www.openstreetmap.org/way/1418150323) and [second](https://www.openstreetmap.org/way/1418150324) gantries locate the crossing on the December 26, 2026 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Their common node is about 1.36 m from the fitted centre. The [USGS 3DEP survey](https://registry.opendata.aws/usgs-lidar/) resolves both arches and the sign. The [Clark County report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf) covers the July 8 to August 1, 2022 acquisition.

1. Use work unit `NV_ClarkCo_2_B22` within 62 m of 36.1469435° N, 115.1552737° W. Use the city's local 90,000 and 111,000 m per degree scales for east and north. Fit a local ground plane to class 2 points within ±33 m on each axis. Reject ground residuals over 0.2 m and refit twice. The plane is about 620.34 m at the crossing.
2. Centre the ribs at 36.1469408° N, 115.1552590° W. Fit along the nearly east and north axes given by normalizing the east/north pairs (0.991, 0.133) and (−0.438, 0.899). Let `s` be distance along each axis divided by 21.336 m. Select points less than 0.85 m from the axis with |s| below 1.15, between 3 and 25.12 m above ground. Within |s| ≤ 0.27, keep only points above 21.5 m to exclude the suspended cabinet.
3. Fit a common even quartic to both profiles. The 1,314 distinct returns give 1,342 point-to-rib samples including overlap. The fitted height in metres is `24.737 − 15.128 s² − 3.369 s⁴`. The residual is about 0.17 m RMS. This models the top of the visible steel. The observed lower ends reach |s| ≈ 1.06, about 45.2 m apart. The nominal span alone would place them too far inward. The northwestern leg is partly hidden from the survey, so the model extends its curve symmetrically.
4. Project with [the map calibration](../src/mapdata.blood) and lower screen y by 0.55 half-samples per metre of height. The resulting crown is at (590.786, −993.685) in world half-samples. The cabinet returns span roughly 12–18 m above ground. Its face fits about nine by four pixels at this angle. The [Blood model](../src/gateway.blood) groups the lamps into thin strokes with a narrow halo and uses two small stays.

## Light on the boulevard

[Watch one shadow straighten and bend the other way](ARCH-ALIGNMENT.md) as the morning sun crosses the plane of the arch.

With the v2 northern map, [the ground pass](../src/gatewayground.blood) casts shadows from both fitted ribs and the cabinet suspended 12–18 m above the road. It uses the [same sun and cloud attenuation as the aircraft](AIRPORT.md#aircraft-shadows). Each point starts at its ground position and moves opposite the sun in proportion to its height. Overlapping shadows darken the pavement only once. Long rays fade between 48 and 76 m of ground travel. The mask rejects roofs and walls at the receiving point. It cannot detect a building blocking the light along the ray.

After dusk each of the four supports picks up a small pool of blue-white light in time with the existing sweep. Spill, shadow contrast and the distance fade are estimates. Cloud cover uses the airport observation as an approximation for the whole city. The selected sky drives the shadow while the two lighting clocks blend on release of the dial. A v1 map keeps the original arches without ground effects.

For a comparison use `north_pan(-731,-1825)` on December 27, 2026 at 10:00, noon and 14:00 Pacific time. At `north_pan(-731,-2664)` the steel lies just below the display and the afternoon shadow can reach the bottom rows. Check the four pools at 22:00, then advance 15 seconds and rewind. Run `blood test --release --guard -k Gateway` for the surveyed profile, clipping, shadow, roof and pulse checks.

Against the same build without the ground pass, the three STRAT proofs changed 370 pixels at noon, 239 at sunset and 280 at night. All changed pixels passed an independent check of the v2 roof mask. The other eight north proofs and all eleven v1 proofs were byte-identical. A private release replay matched 912 cold redraws, including clipped pans, a passing shadow with the arch offscreen, dawn, dusk, storms and 30 release frames. Over 10,000 draws per case on a shared Apple silicon Mac, the ground pass alone used 16.6 µs of process CPU per frame at noon and 8.2 µs at night.

## The west sidewalk

The [city confirmed the photo platform was open on March 15, 2023](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/34ef098). [Local reporting](https://www.reviewjournal.com/?p=2740931) puts it in a parking lot. The May 16, 2024 [USDA NAIP aerial survey](https://naip-usdaonline.hub.arcgis.com/) of tile `3611555SE` shows the approaches. The deck perimeter remains unverified in the imagery and mapped paths, so both photo stops in the scene use estimated sidewalk viewpoints.

About three in four existing parties at [Bob Stupak](https://www.openstreetmap.org/way/1433952352) use the new [137 m branch](../src/gatewaywalk.blood) west of the crossing. They follow [Scenic Byway Trail](https://www.openstreetmap.org/way/730898606) and turn toward the [hotel entrance](https://www.openstreetmap.org/way/1436968775). The centreline and distances come from the December extract. The split, 0.5 m offsets for opposing walkers and fade into the entrance are estimates. Their original signal slot and 3.1 m companion spacing carry through the turn. The southwest rib briefly hides them.

Two thirds of northbound groups on this branch pause 27 m beyond the turn, roughly 45.5 m from the sign. The survey showed no returns within a metre horizontally and vertically of six sightlines from the two viewers at eye height 1.55 m to three points on the cabinet, excluding the immediate endpoints. This is a coarse visibility check.

For a replay use December 27, 2026 at 20:31:29 PST (`1798432289000` ms). Watch the same pair cross, turn north at about +23 s, stop between +42.733 and +54.941 s, pass behind the nearer support around +80 s and continue toward the hotel after the next signal cycle starts. Rewind to +52.4 s for the camera flash.

## Replays and limits

The loader checks both 24-bit exposures over x = 284…306 and y = −502…−483 in source samples. The site fingerprint is `b5cf804ed789cdaa` on both reference northern cache versions. A missing, short or different site leaves the map untouched. The drawing runs after projection and before aircraft and pedestrians. It shares the city’s solar exposure and movement clock, including the half-second handoff when the dial is released. It needs no live feed or additional files.

Run `blood test --release` and `--north-check` with the registered local maps. In `north-strat-*.ppm`, subtract 731 from screen x and 1825 from screen y to recover world half-samples. Before the ground pass, the arches alone changed only x = 570…611 and y = −1000…−967. For the walkers, compare each pixel centre shifted 1.5 pixels toward the feet against the original and new west legs from the corner onward. Each difference was within 3 world half-samples of either line.

| Against `8701e23` | Arches alone | Arches and walkers |
| --- | ---: | ---: |
| Noon | 291 changed pixels | 385 |
| Sunset | 490 | 490 |
| Night | 501 | 537 |

The other 32 standard event, north and south frames matched byte for byte. The unprojected road and terrain remained identical. The private macOS replay matched 512 complete redraws over 32 cameras and 630 dial and release frames on each of the original northern map and a v2 traffic build. The visible arches took about 6 µs by day and 16 µs at night over 10,000 local draws per case. These timings measure only the added drawing pass.

For January 3–9, 2027 Pacific time, a private test sampled every simulated 96-second slot in both directions. It assigned the branch to 9,469 of 12,600 slots before applying footfall. Across 6,060,160 one-second movement steps, the 376,935 occupied crossing samples matched the prior path exactly. The latest occupied sample was 26 s into the 31 s protected interval. This checks simulated movement. Actual party counts remain unknown.

At 2.5 cm intervals in both directions, the 10,960 new positions cleared the surveyed tower and hotel foreground, including all 4 × 5 pixels of each visitor. The closest centre was 1.61 m from a modelled footing and 7.78 m from the main southbound carriageway centre. The approach crosses the [hotel driveway](https://www.openstreetmap.org/way/730898591). It carries no simulated turns yet.

Recheck occlusion and clearances when the map changes. Before adding hotel turns, reserve driveway crossings for the walkers. Verify plinths and the exact platform approach against a newer local survey. Check the lamp program if the city publishes operating times.
