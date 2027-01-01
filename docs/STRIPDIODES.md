# Seven illustrated Strip displays

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437601100,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bepis-view.webp?v=two-expressions-1" alt="The illuminated signs along the illustrated Strip at night"></a>

Use this night view to find the signs between Horseshoe and ARIA. The offsets below show when to watch each design.

Reviewed 31 December 2026 in Las Vegas. These are **original imagined spots** made for a handful of ASCII cells. The signs, businesses and venues have local evidence. The designs, timing, palettes, pairings and placement of the spots are creative choices. No advertiser supplied this rotation. It has no live feed, recorded campaign, performer, character, audio or scheduled event.

## Review at native scale

Use the illustrated Strip at pan (0, 0), full 2560 × 1664 output. Coordinates below are inclusive and start at zero. Source positions refer to the 1280 × 832 illustration. The cell bounds include partial coverage. For a whole-cell crop, start at pixel (5 × column, 7 × row − 1).

Set the motion clock to **1798437600000 ms** (27 December 2026, 10 PM Pacific). Each row gives three offsets in milliseconds from that clock, in the order of the artwork described. Let each sample play for two seconds. A 46-second continuous hold covers every rotation.

| Face | Source bounds x / y | Samples | ASCII columns / rows | Three original spots | Offsets in ms |
| --- | --- | ---: | --- | --- | --- |
| Horseshoe, Flamingo | 830–835 / 491–501 | 54 | 332–334 / 140–143 | Horseshoe silver U and coral glint, Ole Red gold strum, World Series of Poker diamond on felt | 1850, 16850, 31850 |
| PH / Miracle Mile curve | 943–963 / 583–598 | 79 | 377–385 / 166–171 | PH orbit, Miracle Mile turquoise and lime folds, PH Live crossing lights | 30200, 3800, 17000 |
| PH roadside pylon | 965–968 / 591–598 | 24 | 386–387 / 169–171 | Compact orbital tilt, Miracle Mile folds, PH Live amber meters | 21700, 33300, 10100 |
| Smaller frontage | 973–982 / 604–608 | 40 | 389–393 / 172–174 | PH orbit, Miracle Mile rain and pool, PH Live crossing lights | 11625, 24125, 36625 |
| Harmon Corner | 994–1021 / 613–620 | 132 | 397–408 / 175–177 | Sugar Factory candy twists, Rainforest Cafe canopy and water, Taco Bell Cantina swinging bell | 26300, 41100, 11500 |
| ARIA | 982–986 / 627–642 | 65 | 392–394 / 179–183 | ARIA silver folds, The Shops at Crystals facets, Sky Suites rising horizon | 22525, 37025, 8025 |
| Cosmopolitan | 956–958 / 616–621 | 15 | 382–383 / 176–177 | Cosmopolitan pearl crescent, The Chandelier falling beads, Marquee light fans | 200, 11000, 21800 |

The seven traces occupy 409 samples. Six top samples **within** the Horseshoe silhouette remain warm white at fixed exposure. Its other 48 change. The other headers, legs, gaps, pool, vegetation, bridge and ledges keep their existing treatment. Only broad colour and motion can be expected on the four cells touching Cosmopolitan or the five touching the PH pylon. Lettering and exact logo recognition exceed this resolution.

## Evidence and exclusions

