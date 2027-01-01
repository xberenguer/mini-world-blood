# Harry Reid west apron

At the Koval Lane end of the Atlantic-side apron, one parked helicopter
runs its rotor down over a painted circle. Look for a small change in the
ink and the moving shadow. Both skids stay in place. The helicopter and
its timing are an **offline illustration**. No flight, operator, current
occupancy or actual engine run is inferred from an aerial photograph.

## Where to look

In a daylight preview set the native camera to `(2010,588)` and start at
`1782925751486` ms (July 1, 2026, 10:09:11.486 am Pacific). The hub is near
the middle of the view. Watch for seven seconds, then compare the stopped
blades. Try `(2011,589)` for an odd pan and `(2761,585)` for a held eastern
camera. The latter puts the pad left of center. A second example starts
at `1798310790638` ms on December 26.

For a short comparison at `(2011,589)`, try `1782925751736` and
`1782925753736`. An independent calculation with the original daylight
slab and shared font found changes in 54 of 56 consecutive 125 ms steps
over the seven seconds. The largest color-channel difference between
those two instants was 14 out of 255. Treat these as review targets.
The integrated apron, atmosphere and final renderer can change the fit.

## Position and evidence

* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  raster 126219, `m_3611563_ne_11_060_20240516`, May 16, 2024, 0.60 m
  sampling. Five occupied rings form a diagonal row. Fitting the bright
  annulus on the second from the south gives a diameter of about 15.1 m
  and a center near 665516.3 E, 3996207.7 N in UTM zone 11N. The working
  pin is 36.09641847, −115.16139028, or (1643.84, 707.94) in the city.
  Extra digits preserve the projection. Allow roughly a metre in the fit.
  The airframe axis points approximately 295° true, with the mast about
  1.5 m forward of center. Pale blade ends and a muted red cabin follow
  the aerial. The small ochre tail follows the city's model convention.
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

## Separation from existing traffic

Distances below are from the ring center. Geometry © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
December 26, 2026 Nevada extract. The ring comes from NAIP. The
[larger mapped helipad](https://www.openstreetmap.org/way/1106114630)
is a different strip about 50 m south.

| Neighbor | Separation and ownership |
| --- | --- |
| [Apron 183152836](https://www.openstreetmap.org/way/183152836) | 14.3 m to the edge. All new samples stay within 14 m. No slab replacement. |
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
speed and return to the same resting angle. One combined blade coverage
handles a dial release. The whole vignette fades in between sun elevations
of about 24° and 30°. There is no dusk or night contribution.

Every fine sample checks its adjoining ground bits and the first obstruction
toward the eye. The sun ray checks the mast, cabin and receiving pavement.
Body and rotor casts use one maximum. The window samples the first open
pavement hit along its reflection ray, near (1643, 709), and tests that
point's sunlight. The shared sky, cloud and eclipse exposure controls the
result. The model adds no fixed shade or light source.

Use `blood test --release --guard -k 'KLAS west apron'` after wiring.
The tests include a synthetic held view through `ascii_finish`, restoration
on the next pass, a reversed sun and a covered tap. Run the integrated
`--ascii-check` and compare the cameras above in motion, across a seek,
through the wide transition, at dusk, at night and with a fresh or stale
flight pool. At this scale some alignments change only the ink color.
Recheck glyph changes over the cabin on the finished apron material.
The pin and model are specific to LAS. Other cities need local evidence.
