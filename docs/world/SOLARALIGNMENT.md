# Noon shadows and solar eclipses

<a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1712598152900,32776700,-96797000,15600000,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/eclipse-dallas-wide.webp"><img src="../gallery/eclipse-dallas-wide.gif" alt="The Moon’s shadow crosses Mexico and Texas toward the Great Lakes in the ASCII Earth view"></picture></a>

**April 8, 2024.** The camera stays over Dallas at 15,600 km.
Each frame advances the clock two minutes from 17:42:32.9 to
19:42:32.9 UTC. The dark centre is the region of totality. A much
larger area sees a partial eclipse. Click the animation to open the
starting view. The browser holds the selected instant.

## Compare the same local clock

<a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1712515352900,32776700,-96797000,15600000,0"><img src="../gallery/eclipse-dallas-before.webp" alt="The same wide camera over Dallas the previous day at 18:42:32.9 UTC"></a>

April 7 at 18:42:32.9 UTC. This is the same camera as the animation
at its midpoint. For a closer look, compare the same UTC time one day
apart from 7,000 km above Dallas.

| April 7 · ordinary daylight | April 8 · totality |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1712515352900,32776700,-96797000,7000000,0"><img src="../gallery/eclipse-dallas-near-before.webp" alt="Texas and the Gulf Coast in daylight before the eclipse"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1712601752900,32776700,-96797000,7000000,0"><img src="../gallery/eclipse-dallas-near.webp" alt="Totality across north Texas with partial shade beside the Gulf Coast"></a> |

The [playback links](EARTHVIEW.md) require an Earth build that
includes this eclipse table. Earlier releases accept the coordinates
but show ordinary daylight. These are clear-sky simulations. The
underlying land survey is historical and weather layers are off.

## Check the Sun against the clock

At summer solar noon, a one-metre pole on level ground casts roughly
19 cm of shadow at LA City Hall and 22.5 cm on the Las Vegas Strip.
Neither city reaches the tropical overhead Sun. In Honolulu, an upright
object can appear to lose its shadow twice a year.