- The supplied daytime views distinguish the PH roadside pylon from the screen above the Harmon tenants and show green, blue and coral against the adjacent dark frontage. The separate Horseshoe view gives a pale cap over a charcoal, silver and coral face. Capture dates are unconfirmed. No source images are included.
- [Daktronics, 25 March 2019](https://www.daktronics.com/news/caesars-entertainment-partners-with-vision-sign-and-daktronics-for-multiple-las-vegas-marquee-renovations) separates the PH pylon from its smaller building-mounted barrel display. [SNA’s installation report](https://snadisplays.com/news/miracle-mile-shops-in-las-vegas-modernized-with-high-end-video-technology/) and [8 October 2024 interview](https://snadisplays.com/blog/watch-interview-case-study-of-miracle-mile-shops/) distinguish two frontage screens and a separate blade on Harmon Avenue. The large wall has a tight turn. The existing illustrated entrances approximate these fronts. No extra barrel or blade has a separately verified opening here. [Caesars](https://newsroom.caesars.com/Property-Fact-Sheets/Planet-Hollywood-Resort--Casino/default.aspx) identifies PH Live and the surrounding shops.
- [Horseshoe operator photographs](https://brandedcities.com/wp-assets/photosheets/lv/lv_horseshoe_ps.pdf) and [February 2026 layout](https://brandedcities.com/wp-assets/specsheets/lv/lv_horseshoe_spec.pdf) show three orientations. Only one appears here. [Ole Red](https://olered.com/lasvegas/the-rooftop/) and [the 2026 WSOP venue listing](https://www.wsop.com/tournaments/2026-57th-annual-world-series-of-poker/) inform the concepts. A tournament motif carries no event date.
- [YESCO’s Harmon retrofit](https://www.yesco.com/yesco-completes-retrofit-of-iconic-harmon-corner-led-wall-on-las-vegas-strip-as-part-of-building-renovation/) and [February 2026 operator template](https://brandedcities.com/wp-assets/specsheets/lv/lv_harmon_spec.pdf) establish the 306 × 60 ft wall and left curve. [Harmon Corner](https://www.harmoncorner.com/) identifies the three tenants. The small turn is dimmer and follows the existing stepped edge. Leave Elara’s glass alone.
- [ARIA photographs and location](https://www.brandedcities.com/wp-assets/photosheets/lv/lv_aria_ps.pdf), [February 2026 layout](https://brandedcities.com/wp-assets/specsheets/lv/lv_aria_spec.pdf) and [Sky Suites](https://aria.mgmresorts.com/en/hotel/sky-suites-one-bedroom-penthouse-panoramic.html) inform the tall face by Crystals. The separate [63LV installation](https://brandedcities.com/markets/lasvegas/) needs its own registration.
- The [Cosmopolitan unveiling](https://lasvegassun.com/news/2010/aug/03/cosmopolitan-resort-casino-unveils-strip-marquee/) identifies the bridge-side marquee. Keep its one narrow visible face distinct from [the roof and lobby art](https://cosmopolitanlasvegas.mgmresorts.com/en/amenities/digital-art.html). [The Chandelier](https://cosmopolitanlasvegas.mgmresorts.com/en/nightlife/the-chandelier.html) and [Marquee](https://cosmopolitanlasvegas.mgmresorts.com/en/nightlife/marquee-night-club.html) inform its other two spots.

## Integration and verification

[The controller](../src/stripdiodes.blood) takes the current composited plate and motion phase in milliseconds. In the active sign stage, call `strip_diodes(mut out,phase,t)` once after `observed_center` and `observed_south` and before weather and glyph conversion. The shared `panel_services` path already passes each side of a time transition its own phase. Keep the static `neutral_lamps` call to `observed_south` free of animated content. Keep paired source views, real media playback, older comparison effects, north signs, Harrah’s, Paris and the Bellagio water treatment separate.

Each face uses a local offset and a different 10.8–15 second slot. The previous spot continues moving through a 1.4 second dissolve. The clock reduces before the offset, so rewinding through zero and seeking across a loop need no playback state. All lighting is blended over the existing backlight inside the mask. There is no added glow or reflected light outside it.

[Guarded tests](../src/stripdiodestests.blood) cover independent row runs, the small two-sample notch in the curve, signed time, motion within each spot, changes between spots, wrap boundaries, the cap and printable projection. Run `blood test --release --guard -k 'Strip diodes'` in the integration build. Use the prepared projector’s ASCII check, then compare day, dusk and night, still and moving, both directions of a time jump, half-sample pans and a wider view. Confirm that the same phase reaches the alternate live path and that changes remain inside cells touching the signs.

The private Python check translated the controller and existing column masks and compared all 409 positions. Over 46 seconds at 17 ms intervals, all 2,706 samples of the clock retained exactly that footprint and the same six cap values at fixed exposure. The largest change in one colour channel between adjacent samples was 15 of 255. All 21 replay offsets selected the intended spot a quarter of the way through its slot. A source check found one controller call in the shared live stage and none in the static bake.

The synthetic dusk pair at phase 0 and 12000 ms changed 89 of 91 intersected cells. All 21 placements showed colour movement at three exposure settings in the character model. Only the daylight plate came from the installation. Dusk and night used a synthetic background and the existing panel backlight formula. Compiled playback, performance and final device captures remain integration checks.

These masks are specific to this Las Vegas illustration. Other cities can reuse the clock and dissolve after a separate local survey. No LA screen location is inferred.

## Additional outward faces

[Strip boards](../src/stripboards.blood) covers the roadside Resorts World face, SAHARA, [Fontainebleau](https://www.yaham.com/the-iconic-led-signage-at-fontainebleau-las-vegas.html), MGM Grand, [Park MGM](https://yahamled.com/park-mgm-pylon-las-vegas/), New York-New York, LINQ Promenade, [Elara](https://snadisplays.com/projects/elara-hilton-las-vegas/) and Forum Shops. Use the visible portion only, preserving the structure and unmoving crown. The northern masks verify their source artwork before drawing. The three moving programs per site use original ASCII motion and site colors. They are artistic studies of each venue, independent of its real-time ad schedule. No user photos or video frames are in the controller.

The placement review used Clark County lidar and the display dimensions and photos where available. Shield the Sphere and existing animated signs from these additions. Compare identical timestamps with just the new signs enabled and disabled. In the near-view review, all nine changed visible pixels in 154 of 154 frames each in daylight and darkness. Test at a wider zoom as well and check transitions on both sides of the northern boundary. The smallest faces can merge with adjacent glyphs. Recheck after any site, camera or artwork change.
