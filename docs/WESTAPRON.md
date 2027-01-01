# Harry Reid west apron

<a href="gallery/readme-bay.webp"><img src="gallery/readme-bay.webp" alt="The west apron at Harry Reid International Airport beyond the south Strip"></a>

Look near the upper edge, right of center, for the Koval Lane apron. Use the July replay for the rotor motion.

At the Koval Lane end of the Atlantic-side apron, one parked helicopter
runs its rotor down over a painted circle. Look for a small change in the
ink and the moving shadow. Both skids stay in place. The helicopter and
its timing are an **offline illustration**. No flight, operator, current
occupancy or actual engine run is inferred from an aerial photograph.

## Where to look

Use the offline model at scale 128. Set the camera to `(2010,588)` and start at
`1782925751486` ms (July 1, 2026, 10:09:11.486 am Pacific). The hub is near
the middle of the view, at the `o` covering x 1275–1279 and y 825–831.
Look for a change in the eight ink pixels. Count frames from zero at
20 fps. The rotor stops at +7,000 ms, frame 140.

| Review | Frames | Offsets from the start | What to check |
| --- | --- | --- | --- |
| Raw samples | 37 and 74 | +1,850 and +3,700 ms | Ink changes by up to 17 levels, with the same outline. |
| Encoded playback | 15 and 44 | +750 and +2,200 ms | A 20-level peak on the hub in the reviewed clip. |
| Native regression | 4 and 15 | +200 and +750 ms | Expect more than 10 and less than 35 levels in the red channel at (1276,827). |
| Stop | 140 and 147 | +7,000 and +7,350 ms | Check for identical hub pixels. |

The five raw samples at frames 0, 37, 74, 111 and 147 had a peak range
of 10 before tuning and 17 afterwards. In the 25 by 21 area centered
on the hub, 43 pixels changed by more than two levels in both runs.
Eight now exceed ten, up from zero. The decoded hub retained its `o`
mask through all 148 frames. These values describe one clear-sky capture.
Compression can shift the extrema.

For two adjacent moving cells try `(2008,586)` at +150 and +1,450 ms.
Check an odd pan at `(2011,589)` at +4,600 and +5,300 ms, then the held
eastern camera `(2761,585)` at +250 and +5,300 ms. For December 26 try
`1798310790638` ms at the original pan and compare +50 and +400 ms.
These alternate offsets come from a calculation with the shared font
and slab material. The winter fade still needs an integrated replay.

## Position and evidence

* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  raster 126219, `m_3611563_ne_11_060_20240516`, May 16, 2024, 0.60 m
  sampling. Five occupied rings form a diagonal row. Fitting the bright
  annulus on the second from the south gives a diameter of about 15.2 m
  and a center near 665516.3 E, 3996207.7 N in UTM zone 11N. The working
  pin is 36.09641847, −115.16139028, or (1643.84, 707.94) in the city.
  Extra digits preserve the projection. Allow roughly a metre in the fit.
  The airframe axis points approximately 295° true, with the mast about
  1.5 m forward of center. The three pale ends fit a parked bearing near
  74° true modulo 120°. The muted red cabin follows the aerial. The small
  ochre tail follows the city's model convention.