The [Bishop Museum calendar](https://www.bishopmuseum.org/planetarium/astronomy-resources/lahaina-noon/)
lists Honolulu's 2026 Lāhainā Noon on May 26 at 12:28 pm and July 15
at 12:37 pm Hawaii Standard Time. These are rounded times for a city.
The minimum shadow depends on position within the city and the exact
instant. The following figures use latitude 21.3° N, longitude 157.8583° W.

| 2026 local date and solar transit | Blood elevation | USNO elevation | Shadow per upright metre |
| --- | ---: | ---: | ---: |
| Honolulu · May 26 · 12:28:32 HST | 89.950° | 89.952° | 0.9 mm |
| Honolulu · July 15 · 12:37:29 HST | 89.901° | 89.899° | 1.7 mm |
| LA City Hall · June 21 · 12:54:52 PDT | 79.381° | 79.383° | 18.7 cm |
| LA City Hall · December 21 · 11:51:12 PST | 32.511° | 32.509° | 1.57 m |
| Las Vegas Strip · June 21 · 12:42:35 PDT | 77.321° | 77.323° | 22.5 cm |
| Las Vegas Strip · December 21 · 11:38:55 PST | 30.450° | 30.448° | 1.70 m |

Transit times are rounded to the nearest second. The [US Naval Observatory
API](https://aa.usno.navy.mil/data/api) supplies upper transit to a minute
and [celestial navigation data](https://aa.usno.navy.mil/data/celnav)
at a UTC second. Refine the time by about 240 seconds per degree of
difference between west longitude and the Sun's Greenwich hour angle.
Use the calculated centre altitude Hc and azimuth Zn before applying
observation corrections. LA is at 34.053762, −118.242921 and the
Strip at 36.1142, −115.1728. The numbers use a clear geometric
horizon. The pole lengths are ideal projections, independent of what
fits into one ASCII character.

The [shared solar direction](MOJAVESUN.md) drives the [Earth camera](../../src/earthcamera.blood).
Tests compare the three components of its unit vector with USNO because
near zenith a tiny horizontal change can swing azimuth by several degrees.
Across the six transits and both museum clock minutes the largest vector
separation was under 0.0055°.

## Local eclipse checks

**Eclipse Predictions by Fred Espenak, NASA's GSFC.**

The [element table](../../src/solareclipseelements.blood) covers the
32 [solar eclipses](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html)
from 2017 through 2030. There are twelve partial, ten annular, nine
total and one hybrid event. Outside the table and the six-hour interval
of each fit, the eclipse calculation is inactive. Inside the interval,
each location sees only its own overlap during daylight.

| Place | Date | UTC near maximum | Blood covered area | USNO covered area |
| --- | --- | --- | ---: | ---: |
| Albuquerque | 2023-10-14 | 16:36:54 | 89.59% | 89.7% |
| Las Vegas Strip | 2023-10-14 | 16:26:35 | 81.84% | 81.9% |
| LA City Hall | 2024-04-08 | 18:12:13 | 48.83% | 48.8% |
| Las Vegas Strip | 2024-04-08 | 18:20:06 | 51.24% | 51.3% |
| Dallas | 2024-04-08 | 18:42:33 | 100% | 100% |
| London | 2025-03-29 | 11:03:20 | 30.62% | 30.6% |
| Reykjavík | 2026-08-12 | 17:48:42 | 100% | 100% |
| London | 2026-08-12 | 18:13:16 | 91.35% | 91.4% |
| A Coruña | 2026-08-12 | 18:28:15 | 100% | 100% |

Use the [USNO Solar Eclipse Computer](https://aa.usno.navy.mil/data/SolarEclipses)
at zero metres elevation. The [guarded tests](../../src/solareclipsetests.blood)
record coordinates and UTC milliseconds. Twelve local comparisons at USNO
maximum differed by less than 0.11 percentage points. A separate search
for 24 exterior contacts and eight totality boundaries differed by at
most 4.3 seconds. The USNO and NASA predictions use different time and
lunar models. At the NASA coordinates of greatest eclipse all ten total
or hybrid cases reached full coverage. For ten annular centres the
computed area was within 0.008 percentage points of the squared published
diameter ratio. The twelve partial eclipses each produced a shadow on
a one-degree daylight grid at the published instant.

## How the shadow moves

Each comment in the table is the NASA file stem. For example, see
[October 2023](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2023Oct14Abeselm.html),
[April 2024](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2024Apr08Tbeselm.html)
and [August 2026](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm2001/SE2026Aug12Tbeselm.html).
Read the polynomial coefficients in ascending powers of hours, the
two tangent values, TT reference time and the edition's ΔT. Each
prediction is fixed to that edition for repeatable offline playback.

[Blood](../../src/solareclipse.blood) evaluates the
[Besselian elements](https://eclipse.gsfc.nasa.gov/SEcat5/beselm.html)
at the supplied instant. It treats the UTC replay clock as UT, adds ΔT for
the dynamical polynomials, and subtracts the corresponding sidereal
rotation from the Greenwich hour angle. It projects the observer's
WGS 84 sea-level position into the [local shadow geometry](https://wwwceti.obspm.fr/public/ressources_lu/pages_eclipses-soleil/circonstances-locales_impression.html).
The cone radii give the sum and signed difference of two apparent disk
radii. The intersection area divided by the solar disk area gives
obscuration. A smaller central Moon leaves a bright annulus.

The display gain follows the square root of uncovered area with a
small diffuse floor at totality. This is a visual approximation.
Atmospheric scattering, the uneven lunar limb, solar limb darkening,
local elevation and the observer's skyline can change actual visibility
and brightness. The calculation provides no observing or timing guidance.

```sh
blood test --release --guard -k "Solar alignment" -k "Solar eclipse"
```

## Globe and geographic camera

The eclipse pass runs on the composed ground before the final ASCII
conversion. The regional terrain, cities and clouds share one moving
shadow. A UTC day lookup skips the solver on all ordinary dates. During
an event a conservative angular bound rejects views outside the daylight
shadow. In an affected view the camera projects the same surface
normal as the Earth ray. It samples a four-pixel grid aloft and a
sixteen-pixel grid below 350 km. At steep changes and across the
limb it resolves individual rays. Below about four degrees of solar
elevation the effect fades away with the daylight.

The globe and oblique camera tests cover both sides of the grid change.
At 24 sample views, a separate comparison against every full-resolution
ray on a white surface found a maximum channel difference of two levels
out of 255. The test includes both lenses over Dallas, LA, Las Vegas,
Reykjavík, the night hemisphere and an ordinary day in Honolulu.

## Street and city views

LA and Las Vegas keep the normal solar vector, civil time and lighting
schedule. Their building shadows soften according to the remaining
direct light. With visible solar fraction `v`, the shadow contrast
multiplier is `v / (0.15 + 0.85 v)`. The assumed 15% diffuse share is
an artistic estimate. The usual cloud response still applies. The
eclipse changes brightness without advancing the clock to evening.

The standalone LA camera applies the same field as the geographic
camera to a fresh copy of the ground. The standalone Vegas renderer
retains a clean ASCII frame for sparse updates. During a local eclipse
it keeps one additional 16.25 MiB display buffer and shades only
changed tiles. Each tile covers 32 by 17 whole characters. Restoring
the clean frame before every draw prevents an unmoving scene from
getting darker over time. The geographic camera receives the original
city colours and applies the eclipse once after combining its layers.

The [city tests](../../src/solareclipsecitytests.blood) exercise a
held clock, a foreground change in the last glyph, a rewind and an
unaffected daylight view. Comparing the Vegas tile gains against
individual rays at five zoom widths from 32 to 3309 showed at most
one channel level of difference on white at the local maxima in
October 2023 and April 2024. At Reykjavík totality in August 2026,
both US cities retained their full normal daylight.

For a direct visual comparison, use the same camera on consecutive
days. Each pair below places the eclipse on the second day.

| View | Latitude | Longitude | Height in metres | Earlier UTC ms | Eclipse UTC ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dallas | 32.7767 | −96.797 | 1200000 | 1712515352900 | 1712601752900 |
| Las Vegas Strip | 36.1142 | −115.1728 | 3007 | 1697214395300 | 1697300795300 |
| LA City Hall | 34.053762 | −118.242921 | 3007 | 1712513533200 | 1712599933200 |


## Rebuild the comparison

Use [the pinned EAR1 survey](README.md#rebuild-the-coarse-global-survey)
in a directory outside the checkout. Its base colours come from NASA
Blue Marble Next Generation, the night survey from NASA Black Marble,
and the elevation from GMT Earth Relief and [SRTM15+](https://doi.org/10.1029/2019EA000658).
The [NASA eclipse tables](#local-eclipse-checks) supply the shadow.
These are rendered ASCII frames, with no recordings or added graphics.

With Blood and FFmpeg available, run from the checkout root.

```sh
tools/gallery.sh render --eclipse ../earth-data ../eclipse-review
tools/gallery.sh check --eclipse
```

The first command checks the SHA-256 digest of `earth.bin`, builds
one headless renderer and writes a new review directory. It uses the
same [ground pass](../../src/earthatlas.blood) and [printable font](../../src/font.blood)
as the Earth page. The [camera list](../../tools/eclipse-shots.txt)
selects 128 × 74 whole characters starting at column 192 and row 82.
The animation runs at ten frames per second. Its WebP poster uses frame
30, counting from zero. The second command checks the committed crops.
Both commands decode every output frame and reject non-ASCII cells.
Run `tools/gallery.sh check` for the entire archive.
