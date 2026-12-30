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

## Keep new detail soft in its surroundings

For every city and corridor, check each addition at the same camera
before and after, near and far, by day, at dusk and at night. Inspect
the finished characters. Measure brightness, contrast and saturated
areas against neighboring blocks as well as the previous frame. Flag
outliers for review. Preserve observed light sources, signals, motion
and material texture. Keep the checks out of the live frame loop.
Record dated evidence and explain any unusually bright exception.

Preserve the survey checks that identify a compatible map. When a new
facade shares samples with a citywide lighting, road or shadow layer,
validate against the original samples and apply the finish after those
layers have loaded. Check the loader report and compare a few unchanged
blocks outside the edit at the same clock and zoom. Include both sides
of each scale change. See the [Fremont night check](docs/FREMONT-HOTELS.md#preserve-the-streetlight-survey).

## Keep rendering cost tied to the view

Keep the simulation and rendering in Blood. A larger world should increase
what can be explored while keeping work per frame bounded by screen size
and visible features. Use projected size and coverage to blend levels of
detail continuously. Preserve the common clock, moving shadows, bright
screens and the combined light of distant traffic. A pinch or drag must
never switch off a visible layer or restart an animation.

Measure the same camera path before and after each expansion, including
a cold daylight zoom, dusk, night, a quick reversal and a stationary hold.
Aim for 60 fps during interaction and lower CPU use at rest. Check actual
presentation gaps separately from renderer timings and inspect the ASCII
recording for rectangular updates and changes on release.

## Carry each city improvement into Los Angeles and future regions

Maintain the [cross-city feature inventory](docs/CITYPARITY.md). Every
Las Vegas feature, including fixes and test cases, needs an LA decision
and a check in each later city. Share the Blood implementation where the
behavior matches. Keep geometry, sources, restrictions, schedules and
local identity specific to the place. Record unsupported or inapplicable
cases explicitly. Do not count a data file as a visible feature.

Check daytime, dusk, night, moving and still views, both directions of
the city boundary, and a repeatable street-to-Earth route on the same
hardware. Record frame times and screen evidence as well as source and
traffic coverage. Preserve current timing under drag, pinch and seeks.

## Aim for 1:1 realism on every road

Review the original map and every expansion by road segment, direction
and approach. Match through lanes, merges, drops, turn pockets and bus
lanes to dated evidence. Record signs, posted and conditional speed
limits, streetlights, stop lines, crossings, signal phases and priority.
Keep measured speed distinct from the legal limit. Check turns on red
against jurisdiction, direction, posted exceptions, time restrictions,
pedestrian phases and conflicting traffic. Test a full stop and yielding
before permitted movement. Never infer a permitted turn from a missing
tag. Track unknown evidence, spatial coverage and actual behavior in the
[release checklist](docs/ROADNETWORK.md). Verify what is visible on the
shared ASCII grid as well as what the simulation counts.

Treat 1:1 as the target for Las Vegas, Los Angeles, every connector and
every future region. For every released road system name the owner,
data edition, observation dates, limits and missing evidence in the
[road verification record](docs/ROADCHECKS.md). Include one occupied
and one excluded movement, a coverage denominator, the relevant
directional counts, controls and an explicit fixed-light check. New
territory must extend these checks. Never carry the evidence from a
different approach, date, neighboring road or renderer into a claim.

Before promotion, run the guarded Blood tests, then the exact packaged
binary with `--road-check` and `--ascii-check` in its prepared data
directory. Preserve the exit codes, logs and camera comparisons. A failed
or missing check blocks promotion. Reconcile changed data or assumptions
with new evidence before updating a baseline. Keep a tested rollback.

## Check each urban neighborhood for missing trips

Treat a populated block that never receives a reachable trip as a coverage
defect. Test every eligible street over a representative weekday and weekend.
Check the same camera at night, at peak periods, and at street and district
zoom. Record whether trips are scheduled, reach the block and actually
render. Investigate groups of uncovered streets before a release. Preserve
real gaps, closures, access restrictions and quiet rural roads. Apply this
to every city, expansion and level of detail.

## Match traffic to the streets

Keep one agent focused on traffic throughout active city development.
Work toward one visible vehicle per real vehicle where the evidence
and view support it. Verify each approach against dated lane use,
directional counts by hour and day, signal phases and queue observations.
Compare arrivals, discharges, turns and stopped lines in rendered frames.
Include bus and pedestrian conflicts, individual driving styles and the
effects of special events. Distinguish nearby counters from measurements
at the junction. Report assumptions and gaps alongside performance costs.

Apply this across every map edition, including the Strip and resort
drives. Preserve measured directional totals at their count lines. Do not
treat a nearby count, a road class or lane capacity as observed demand at
a junction. Trace trips to legal connections and destinations, propagate
upstream waits through turns and check the same vehicle on each side.
Let isolated branches sit empty. Compare the full year of modeled flow
with dated controls, including weekend peaks and quiet nights.

## Verify fixed road lighting

Require location evidence for fixed fixtures. Road class, a repeating
spacing, a bright image edge and area radiance cannot establish a lamp.
Separate the unlit surface, verified fixtures, signals, vehicle lights
and reflections in every renderer and overview. Keep an unknown fixture
unconfirmed. For every release test an unlit branch, its parent, an
interstate, a mapped light, an urban junction and a busy Strip section
with and without traffic. Inspect dawn, noon, night and moving views.

## Check the entire road network

Keep a whole-map road audit active during development. Repeat it on changes
to sources, projection, clipping, layers, traffic or bounds. Cover the
original city, its joins, every expansion section and new territory. Use
the user's reports as regression views. Find other gaps independently.

* Compare source ways with rendered pavement, actual route directions,
  vehicle movement and walking links separately. Look for clipped tails,
  artificial kinks, bad bridges, paths hidden by ground or buildings and
  homes with no plausible approach. Check stationary and moving views.
* Follow every unexplained break back to evidence. Preserve real curves,
  grade separation, cul-de-sacs, gates and restrictions. Never create a
  connector just to clear a warning. Proximity alone cannot prove access.
* Aim for realistic moving traffic on every eligible road, including
  local streets. Match demand to time and place. Keep private access,
  public through traffic and pedestrians distinct. A quiet street can
  have no cars in a particular frame.
* Track coverage, unresolved cases, evidence dates and replay positions
  in the [road audit](docs/ROADNETWORK.md). Recheck fixed cases before
  each release and carry unresolved ones forward.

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
  Keep the gold tower garage and the road west of it as regression
  views for every map and release. Compare full and cropped frames,
  still and dragged, in both directions of time. Check raised decks,
  canopies and lower roofs separately. A surface gets one direct cast.
  Reject a stationary ghost or a night cast before promotion.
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

## Keep one continuous Earth

* Use the Vegas metre projection and 1× nearest view everywhere on the wallpaper.
  Keep the geographic focus under the pointer through every scale. Allow dragging
  past local coverage, including Vegas to LA without visiting the full globe.
* Record the two-way journey, including a direct cross-desert drag, a full Earth
  view, the actual local handoffs and a day and night comparison. Check the
  surveyed points in zone 11 and require continuity at every new road join.
* Complete the two cities first. Then survey the full road corridor and each
  intervening settlement. The simplified Census line is a registration guide.
  Check the real carriageways and junctions before enabling local traffic.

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

Treat every point in the 384 × 320 km LA–Vegas survey as a close-up
destination. Plan and track coverage by geographic area, independent of
roads, towns and landmarks. Check remote valley floors, ridges, washes
and all four corners as well as the highway. Distinguish base coverage,
higher-resolution surveys, the detail available to each renderer and the
detail that is actually visible. A complete base grid alone does not
finish the close-up work.

## Coastal and harbor realism

Apply the same standard of evidence to the Los Angeles shoreline and
the ports of Los Angeles and Long Beach as to the airports. Survey each
beach, rocky headland, pier, breakwater, channel, anchorage and berth.
Check placement and dimensions at visible scales. Preserve the shoreline
through day, night, tides and zoom changes. Keep vessel hulls on navigable
water, keep a berth occupied through a transfer and line up the crane,
container, tractor and yard movements.

Distinguish observations, historical replays and modeled vessel motion.
Report the UTC time and coverage for a replay. Reject stale, invalid or
unavailable live positions and keep the offline model usable. Never save
credentials, identifiers or vessel histories in the repository. Compare
the same departure, approach and transfer in motion and after a seek.

Keep each modeled transfer consistent from a vessel slot to the spreader,
carrier, storage stack and outbound truck or train, and back for exports.
Validate inventory, loading order, turnarounds and replay after a time jump.
Use published terminal layouts, equipment, throughput, shifts and hours.
Verify port buildings, gate queues, inspections, empty returns and repairs.
Label inferred dispatches and any gaps in observed coverage. Keep private
cargo records and vehicle or vessel identifiers out of public builds.

## Show the change in visual pull requests

Put a verified public capture near the top of the pull request description
as soon as it is available, even in a draft. If the draft precedes the
capture, add it when the gallery check passes. A single picture can show a
new place. Pair the same camera and clock for a visual fix, or show a short
loop for motion. Include the replay coordinates, give the image meaningful
alt text and use a still for reduced motion. Pin the media to a pushed
revision, check that the links load and refresh the examples if the result
changes before merge.

For inline views in chat, guides and reviews, keep the characters readable
at their native 5 × 7 size. Choose the zoom in the game and crop on whole
cell boundaries. A crop about 120 columns wide fits most reviews. Link
wider context separately when needed. Avoid scaling down the full display
to make a thumbnail.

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

## Barcelona and future cities

Bring Barcelona to the same level of detail as Las Vegas or better.
Use the shared metre projection for Los Angeles and Las Vegas. At each
zoom a metre east, north or up must produce the same screen displacement
in every city. Test all three axes, inverse picking and a real landmark
span. Keep the selected position through the Earth handoff. Use local
sunlight, civil time, weather and seasons with a reproducible UTC clock.

Cover the municipality, waterfront and hills. Check building footprints
and heights, courtyards, the street grid, parks and trees, beaches, the
port, light, shade, landmarks, walking, roads, buses and rail. Keep a
dated list of verified coverage and missing layers. Use Volta's public
geographic sources as a reference for future regions. Check each data
licence and distribute approved numerical packs separately. Keep the
shared render and simulation in Blood and every view in printable ASCII.
