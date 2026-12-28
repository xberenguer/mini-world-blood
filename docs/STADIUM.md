# Allegiant Stadium exterior

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798387200000,1200,1664"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium.gif?v=vegas1" alt="Allegiant Stadium casts a moving shadow across its surrounding pavement." width="640"></picture></a>

[Follow the stadium shadow](https://xberenguer.github.io/mini-world-blood/#view=1798387200000,1200,1664) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/sun-stadium-view.webp?v=vegas1) · Five minutes pass between frames. Use the roof edge to track the sun.

Try the South Strip camera at (1360, 1060). `--event-check` holds that view through arrivals, kickoff, departure and closing. Compare `stadium-concert.ppm` with `stadium-quiet.ppm` for the same evening hour on consecutive dates. The upper strip reflects down the dark glass. A few windows warm as the gates open. The field lights are visible through the membrane.

## Roof and footprint

[The survey model](../src/stadiumprofile.blood) uses the [map projection](../src/mapdata.blood) and the same scale as [Luxor](LANDMARKS.md). I compared the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) with the [USGS 3DEP](https://registry.opendata.aws/usgs-lidar/) point cloud `NV_ClarkCo_2_B22`. [Survey flights](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=1) ran July 8 to August 1, 2022. The [outer shell](https://www.openstreetmap.org/way/691478555) and [opening](https://www.openstreetmap.org/way/1249542290) are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).

| Measurement | Map fit | Independent height survey | Value used |
| --- | --- | --- | --- |
| Long axis east of north | 25.1° shell, 25.2° opening | 25.2° cushion direction | 25.2° |
| Opening along short and long axes | 170.8 × 213.4 m | about 171 × 214 m | 171.2 × 214 m |
| Outer roof along those axes | 247.8 × 294.5 m | about 251 × 298 m | 250.8 × 297.4 m, clipped to the map |
| Height over nearby classified ground | — | 61.4 m crown, roughly 47–54 m around the rim | fitted crown and varying lip |

With local coordinates `u` across and `v` along the field, the central surface fits `61.38 − 0.000562 u² − 0.000746 v²` metres. Two corrections along each camera ray account for the fall from the crown at (1266.054, 1182.16). Fits to the residual height ripple give a 4.67 m pitch. Two transverse lows lie near `v = ±38.5 m`. The three banks and rotated orientation are also visible in the [USDA aerial survey](https://naip-usdaonline.hub.arcgis.com/) tile 3611563NE from May 16, 2024. Reflective glass and the narrow ends produce sparse returns. The fitted dimensions are approximate.

The [stadium authority](https://www.lvstadiumauthority.com/docs/2020/09/17/6d-Allegiant%20Stadium%20by%20the%20Numbers.pdf#page=1) lists 107 ETFE panels averaging 15 ft wide and 9.5 acres of membrane. The exposed ellipse covers about 7.1 acres, consistent with the [builder’s seven-acre opening](https://www.mccarthy.com/projects/allegiant-stadium). The [architect](https://www.hntb.com/designer/welcome-home/) describes inflated, three-layer cushions over the [supporting cable net](https://www.freyssinet.com/case-study/vegas-allegiant-cable-roof-stadium/). The render follows visible seams. The pitch and ellipse determine the cropped end strips, so individual seams near the rim are approximate.

## Sun and pavement

The [ground shadow](../src/stadiumcast.blood) on the registered district map uses the same local axes as the visible roof. The source footprint carries a single 69 m height. At load time, the renderer checks both the survey and the complete height and receiver window. It replaces that uniform height only inside the stadium footprint. The central membrane follows the fitted curvature above. The rim varies from 46.6 to 53.6 m. The band between them uses linear interpolation along each radius. This band is an estimate.

Each horizon cell spans two map samples per axis. Heights round to the nearest 1/0.55 m. Mixed edge cells keep the footprint from the map. A roof change, different source survey or changed receiver mask retains the original heights. The display reads the prepared values with the regular city solar sweep. No change is made to the files on disk or the night lighting.

## Visible surfaces and light

The camera sees the southwest side. [Enclos](https://enclos.com/news/las-vegas-nfl-stadium-from-the-ground-up/) describes a 12° outward cant, louvers and metal ribbons. The base is inset by about 11 m. The bright bands approach each other on the west side. At the south end a dark recess spans about 73 m, based on the [reported field tray opening](https://www.reviewjournal.com/business/stadium/challenge-for-las-vegas-raiders-stadium-is-moving-grass-field-inside-1568670/). Its lip stays inside the footprint. The field tray and exterior shadows on the surrounding pavement retain the terrain bake.

The [north concourse doors](https://www.lvstadiumauthority.com/docs/2020/09/17/6d-Allegiant%20Stadium%20by%20the%20Numbers.pdf#page=2), the [torch beside them](https://www.allegiantstadium.com/news/detail/allegiant-stadium-operated-by-asm-global-home-of-the-las-vegas-raiders-redefines-corporate-and-private-events-in-las-vegas) and the east media wall face away or sit behind the roof. They remain hidden. The two roof names use [the city's own glyphs](../src/stadiumlettering.blood) on concentric arcs, sampled four times per pixel. The [installed white lighting](https://genledbrands.com/agilight/news-article/agilight-illuminates-raiders-new-stadium/) informed the cool trim palette.

The [shell](../src/landmarkstadium.blood) uses the [existing Las Vegas solar vector](../src/time.blood) for directional roof and wall shading. The daylight term fades at low elevation. The [stadium calendar](LANDMARKS.md#stadium-calendar) controls gate and field light. The event wash is diffuse because the [membrane filters light](https://www.hueck-folien.com/en/design/arctens/allegiant-stadium). The ribbon bends, mullion spacing, glints, recess lights and event colors are illustrative. They do not report live venue activity.

[Fine strokes](../src/stadiumdetail.blood) use the same inset as the source pass. Their geometry is cached in memory on the first visible frame. Each redraw samples the current exposure and gate intensity, blends only visible strokes and invalidates each affected glyph once. The [projection hook](../src/farview.blood) runs before the names, road details and aircraft. No artwork, survey files, new map bake or network connection are needed by this layer.

## Verification

Run `blood test --release` for the [survey, lighting and scalar damage tests](../src/stadiumdetailtests.blood), [four-point name coverage](../src/stadiumlettering.blood), [registration and clipping](../src/landmarktests.blood) and [independent full projection](../src/farviewtests.blood). The equal-exposure test visits a quiet morning, afternoon and morning again. Omitting the solar direction from the cache key would retain the wrong shading.

I compared release builds on macOS with Blood 0.0.22, the same private map data, no network and an empty transit timetable. The baseline was `e5fa7f7`. In separate directories run `--south-check`, `--event-check`, `--north-check` and `--newyear-check` for each build. Of 41 PPM pairs, 26 were byte-identical. The other 15 comprised the six stadium views, three other event views and six south views. No differences occurred outside the character cells covering the original stadium mask.

| Frame | Pan | Changed cells | Baseline SHA-256 prefix | Updated prefix |
| --- | --- | ---: | --- | --- |
| south-noon | 1240, 920 | 909 | `8038006b3e64` | `c69604306b80` |
| south-sunset | 1240, 920 | 910 | `b7821b8c570d` | `dad5d28bb27e` |
| south-night | 1240, 920 | 909 | `fd7d918b6a37` | `244f35a9be93` |
| stadium-kickoff | 1360, 1060 | 908 | `ff32d1516068` | `811f5dcae217` |
| stadium-concert | 1360, 1060 | 909 | `19299754b464` | `a4a1e2de2a3f` |
| stadium-quiet | 1360, 1060 | 909 | `633975ab3bd6` | `ad52d0efb729` |

To check the boundary independently, take the inclusive rows from `stadium_bounds(x)` for each `x` from 1218 through 1313. At these even camera offsets each source point maps to the four display pixels starting at `(2x − pan.x, 2y − pan.y)`. Group them by integer column `pixel_x / 5` and row `(pixel_y + 1) / 7`. The original 7,529 source samples cover 30,116 map half-samples. A separate local topmost-way check found 18,210 on the shell and 11,906 on the opening, with no visible roads under any stroke. The map inputs and proof images remain private.

A separate replay compared 624 complete warm frames to forced redraws at 24 poses, including clipped starts, reversals, all four pan parities and off-site views. A further 630 frames matched during accelerated time and release in both directions. These counts describe a local validation run. The committed tests use synthetic buffers so they can run without maps.

The release suite passed 650 native tests. The portable check passed 629 tests and two 56-frame window replays. Pattern and City 1 input both retained their show and New Year proof hashes. For a future survey, check the occlusion mask first, then revisit the ribbon turns and glazing against updated measurements. A camera facing the north end would need a separate model for the operable doors.

## Drawing cost

The detail cache stores 16,922 nonempty strokes in scanline order for these dimensions. Compact row offsets let partial views skip hidden rows and stop after the last visible column. A full view can reuse the relative glyph mask when translated by whole characters. All colors still come from the current time and the pixels currently under the stroke.

I timed the fine pass alone in one release binary against `2dc279c`, alternating both implementations in 18 pairs of 400 draws per camera case. Each draw varied exposure. On this shared Mac the median cost fell from 234 to 113 µs at a fixed camera and from 219 to 115 µs while panning. The two clipped cases fell from 80 to 69 µs and from 52 to 32 µs. These are local timings for the detail layer only.

All 41 offline images remained identical to `2dc279c`. A separate 385-view comparison exercised all 35 offsets within a character, whole-character translations, edge clipping and re-entry. It matched pixels, keys, sparse rows and upload masks exactly.