* [Harry Reid's aviation office](https://www.harryreidairport.com/business/airport-operations/aviation/aviation-affairs-overview)
  lists Atlantic Aviation at LAS. [Papillon's Koval terminal](https://www.papillon.com/location/las-vegas/)
  and [its fleet description](https://www.papillon.com/about-papillon/our-aircraft-fleet/h130-airbus-ecostar/)
  support a three-blade tour helicopter as a local example. They do not
  assign this circle to a company.
* The [Airbus H130 drawing](https://www.airbus.com/sites/default/files/2025-01/master-ground-rescue-booklet-h130.pdf#page=4)
  gives a 10.68 m fuselage, 10.69 m main rotor diameter and 3.34 m rotor
  height. The [ASCENT flight study, p. 5](https://ascent.aero/documents/2019/07/ascent-project-038-2018-annual-report.pdf/#page=5)
  supports clockwise rotation viewed from above. The body uses the shared
  [EC30 silhouette](ROTORCRAFT.md). Blade width, glass angle, paint
  response, ground-run timing and speed are visual estimates.

## Keep the paint with the concrete

The five annuli were measured in the same aerial. The radius is the
peak of the median radial brightness profile. The last column is the
integral of excess brightness from 6.65 to 8.55 m against the adjoining
8.65 to 9.40 m band, averaged across RGB. The decimal places keep the
fits registered to the map. The source samples are 0.60 m apart.

| South to north | UTM 11N east, north (m) | Radius (m) | Excess (levels × m) |
| --- | --- | --- | --- |
| 1 | 665508.42, 3996189.66 | 7.58 | 16.9 |
| 2, model | 665516.34, 3996207.66 | 7.60 | 20.4 |
| 3 | 665524.26, 3996225.78 | 7.65 | 21.7 |
| 4 | 665532.42, 3996243.78 | 7.65 | 21.2 |
| 5 | 665540.22, 3996262.02 | 7.55 | 19.7 |

Add `west_apron_ring(u,v)` to the daylight shade once in the kind 7
concrete branch of [district_ground](../src/districtmaterials.blood).
The 1.4 m triangular filter integrates to 16.8–21.0 levels × m. The
filter width describes sampling. Physical stripe width remains unresolved. Preserve
the grain, slab joints, night RGB and receiver bits. The installed
district carries this paint through travel, flight reports and zoom
changes. Only the older plate uses a local fallback on the occupied ring.

In SDT1 revision `0x6f5de863` all 274 nonzero taps are on open concrete,
kind 7, height 0, plan 0 and detail 0. The nearest is 5.25 m inside the
apron edge. Check this intersection again if the plan changes. The
four-tap average keeps 99–104% of each ring's summed bias after rounding.
An independent projection at the review pan found 27 affected cells
with a median increase near two RGB levels and a maximum near four
in the cell mean. All 23 static cells among them matched the raw capture
exactly. Each circle spans only about 2.3 by 1.2 characters.
Expect interrupted arcs. Avoid drawing an extra glyph or filling the disk.

## Separation from existing traffic

Distances below are from the ring center. Geometry © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
December 26, 2026 Nevada extract. The ring comes from NAIP. The
[larger mapped helipad](https://www.openstreetmap.org/way/1106114630)
is a different strip about 50 m south.

| Neighbor | Separation and ownership |
| --- | --- |
| [Apron 183152836](https://www.openstreetmap.org/way/183152836) | 14.3 m to the edge. The helicopter and its shadow stay within 14 m of the occupied center. |
| [Service road](https://www.openstreetmap.org/way/28573602) | 18 m to its line, outside the polygon. No verified tug or van itinerary. |
| [Taxilane](https://www.openstreetmap.org/way/1106114646) and [taxiway](https://www.openstreetmap.org/way/480508875) | 35.5 m and 57 m. No crossing, taxi or runway updates. |
| [Jet bridge](https://www.openstreetmap.org/way/1105164605) and 57 fitted stands | Nearest bridge about 1,278 m, nearest decoded stand about 1,271 m on both supported maps. |
| [Four D turns](../src/airportpaths.blood) and [three service paths](../src/serviceroads.blood) | D stand anchors over 2.6 km away. Service paths over 2.4 km away. |

The [Sands-side apron](https://www.openstreetmap.org/way/531156753) has five
mapped parking lines and the [Janet-side apron](https://www.openstreetmap.org/way/183152837)
has one. Neither supplies a verified ground-vehicle movement. Only about
3 m of [another service way](https://www.openstreetmap.org/way/241974965)
intersects the Atlantic-side polygon. The aerial cannot resolve vehicle
routes, so none have been added.

## Rendering and checks

The point falls inside `on_airfield`. Both camera paths yield to waiting,
reported and stale flight states, retained tracks and arrival records.
Native drawing also requires zero incoming points. A fitted gate layout
and the paired KLAS survey headers are required. This never adds a plane
to a pool, reserves a stand, increments a report count or switches on a lamp.

A seeded two-hour interval on the motion clock contains a 24 s start,
32 s idle and 28 s coast. The three blades blend toward swept area at
speed and return to the same resting angle. A narrower 0.88 m filter
keeps the estimated 0.31 m chord integral. The pale outer sections
start at an estimated radius of 2.85 m. One combined blade coverage
handles a dial release. The helicopter fades in between sun elevations
of about 24° and 33°. It contributes nothing at dusk or night.

Every fine sample checks its adjoining ground bits and the first obstruction
toward the eye. The sun ray checks the mast, cabin and receiving pavement.
Body and rotor casts use one maximum. The window samples the first open
pavement hit along its reflection ray, near (1643, 709), and tests that
point's sunlight. It uses the district tone at that hit, including partial
slab coverage. The shared sky, cloud and eclipse settings control the
result. The model adds no fixed shade or light source.

Use `blood test --release --guard -k 'KLAS west apron'` after wiring.
The tests include the native material through `ascii_finish`, ring
coverage, restoration, a reversed sun and a covered tap. Run the integrated
`--ascii-check` and compare the cameras above in motion, across a seek,
through the wide transition, at dusk, at night and with a fresh or stale
flight pool. At this scale some alignments change only the ink color.
Recheck glyph changes over the cabin on the finished apron material.
The pin and model are specific to LAS. Other cities need local evidence.
