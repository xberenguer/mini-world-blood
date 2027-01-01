# New Year’s Eve 2026–27

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/plaza.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/plaza.gif?v=vegas1" alt="A streak rises above the Plaza and spreads into a burst over downtown." width="500"></picture></a>

[Open the New Year replay](https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/plaza-view.webp?v=vegas1) · Follow the launch above the roof just after midnight.

The two scheduled shows start on **January 1, 2027 at 00:00 Pacific** (08:00 UTC). The dial replays the preceding 24 hours. Use the fixed-time checks below to inspect the scene outside that interval. From the Strip centre, move east for MGM Grand. A little north of the original map, `north_pan(-730,-1420)` frames the three northern launches. Downtown, `north_pan(-1540,-3212)` includes the Plaza and Fremont canopy. The northern sites require [the registered map](NORTH.md). The original central view works without a map cache.

## What was announced

The [LVCVA announcement of December 17, 2026](https://press.lvcva.com/news-releases/countdown-to-2027-las-vegas-delivers-skyline-fireworks-and-star-studded-stages-this-new-years-eve/s/7b810432-c3b2-41dd-8f7c-ef05846533ad) lists nine Strip resorts for a midnight launch. The [December 21 guide](https://www.visitlasvegas.com/experience/post/cue-the-fireworks/) specifies eight minutes, blue and silver colours and several ring effects. The original scene already includes Treasure Island, The Venetian, Caesars Palace, Planet Hollywood and ARIA. This extension adds the other four.

The [Plaza’s 2027 celebration page](https://www.plazahotelcasino.com/entertainment/new-years-eve/) confirms a separate midnight launch downtown. The [December 31 Las Vegas Sun report](https://lasvegassun.com/news/2026/dec/31/what-to-expect-on-the-strip-and-downtown-for-las-v/) gives **eight minutes and more than 1,100 shells**. Both displays last until 00:08 Pacific. In the simulation 120 leading bursts and 1,043 smaller launches give the Plaza its own rhythm, with warm trails against the streetlights. Between the larger rings on the Strip, smaller blue and silver stars follow overlapping arcs. Launch order, palette variations, firing times, heights and counts are interpretations. There is no live firing feed.

### Before midnight

A local observation placed scattered fireworks over the Strip and downtown about 10–15 minutes before midnight. The replay starts small isolated bursts at 23:45 Pacific on December 31, 2026. Their approximate sky positions and cadence do not identify individual rooftops or ground launch sites. Early light ends before the synchronized shows. The same time and world position drive each arc at normal and wide zoom. Earlier and later years stay unchanged. No repeat rooftop show has been confirmed after 00:08.


All five additions use the selected instant, beginning at Unix millisecond `1798790400000`. They never repeat on another day or in another year. The Strip stops at 00:08:00 PST. Lift paths, effects, smoke, timing within each eight-second phrase, and final colours are illustrative. The simulation has no live firing data or cancellation feed.

## Rooftop placement

Project the building footprints through `strip_xy`, then subtract 0.275 source samples from y per metre above ground. The following points are visible screen anchors inside the projected roofs. The actual launch hardware locations are unknown. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/), Nevada extract dated December 26, 2026 at 21:21:21 UTC.

| Building | Approximate model height | World sample (x, y) | Inside edge by |
| --- | ---: | ---: | ---: |
| [MGM Grand](https://www.openstreetmap.org/way/115093734) | 89 m | 1268, 687 | 5.26 samples |
| [Resorts World](https://www.openstreetmap.org/way/316303708) | 205 m | 384, −103 | 1.62 |
| [Fontainebleau](https://www.openstreetmap.org/way/134068318) | 224 m | 466, −285 | 4.64 |
| [STRAT](https://www.openstreetmap.org/way/135457469) | 280 m pod cap, clear of mast | 279, −573 | 5.47 |
| [Plaza north wing](https://www.openstreetmap.org/way/34000107) | 56.5 m | −236, −1186 | 2.77 |

The northern positions were checked against the visible owner at all four map subsamples. The [Plaza model](FREMONT-HOTELS.md) resolves the upper wing inside the [larger hotel footprint](https://www.openstreetmap.org/way/33967431). Its registration flag must be present. At each other northern roof the two exposures in a 3 × 3 patch must match the reference bake. A different roof loses only its own launch. Recheck any changed surface before updating its stamp. MGM Grand uses the registered Strip coordinates and continues across the packed east margin when available.

## Watching from the Plaza

The [City’s December notice](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/43379b1) sets the Fremont closures from 17:00 on December 31 until 04:00 on January 1. It specifies a portion of the east lane on Main. The [ticketed Fremont event](https://fremontstreetexperience.com/countdown-under-the-canopy/) opens at 19:00. Its existing [canopy spectators](NORTHWALK.md) are separate from the people who stop for fireworks near the Plaza.

Two pairs use the west [Main Street footway](https://www.openstreetmap.org/way/1433849879). They start arriving from the north about three minutes before midnight, watch the Plaza show, then continue south in stages. The first pair leaves soon after the modelled finale. The second lingers about a minute. All four symbols clear the path by 00:09:34 PST. These are illustrative passersby, with expanded spacing for legibility. The timing, group sizes and 1.24 m/s walking pace are estimates. They stay on the sidewalk. The Plaza also describes a Main Street viewing area closed to vehicles during its show. It gives no separate start or end time for traffic control.

Follow stations 25 through 61 m from the northern end of the mapped way, 0.20 m toward the buildings from the centre of the footway. At 2.5 cm steps, all 1,441 sampled positions fell on paving or curb. Each full four-by-five-dot pedestrian symbol cleared all elevated surfaces and the path stayed at least 6.9 m from the nearest mapped vehicle centreline. A sweep of 204,120 Main Street lane positions across normal and diverted traffic, four camera alignments and six vehicle types kept every body clear of the entire pedestrian symbol. The nearest simulated northbound lane centre was 18.9 m away. Southbound headlights can illuminate the sidewalk. If the Plaza fails map registration, the group stays hidden.

## Inspect the scene offline

Run `./projector --newyear-check` in a private working directory with registered `strip.png`, `margins.png`, `south.bin` and [`north.bin`](NORTH.md). The command uses the window renderer with a blank room history, empty timetable and no live observations. It opens no window and overwrites the six PPMs below at native scale. The first four share the same camera and crop to make the downtown approaches easy to compare.

| Output | Pacific time | Pixels | View |
| --- | --- | ---: | --- |
| `newyear-before.ppm` | Dec 31, 2026 at 12:00 | 896 × 630 | Downtown before the restrictions |
| `newyear-closed.ppm` | Dec 31 at 22:00 | 896 × 630 | Downtown during the announced restrictions |
| `newyear-plaza.ppm` | Jan 1, 2027 at 00:00:02.380 | 896 × 630 | Plaza and Fremont canopy |
| `newyear-reopened.ppm` | Jan 1 at 12:00 | 896 × 630 | Downtown after reopening |
| `newyear-north.ppm` | Jan 1 at 00:00:02.380 | 720 × 1368 | Three northern Strip rooftops |
| `newyear-mgm.ppm` | Jan 1 at 00:07:57.600 | 400 × 490 | MGM Grand across the east margin |

The closure labels refer to announced time windows. Vehicle movements are simulated. Missing maps or an unrecognised northern roof stop this check before writing the previews. The independent central `--nye-proof` still works without the extensions.

## Replay and comparison

The motion is stateless. Each frame reconstructs the current and previous phrases, so seeking, reversing, pausing or releasing the time dial cannot replay missed bursts. An accelerated street phase has no effect on launch timing. Northern lights mark touched groups of 20 source samples for sparse restores and projection. A private native run checked 256 full redraws against warm frames at 32 cameras, including clips, all four half-step combinations, centre, east seam and both end times. Another 279 warm redraws at nine downtown cameras matched with the sidewalk group present. Comparing 120 crops before and after the group was added, at most 79 dots changed and the symbols remained clear of all elevated surfaces. A further 630 full frames matched during forward and reverse holds and release across midnight and the end of each display.

The fireworks update changed the two `--nye-proof` checks at 00:07:57.600 PST. The only added light in this view comes from MGM Grand. Run `python3 tools/vegas_check.py` with Blood 0.0.22, optionally adding `--rgb` and the private registered input described in [DEVELOPMENT.md](../DEVELOPMENT.md). Compare to commit `efeb262` in a separate clean checkout.

| Input | Original SHA-256 | Updated SHA-256 |
| --- | --- | --- |
| Generated pattern | `418fbc0ea21fca84f51aba755ac478c30e9d6544f14b41f916e8b226e73c741a` | `9b6d28b80d797bc1b75b20f82d972e70a9b8e5e47e630fc3865170c25ab384a1` |
| Registered city | `d7a3b571ce36b7eaf294eb0a214dca1a210b2897ef8f24278cacbdcb168d864b` | `92397bb00b535992aab038a9eddb42a434fd926cd75a3d5138a4c0e39265b86a` |

To isolate the changes, compare the 1280 × 832 frames just before `proof_at`. Draw `newyear_mgm` separately into zeros. The updated frame must equal the old frame plus that isolated light, saturating each RGB channel at 255. For each changed source sample (x, y), its four output dots have coordinates (2x + dx, 2y + dy) for dx and dy in {0, 1}. Divide the dot x by five and the dot y plus one by seven, rounding down, to obtain all affected glyph cells. Compare the two final PPMs outside this union too.

| Input | Changed samples | Reachable cells | Changed cells | Changed dots | Dots changed outside reachable cells |
| --- | ---: | ---: | ---: | ---: | ---: |
| Generated pattern | 1,825 | 230 | 217 | 7,473 | 0 |
| Registered city | 1,821 | 230 | 213 | 7,455 | 0 |

Both source differences fit x 1242–1279 and y 604–661. The independent margin test adds 813 lit samples on the east side and zero on the west. Both `--show-proof` frames are byte-identical to the originals. Keep all proof inputs and images private.

The native macOS release suite passed 595 tests with two Linux-only skips. All 35 PPMs from `--event-check`, `--north-check` and `--south-check` matched the clean baseline. The portable run passed 574 tests, both 56-frame motion runs and all four image checks. On this Mac, 5,000 isolated draws per camera averaged about 0.07 ms for MGM, 0.05 ms for the Plaza and 0.15 ms with all three northern Strip sites visible. The latter averaged 0.31 ms during the last four phrases. These times exclude the rest of the scene and projection.

The updated release with the shared Linux GL layer at `8701e23` passed 618 macOS, 615 ARM64 Linux and 597 portable tests. The two hosts independently built identical map caches and matched all 43 fixed images including these six previews. Comparing with the newer central lighting at `08da970` left the ordinary show untouched on both inputs. The New Year changes stayed within x 2480–2559 and y 1210–1328 on the final 2560 × 1664 raster.

## Next checks

Check the modeled cadence against timed recordings when available and recheck rooftop visibility after a new survey. Keep any future year’s dates and participating venues separate.


### I-15 traffic in the same frame

The later freeway update places a charter coach in the upper left of the New Year frame. Only four cells on the registered map and five on the test pattern changed, all within pixel columns 50–59 and rows 125–145. Restoring the previous body for just reservation 135885 reproduced both earlier frames byte for byte. The MGM display and both `--show-proof` frames are unchanged. The current `--nye-proof` references in [the offline check](../tools/vegas_check.py) are as follows.

| Input | SHA-256 with the coach |
| --- | --- |
| Generated pattern | `1f2761c60110e5e621e7358a2bc0e575655546ef0eddaa65c3dc21f677f787fd` |
| Registered city | `8ca03f651cba6ce386dcbc916333ead0ddbf3771c9a0e41cdbbec932e1177d4e` |
