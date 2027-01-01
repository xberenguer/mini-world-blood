# Las Vegas to Los Angeles feature parity

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strip.webp?v=vegas1" alt="The High Roller and fountains in the Las Vegas night view." width="690"></a>

Compare the Strip at night with the [Los Angeles skyline](la/README.md).

[Neighborhood surfaces and relief](DISTRICTS.md) · Check occupied roofs, parking rows, roof-edge shadows and underpasses at both desktop fields in daylight, dusk and darkness. Vegas has 20 registered windows plus the listed site checks. Los Angeles retains its own terrain and regional traffic. The equivalent roof survey and seasonal rink inventory remain open there.

[School courts, raised pool decks and cleared sites](DISTRICTS.md#schools-housing-and-the-airport) · Compare Vegas at the nearest view and at a wider setting in sun, dusk and darkness. Verify roofs across the old centre join, gaps in courtyards and clock boundaries for temporary details. The Vegas checksums, county parcel edits and venue programmes are local. Preserve the nine LA reference views. LA needs separate rooftop heights, confirmed demolitions, parking plans and event dates before applying the same treatment.

[Terraces, earthworks and airport motion](DISTRICTS.md#open-ground-finished-terraces-and-daylight) · Check every row touched by a moving vehicle light at the top, bottom and internal character seams. Las Vegas uses the turn-around vehicle pass. Los Angeles has a separate apron renderer. Keep its reference captures independent and require a local survey before transferring any parcel or roof.

[Stores and charging](PREMISES.md) · Las Vegas has native material and sign checks. Los Angeles has a separate station and route inventory. Storefront coverage and on-screen visits remain open in both cities.

**North Strip and central view · 31 December 2026** — [Skyline, lots and supported roof colors](NORTHSKY.md), [habitat movement](HABITAT.md) and [LED masks](STRIP-LIGHTS.md). These are Las Vegas sites. Keep the depth, shade, material confidence, motion and final 5 × 7 readability checks for LA and later regions. LA needs its own roof registration and sign inventory. No Vegas plates, animals or branded programs are assigned to LA.

**Review snapshot · 29 December 2026 · Ohio `38ab911`**

The reference target is the **Linux wallpaper at 1×**. The baseline covers source and pinned survey data. The checks below still need a release build, real playback and timings. Record macOS and browser results separately.

| Start here | LA decision | Acceptance check |
|---|---|---|
| [One Earth and controls](#one-earth-and-controls) | Shared | Preserve focus, heading, scale, local time and a single printable image across both city boundaries. |
| [Frame delivery](#proof-of-motion-and-cost) | Partial · **verify next build** | Measure real LA pan and pinch, reversals and idle. Confirm equal light and detail on release. |
| [Roads and trips](#roads-and-trips) | Partial · **verify street coverage** | Four lanes each way on SR 60 at Wilcox, tested across 672 frames. Check legal local trips and follow vehicles through joins. |
| [Light and displays](#light-water-and-displays) | Partial · **verify next build** | Inspect the reviewed LED fix on the intended Vegas face, its glass and its neighbors. LA needs its own display evidence. |
| [Terrain and buildings](#terrain-and-buildings) | Partial | Reconcile survey coverage, check low roofs, seasons, wet edges, emitters and shadows. |
| [Public life](#places-with-la-replays) | Partial | Six LA replay families have source paths. Check readable action at wallpaper scale, access, quiet dates and expiration. |
| [Transit and flight](#transit-and-flight) | Partial for transit and aviation | Follow an LAX arrival beyond the rapid exit across a controlled crossing and along a connected route to an available stand. |
| [Vegas scene index](#vegas-scene-index) | Decisions for scenes 1–184 | Keep local identity. Transfer the behavior only where there is evidence. |
| [Release record](#release-record) | Pending | Attach dated observations, source and host editions, frame evidence and remaining gaps. |

**Shared** means the same mechanism reaches both views. **Partial** means a subset, a different implementation or unresolved visibility. **Pending** needs local evidence, integration or a decisive check. **Inapplicable** means the original site, event, authority or input belongs elsewhere. None of these labels certifies a release. “Verify next build” reserves the three changes in progress for fresh evidence. Include the source changes for one-time camera resume and both wall programs when testing the installed edition.

Use the [project rules](../AGENTS.md), [Vegas guide](../README.md), [development checks](../DEVELOPMENT.md), [coverage log](../PROGRESS.md), [data boundaries](../DATA.md) and [LA credits](la/SOURCES.md). The scope includes optional and private paths, with their limits. A guide entry, pack, preset, model count or diagnostic close-up alone cannot pass a visible check. The same decisions apply when adding a third city.

## One Earth and controls

| Feature and evidence | LA status and check |
|---|---|
| [Shared frame](../src/planetpaint.blood) · [LA compositor](../src/lacity.blood) · [ASCII audit](../src/asciicheck.blood) | **Shared.** Compose terrain, depth, moving lights, people, reflections, shadows and credits in Blood before the final fit. At 2560 × 1664 check 512 × 238 cells, one printable ASCII glyph 32–126 per 5 × 7, at most ink and paper, space for a flat cell, only first and last rows clipped. Check dirty cells, retained frames and edges. Reject any overlay after the fit. |
| [Desktop Earth](world/DESKTOP.md) · [lens and tests](../src/planetlens.blood) · [zone 11](../src/laprojection.blood) | **Shared.** Fixed Vegas viewing angle and a common 1× standard limit. Verify optional [city inspection](world/DESKTOP.md#inspecting-los-angeles-and-barcelona) at 4.3×, 10× and 32× in LA and Barcelona. Check reset to 1× and the approach to each survey edge. Preserve the point under the fingers across the affine and globe blend, including fractional input. Check 397 road controls, round horizon, date line, poles and off-limb grabs. A successful round trip only proves registration. |
| [Controls](CAMERA.md) · [GTK input](../src/controls.blood) · [atlas handling](../src/atlaslive.blood) | **Shared** direct drag and two-finger pinch. **Partial** for Vegas edge holds and saved view. Start on exposed wallpaper, test a click, tap and hold each 200 px border quadrant, drag takeover, slow spread, fast reverse, end and cancel. In a private headless layer-shell QA client, distinguish pinch begin, cumulative scale updates, end and cancel. Compare with real input separately. Check no focus theft, stale deltas, snap or phantom movement. Recheck the same sequence at each zoom bound. |
| [Places](../tools/vegas_places.py) · [zoom](../tools/vegas_zoom.py) · [home flight](../src/planethome.blood) | **Shared.** Search and select a named stop, try −, 1× and +. Command+F3 or Central Strip flies home. Repress, interrupt by drag, pinch, zoom or another selection, then finish at the exact Strip center. Compare with direct Last Vegas view. Check LA presets 102–104 and 106–127, Earth 101 and Vegas return 105. |
| [Frame reuse](HELD.md) · [resume packets](../src/places.blood) · [history](../src/history.blood) | **Partial.** Check exact background restoration after a transient foreground change. Test a settled Vegas view after about 2 s, an ordinary restart and a deliberate update separately. Verify a fresh one-shot Earth position, reject stale inode, time and range, preserve the previous good view. Check the exact field and preview offset. Do not infer persistent LA history from a handoff. |
| [Clock queue](../src/shift.blood) · [shortcut definitions](../tools/omarchy/vegas.lua) · [Pacific time](../src/time.blood) | **Shared** Linux timeline. Command+F1/F2 step minutes, F11/F12 move by 14 local days, F6 returns to live or selects 12 elapsed hours earlier from live. Test taps, held repeat, release, midnight, leap day, skipped and repeated hours, year change, seek back and restart. Keep the system clock, input focus, camera and hardware lighting independent. |
| [Hold and release](../src/release.blood) · [scene clock](../src/living.blood) | **Partial.** Vegas can advance the calendar while keeping nearby movement readable and dissolves from the last drawn phase over 500 ms on release. Check that LA traffic, park visits, vehicles and screens follow the intended clock on holds, release, reverse and immediate reset. Verify no double vehicle or stale bank of lights. |
| [Host controls](CAMERA.md) · [frame upload](UPLOAD.md) · [window](../src/windowcity.blood) | **Partial.** Vegas Mac desktop has LV menu, click-through, hold and tour. Focused window uses WASD, H or Home, Command with −/0/+, L for current time. Verify actual LA entry and output per host. Linux layer-shell, selected output, optional bar shading and ordered shortcuts are **inapplicable** as Mac bindings. |
| [Vegas web](BROWSER.md) · [LA web guide](la/README.md) · [Earth editions](world/README.md) | **Partial.** Verify the actual published edition separately. Vegas web uses drag or arrows, Destinations, Space, Home, ± minute, clock and Now/0. LA guide uses arrow movement, wheel or pinch, ± zoom, Home to City Hall, 15-minute clock arrows, Shift for hours, Play, Pause and Live. Test offline reopen, map selection, failed load and saved replay links. Do not assume the separate web views have the continuous desktop journey. |

### Proof of motion and cost

**Partial · verify next build.** Use [performance](PERFORMANCE.md), [travel](TRAVEL.md), [quiet views](QUIETVIEWS.md), [delivery](UPLOAD.md), [Earth tests](../src/earthtests.blood) and [native handoff tests](../src/planetmap.blood). Apply this procedure to each row below.

1. Record build, host, pack digests, time, light, camera, scale, start state and input trace. Capture a cold daylight run, the same warm run, dusk and night. Repeat summer and winter. Keep the clock advancing during normal interaction. Use an identical fixed instant separately for pixel comparisons.
2. Travel Strip → southern valley → Mojave → LA edge → City Hall → Echo Park → SR 60. Reverse it. Also drag directly between cities without orbit, then pull from a street to full Earth and back. Try a diagonal, fast pinch reversal, cancel, stationary hold, F3 and manual interruption. Check both edges of each blend, including missing optional packs.
3. Compare full vs cropped, fresh vs retained, held vs moving, and first settled frame vs a fresh frame at the same pose and time. Inspect real playback before, during and after each action. Follow identifiable cars, passengers, water, room lights and screen frames through joins. Reject duplicates, skipped travel, new shadows, exposure pulses, stale rectangles, detail disappearing under input and jumps on release.
4. Aim for **60 presented frames/s during input** (16.67 ms). Report cold first image, CPU work and actual presentation gaps separately, median, p95, p99, worst gap, dropped frames, idle CPU, peak resident memory and cache growth. Keep work bounded by visible area. Compare identical hardware and camera traces. Compare cached and invalidated background refresh, upload, presentation and resize independently. At rest separate traffic cadence from the 10 s LA backdrop clock. A faster redraw that changes brightness, projection or motion fails.
5. Record arrival, simulation, drawing and recognizable movement separately. At the final glyph grid compare successive frames at normal speed and a quiet control. Use an isolated layer comparison to localize failures. A changed sample can be hidden by a roof or quantized away. Include the 1× result even when a higher diagnostic zoom looks good.

### Reusing stationary frames

Vegas and LA compare the completed scene in groups of eight ASCII cells.
[Vegas](../src/projectioncache.blood) updates its saved image in place.
[LA](../src/planetpaint.blood) exchanges the completed image and its spare
basin buffer only in a fully covered flat view. Every vehicle, reflection
and shadow still runs on the same clock. A camera move, time refresh, city
edge, curved Earth view or interrupted arrival needs a full conversion
before another comparison. Leave scratch storage to the road or globe
while those layers are using it.

For each region compare a fresh projection with the retained path. The
[LA regression](../src/atlasprojectiontests.blood) checks every pixel,
glyph key and update mask after edits and reversals, including the clipped
top and bottom rows. Measure settled CPU separately from motion and upload.

## Terrain and buildings

The [south district survey](SOUTH-DISTRICT.md) uses the Vegas relief,
projection and sun. On January 1, 2027 nine comparisons at LAX and
downtown Los Angeles matched the previous edition byte for byte, including
the LAX approach sequence and day, dusk and night at regional scale.
This verifies isolation. An equivalent pass in Los Angeles still needs
local elevation returns, materials, operator maps, newer construction
checks and its own motion and brightness review.

At a change of resolution, test permanent roofs and walls before a
detailed tile arrives and again after it settles. Zoom out and back at
day, twilight and night. A venue closing may turn off a sign or windows.
Its structure must remain in place while it still covers visible cells.
Use [The Orleans](ORLEANS.md#keeping-the-hotel-in-the-valley-view) for
Vegas. In LA and Barcelona check the corresponding city and regional
views against their own geometry, including the first frame after a
camera jump. The Orleans itself is specific to the Vegas survey.

Also check a one-pixel daylight pan across the [Gold Coast windows](GOLDCOAST.md),
a cold zoom at [West Fremont](FREMONT-HOTELS.md), and the morning and
afternoon silhouette at [Red Rock](REDROCK.md). LA and Barcelona should
hold the same real-world building and lighting across lens changes using
their own local surfaces. Apply the [apron visibility check](APRON-LIGHTS.md)
at LAX and El Prat. The KLAS ground mask, Strip roof identifiers and
Vegas solar fixes are specific to their checked surveys. Require evidence
for each location before adding any extra lamps or changing a footprint.

At [Four Queens South](FREMONT-HOTELS.md#four-queens-south-tower) and
[El Cortez](FREMONT-HOTELS.md#el-cortez-on-fremont-east), check a
taller roof above the original lower floors. Test foreground coverage and sun
direction on both sides of the detailed view. Keep the correction keyed
to its Vegas survey. In LA and Barcelona, verify foreground occlusion
and a reversible clock seek using registered local buildings before
adding any height correction. Recheck scheduled lighting after leaving
a view, crossing a show boundary and coming back.

Use [map registration](../MAP.md), [the terrain recipe](TERRAIN-BUILD.md), [regional plan](VALLEYPLAN.md), [map editions](VALLEYWORK.md), [site registration](VALLEYSITES.md) and [LA validation](../src/lacity.blood). Retain the original source date, precision, bounds, confidence, checksum and license for each layer. Prefer measurements and fitted classes. Never paste imagery into a modeled surface.

| Survey or behavior | LA decision and acceptance |
|---|---|
| [North](NORTH.md), [west](WEST.md), [east and south](VALLEY.md), [Summerlin](SUMMERLIN.md), [outer coverage](MOUNTAINCOVERAGE.md) | **Partial.** LA has Civic Center, Echo Park and South covering 42.0625 km², a 64 × 48 km core and a 128 × 96 km [basin](la/BASIN.md). Check all edges in both directions, including corners, missing optional south group and outer ring. Inspect the same ground under local, district and overview scales. No duplicate or empty ownership strip. |
| [Nevada footprints](NEVADAROOFS.md), [east blocks](EASTBLOCKS.md), [outer homes](OUTERHOMES.md), [private infill](OUTERINFILL.md) | **Partial.** [Orange County](la/ORANGEBUILDINGS.md) adds 621,106 outlines. [LA districts](la/BUILDINGS.md) have 36,058 outlines. [County core and ring](la/BASINBUILDINGS.md) add 2,641,552 records. Check County 2020 footprints against 3DEP height support, stepped roofs, courtyards, holes, demolition dates, setbacks and clear street cores. Include a house, a tower, a school and a warehouse at every seam. Unknown roofs stay unknown. |
| [LA ground](la/COVER.md) · [roof sampling](../src/laroofs.blood) · [facades](../src/lafacades.blood) | **Partial.** Two-metre classes from NAIP and elevation, 14 specifically assigned towers, optional aerial finishes on 22,678 of 38,046 tiers. The [optional near layer](world/DESKTOP.md#extra-la-ground) adds 70.00406 km² outside the districts. Check the 256 m blend and 35 lower-layer fallbacks. It adds no roads or traffic. Compare City Hall crown, U.S. Bank, the Wells Fargo pair, lower roofs and yards. Reject shifted color, shadow in an albedo sample, vegetation on asphalt or a window grid that swims. Test zero confidence and missing roof pack. |
| [Private illustration](la/README.md#optional-personal-illustration) · [desktop loader](../src/atlaslive.blood) | **Inapplicable** to a survey-only installation. The optional paired personal daytime backgrounds have separate registration and terms. The inspected atlas path passes empty pictures. Check day fade, dusk removal and occlusion independently in a host that supports them. Keep all private inputs outside releases. |
| [Growing year](GROWING.md), [fields](GROWINGPITCHES.md), [gardens](GARDENS.md), [Pearson trees](PEARSONTREES.md), [survey canopy](CANOPY.md) | **Partial.** LA has classified ground and selected planted scenes including Echo Park lotus. **Pending** equivalent annual cycles across lawns, courses, deciduous and evergreen trees, irrigated lots, scrub and mountains. Compare fixed coordinates through both solstices, spring emergence, autumn, heat and snow. Hard surfaces and irrigation boundaries must survive. |
| [Wide relief](../src/widerelief.blood) · [checks](../src/widerelieftests.blood) · [Mojave sun](world/MOJAVESUN.md) | **Shared** geographic solar inputs. **Partial** valley-specific measured normals and elevation response. Compare opposite slopes at the same instant, low sun, winter, night and a 30 s grid rollover while panning. Protect water, developed cells and asphalt, suppress fixed noon shading and grid seams. At 12:30 UTC on June 21, 2026 check Vegas and LA on opposite sides of geometric sunrise. |
| [Corridor survey](world/MOJAVEPACK.md) · [desktop subset](../tools/pack_corridor.py) · [I-15 study](world/MOJAVEROAD.md) | **Partial.** Distinguish the full 1920 × 1600, 200 m MJV1 recipe with MOD13Q1 greenness, snow and red measurements from desktop MJC1 elevation, two leading WorldCover classes, share and radiance. Check GLO-90 relief, the 2021 ESA 5 × 5 cover samples, 9,216 LA overlap controls and passes, basin edges and settlements. A tested single granule cannot stand for a year. [Desktop relief](world/ATLASTERRAIN.md#mountain-detail-at-desktop-zoom) and the regional browser can use 10 m heights, including locations away from roads. Check a section join, missing neighbour, solar rewind and city return. The hosted globe, I-15 and Barcelona keep separate surveys. **Partial.** [Two-way motorway traffic](world/OPPOSITE.md) uses historical profiles on mapped stretches. Ramp trips and continuous vehicle identities across the city boundaries remain open. |
| [Earth data](../tools/earth_inputs.txt) · [Southwest pack](../tools/pack_pacific.py) · [basin blend](../src/planetbasin.blood) | **Shared** geographic journey with optional layers. Check EAR1 historical months and 2016 night against PAC2 seasonal 2004 composites and 2025 VIIRS (11 months, no November, median retains zeros). PAC2 starts at global offset (2752,2560), 2048 × 1536 one-arcminute cells. Test pixel centers, coastlines, sharp city clusters without blurred orbs, zero daylight leaking into night and continuous dimming toward individual lights. Missing maps must degrade safely. |
| [New sites](VALLEYSITES.md) · [calendar review](CALENDAR.md) · [ideas](IDEAS.md) | **Pending** recurring city-by-city review. Finish both urban footprints before filling the intervening towns. Audit existing gaps as well as expansion. For a new tower, closure or changed use record an effective interval, check both sides, retain supported replays and recheck adjacent roads. A proposal stays separate from visible work. |

## Light, water and displays

**Linux weather after a time jump.** At ground level the downloaded
two-dimensional satellite mask no longer changes station exposure or
paints a haze over the city. The measured cover, wind and precipitation
remain available independently. A new station exposure eases toward its
target over about 95 seconds for a 95% change at normal frame rates. A
clock selection takes effect immediately. A long sleep cannot accelerate
a fade.

At altitude the new regional mask eases in and out over 90 seconds in
world coordinates. Check both sides of the 12.5 to 60 km transition in
Las Vegas, on the corridor and at Los Angeles. An explicit seek also
retires LA scenery replies for the previous clock, even on a quick
round trip. The ordinary ten-second refresh still allows overlapping
pages. These checks cover the Linux wallpaper. Separate macOS and browser
host behavior needs independent verification.

Run the guarded `Wallpaper` and `LA clock` tests. At UTC ms
`1798654224150` compare dry frames with six eighths station cover before,
during and after a late full-cover cloud packet. Require identical
finished ASCII pixels at native fields 64 and 128. Then repeat with
clear and overcast reports. Check the independent feed readout, a
reversed fade, changing altitude, a delayed worker and a cold return
to the same time.

| Mechanism and evidence | LA decision and failure to catch |
|---|---|
| [Local eclipses](world/SOLARALIGNMENT.md) · [city checks](../src/solareclipsecitytests.blood) | **Shared.** Compare April 8, 2024 at 18:12 UTC in LA and 18:20 UTC on the Strip. The solar direction and lamp schedule should stay steady while shadow contrast falls. At Reykjavík totality on August 12, 2026, both US cities should remain bright. Check local clips, a held clock, rewinding and the city boundary on each host. Follow the [Baker camera](world/SOLARALIGNMENT.md#city-hall-and-baker-boulevard) at 18:10 UTC, including a seek to the same place from a new section origin. |
| [Sun and casts](SHADOWS.md) · [crossings](PORTALSUN.md) · [aligned arch](ARCH-ALIGNMENT.md) · [deck masks](../src/i15decksun.blood) | **Partial.** LA computes local sun in the road grid and projects building and selected object shadows. Verify exactly one moving direct cast on lower roofs, street trees, parked vehicles, decks, canopies, portal pavement and site joins. Run sun off/on, morning, noon, evening, night, both seasons and rewind. Preserve recess shading. Recheck the Vegas gold tower garage and road west of it, plus Bunker Hill and the 101 spans. |
| [Dark surfaces](NIGHT.md) · [old-city correction](CITYNIGHT.md) · [overview](../src/neutralnight.blood) · [regional roads](REGIONALTRAFFIC.md#what-the-lights-measure) | **Partial.** Separate stock, neutral and regional editions. Keep the checked tree and car layer (CNP1) active. Exclude deck samples (DKS1) and anchored model interiors from the lossless night correction (ULN1). Preserve the original registration decisions and compare the [strict overview inputs](../src/neutralmaterials.blood) with the native view. BSN1 has a separate regional path. These Nevada companions are **inapplicable** to LA. Compare loaded and absent, invalid edition, day unchanged and original building emitters retained. |
| [LA fixture footprints](../src/lalights.blood) · [regional pavement](../src/laregionalroads.blood) · [night exposure](../src/nightexposure.blood) | **Partial.** 15,695 selected district lamps. Regional road strokes supply no poles or fixed emission. Separate area radiance, fixtures, window lights, signals, moving pairs and reflection. Check an unlit branch, parent, interstate, mapped light, intersection and busy frontage with traffic on/off at dawn, noon, night and in motion. Unknown remains unconfirmed. Never tune a resort to a satellite brightness ratio. |
| [Drainage replay](DRAINAGE.md) · [measurement clock](../src/drainage.blood) | **Vegas only for now.** Los Angeles needs independently registered gauge sites, cross sections, catchments, ocean outlets and deck masks. Share the clock and observation checks. Keep the Vegas record off the LA River. Verify dry beds, storm playback, expired observations, bridge coverage and timing at normal and wide zoom before admitting a local edition. |
| [Glass and water rays](REFLECTIONS.md) · [visibility tests](../src/raytests.blood) · [lake](MAP-WATER.md) | **Pending** equivalent registered optical paths in LA. Facade tint alone cannot demonstrate them. Check curved Wynn and Encore normals, gold tower roof, dark Resorts World glass outside the meshes, Bellagio quiet vs burst and pools. Use actual masks, visible surfaces and nearer blockers. Inspect moving source, edge of crop, waves and offscreen margin. Reject self-feedback and light through walls. |
| [Shoreline](../src/meadshore.blood) · [spectral ground](../src/meadcolour.blood) · [dry bed](MEADGROUND.md) · [permanent detail](BOULDERBEACH.md) | **Partial** water classification. **Inapplicable** Nevada waterline and dock geometry. Check the Hemenway, Callville and Boulder Beach/RV Village editions against dated level, survey and vegetation. Preserve dark terrain, wet patches, road, campsites, ramps and parking. Inspect H/C dense vs ridge boundaries and blend into adjacent terrain. **Pending** independent LA coast, port and reservoir checks over the same scales. |
| [Measured tidal profiles](la/TIDAL-PROFILES.md) · [checks](../src/latidaltests.blood) | **Partial.** Six LA reaches use surveyed crossings and slopes. Check the wet edge, breaker alignment, the pier gap and dry patrol and dog routes at both tide extremes. Use local datums when extending the survey. |
| [Marina del Rey breakwater](la/COAST-ROCKS.md) · [checks](../src/lamarinarocktests.blood) | **Partial.** Verify the exposed and sheltered faces at both tide limits, both six-second lights and passing boats. Use local elevations, gauge datums and aid positions at other harbors. |
| [Santa Monica Bay wind and swell](PORTMET.md#santa-monica-bay-beyond-the-breakers) | **Partial.** Compare long and short measured periods over open water, across zoom, beside piers, inside sheltered basins and after reports expire. **Inapplicable** to inland lakes and port channels. Their wave fields need separate local observations and geometry. |
| [Playa visitors](la/BEACH-VISITORS.md#offshore-temperature-and-swimming) · [offshore observations](PORTMET.md) | **Partial.** A nearby Santa Monica Bay temperature report can affect modeled swimmers at Playa del Rey. Check warm and cool replays, water closures, expiry and offline fallback. The bay reading is **inapplicable** to Lake Mead and the harbor. Other beaches require separate station and attendance evidence. |
| [Harbors](HARBORS.md), [Boulder](BOULDER.md), [gondolas](GONDOLAS.md), [Sahara](SAHARA.md), [Desert Shores](SHORES.md), [Bellagio](STRIP-LIGHTS.md#quiet-water-and-working-fountains) | **Partial.** Echo Park has boats, dock, planting and fountain. Grand Park has scheduled water. Verify launch, travel, return, wake, weather, seasonal closing, dry/wet boundaries, dock light vs boat lamp, bridge occlusion, jet timing, mist and wind. No added craft or invented activity from bright pixels. |
| [Weather and tracks](OBSERVATIONS.md) · [weather renderer](../src/weather.blood) · [browser observation](NWS.md) | **Pending** equivalent LA observations. The LA light path uses `Conditions{}`. Keep clock, observation UTC, product validity and stale/offline fallback separate. Test cloud dimming, wind effects, rain, drizzle and thunder across seams. KLAS and Vegas feeds are **inapplicable** locally. The separate GOES-18 prototype uses Dec 28, 2026 around 20:31 UTC and Dec 29 around 08:31 UTC. Check scan interval, confidence, valid cloud-top heights, missing values and daytime shortwave attenuation separately. Do not read nighttime cloud probability as measured opacity. No inferred live layer from a replay or Sphere clouds. |

### Screen review

Keep the [facade inventory](STRIP-FACADES.md) with the lighting review.
Share printable wall lettering, coverage filtering, exposure, room timing
and date-seek checks. Los Angeles needs its own verified wall positions,
materials, names and display dates. A Vegas sign or a holiday show is
site-specific. Keep daytime film, permanent signs, animated panels and
vehicle beacons on distinct lighting paths.

- **Inapplicable** as LA assets · [Sphere](SPHERE.md), [56-show guide](SPHERE-SHOWS.md), [player checks](../src/sphereplayertests.blood), [Ohio replay tests](../src/planetreplaytests.blood). Keep the local rotation distinct from the published gallery. Verify continuous visible motion, native exposure timing, first and last frames, BEPIS → Ohio coast passes, expressions, solar cues, mixed rates, LED3/LED4 order, held/reversed clock and wrap under camera travel. Check invalid pack fallback, review cuts separately and keep unreviewed material out.
- **Pending · verify next build** · [Resorts World](rwglass.md), [west program](../src/westfilm.blood), [wall media](../src/wallmedia.blood), [BEPIS](../src/bepis.blood). At Vegas pan (−400,−880), `1798437930000`, inspect the 23 × 25 west program (130 s) and 2 × 25 east program (30 s), each at 25 exposures/s. Check both wraps, street to wide, day and night. An invalid recording selects only that wall’s own program. A valid black frame stays black. Compare the reviewed source with consecutive final glyphs through the transition. Reject a fixed blue crescent, glass halo, missing first exposure, repeated still, spill or an east/west substitution. Record which optional inputs and edition were present.
- **Pending** LA equivalents · [Strip lighting](STRIP-LIGHTS.md), [I-15 marquees](MARQUEES.md), [South Point](pointdisplay.md), [desert panels](desertpanels.md). Audit South Point, Mandalay I-15, Allegiant, Caesars and Harmon separately. Count visible face samples apart from housing, distinguish architecture, steady illumination and an actual approved moving program. Verify orientation, cast, daylight contrast and a quiet comparison. Keep the east Boulevard pylon separate from the freeway sign. Never transfer a campaign or infer a screen from glow. LA City Hall's dated projection is a different effect.

## Roads and trips

[Follow a day of visits](DAYLIFE.md) for the Vegas reference. Reuse the
household reservation, measured approach, stop, walk, dwell and return
sequence for LA and Barcelona with each city's own paths and local hours.
Keep a service date with a transit trip. A parked car must stay parked
while its occupants walk. Track both the booked count and the number of
journeys visible after the final character pass at each camera width.

See [the Vegas to LA drive](world/REGISTERED-DRIVE.md) for the route, camera stops, coverage and limits. Check [both directions](world/OPPOSITE.md) for missing lanes and verify deck masks over vehicles and lights at each zoom level.

**Partial · verify every new coverage area.** Compare the [whole-network audit](ROADNETWORK.md) and [Vegas through routes](CITYTRAFFIC.md) with [LA district streets](../tools/terrain/LA_ROADS.md), [regional geometry](../tools/terrain/LA_REGIONAL_ROADS.md) and [freeway movement](../tools/terrain/LA_REGIONAL_TRAFFIC.md). Preserve the number and direction of people and vehicles across all levels of detail. Report any sampled subset.

Use the [registration and crossing checks](VEHICLES.md) for each
city. Clark County controls and synthetic IDs stop at that county's
model. LA still needs a separate stock reconciliation and verified
owner handoffs at its own boundaries. Compare a single vehicle's
two-way history and a held and moving view before claiming parity.
Neither a visible road nor several counter hits prove a second car.

### What actually has a route

| Layer | Inspection at the reference revision | Next check |
|---|---|---|
| Detailed LA | The three LAR1 files contain 24,814 pieces. Summing `hypot(x1−x0,y1−y0)/16` over all records gives **698.917 km**, including hidden spans. The [LA guide](la/README.md#what-is-mapped) says 688.917. Reconcile the definition before publishing a percentage. | Check true node and grade continuity, including 36 Echo and 34 South joins. 14,704 pieces have an explicit lane count. The other 10,110 have a fallback value. Report simulated and visible lanes separately. |
| [Downtown dispatch](../src/latraffic.blood) | Six US 101 through streams, 67 northbound and 59 southbound links, 18 masking spans. Broadway uses 65 pieces with one modeled lane each way, 7th to Temple. Dispatch threshold 0.029. The [ordinary street layer](la/LOCALTRIPS.md) covers the district surfaces separately. | Check [101 headways and deck masks](../src/la101tests.blood) and [Broadway counts and release](../src/labroadwaytests.blood). At (−242,−11) compare `1798513200000` and +7500 ms. Preserve the distinct route clocks. |
| [Illustrated arterials](ARTERIALS.md) | Vegas uses six local budgets on Desert Inn, Flamingo and Paradise. LA uses local counts, addresses overlap on the same pavement and keeps its own queues. | Verify the same car across approaches, clearance at signals, access changes, darkness, weekdays and weekends. Carry this check to future maps. |
| [Road decks](../tools/terrain/LA_GRADES.md) | A matching local overlay associates 4,130 higher segments with 7,940 lower links. | Check the same lamps on approach, under the deck and on departure at two scales. Keep unresolved spans separate from at-grade signals. |
| [Ordinary streets](la/LOCALTRIPS.md) | 177,836 full schedules plus seven reviewed sections. 556 entire paths and seven overlapping ends are held. 15,167 paths have matched count sections. The others use road class and local geometry. | Repeat the 12-view test and a seven-day count sweep with every street edition. |
| [Regional dispatch](../src/laregionaltraffic.blood) | 883,534 LRS1 lines. LRT1 selects 4,954 links on 15 freeway pairs, 1,044.54 directional km. At 1× the desktop admits the full simulated schedule and assigns through lanes. Smaller scales fade a stable subset. US 101 is excluded. | At I-10/I-405 (−17647,−2258) replay `1798513200000` and `1798473600000`, then +2 s. Compare tickets, type, spacing, visible lamp pairs, depth and energy at 1× and farther away. [Flow tests](../src/laregionalflowtests.blood) |
| [Terminal Island](../tools/terrain/PORTDRAY.md) | Five directed paths follow Navy Way, Terminal Way and a visitor ramp. Two daily Pier 400 visits on open days keep the same tractor and cargo through the gate. | Verify traffic counts, signal phases, fixed lighting and the adjacent road connections. |
| [District transition](../src/lacity.blood) | At zoom 0.21 and above near the center, three active districts suppress about **25.75 directional km** of regional paths inside their boundaries. Sum link end minus start along flagged links, grouped by route. About 16.25 km on 110, 8.79 on I-10 and 0.70 on I-5, before fade margins. | Traverse 0.20 ↔ 0.21 and each boundary in both directions. Rebind to verified detailed carriageways, keep identity, wait and grade through the change. Opening the mask can superimpose a misregistered stream. |

### SR 60 regression

The reported **34.036383, −118.126208** is LA (+10751,−2052) m from City Hall. Center (+10751,−2406) between the two carriageways. In the supplied 1742 × 1268 crop at 1×, 49 red clusters match eastbound path 26 with about 3 px median distance. The projected roof fit agrees across four quadrants within 1 px. Path 27 runs westbound. This site lies outside the district masks.

- Reproduce the crop with the [projection](../src/laprojection.blood) and approximately `x = 0.554158 E − 0.535522 N − 6358`, `y = −0.372752 E − 0.390654 N + 3719` for ground. Clip the lines to the crop, then join the low 20 bits of each [traffic key](../src/laregionalflow.blood) to its road index. The pinned pair has SHA-256 prefixes `1737d176752c` and `43aa93f9563d`.
- About **6.46 km** of primary carriageways have paths. **68.57 km** of other lines have none, including 15.92 arterial, 2.66 ramp/service, 4.54 collector and 45.44 local km, rounded independently. The figures describe clipped road lines. Eligibility, lane-km and movement require separate checks. Check local record 435254 about 16 m from the reported point and arterial 433559 about 62 m away. Lines 433561 and 433555 cross in projection without a common endpoint.
- Check eastbound link 4283 / road 433201 and westbound 4589 / 433205, tiles 434 ↔ 435. Local December 29 OSM evidence tags four lanes on ways 52120471 and 52120472. Split the profile at actual changes, keep exit-only lanes separate, and check both approaches to Garfield/Wilcox. The 2024 Caltrans row 2700 at Crossroads Parkway supplies 242,000 daily and 14,800 peak **two-way** for the model. It cannot assign local ramp demand.
- Compare retained and visible vehicles by lane. Check lateral position on the original pavement, left/right headlamp separation, red tails, brakes, different speeds, overtakes, rigid turns, queues, bridge occlusion and uninterrupted distant movement. Preserve totals. Assigning `ticket % lanes` after an eight-ticket stride can select the same lane repeatedly. Do not multiply the flow by drawing the same trip four times.

### Transfer the Vegas behavior

| Vegas controls | LA decision and acceptance |
|---|---|
| [Road survey](MOUNTAINROADS.md), [street extensions](MOUNTAINSTREETS.md), [local eligibility](../src/rimaccess.blood) | **Partial.** Trace each source way → pavement → grade → legal directed edge → lane → reached stop, walking link or destination. Audit clipped tails, crossings, apparent dead ends, houses over roads, gates, construction, cul-de-sacs and isolated branches. Keep walking, restricted access and through driving separate. No proximity joins. |
| [Counts](CITYTRAFFIC.md), [regional demand](REGIONALTRAFFIC.md), [households](HOUSEHOLDS.md), [return outings](OUTINGS.md) | **Pending** district and local trip coverage. Vegas VUC1 admits 110 directions on 40 named roads with 85 paired counters. Use local LA counts, dated direction splits and legal entries. Book each trip once, propagate waits, park, then return the same model car. Preserve plausible zero hours. Report eligible, scheduled, reached, painted and legible segments and inhabited blocks for weekday, weekend, peaks, overnight and a full modeled year. |
| [Strip queues](SOUTHROADS.md), [north junctions](NORTHROADS.md), [seam](NORTHTRAFFIC.md), [Rancho](WESTTRAFFIC.md), [turn examples](DETAILS.md#two-possible-right-turns-on-red) | **Partial.** Check stop signs, yields, signal heads, line positions, phase and clearance, bus pockets, pedestrian conflicts, approach counts, discharge, spillback and blocked exits. Test legal, prohibited and unknown turns on red. Require jurisdiction, direction, time, posted exception, full stop, clear crossing and gap. No permission from missing tags. Record inferred cycles and driving choices as modeled. |
| [I-15](I15FLOW.md), [south continuation](VALLEYROADS.md), [I-215 connector](BELTWAY.md), [Hacienda](HACIENDATRAFFIC.md), [overview](WIDECARS.md) | **Partial.** Track individual and aggregate movement through merges, drops, ramp signals, lane changes, tunnel mouths and decks. Check posted and conditional limits separately from measured speed, vehicle mix and driver variation. Test held, reversed and moving views over Sloan and Exit 10, then LA 101 and 60. Preserve identity and the combined light of distant tickets. |
| [Primary road light transfer](PRIMARYLIGHTS.md) at (12614, 6832), field 213 to 256 and back | **Separate schedule.** LA [groups pairs at distinct scales](../src/laregionaltraffic.blood). Keep the [LA clock and zoom controls](../src/laregionalflowtests.blood). For future cities check every intermediate weight, partial groups and the reverse trip. |
| [Crews](I15WORK.md), [work zones](WORKZONES.md), [Tropicana](TROPICANA.md), [incidents](INCIDENTS.md), [roadside assistance](../src/assistance.blood) | **Pending.** Separate real dated restrictions from modeled breakdowns, emergency responses and two-car stops. Check approach warning, cone taper, workers, amber/hazard cycles, queue diversion, reopening and next-day absence. Do not repeat the 2024 OYO restriction in 2026. Confirm local LA closures before changing routes. |
| [Road users](DETAILS.md#small-street-details) · [vehicle shapes](../src/bodywork.blood) · [LA car drawing](../src/la101paint.blood) | **Partial.** Check vans, flatbeds, pickup details, trucks, taxis, patrols, motorcycles and varied dusk switch-on. Test Koval walkers, Sahara pedestrian clearance, a cyclist stopping at Twain, companion photos and an accessible path behind a parked coach. Confirm real riding, crossing and door links before transferring them. |
| [Dated drives](VENUE.md), [ARIA cabs](../src/ariacabs.blood), [arrival reservations](../src/drives.blood), [special gates](NYEGATES.md) | **Pending.** Trace legal entry, turn signal, pickup dwell, overtaking or yield, drop-off, pedestrian transfer, return booking and outbound queue. Include a coach conflict, a full lot, mixed events and a visit spanning midnight. Reuse the location's calendar and the road clock. |

**Pending LA pilots.** D, E and S refer to the zero-based downtown, Echo and South road indices. The December 28–29 project audit matched these 2024 FHWA HPMS records against the December 28 OSM district extract. A second join by source nodes found continuous one-way chains with endpoint error under 5 cm. Use the [district record format](../tools/terrain/LA_ROADS.md) and [Vegas eligibility rules](CITYTRAFFIC.md). Recheck lane restrictions, signs, turn relations and safe entrances before admitting traffic. Retain the local HPMS and LADOT source rows with the audit. These are proposed tests, outside the SR 60 crop.

| Candidate | Local evidence | Controlled first replay |
|---|---|---|
| Main northbound, Temple → Arcadia → César Chávez | D7514…D7485 along 28 connected pieces, 583.8 m. HPMS 1318086 and 1386837 agree at 16,676 vehicles/day. | Start (115,33), cross over US 101 to (474,493). Exclude turn pockets. The [101 masks](../src/la101cover.blood) hide the lower stream, never the crossing car. Stop before the change by College. |
| Third westbound and Spring southbound | Third D7387…D6644, 250.5 m, HPMS 1369182, 34,398/day. Spring D7718…D7835, 201.0 m, 1394043, 18,734/day. | Cross Broadway near (−475,−304). Check signal coordination and through share. Stop at section changes. Hide any later extension inside the tunnel. Indices identify endpoints, never a contiguous array slice. |
| Echo Park and Sunset | (−1301.5,2566.75), LADOT 639, signal inventory 2532. E4597/E5819/E4591/E5622. June 4, 2019 turns cover 07–10 and 15–18 Pacific. | Compare measured windows with quiet hours. Check 5,678 eastbound and 5,114 westbound through movements summed over those windows. Neither the inventory nor counts supply live phases. Never transfer Sunset volume to Portia. |
| Welcome and Council | (−1753.94,1335.38), LADOT 8551. Welcome north arm 136 NB / 194 SB on July 28, 2015. Stops D1472/D1473. | A sparse residential check. Compare both arms and actual access trips, with long quiet intervals. Keep this single day distinct from an annual profile. |

## Transit and flight

| Vegas system and evidence | LA status and acceptance |
|---|---|
| [Deuce riders](RIDERS.md), [transit data](../DATA.md#transit), [terminal roads](TERMINAL.md) | **Pending** comparable local buses. Separate published routes, scheduled stop times, interpolated vehicles and optional live trip updates. Verify direction, stop side, vehicle identity, door dwell, boarding and leaving, missed reports and stop transfers. Test terminal RED LINE and 108 against a quiet period. |
| [117](RTC117.md), [201](RTC201.md), [202](RTC202BRIDGE.md), [207](WESTBUS.md), [Meadows](MEADOWS.md) | **Inapplicable** as LA routes. **Pending** local equivalents. Follow one rider and coach over the South Point loop, Rainbow stop, temporary Koval detour, opposed buses and shopper return. Verify pedestrian clearance, clock change, bus priority, queue release and expiry. |
| [Monorail](NORTH.md#monorail), [airport trams](APM.md), [shuttle loop](SYMPHONY.md), [pub shuttle](PUBSHUTTLE.md), [Silverton](SILVERTON.md) | **Partial.** Union Station and Angels Flight have local clocks. Station service cannot stand for a network. Check boarding, pause, directional departures, passing point, platform occlusion, indoor disappearance, low service and overnight change. Connect special shuttles only to verified pickups and dates. |
| [Harry Reid](AIRPORT.md), [ground report loss and zoom](AIRPORT.md#when-ground-reports-stop), [turnarounds](GATE-TURNS.md), [apron lamps](APRON-LIGHTS.md), [flight lights](FLIGHT-LIGHTS.md) | **Partial** at [LAX](../tools/terrain/LAX.md). Four measured axes, displaced thresholds, local terminal geometry, runway lighting, reverse-flow replay, roll, exit and climb. [Taxiways and holds](../tools/terrain/LAXTAXI.md), [apron lights](../tools/terrain/LAX-APRON.md), [stands, service and pushback](../tools/terrain/LAX-STANDS.md) now share the survey. LAX uses a separate model. The KLAS handoff requires local paths and observations before it can apply elsewhere. Through routing, crossing permission and continuous aircraft identity remain open. Check opposite winds, a runway hold, dwell, seasonal fleet, overnight operation, shadows and an idle stand. Preserve pavement when aircraft leave. |
| [North Las Vegas training](VGTTRAINING.md), [tower hours](VGTHOURS.md), [surface reports](VGTAPRON.md) | **Pending.** Keep touch-and-go lessons, circuits and lighting windows separate from observed tracks. Recheck field coverage, type, speed, height, interpolation, apron boundaries, report loss and stale removal. A synthetic surface exercise stays labeled as a test. |
| [Scale](jettypes.md), [jet details](jetdetail.md), [paint](airpaint.md), [engines](ENGINELAYOUTS.md), [Airbus lamps](AIRBUSLIGHTS.md) | **Partial** at LAX. Scheduled types, compatible operator colors, fitted stands and shared phase lights. Check nominal vs reported dimensions, livery evidence, rigid wing/engine placement, bank, ground contact, navigation, landing, taxi, beacon and strobe timing on bent taxiways, takeoff and distant overflight. |
| [Business](BUSINESSJETS.md), [regional jets](REGIONALJETS.md), [light aircraft](LIGHTPROFILES.md), [additional types](LIGHTTYPES.md), [rotorcraft](ROTORCRAFT.md) | **Pending.** Preserve type distinctions, engine position, rotor sweep and simulated vs observed identity. Check unsupported reports fall back conservatively. Do not transplant the Vegas fleet or observation radius. |
| [Live feeds](OBSERVATIONS.md), [offline operation](../DATA.md#live-inputs), [history](../src/history.blood) | **Partial** common clock and offline path. **Pending** local aircraft, weather and arrival integrations. Test offline → valid → late → expired → recovered, source loss during motion, and history vs current time. Suppress current observations during previews. Preserve source credit and terms. No credentials, personal positions or local captures in a public pack. |

## Places with LA replays

These comparisons remain **partial** until the normal host shows the intended action. Coordinates below are LA east and north **metres from City Hall**, times are UTC milliseconds. For a native diagnostic, `--la-view TIMEMS EAST_MM NORTH_MM ZOOM_PER_MILLE` uses millimetres and thousandths. Start with 1000 and repeat on real wallpaper. A published 4×–40× close-up cannot substitute for 1×. Compare changed glyphs inside the feature against matched quiet frames.

| Site and linked checks | Replay and visible test |
|---|---|
| [Huntington Dog Beach](la/HUNTINGTON.md) · [SeaLegs](la/SEALEGS.md) | At `1784406247240`, (19479.812,−42295.020), 32×, watch a dog enter the wash on a lead. Compare the two November tides, wet tracks and dry route. At (16349.377,−38424.529) compare the July set with the winter shutdown. Recheck access, local tide reference and opening dates for any new beach. |
| [Hermosa headquarters](la/HERMOSA-HQ.md) · [Passport](la/PASSPORT.md) | At `1784393355940` watch the board turn beside the pickup. At (4205.083,−33406.644), 32×, compare the December 18 Friday dwell, Saturday through trip and December 25 exception. These short approaches cannot establish regional passenger totals or an entire route. |
| [Patrols](la/BEACH-PATROL.md) · [lookouts](la/BEACH-LOOKOUTS.md) · [Venice](la/VENICE-STATIONS.md) | Venice ATV (−21938.126,−6610.694) at `1784402056800`, 32×. Check the wheels, paired tracks, guards at the cabin and no road-style headlamp at night. The 29 beach sites have local operating assumptions. The tower design, shifts and sand routes do not transfer to Lake Mead. |
| [Hermosa](la/HERMOSA.md) · [10th Street](la/TENTH.md) · [Pier Plaza](la/HENNESSEY.md) · [13th Street](la/CYCLERY.md) | (−14961.001,−21027.692) at `1784406315370` and (−14992,−21281) at `1784418423500`, 32×. The pair pauses on the path. The driver stops at the cones and walks to the ramp. Check the quiet winter visit as well. |
| [South Bay crossings](la/SOUTHBAY.md) · [Claremont](la/CLAREMONT.md) · [Santa Monica](la/WINTER-VILLAGE.md) | (−15748.153,−18542.284) at `1784405807500`, 32×. Watch the two groups cross in the diagonal phase. Check the summer rescue boards and the winter rink on their separate calendars. |
| [AquaLink](la/AQUALINK.md) · [AquaBus](la/AQUABUS.md) | (4300,−33314) at `1781906431000`, 14.6×. The two boats leave opposite faces of the Queen Mary landing. A winter replay retains the floats. The service clock is local to Long Beach. |
| [Rosie’s](la/ROSIE.md) · [volleyball](la/BEACH-COURTS.md) · [Santa Monica](la/BEACH-PATH.md) | (9020,−33195) at `1784406259650`, 32×. Watch a dog wait through two bounces and bring the ball back. Check the late closure. The two-lane beach crossing and its yielding cyclists are specific to the recorded path. |
| [Venice bowls](la/VENICE-SKATEPARK.md) · [waterfront tables](la/WATERFRONT.md) | (−21571,−7092) at `1784402075000` and (5176.21,−32150.62) at `1784434380000`. The skater slows at the rim. A rooftop server visits a table at dusk. Wet surfaces and local hours change the scene independently. |
| [Pier 400](la/HARBOR.md) · [transfers](../tools/terrain/PORTBOX.md) · [vessel observations](../tools/terrain/PORTTRAFFIC.md) | (−1272.149,−36086.405) at `1798662984241`, then (−1216.775,−36359.983) at `1798663070241`. Follow the carrier and portal on one UTC clock. Rewind after the set-down. Compare export direction and the quiet yard during an observation replay. Local arrivals and cargo dispatches remain separate. |
| [Angels Flight](la/ANGELSFLIGHT.md) · [tests](../src/laangelstests.blood) | (−677.355,−259.460), `1798408836217`, +37.5 s, +75 s. Follow both rigid cars through the turnout. Compare `1798444800000` at rest. Verify anniversary dates expire. [Passengers](../src/laangelscars.blood) require 2× and car casts 2.5×. |
| [Union Station](la/UNIONSTATION.md) · [tests](../src/launiontests.blood) | (755,242), `1798606482000` → `1798606573000`. Two A Line trains share the island and leave. Check brake, windows, opposite doors, roof and quiet service. [Boarding riders](../src/launionlife.blood) require 1.8×. |
| [Echo Park Lake](la/ECHOPARK.md) · [tests](../src/laechotests.blood) | (−1574,2160), `1798426884121` vs `1798444800000` moored only. Check paddling, seasonal lights, fountain, lotus and shadow. Compare Oct 15/16 colors. [Swan bodies](../src/laechoswans.blood) simplify below 2.5×, rider detail requires 5×. |
| [Grand Park and City Hall](la/GRANDPARK.md) · [tests](../src/lagrandtests.blood) | (−244,188), `1798576200000` lunch, `1792893600000` autumn, `1798790394000` → `1798790400000` New Year. Check walks, play water, crowd direction and projection clipped to the tower, then a quiet date. Verify the earlier fountain reconstruction separately. |
| [Peacock Place](la/PEACOCKPLACE.md) · [tests](../src/lalivetests.blood) | (−2136,−1032), `1798428735000` market and ice, `1798515135000` ice only, `1799379135000` out of season. Check market removal, session breaks and midnight carry. [Skaters](../src/laliveskating.blood) begin exactly at 1×, visitors at 1.4×. Compare a small pinch away and back. |
| [Memorial Coliseum](la/COLISEUM.md) · [tests](../src/lacoliseumtests.blood) | (−4207,−4353), `1793501280000` vs `1798574835000`. Test all seven dated home games against a quiet day, rim, cauldron, changing seats, players and depth. [Field action](../src/lacoliseumlife.blood) starts at 0.84× and crowd twinkles require 1×. Check the South group was accepted. |

## Vegas scene index

The ranges below assign every numbered entry in the [184-scene guide](EVENTS.md) once. They use the guide's primary place numbers. Its later variants and the [119 dated moments](REPLAYS.md) inherit the same decisions. Open the linked guides for the exact camera, dates and sources. Compare [moving examples](WATCH.md), [small details](DETAILS.md), [paired moments](MOMENTS.md) and [still frames](GALLERY.md). An illustrative still is a control for geometry only.

**Read the last column as the LA decision for the behavior.** Each original Vegas property, sponsor, calendar, route and performance is **inapplicable** as imported LA content. “Pending” calls for a substantiated local analogue. Where part of an action transfers, check the missing parts independently. Nearby linked subjects without a place number remain in scope.

<details>
<summary>1–63 · Strip, screens, local trips, Downtown and New Year</summary>

| Guide | Vegas evidence and visible action | LA |
|---|---|---|
| 1–4 | [Bellagio](../src/fountains.blood) jet banks, changing patterns, mist, rail guests, Flamingo crossing groups and staggered arrivals on bridges | Partial · Grand Park and Echo water, local foot traffic |
| 5–6 | [Guest rooms](../src/roomclock.blood), [residential lights](../src/houses.blood), evening returns and overnight occupancy | Partial · tower windows, pending linked home trips |
| 7–9 | [Wynn lake show](../src/northsigns.blood), [Venetian](GONDOLAS.md) under-bridge boats, [High Roller](../src/rollerlights.blood) rotation, cabin and rim lights | Partial · lake trips only |
| 10–13 | [Tower survey](STRIP-TOWERS.md), [Eiffel iron](parisiron.md), [balloon](parisglobe.md), [hotel](parishotel.md), [street](parisstreet.md), Harrah’s, [Caesars and Flamingo](FACADES.md), [Rio flag](rioflag.md). Test lit edges, recesses, facade sequences, fabric, rotating light and cast direction | Partial · registered towers and lighting |
| 14–23 | [Rio](VENUE.md) theater and lounge, [Sphere lot](SPHERE.md#dated-parking-and-pedestrian-activity), [spring](SPRING-PARKING.md) film and concert changes, overlapping audiences, aisle use, midnight exits and return cars | Pending · follow a continuous vehicle and party |
| 24–31 | [Coupe meet](../src/coupeevening.blood), ARIA taxi, Koval, Twain, turning queues, repeat visitors, overpasses, [responders](../src/responders.blood) | Partial · through cars and Broadway queues |
| 32–37 | Breakdown, detector crews, two-car stop vs shoulder, Strip cones and Deuce boarding. Compare active, break, clear and ordinary dates | Pending · local calls, roadwork and bus stops |
| 38–43 | [Fontainebleau Oasis](OASIS.md), tree, weekday skaters, midnight, summer swimming and rooftop cinema on the same deck | Partial · Peacock ice only |
| 44–48 | [Gateway](GATEWAY.md) sweep and photo flash, [Brown Drive cycles](../src/browncycles.blood), monorail, [LVCC](LVCC.md) West Hall CES curb and coach activity | Partial · rail only |
| 49–53 | [Canopy](../src/fremontshow.blood), [hotels](FREMONT-HOTELS.md), [East Fremont walks](NORTHWALK.md), Container Park, Arts District, Circa, Plaza and [festival](FESTIVAL.md) street changes | Partial · city projection and public gatherings |
| 54–58 | [Symphony Park](SYMPHONY.md) three stages, family transfers, Downtown Loop, [DISCOVERY](DISCOVERY.md) school coach and museum return | Pending · full local trip and visit |
| 59–63 | [New Year](NEWYEAR.md) and [gates](NYEGATES.md), drain and reopen roads, Fremont and Main restrictions, nine Strip launches and separate Plaza timing | Partial · NYELA countdown only, no borrowed fireworks |

</details>

<details>
<summary>64–103 · Venues, southern survey, South Point and the west valley</summary>

| Guide | Vegas evidence and visible action | LA |
|---|---|---|
| 64–67 | [Arena](ARENA.md), [Tropicana construction](BALLPARK.md), haul and moving cranes, [Luxor and Mandalay](LANDMARKS.md) tower, beam and edges | Partial · venue timing, pending dated construction and optics |
| 68–71 | [Welcome sign](WELCOME.md) parking, line and shutter, [Thomas & Mack and Pavilion](MACK.md) entrances, concurrent games, walks and departures | Partial · crowds without those access chains |
| 72–76 | [Stadium](STADIUM.md), [retractable field](FIELD.md), [lots](STADIUMLOTS.md), [Hacienda Bridge](HACIENDA.md) inbound and outbound walking waves, game and concert lighting | Partial · Coliseum game states. Field tray inapplicable to a fixed field |
| 77–80 | Airport exit split and merge, [Town Square](TOWNSQUARE.md) walkers, seasonal pop jets, noon balloon drop | Partial · park water only |
| 81–86 | [Sunset](SUNSET.md) games and diamonds, [model boats](SUNSET-MODELS.md), [Ethel M](GARDEN.md) lights, choir, artificial snow and closing | Partial · organized sport, lake and seasonal park effects |
| 87–88 | [Silverton](SILVERTON.md) shuttle, pool deck, changing tray and guest path | Pending · resort transport and deck life |
| 89–95 | [South Point](SOUTHPOINT.md) valet, 117, basketball, equestrian shows, showroom, exhibitions, auctions, noon and overnight parties, [mast](pointflag.md), [light](pointlights.md), [day casts](pointshade.md), pool and [west halls](pointarena.md) | Partial · venue clock only. Check west-facing stepped roofs, seams, trim and doors separately from east/Silverado routes, gates and hotel access |
| 96–100 | [El Camino](ELCAMINO.md), [parish dates](GREEKCALENDAR.md), [Hacienda and Russell](HACIENDATRAFFIC.md), [Spanish Trail](SPANISHTRAIL.md) golf, carts and charity start | Pending · local access, participation and seasonal calendar |
| 101–103 | [Washington and Rancho](WESTTRAFFIC.md), [207](WESTBUS.md) and [Meadows](MEADOWS.md) return shopping trip | Partial · city signals, pending bus and destination continuity |

</details>

<details>
<summary>104–165 · Aviation, weather, screens, neighborhoods and special days</summary>

| Guide | Vegas evidence and visible action | LA |
|---|---|---|
| 104–111 | [Airport](AIRPORT.md) landings in both directions, runway crossing and hold, pushback, climb, gate turnover, carts, approach strobes, moving lights and shadows | Partial · LAX runways, lights, flights and shadows. Mapped stands, apron lamps, taxi centerlines, guards and local pushback. Through routing pending. |
| 112–116 | Terminal trains, overnight changes, bus transfer, VGT field lights and touch-and-go | Partial · rail cadence, pending airport systems |
| 117 | Changing solar direction and seasonal day length | Shared · local solar input, check shadows separately |
| 118–121 | Weather, wind, rain, lightning, reported aircraft and real-time bus predictions | Pending · local observation feeds |
| 122–123 | Resorts World walls and Sphere recordings | Inapplicable · preserve local programs and independent registration |
| 124–130 | [Chivalry](CHIVALRY.md) riders and lanterns, [Spring Valley](SPRINGPARKS.md) Echo Trail, Paul Meyer baseball and tennis, 201 at Rainbow, [Preserve train](PRESERVE.md) | Partial · calendar, park and train primitives |
| 131–135 | [Flamingo keeper](HABITAT.md), [Desert Breeze](BREEZE.md) skaters, [Durango](DURANGO.md), [Gold Coast](GOLDCOAST.md) and 202, [Boneyard](BONEYARD.md) tour and night lights | Pending · site-specific local visits |
| 136–141 | Pearson foliage, [Mantis](MANTIS.md) plume window, Spanish Trail, Lorenzi, Sunset stripes and Strip planting cycles | Partial · selected planting, pending field-scale seasons and timed effects |
| 142–146 | [Dog chase](DOGRUN.md), [kart circuits](KARTS.md), [market pickup](MARKET.md), [Aviators](AVIATORS.md) opening, suspension, resumed game and doubleheader, Summerlin fairways | Partial · dated games only |
| 147–152 | [Shores](SHORES.md) dusk, [alley market](ALLEY.md) setup and chalk, Lagoon Beach boats and swimmers, [parade](PARADE.md), [bookstore](BOOKSTORE.md) courtyard and [gate pools](GATEPOOLS.md) | Partial · seasonal lake activity and dated stalls |
| 153 | [Runway identifiers](../src/reil.blood) on the correct approach | Pending · local airfields |
| 154 | [BEPIS](SPHERE.md#bepis) motion and exposure changes | Inapplicable · original property program |
| 155–158 | [Magical Forest](OAKEY.md), [Orleans](ORLEANS.md) wing and sign, [Decatur](DECATUR.md) late pickup, [game shuttle](PUBSHUTTLE.md) loading | Pending · specific hours, occupancy and destinations |
| 159–163 | [Tropicana](TROPICANA.md) rail removal, utility and power works, temporary 202 at Koval, [disc golf](DISCGOLF.md) drive and putt | Pending · verify dates and clear frames |
| 164–165 | [Flushed and Crying](SPHERE.md#two-expressions) | Inapplicable · continuous Sphere expression checks remain Vegas-specific |

</details>

<details>
<summary>166–184 · Outer roads, wildlife, Lake Mead, Silverado Ranch and nearby blocks</summary>

| Guide | Vegas evidence and visible action | LA |
|---|---|---|
| 166–168 | [Cliff Shadows](CLIFF215.md), [Alexander and Hualapai](ALEXANDER.md), [Calico Hills](CALICO.md) cyclists | Partial · regional freeway, pending local junction and cycling trips |
| 169–173 | [Gilcrease](GILCREASE.md) wagon and evening stop, [Speedway](SPEEDWAY.md) stock cars, [Railroad Pass](RAILROADPASS.md), [Hemenway Park](HEMENWAY.md) bighorns | Pending · recreation, special traffic and local wildlife |
| 174–177 | Boulder Basin wake, Callville dock lighting, Charleston Peak seasons, [Highlands Gardens](OUTERHOMES.md) shadows | Partial · local water, ground and daylight |
| 178–179 | [I-11 and Horizon exit](OUTERHOMES.md#take-exit-20), turn signal and deceleration toward College | Partial · freeway only, pending ramp continuity |
| 180–181 | [Silverado cranks](HARMONIES.md), [meeting](SILVERADOMEETING.md), [park play](../src/ranchplay.blood), [dog lawns](../src/ranchdogs.blood) and [Horseman’s barrels](BARRELS.md) | Pending · precise sites, dates, paths and heat limits |
| 182–184 | [Callville handcart, Aventura practice and Sloan walls](REGIONAL-ACTIVITY.md). Compare load out and return, a ball pass and changing industrial light | Partial · façade light, pending site action |

</details>

### [East Tropicana and UNLV](DISTRICTS.md#harmon-to-wilbur)

Las Vegas joins 105 measured residential roofs across the east illustration boundary. The Club 36 steps and three arena lots retain their separate vehicle paths and night exposure. Echo 1055 has a two-level solar footprint. Repeat the join, coverage and shadow checks at fields 128 and 224 through day, dusk and night. Watch arrivals as well as empty paving. Los Angeles and future cities need their own building outlines, vertical measurements and lot surveys. Keep those sites open until verified against local evidence. The east illustration span belongs only to the Vegas plate.

### [Airside roofs and playing surfaces](DISTRICTS.md#concourse-d-and-valley-playing-fields)

Repeat the review of curved roof sections and the distinction between infields, warning tracks and worn turf in each city. Verify the outlines at both zoom levels, including at the edge of a survey. Keep moving aircraft, shadows, event vehicles and night fixtures independent of daytime material changes. The Las Vegas calibration covers Concourse D and 20 additional diamonds. Los Angeles needs separate local imagery and flight tests for equivalent places.

### Surface lots

Vegas has 21 selected lots with local aisle geometry and vegetation masks.
Review at fields 128 and 224 in daylight, dusk and darkness. Compare LA
frames with the previous build to catch spillover. LA still needs its own
lot boundaries, covered parking checks and planting survey before adoption.

### Harry Reid terminal roofs

Check six airport cameras at fields 128 and 224, with identical daylight,
dusk and night clocks. Inspect the round gate ends, walkways, service
bridges and marked metal sections. Night frames must match the prior build.
Recheck the nine LA views. LAX has different building footprints and roof
finishes and needs local registration before applying any similar change.

## Release record

### Reported views to retain

Keep the original test and a local LA comparison for each fix. Vegas **pan**, **field** and **display** values below are the recorded controls. They are different from LA metre offsets. Use [dated replays](REPLAYS.md#reading-the-camera) and the [road ledger](ROADNETWORK.md#release-checklist) for the coordinate convention and evidence fields.

| Vegas regression | Positive and quiet comparison | LA decision |
|---|---|---|
| Central Strip (0,0), `1798507619600` | Watch Spring Mountain/Sands near display (1279,371) and (1103,464). Compare westbound compact and eastbound motorcycle stopped and released. Check ordered waits across an input reversal. | Partial · reproduce on Broadway, then cross-street turns |
| Silverado Ranch and South Point | At pan (6900,4400) compare `1798488000000` and `1798488240000`. Check the [park shadows](SHADOWS.md#silverado-ranch-park), three bounded lawns, two added covers plus the existing finish, one daylight dog and handler clear of walks. [Material and cast tests](../src/ranchdogtests.blood) cover both stamps. Inspect hub, ballfield, skate and court activity, one-off meeting and music installation separately. | Pending · mapped neighborhood visit, no inferred assignments |
| South Point pan (6428,4736) | Compare `1798488000000`, `1798509600000` and `1782068400000`. Inspect west pier and inset at (980,908) and (981,908), moving roof shade at (978,900) and (983,902), then the east forecourt, Silverado approaches, event gates and route continuity via Gilespie. Near display (1290,811) check the shuttle at `1798427712348` and car at `1798488064348`, ±2 s. Verify rigid turn and bus conflict. | Partial · compare Coliseum approach and service visibility |
| Hemenway Harbor pan (25088,−9079), field 252, center (26368,−8247) | Check Dec 10, 15, 22 and 25 Sentinel support, slope, dry-bed variation and classification beyond both study windows. Reject an orange band, flat replacement or filled pier. At Callville test dry (23600,−15740), wet (23680,−15520) and dock clearance (23796,−15672). Check [BBD1](BOULDERBEACH.md) roads remain usable and night unchanged. | Pending · port and lake edge comparisons |
| Lake road pan (25088,−8035), field 54, center (26368,−7203) | Check source (13706,−3508) and (13706,−3507) for the old scalloped edge. Compare asphalt, curb, paint, lamps and wet cells in motion. [Edge tests](../src/valleyroadglowtests.blood) | Pending · inspect LA road and terrain joins |
| House view (11947,16460), 1×, near 35.828, −115.285 | Near 35.828, −115.285 compare unmetered branch, parent, Knight Ranch turn, Sloan, Exit 27, old-city streets and a real fixture. Repeat with moving lamps absent. Compare detail with neutral overview at 04:15, 10:00, noon and 22:00 Pacific. | Partial · LA selected lamps and dark regional roads |
| Jean, Henderson, Summerlin and new suburbs | Check pavement surviving the base layer, gated street visibility without public routing, two-way 215 join, clipped endpoints and garage access. Repeat [Sloan](WIDECARS.md#replay) at pan (11837,14084) with 0, 16, 100, 1000 and 0 ms offsets and several fields. | Partial · regional edges and district transitions |
| Gold tower, Wynn, Bellagio, Resorts World and M Resort | Compare tower/garage, road west, lower roofs, curved glass, lights, water and both LED meshes. Audit M Resort expansion, Tower II, pool and parking against dated geometry and emitters. Leave unsupported changes open. Satellite contrasts vary by date, view and neighborhood. | Partial · Financial District. Pending · equivalent measured reflections and site updates |

### Evidence required before marking a pass

- **Evidence from small or distant scenes.** Test the [wide traffic](../src/widecarstests.blood) and [event](../src/wideeventstests.blood) paths at fractional zoom and full fit. Check distant beam, stadium wash, garden beds, continuous canopy, countdown, fireworks and animated walls, then return to street view. Verify no second copy, no idle afterimage and no extra drawing work on an absent layer.
- **Edition.** Record city, revision, host, source dates, asset digests, optional sections accepted or rejected, private vs public edition, clock mode and weather validity. Keep source IDs, units and license with the measurement. Separate measured, historical, current, modeled and unknown attributes. Label future schedules, amendments, expiry and next review. Never turn a one-off date into an annual recurrence.
- **Private state and recovery.** Test the [ledger](../src/history.blood) with current, missing and invalid copies. Preserve exclusivity, rollback and input freshness. Diagnostic replays must not overwrite live history. Verify a clean launch without optional inputs before testing an update.
- **Checks.** Select the relevant [native entry points](../src/main.blood) and [offline tests](../DEVELOPMENT.md#offline-verification). Examples include `--ascii-check` on a prepared valley, `--motion-check`, `--pan-check`, `--event-check`, `--newyear-check` and regional checks. Use [LA pack tests](../tools/test_pack_la_roads.py), [road tests](../src/laroadtests.blood), [regional tests](../src/laregionalroadtests.blood), [reference probes](../tools/check_la_roads.sh) and the linked scene tests. Test missing and corrupt inputs without weakening registration. Keep diagnostic evidence separate from a normal client recording.
- **Visible outcome.** Record camera coordinates and units, timestamps, before/active/after and quiet states, forward and reverse playback, idle and moving frames, final printable crops, observed motion, costs, coverage losses and open questions. Check full-frame ASCII before publishing only complete-cell public crops. Keep personal artwork, recordings, private packs, accounts and live history out of version control. Preserve a tested rollback.
- **Next city.** Start with real blocks and one observable action. Rotate ordinary neighborhoods, workplaces, transport and landmarks. Recheck dated references, distinguish an inaccessible street from a missed trip and document the next gap. Keep this index and the road checklist current with each new feature, fix or regression.

| Build and host | Feature, place and edition | Source date and coverage | Camera, time and input | Motion and quiet evidence | Frame cost and memory | Decision, gap and next review |
|---|---|---|---|---|---|---|
| Dec 30, 2026 · macOS and headless Linux | [LAX runway 24L](world/DESKTOP.md#watch-a-takeoff), regional edition | LAWA Q4 2025 profile, synthetic departure, no live source required | 33.94795, −118.4228, 1,879 m, UTC ms 1798567266044. Mac menu and Places 24L | Both clocks start at the final six seconds of roll. The shadow separates in daylight. A predawn departure has no direct sun shadow. LAX and Last Vegas view restore the prior time. | The Linux software compositor acknowledged the replay and delivered five checked views. No hardware frame-rate claim. | Survey coverage matters. Recheck the clock after a cold page load, an explicit clock change and a return to the wide airport. Keep private LST1 neighborhood traffic outside this result. |
| Dec 30, 2026 · macOS candidate | [Jet pitch](../src/laxclock.blood) · LAS, LAX and BCN | Modeled swept jets, no feed attitude inferred. [Airbus rotation](https://safetyfirst.airbus.com/a-focus-on-the-takeoff-rotation/) and [flare](https://safetyfirst.airbus.com/a-focus-on-the-landing-flare/) inform the curves | LAX 24L at 1798567272044 and 1798547399086 UTC ms, public 4.3× ground cameras in [the replay test](../tests/la.cjs) | Same at −3 s and lift. Only the jet area changed at +3, +8 and +15 s. LAS 26R at 1798509959000, pan 4275,728, field 128. El Prat shares the model | 261 focused Blood checks across both changes. Pending Linux, browser, BCN frame review and signed release | Verify arrivals and departures at ordinary zoom before promotion |
| Dec 30, 2026 · macOS candidate | [Vegas relief](../src/valleyridge.blood) · both regional paths | Existing measured grid. No extra source resolution. The algorithm applies to the Vegas ridge tiles only | UTC ms 1797364800000 at field 128. Callville 22136,−16342 and Charleston −35040,10912 | Eight daylight perimeter views changed. Same central control at 0,0. Callville repeated exactly after night | Check gallery pairs, motion and frame costs before release | LA and BCN use separate terrain samplers |
| To record | LA performance | Baseline and candidate | Same two-way route | Pending | Pending | Verify next build |
| To record | LA 1× traffic | SR 60 and district evidence | Same weekday, weekend and night | Pending | Pending | Verify next build |
| To record | Vegas reviewed LED fix | Program, mesh and exposure rate | Independent loops and zoom | Pending | Pending | Verify next build |

### Open athletic grounds and turf · 31 December 2026

[UNLV](UNLV.md) registers each playing surface independently of the
stands and roofs. The importer treats stadium perimeters as boundaries
unless a building is tagged. Apply the same rule on future imports.
[Las Vegas turf](TURF.md) uses registered daylight brushes across its
five sheets. Keep Los Angeles materials and phenology local. Use Grand
Park, the Coliseum and Griffith Park to check for unintended changes
in shared rendering. Other venues still need their own measured plans
and dated evidence for any [replay](UNLVGAMES.md).

### Resort shifts and parking

The [Vegas casino shift and parking pass](RESORTPARKING.md) uses local headcounts, commuting weights, surveyed rows and a Pacific clock. LA can reuse the household, paint and appointment logic after a local survey. No Vegas lot geometry or staffing totals are assigned to LA or Barcelona.

### Household keys, duty lights and galley service

| Feature | Las Vegas | Los Angeles and future cities |
| --- | --- | --- |
| [Journey duty](SERVICE-COUNTS.md) | Compare separate supplemental, paired and shoulder ledgers. Keep routine trips dark and verify cue at the shoulder. | Reuse the role and assignment split only with a local schedule. Do not transfer a Nevada call share to LA. |
| [Vehicle keys](CUSTODY.md) | Synthetic Clark household, registered equipment, grants and per-driver distances. Verify outward, parked, return and handback, including reverse seek. | Shared transactions have city keys. A local registry, vehicle authority, transport calendar and measured paths are still needed. |
| [Aft loader](GATE-TURNS.md) | D17 approach, work, withdrawal, E2 dark view | Gate 85 and 69B. Check parked and skipped visits, apron shadows and clearance from other traffic. Repeat the geometry checks per airport. |
| [Clear-road speed](DRIVERHABITS.md) | Desert Inn retimed inside the existing linked crossing clock | Independently measure ground velocities through bends and retain established release times. No Vegas knot table applies. |

### Traffic after existing allocations

| Check | Las Vegas | Los Angeles and future cities |
| --- | --- | --- |
| [Supplemental journeys](VALLEY-DEMAND.md) | Count departures by path and verify downstream poses. Keep access holds and full overlap exclusions separate. | Check local schedules, through allocations and turning movements against local counts before applying any reductions. No Vegas rates transfer. |
| [Urgent trips](SERVICE-COUNTS.md) | Measure active journeys separately from visible light intervals. Test local origin blocks and an independent set of dates. | Obtain local response histories and eligible vehicles. No Vegas substitution. |
| [I-15 inner lanes](INNERPACE.md) | Verify two-way joins, county bookings, all four counters and visible motion. | Require local speed evidence and preserve boundary transfers. |

### Small surfaces at normal zoom

| Check | Las Vegas | Los Angeles and future cities |
| --- | --- | --- |
| [Courtyard pools and paving](DISTRICTS.md#southwest-neighborhoods-and-outdoor-pool-surfaces) | Verify registered four-band cohorts against roof, road, canopy, shade and nighttime receivers. Keep ambiguous basins separate. | Map local swimming-pool outlines, acquire a matching dated infrared survey, recalibrate and check actual glyphs. The Vegas plate cannot populate another city. |
| Moving regional view | Check exact exposure and previous-frame erasure at the native and intermediate zoom steps, including pan reversals. | Check the shared renderer and ground sampling separately from city-specific terrain, sun and live activity. |

### Initial pullback check, 1 January 2027

In paired 2560 × 1664 Linux desktop runs the longest frame gap during the first 350 ms after zoom input fell from 224.6 to 91.3 ms on the Strip by day, 159.9 to 65.8 ms there at night, 208.8 to 80.5 ms at Mandalay and 74.1 to 60.3 ms west of St John. These are individual first-use comparisons. Rapid multi-step input still needs work to sustain 60 fps. Nine Los Angeles control captures matched byte for byte. Keep comparing the first pullback separately from repeat gestures.
