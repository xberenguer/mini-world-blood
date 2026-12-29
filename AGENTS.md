# Mini World Blood

## Always render the entire city in ASCII

Every visible scene on macOS, Linux, the web and in the GitHub gallery must
use the shared printable ASCII font (32 through 126). Every 5 by 7 cell
contains one glyph with at most one ink and one background colour. A flat
cell is a space. Only the first and last rows of the full display are clipped.

Apply this rule to every building, person, vehicle, screen, reflection,
light, shadow, effect, credit and animation frame. Mark all foreground
changes for the final ASCII pass. Finish compositing before that pass.
Never draw pixels, sprites, video, text or watermarks over the finished
grid. Keep the simulation and scene rendering in shared Blood code.

* Check scene changes with `./projector --ascii-check` on the prepared
  valley and exercise the changed subject in a final frame. Include moving
  and stationary cameras when either path could change.
* Publish only full-cell crops of the public survey in `docs/gallery`.
  Regenerate them with `tools/gallery.sh render`. Run `tools/gallery.sh check`
  on every gallery change. An unmatched cell in any frame blocks publication.
  See [the verification instructions](DEVELOPMENT.md#ascii-gallery).
* Keep artwork, local maps, personal data, observations, media packs,
  credentials, saved state and intermediate captures out of Git.

## Show the change in visual pull requests

Use the most useful verified public captures from testing in the pull request
description. A single picture can show a new place. Pair the same camera and
clock for a visual fix, or show a short loop for motion. Link to the replay,
give the image meaningful alt text and use a still for reduced motion.
Keep test results with the pictures. Skip pictures when there is no useful
public capture or no visible change. Never publish a private desktop,
work-in-progress capture, source artwork or local survey.

## Keep a managed desktop current across machines

When a user has requested ongoing updates for a specific running desktop,
keep that installation and its launcher current with GitHub during active
development. Check upstream on resuming, at milestones, after merges and
before handing off. Another machine can publish a change during a build.

* Compare the running source tree with the latest main branch. Check the
  published map and show content against its release hashes separately.
  Review new work on topic branches before integrating it.
* Exercise the affected locations, time controls, animation and camera in
  the shared builds. Verify ASCII, resize, restart and the signed app.
  Keep a tested fallback and preserve the user's camera and settings.
* Check the actual running build and launcher after installation. A change
  in commit ID alone can leave the source tree identical. Do not restart
  a matching build or reopen a session the user has stopped.
* Keep machine paths, launch records and local media outside the repository.
  Record what shipped, tests and unresolved differences in the handoff.

## Match traffic to the streets

Keep one agent focused on traffic throughout active city development.
Work toward one visible vehicle per real vehicle where the evidence
and view support it. Verify each approach against dated lane use,
directional counts by hour and day, signal phases and queue observations.
Compare arrivals, discharges, turns and stopped lines in rendered frames.
Include bus and pedestrian conflicts, individual driving styles and the
effects of special events. Distinguish nearby counters from measurements
at the junction. Report assumptions and gaps alongside performance costs.

## Keep adding small things to discover

During ongoing city development, keep one agent dedicated to place-specific
activity. Take a detail from research through implementation, testing and a
replay example, then pick the next unclaimed place. Rotate through ordinary
neighborhoods as well as landmarks. Coordinate locations with the other
contributors. Keep the camera under the viewer's control.

* Start with a real place and an action a viewer can spot, such as the
  skaters on the Fontainebleau pool deck. Check that the scene is missing.
  Use public evidence for the location, date or operating hours. Identify
  modeled motion, timing and attendance in the documentation.
* Judge changes at the zoom people use to explore the district. Show
  a before and after from the same position. If a feature is too small
  to see even at maximum viewer zoom, spend the time on visible streets,
  building silhouettes, motion or lighting instead.
* Show what happens before, during and after the moment. Keep rare events
  rare. A published date must not become an annual event by accident.
  Simulated choices should replay at the same clock and conditions.
* Use the shared Blood renderer. Check an active frame, a quiet comparison,
  a time jump in each direction, camera movement, performance and ASCII.
  Verify the normal macOS, Linux and browser paths before listing a scene
  as available there. Keep test-only examples separate.
* Record the place, local time, camera, visible clue, sources, checks and
  next site in the guide or progress log. Keep finished work on a project
  branch and include the test results in each pull request.

## Make the whole city work year round

Seasonal realism and keeping up with the changing city are standing
project goals. Apply them across the Strip, nearby neighborhoods, the
desert and future map extensions on macOS, Linux and the web.

* Remove fixed cast shadows from existing and new areas. Check the
  illustrated Strip, generated ground, lower roofs and joins with sunlight
  off and on. Compare morning, noon, evening and night in both seasons.
  Each cast should follow the sun and vanish at night. Preserve actual
  materials, recessed openings and local artificial lighting.
* For each location, check what changes with the Las Vegas calendar,
  sun, local weather, land cover, visitor demand and operating hours.
  Preserve what stays constant. Treat irrigated grass, native scrub,
  deciduous trees, evergreens and hard surfaces separately where evidence
  supports the distinction. Avoid a blanket tint over the city.
* Prefer measured changes and public, dated sources. Record the coverage,
  observation date, assumptions, expiration and next check. A past event
  is still replayable. Never present an old schedule as a live observation.
* Carry new development, closures and changed uses through the map,
  movement and appearance when evidence permits. Check both sides of
  the change and preserve historic views where a dated model exists.
* Test representative dates throughout the year, midnight and year
  transitions, leap years, daytime and darkness, unusual weather,
  adjoining map boundaries, rewind and restart. Compare fresh and
  cached frames. Watch memory and frame time as coverage expands.
* Keep updates reproducible and independent of private accounts.
  Record work still needed in the progress log. Keep the project usable
  offline when a public service is absent.

## Carry seasons across the Mojave
Before starting valley work, check the [shared work split](docs/VALLEYWORK.md)
and the latest upstream changes. Keep terrain and host integration separate.

Follow the [regional connection plan](docs/world/README.md#connect-the-valleys-passes-and-roads-between-the-two-cities).
Work outward from I-15 across the full Las Vegas to Los Angeles region.
Expand the surveyed road network and verify alternate paths. Distinguish
a connected line from a drivable route with checked turns and directions.

Plan the Las Vegas to Los Angeles corridor as continuous terrain. Check
the intervening desert, mountain passes and valleys along with both
cities. Use the same clock and geographic registration across adjacent
sheets. Account for differences in elevation, slope, snow, vegetation,
irrigation and night lighting where observations support them.

* State the resolution, source years and uncertainty of each layer.
  Separate typical seasonal behavior from current weather and historic
  observations. Keep unsurveyed local activity distinct from mapped data.
* Preserve the detailed city view and manual camera as coverage grows.
  Check that adjacent sheets agree at each scale and that a missing
  regional pack leaves existing views and offline use intact.
* Verify all new terrain through the same printable ASCII checks. Track
  startup cost, memory, travel across joins, date jumps and redraw cost.

## Make the whole landscape respond to place, season and weather

Treat all visible land, water, atmosphere and activity as part of the world,
from a road shoulder to the whole Earth. Extend the same approach beyond
Las Vegas, Los Angeles and the I-15 corridor. During active map work, keep
a dedicated agent on the surroundings. Preserve manual navigation.

* Survey mountains, slope and aspect, ridges, shadowed valleys, washes,
  cuttings, drainage, exposed rock, soil, plants, tree cover, settlements,
  streets, roofs and water. Use measurable differences in material, relief,
  season and moisture. Spend detail where the viewer can see it. Avoid a
  repeated texture or an identical strip along both sides of a highway.
* Follow the local sun and topographic horizon. Keep cloud and storm
  locations coherent from street scale to a regional or globe view.
  Account for wind, haze, precipitation, surface wetness and clearing.
  The same UTC instant and geography should tell the same story at any zoom.
* Use time-stamped public observations for current weather where possible.
  Match historical scenes to observations from the selected date. Track
  station coverage, local differences, resolution, quality and freshness.
  Distinguish observations, interpolation, models and unknown conditions.
  Never carry the current report into an unrelated replay or city. Keep
  the offline experience, controls and user settings intact.
* Use one Blood simulation and the same printable ASCII rules on every
  platform. Compare matching cameras before and after in daytime, dusk,
  night, clear conditions and weather. Check motion, time jumps, zoom,
  seams, frame cost and missing data. Publish useful visual results,
  coverage gaps and next steps with the tests.

## Earth and local cities

Keep [world navigation](docs/world/README.md) centred on the selected
latitude and longitude through every zoom. The user moves the camera.
UTC moves the light. Maintain worldwide coverage at the best measured
scale available. Build the first detailed layers in Las Vegas, Los Angeles
and the Mojave corridor, using real coordinates and seasonal data.
Check pole and date line crossings, boundaries between resolutions,
independent city timing and parity on Mac, Linux and web.
Leave permitted personal wallpapers and any derivatives on the user's
machine. Share source, public numeric data instructions and tests.
