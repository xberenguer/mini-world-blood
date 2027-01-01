# Las Vegas development log

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.gif?v=vegas1" alt="A growing year over the Spanish Trail fairways." width="612"></picture></a>

[See the growing year](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984) · [More scene guides](docs/DETAILS.md)

## 1 January 2027

### From the gold towers to the airport and Silverton

The [south district](docs/SOUTH-DISTRICT.md) now carries 2,036 distinct
surveyed outlines and parts through the same daylight and regional views.
Watch the folds of the W and the ribs on Mandalay as the sun moves. Follow
the low halls and solar fields toward the west hangars, then the runways
to the terminal garages and cargo apron. South along the Boulevard,
compare the outlet roofs, Silverton Village and the Bass Pro gables.
The lodge shuttle and the [store walk](docs/BASSWALK.md) are modeled.
The private input contains geometry and material classes. Its sources,
reproduction checks and unresolved details are in the district guide.

### Ordinary trips from the Strip to Silverado Ranch

<picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/life-aria-in.webp"><img src="docs/gallery/life-aria-in.gif" alt="A van slows at a signal on Frank Sinatra Drive and turns into the ARIA delivery entrance."></picture>

[Follow the van back out and see all 15 clips](docs/DAYLIFE.md).
The Strip now has scheduled deliveries, shopping pairs, taxi pickups
and riders who come home on a later bus. A Rio driver can return for a
parcel or take the same car to the park after work. Two diners walk away
from a parked car at South Point and return after breakfast.

These are inferred visits. The [verification record](docs/ROADCHECKS.md#daily-trips-on-the-final-grid)
separates bookings from visible motion and quiet blocks. Next, connect
the work walks and the drive to breakfast. Keep the central Strip as the
reference view and check the wider camera before extending the sample.

## 30 December 2026

### Fremont on the public survey

The [three hotel updates](docs/FREMONT-HOTELS.md#public-survey-at-noon-and-at-night)
now recognize the public district files. Both editions keep their own
color checks and share the measured roof and shade geometry. The paired
day and night test changed the downtown frames at seven fields while
all four off-site controls and both original neutral views matched.

For the next desktop handoff, update the Linux picker and projector
together. Check the [24L replay](docs/world/DESKTOP.md#watch-a-takeoff),
then pick a [mountain view](docs/world/ATLASTERRAIN.md#use-the-survey-offline)
and return to Vegas. Verify the new Fremont cameras in a fresh browser
build. Keep the optional LA bridge, LA street demand and Vegas night
overlap data separate from the base checks. Next, profile the four-way
terrain joins and continue Barcelona's outer districts and harbor.

### Three places to inspect the relief

The [desktop menus](docs/CAMERA.md#beyond-las-vegas-on-macos) now open
Coyote Creek in the Sierra Nevada, the Panamint Range and the Little Maria
Mountains at 1×. The [three daylight comparisons](docs/world/ATLASTERRAIN.md#mountain-detail-at-desktop-zoom)
use the same positions. Update the projector and Linux picker together.
Check the local clock after leaving the LAX replay, try a stop without
10 m sections, then return to the previous Vegas view. The separate
LA bridge layer remains optional. Verify its extra clearances once the
matching `la-grades.bin` is available in a public download.

### From the Strip to the mountains

The Mac and Linux [desktop camera](docs/world/ATLASTERRAIN.md#mountain-detail-at-desktop-zoom)
can shade close slopes with the same [10 m sections](docs/world/MOJAVE10.md)
as the offline regional viewer. Install the files with the other desktop
maps before signing or launching. At night the original lighting stays
intact. The hosted globe and I-15 drive keep their own surveys.

The first cross-platform run matched 24 frames. The subsequent lighting
change kept all 24 references, corrected a 29-second solar rewind and
cut median first visits by 23% on one Mac. The [gallery](DEVELOPMENT.md#ascii-gallery)
verified 444 files with bounded temporary storage. Next, reduce stalls
at four-section joins and check the same route during live camera input.

For a flight check without weather or traffic feeds, choose
[Replay LAX takeoff · 24L](docs/world/DESKTOP.md#watch-a-takeoff).
The first frame gives six seconds to watch the roll before the shadow
separates from the aircraft.

The [Earth camera](docs/world/EARTHBANDS.md) can now resolve the same
384 × 320 km Mojave survey down to 50 m with local relief or surface
files. Mac and Linux passed 54 focused checks apiece. Browser tests
compared 29 views and exercised both file orders, removal, resize,
reload and invalid files. Next, check integration with city lighting
at the survey edges and the next hosted release.

### Mojave · Vegetation away from the highways

Four [off-road views](docs/world/MOJAVEMATERIAL.md#look-beyond-the-nearest-road)
show the colour of wooded slopes, canyons and ridges from 3.7 to 14.2 km
from a mapped road. The new [regional viewer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-slopes-20261230/Regional.html)
uses the existing 50 m measurements. Compare Telescope Peak at
1798480800000 UTC ms, UTM 11N 491996, 3990400, spacing 100 m.

The Linux guard suite passed 143 checks. All 610 browser comparison
frames matched the native output, including the 480-frame zoom sweep.
The browser also passed pan, clock, resize, retry and restart checks.
The next comparison follows the same slopes from Earth into the region.

### LA coast · Dogs in the wash and a Friday bus

[Huntington Dog Beach](docs/la/HUNTINGTON.md) follows 400 m of measured
shoreline. At 1784406243240 UTC milliseconds, center the LA view on
19479812, −42295020 at 32×. Follow the wet paw prints as the wash
runs back. Compare the same sand at high and low water in the guide.
See [the rescue board check](docs/la/HERMOSA-HQ.md),
[SeaLegs at Bolsa Chica](docs/la/SEALEGS.md) and
[the Passport shuttle](docs/la/PASSPORT.md) for the other replays.
They use public geography, surveys and schedules. The individuals and
their movements are simulated. The browser uses the offline sea model.

* After integrating #200, 3,473 macOS guards and 951 selected Linux
  guards passed. All 176 fixed LA frames and 32 weather frames matched
  between both native builds and Chromium in both hosted and
  [standalone](https://github.com/xberenguer/mini-world-blood/releases/tag/la-dog-beach-20261230)
  tests. The offline run made no external requests.
  All 392 gallery files passed verification. The desktop ASCII check
  covered 81,765,376 cells. Each of four window runs changed the image
  through 96 updates and four sizes. The last two runs had one and zero
  gaps above 1.5 intervals, respectively.
* Before the upstream merge, two rounds over eight LA cameras at three
  times gave 1,152 frames per build. Median zoom time moved from 180.79
  to 165.95 ms, pan from 164.17 to 181.68 ms and held frames from 2.42
  to 3.04 ms. Load varied widely between rounds. Camera changes still
  take too long for smooth navigation. Profile terrain rebuilds separately.
* Desktop handoff is pending the complete road survey. The Jean
  continuity check and neighborhood trips could not pass on the
  available local packs. Keep the tested desktop in place. Rerun both
  checks with the matching data before signing and switching.
  Next coastal checks cover winter shorebirds and the pier footways.

### Earth · Cloud cover and shade during a pan

[Repeat the February 2024 storm test](docs/world/EARTHCLOUDS.md#reusing-the-four-measured-columns).
The renderer now remembers up to four weather samples inside one
frame. Each ray still uses its own sun projection. Changing a cell or
ending the frame invalidates the relevant readings.

At 112 km the native process retired 10.4% fewer instructions. In
the browser, the median full pan fell from 702 to 613 ms. The 136
paired source frames, 21 native pictures and 138 worker pictures
retained the same bytes. All 34 Earth guards passed on Mac and Linux.
Next, continue profiling full storm frames separately from clear sky
and keep the dated archive, invalid-data and survey-edge checks.

### Earth · Spend less time drawing hidden ground

[Compare identical cameras](docs/world/EARTHMOJAVE.md#work-skipped-beneath-the-visible-layer)
at the Strip, Mount Baldy and over the February 2024 storm. The renderer
skips fully obscured terrain, shares one projection with local weather
and checks satellite coverage before sampling the global cloud model.

All 113 Mac PPM frames and 138 browser worker frames retained the same
bytes. The 200 m worker’s median full pan fell from 318 to 221 ms above
the Strip and from 245 to 156 ms over Mount Baldy. A storm still took
702 ms. Native storm results varied under concurrent load and the warm
storm run was slower. Compare paired samples in the same process next.
These figures measure requested redraws, excluding display presentation.

### Las Vegas · Car lights at 6 km

[Compare the same primary road at night](docs/PRIMARYLIGHTS.md). A
busy group of four cars hands light to one car across 42 scale steps.
Previously, the last pair changed in a single step. Noon, dusk and
night zooms passed 576 printable frames and repeated exactly in reverse.
The LA road simulation already spaces its pair changes apart.

The integrated build passed 3,336 Mac guards, 54 focused Linux guards,
367 gallery files and a 671-frame valley check. Two Mac window runs
showed motion at four sizes after restart. The worst submission gaps
on a busy host were 78.6 and 31.0 ms. The separate installed-data
checks still stop at the residential index and the Jean I-15 link on
this machine. Do not promote that pack. Repeat both diagnostics on a
complete installation before switching the running desktop.

Next, check the receiving car's glyph against the full orbital and
local exposures and measure the camera path on the other system.

### Earth · Las Vegas on approach and the Mojave at 200 m

[Compare the same night camera and the Mount Baldy ridges](docs/world/EARTHMOJAVE.md).
A gradual change from 560 km to 104 km keeps the Strip visible while
the glow over the rest of the valley falls away. A second blend, from
320 km to 104 km, brings in 3,072,000 measured cells across the entire
384 × 320 km region. Both use altitude and run the same way in reverse.

The [offline Earth viewer](https://github.com/xberenguer/mini-world-blood/releases/download/earth-mojave-200-20261230/Earth.html)
includes the new layer and 96 sky observations. Pages fetches the
verified supplement when needed. The 800 m survey still works on its own.
The [regional viewer](docs/world/MOJAVEMIDDLE.md) supports a separate
25 m relief download. The globe does not resolve individual buildings or
lamp locations at these altitudes.

Mac and Linux passed 29 Earth guards each. The native and browser
frames matched at night and over the mountains, with both survey
choices. The offline and hosted builds exercised historical weather
and reverse zoom. Full frames remain slower than gesture previews.
Next, skip samples hidden under finer surveys and check the pixels at
the boundaries, in twilight and under cloud.

### Los Angeles · Walk from Pier Plaza to the water

[Walk a dog along The Strand](docs/la/HERMOSA.md), watch over the beach
from the [10th Street tower](docs/la/TENTH.md), or follow three
customers from [the bike shop](docs/la/CYCLERY.md) to the path. The pier,
plaza palms, benches, fishing and [terraces](docs/la/HENNESSEY.md)
share the world clock. Wind, season and local access rules affect who
comes out. The [crossings and Lot A](docs/la/SOUTHBAY.md) have local
traffic examples. See the [road inventory](docs/ROADCHECKS.md#south-bay-beach-crossings)
for their limits.

Long Beach adds a [summer class and rinse](docs/la/CLAREMONT.md) and
[two ferries leaving the Queen Mary landing](docs/la/AQUALINK.md).
Farther north the [Marina entrance](docs/la/COAST-ROCKS.md) gets wet
rock and moving foam. Santa Monica’s [winter market](docs/la/WINTER-VILLAGE.md)
includes a working rink. People, rescue visits, traffic and boat
movements are simulations. The [guide](docs/la/README.md) links to
the measured positions, schedules, uncertainties and replay cameras.

* 3,328 Mac guards and 416 focused Linux guards passed. A local hosted
  Chrome build matched both native builds at 153 fixed cameras and 32
  weather replays. The Marina rocks explain the two changed storm frames.
  Chrome exercised time, pan, zoom, resize, animation and restart.
* Checked all 358 gallery files, including 15 new views with ten loops.
  The [light review](docs/la/HERMOSA.md#light-on-the-waterfront) covers
  84 matched camera and time pairs plus the opening night at the rink.
* The Mac executable passed 671 printable frames and returned exactly to
  its first valley camera. Two window runs produced 96 updates each at
  four backing sizes. The largest submission gaps were 24.7 and 27.7 ms.
  Those are valley window checks. The local road and neighborhood data
  required for a desktop promotion are still incomplete.
* Timing correction. The old comparison reused the first checkout in a
  shared Blood database. The replacement uses separate databases, three
  distinct executable hashes and a control frame that changes when The
  Strand enters the build. Rendered two rounds with reversed build order
  under concurrent load on this Mac. Each build drew 1,152 printable
  frames from eight cameras at midday, dusk and night. Each pass zoomed
  0.19 → 32 → 2.2 → 32, panned and held. Times below are render costs.
  Window presentation is separate.

| Public LA survey | Moving median | Moving p95 | Held median |
| --- | ---: | ---: | ---: |
| Before The Strand, a8e2b190 | 92.39 ms | 203.21 ms | 1.47 ms |
| The Strand, 67e1765d | 90.92 ms | 217.20 ms | 1.48 ms |
| Skip hidden terrain, 4dd4a36e | 65.78 ms | 172.04 ms | 1.67 ms |

The first two measurements do not establish a speedup. The third skips
ground samples only where opaque water or sand covers them. Marina del Rey
fell from 81.27 to 44.90 ms and open sea from 61.07 to 31.29 ms. Pier Plaza
rose from 82.43 to 85.28 ms and downtown from 126.18 to 131.74 ms.
The two rounds show different absolute costs. Keep those controls and
profile the uncovered land and the animated Cabrillo camera separately.
The 70 original views and 32 weather replays checked across this terrain
change retained exactly the same pixels.

Next, extend dog walks where the local rules allow them, check more of the
county lifeguard inventory and measure the cost of a camera change by
layer. The optional local street graph needs a complete drive check.

### Browser release · Shared LA weather

The [December 30 build](https://github.com/xberenguer/mini-world-blood/actions/runs/52703931542)
finished the LA worker checks, then rejected its 4,932,314-byte page
while linking the two weather streams to Vegas. The drive had the
same 4 MiB restriction. Both now use one bounded reader for LA. It
allows room for the 10 MiB WebAssembly input and its encoded page.
Vegas retains its separate 4 MiB limit. Both weather layers still have
to match their original compressed and decoded digests.

Run `python3 -BS web/test_observations.py` and
`python3 -BS web/drive/test_stage.py`. Replay both hosted workers after
linking the streams and check the final site size before deployment.

### Mojave · Ridges and dry lake beds at intermediate zoom

[Compare Telescope Peak and Bristol Dry Lake](docs/world/MOJAVEMIDDLE.md)
at 128 km across. The desktop camera and regional viewer reuse groups
of four 50 m measurements, so slopes and surface colour remain visible
between the close views and the 200 m survey. Existing data files work
offline. Older HTML downloads keep their bundled renderer.

All 48 targeted guards passed on Mac and Linux. The offline worker
matched 257 native comparisons including camera reversals and weather.
The gallery passed 333 file checks. Warm regional pans at 100 and
150 m took 13.58 and 15.84 ms on one Mac. First views took 43–48 ms
after loading the base terrain. Next, measure browser presentation
during a cold pan and verify the light transition at the city edges.

## 29 December 2026

### Earth · Solar eclipses at the local clock

[Follow the shadow over Dallas](docs/world/SOLARALIGNMENT.md) and
[compare Los Angeles and Baker](docs/world/SOLARALIGNMENT.md#city-hall-and-baker-boulevard)
during the partial eclipse. The shared model evaluates 32 NASA
predictions from 2017 through 2030. In Las Vegas, LA and the drive,
shadows lose contrast without moving the Sun or changing the lamp schedule.

The Mac passed 3,268 guarded tests with three Linux-only skips. Linux
passed all 121 targeted checks. The Earth browser worker with full
history and the LA and drive workers passed their public survey replays,
including native frame comparisons at the new cameras. The full gallery
check verified 329 ASCII files. All 16 ordinary controls agreed with
`faada82c`. The nine eclipse views varied with place and universal time.

Next, verify the released browser links and the desktop handoff on both
Macs. Extend the dated element table for events after 2030.

### Earth · Continuous zoom from 104 km to orbit

[Follow the Mojave ridges through the transition](docs/world/ATLASTERRAIN.md#zooming-out-across-the-mojave).
The geographic renderer now filters the survey by the ground area each
sample covers. The city lights retain small bright features as the field
widens. All 32 desktop frames agreed on Mac and Linux, including daylight,
night and a return to the same viewpoint. [Orbital sampling](docs/world/ATLASGRID.md)
also changes gradually around 600, 1,800 and 5,400 km. Remaining work includes the
first Vegas load and the cost of close LA layers.

### Mojave · Measured terrain outside the highway corridor

The [geographic desktop](docs/world/ATLASTERRAIN.md) can use the full
384 × 320 km base with independent 50 m relief and ground color. The
[Black Mountains comparison](docs/world/MOJAVERELIEF.md#black-mountains-at-25-m)
adds one optional 16 × 16 km USGS page to the offline regional viewer.

All 31 geographic desktop samples matched on Linux and macOS. The regional
page passed 52 road and 63 material, weather and terrain comparisons with
the native renderer. Offline Chrome verified zoom focus, clock, pointer
input, resize, retry and restart. The new pack rebuilt byte for byte.
Next compare distant exposure at 104 km, measure the cost of broad views
and extend verified fine coverage without inventing detail.

### Los Angeles · Marina traffic, passenger ferries and the waterline

At [Marina del Rey](docs/la/MARINADELREY.md), inspect individual hulls
and follow the two sailboats passing in the channel. At [Catalina
Landing](docs/la/HARBOR.md#leave-catalina-landing), the ferry follows a
dated service window. Public vessels and the motion of each breaker are
simulated. The [opt-in native marine sampler](docs/PORTMET.md) can use
ten independent wind, water and wave observations. The portable browser
uses the offline sea model.

All 104 public cameras matched on macOS, Linux and Chrome. The two native
hosts agreed on seven additional views with marine observations and
replay, including missing inputs. The native suite passed 3,084 guards
on macOS with three Linux-only skips. Linux passed the 56 focused checks.
The browser passed all 32 dated replays. Next connect individual loads to
vessel slots, cranes, yard stacks and the terminal railway. Continue the
survey of harbor buildings and pier structures.

### Los Angeles · Shoreline and harbor movements

[Follow the pilots and unload a ship at Berth 404](docs/la/HARBOR.md).
The LA viewer has seven coastal replays, including the night approach at
Angels Gate and [Pacific Park](docs/la/PACIFICPARK.md). The public
simulation needs no receiver. The native geographic desktop also accepts
a [local AIS replay or receiver](tools/terrain/PORTTRAFFIC.md). Keep those
inputs private. The observed test day covered 119 supported vessel tracks.

All 101 public LA camera samples matched between Linux and macOS, as did
52 additional checks covering motion, replay and dated weather. The hosted
worker matched the public berth, pilot, night and surf captures. The
32 dated weather views passed in Chrome. Each moving example uses a native
cell crop with a still. The gallery verified 258 images and animations.
Next, extend [the shoreline](tools/terrain/LA-COAST.md) with measured pier
heights, Marina del Rey moorings and time-matched coastal observations.
Recheck the public site and the desktop separately after publication.

### Earth · Measured surfaces and city lights

[Compare Bristol Dry Lake and Charleston Peak](docs/world/MOJAVEMATERIAL.md)
with and without the optional 50 m ground layer. The regional viewer
loads colour and weather separately, offline. Of 49,152,000 sites,
48,073,468 have both class and spectral measurements. Missing or
unreliable samples leave the previous surface in place. A 25 m display
step interpolates the survey. It does not double the measured resolution.

[Replay a desktop zoom](docs/world/DESKTOP.md#checking-the-change-in-light-over-the-valley)
across the valley and the globe. The residential sample averaged about
50 and 49 at 78 and 220 km. It previously jumped from 24 to 127. All
23 night heights matched across macOS and Linux with identical data.
For the next pass, bring the finer elevation and material layers into
this moving camera. Check distant slopes and washes well away from roads.

### Los Angeles · From the stand to the apron

[Watch the bridge and aircraft separate at 76A](tools/terrain/LAX.md) or
[inspect the hold lines](tools/terrain/LAXTAXI.md). The public build now draws
123 surveyed lead-ins, 120 fitted parking positions, 116 bridges, 26 apron
polygons and 70.1 km of taxi centerlines. The 95 holds come from the survey.
Lamp placement, aircraft stays and ground service are modeled. Seven rapid
exits follow mapped taxi lines. A continuous gate-to-runway trip still needs
crossing rules, connected paths and an available stand for the same aircraft.

The combined release passed 34 focused Blood tests, the LA worker replay,
Chrome movement, resize and restart, and the full 246-file ASCII gallery check.
The new pushback clip and the terminal, departure and weather frames were
captured from the public survey. Refresh the hosted build after merging.

### LAX lighting and airline colors

The [LAX model](tools/terrain/LAX.md#aircraft-lights-and-color) uses shared
flight phases and paint. The Mac release passed 20 guarded LAX and KLAS
checks plus five printable views covering daylight, evening, both runway
pairs, the terminal and a departure. The LA WebAssembly build succeeded.
The follow-up on December 30 integrated the beach weather correction
and checked the 32 dated browser replays against native Blood. Headless
Chrome passed local hosted tests for the dated and seasonal views, pan,
zoom, resizing, animation, clock changes, return to live and restart.
The worker exercises the LAX departure, a later frame and exact rewind.
The [takeoff](docs/gallery/la-takeoff.gif) and
[storm](docs/gallery/weather-la-lax.gif) loops now use those public
surveys. All 244 gallery files passed the character and crop checks.
The weather capture imports the same terrain adapter in the gallery
and standalone builder.

The terminal apron is still visibly sparse. Survey gate lead-ins, lighting
and connecting taxiways before extending taxi, turnaround and pushback.
Keep live flights separate from simulated bookings.

### Combined desktop and Baker verification

This tree joins the Linux desktop work in #174 and the [Baker
camera](docs/world/BAKER.md#follow-the-boulevard) in #175. The regional
desktop controls in [Desktop](docs/world/DESKTOP.md) apply to Linux.
The Mac wallpaper still presents the Vegas camera. The Mac command line
can render LA, the drive and Earth separately.

The Apple Silicon release passed 2,985 guarded tests, 656 full printable
frames, five fixed views with rewind and two 96-frame resize runs. Two
signed window runs passed with four backing sizes. In the last run one
submission gap reached 66 ms. The browser worker and local Chrome build
completed the drive, including 48 reference views and the Baker camera.
The Spring Street stop changes the default journey to 15,883,682 ms.
The updated timing and frame checks use native Blood output.

Next, connect the Cocoa window to the shared atlas and LA survey without
changing click-through or the held Vegas view. Invalidate cached upload
rows on both scene transitions. Exercise zoom, drag, return to the Strip,
restart, missing maps and the weather clock in a signed build before
claiming desktop parity. Check Linux and the published viewer separately.

### Beyond I-15

[Explore the Mojave offline](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-regional-20261229/Regional.html) or compare
[the two relief surveys](docs/world/MOJAVERELIEF.md) at the same hour.
The 50 m terrain now reaches all 49,152,000 sample centers in the
384 × 320 km region. [Seven traces and custom stops](docs/world/MOJAVENETWORK.md)
use public road centerlines across three counties. The existing drive
continues to use its own measured lane geometry.

All 25 new road frames matched on macOS and Linux. The offline browser
test matched 52 native views and repeated selections, including recovery
from disconnected stops. The 200 m survey and the older 50 m corridor
file remain usable. [Next steps](docs/world/README.md#connect-the-valleys-passes-and-roads-between-the-two-cities)
continue with the [Baker Boulevard camera](docs/world/BAKER.md#follow-the-boulevard).

The optional camera follows 109 points between two southbound ramps.
It passes within 25 m of the thermometer. All 45 Baker captures matched
on Mac and Linux. The browser reproduced the same day, night, section
and elapsed views. Both joins preserve the freeway timetable and ordinary
view. Before the car can take this branch, reconcile the surveyed ramp
ends, verify lanes and implement the signal and through stop.

### Earth and the 96 regional skies

[Download the offline globe](https://github.com/xberenguer/mini-world-blood/releases/download/weather-earth-history-20261229/Earth.html) and
[compare two satellite scans](docs/world/EARTHCLOUDS.md#all-96-comparisons)
in a single forecast hour. All 96 recorded instants matched native Blood
in the browser test view. The 36 scans posted after scene time carry a
replay label. The wider and local satellite grids expire together.
Lossless Vegas and I-15 terrain transport frees room for the extra observations.
Check a live Pages deployment against the published digests and watch
cold-start time on slower devices before adding another archive.

### Stough Canyon and the Halloran queue

Compare [Burbank's open trail and heat closure](docs/la/STOUGH.md).
At [Halloran](docs/world/SHADOWMTNS.md#same-car-two-temperatures), the
same car waits through dawn as the nearby station reports cooler air.
Seventeen hourly USDA readings cover six drive comparisons. The readings
describe air at the station. Queue movement and walkers are simulated.
On Earth, the eight named comparisons now hold their GFS field to the
hour boundary. Both satellite grids expire 20 minutes after acquisition.

The [offline viewers and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-trails-20261229)
rebuilt from 36 pinned inputs. All six files matched after download.
macOS passed 2,502 checks and Linux passed 2,497. Both rendered 525
printable frames and all 374 paired frame hashes agreed. The signed
window passed animation, four backing sizes and a restart. Both browser
editions passed 32 dated LA scenes and 48 drive frames. The gallery
rebuild preserved the previous 93 regional captures byte for byte.
Recheck the public site after deployment. Next, extend the Earth archive
to the other dated regional scenes. Fetch only the selected hour and keep
late satellite postings distinguishable from what was known at the time.

### Two Sundays at Griffith Park and the September flood at Jean

Compare [the postponed race and the March start](docs/la/GRIFFITHRUN.md),
then [follow the same car through the Jean diversion](docs/world/JEANFLOOD.md#follow-the-same-driver).
[Independent sections](docs/world/DRIVESECTION.md) also allow a precise start
farther along the highway. LA now shares the measured I-10 planting layer
with the drive. In Las Vegas [watch the turf and the jets](docs/STADIUMFEBRUARY.md)
at Allegiant. The event dates come from records. Individual movements,
the waiting spot and the exact flyover path are modeled.

The [observation archive](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-foothills-20261229)
contains 96 regional scans and 7,599 station reports over 22 intervals.
Checks matched all 11,796,480 rain samples, including 3 unavailable cells.
The two race mornings have scans every eight minutes. The [offline viewers](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-sundays-20261229)
rebuilt identically from 36 public inputs. A fresh download verified all
six release files.

All 346 fixed frames matched on macOS and Linux. Guarded runs passed 2,493
and 2,488 tests respectively. Both verified 525 printable ASCII frames.
The signed Mac app passed animation and four backing sizes. The browser
checks covered both Vegas maps at 13 cameras, 93 LA cameras and 30 dated
replays, 48 highway cameras and both Earth builds. Vegas and Earth live
checks each received 19 of 19 replies. The guide check covered 261 guides
and the gallery verified 231 files. The Pages compiler install only requests
missing tools and now limits network retries and total wait.

Next show the nearby air station, observation time and distance along I-15.
Keep radar gaps distinct from a measured zero. Compare the Stough Canyon
trailhead before and during the March 2026 heat closure.

### Two February Mondays at the same crossings

[The Rio Hondo](docs/world/RIOHONDO.md) shows the same stretch of channel
from the LA camera and the interstate. Compare the high flow on February 5
with February 12, 2024. See [Buena Park](docs/la/BUENALOOP.md) and
[Kyle Canyon](docs/KYLEWATER.md) for smaller changes on the ground.
The [observation archive](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-rivers-20261229)
holds 64 radar and satellite comparisons and 7,437 station reports.
Water extent between measured points, individual vehicles and people are
modeled. No personal locations or artwork ship in the archive.

All 315 desktop frame pairs matched, with 525 printable ASCII frames
on each platform. Guarded tests passed on macOS (2,468) and Linux (2,463).
Chrome covered 11 native Vegas comparisons, 93 LA cameras and 27 dated
LA scenes, plus 48 highway cameras. Live Vegas and Earth completed all 19
requests each. The [three offline viewers](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-valley-20261229)
rebuilt identically from 35 public inputs. All six published files matched
a fresh download.

Next compare the plants and ground on each bank from the highway and city
views. Extend the observation windows around Griffith Park and check how a
driver waits through the September flood at Jean.

### Dust, closures and a postponed opening

[Follow the February dust](docs/world/TRIPDUST.md) from the airport to the
[state line](docs/world/PRIMM.md). The measured visibility and road
notices set the scene. Individual waits and brake lights are simulated.
Compare [First Friday a week apart](docs/ARTSQUARE.md), the
[Aviators rainout and doubleheader](docs/AVIATORS.md#the-september-2023-rainout),
and [the pool at Wiseburn](docs/la/WISEBURN.md).

The [observation archive](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-crossings-20261229)
contains 7,437 reports from 32 stations across 21 intervals and 59 regional
snapshots. Eight [Earth comparisons](docs/world/EARTHCLOUDS.md) share
the regional cloud observations. The web drive and LA share two files,
saving 7,480,657 bytes on Pages. The three
[offline viewers](https://github.com/xberenguer/mini-world-blood/releases/tag/weather-routes-20261229)
still work independently. Two builds matched, and all six release files
passed a fresh download check.

**Checks.** All 278 native comparison frames matched on Mac and Linux.
Release tests passed on both systems, 2,434 on Mac and 2,429 on Linux,
plus 525 ASCII frames on each. The Mac repeated the fixed camera after
animation, four backing sizes and restart. The staged Vegas browser
matched eight new opening frames against native. Chromium passed 93 LA
cameras, 22 dated LA replays, 48 highway cameras and 18 highway replays
in both editions. Live Vegas and Earth completed 21 and 20 requests.
All 7,249,920 radar samples matched, including three missing returns.
The gallery check passed 3,050 frames in 190 files.

**Next.** Compare El Monte river flow before, during and after the storm.
Check the Buena Park ride closures and the reported Alexander Road
closure against the weather at their own locations.

### Weather on the road, at the coast and in the city

Watch [three Saturdays north of Jean](docs/world/JEAN.md). In the
September downpour, tires throw spray and vehicles slow down. The
speeds come from a road detector. The drivers, spray and changing road
surface are simulated. Compare [floodwater on Ivanpah Dry Lake](docs/world/IVANPAH.md)
on a later satellite pass.

In Southern California, follow the [backup on I-210](docs/la/ARCADIA.md),
[waves at Cabrillo](docs/la/CABRILLO.md) and [a canceled Pasadena market](docs/la/VILLAPARKE.md).
[The weather guide](docs/world/WEATHER.md) links each example to its camera,
clock, observations and limits. LA and the drive include 46 regional
snapshots and 6,297 station reports from 15 separate intervals. Earth
includes the two February scenes with matching global fields.

**Checks.** Mac and Linux matched all 218 comparison frames and passed
525 full-screen ASCII checks each. The release tests passed on both
hosts, 2,402 on macOS and 2,397 on Linux. The Mac ran a fixed frame,
animation at four window sizes and a restart. The hosted and offline
browser builds matched 93 ordinary LA cameras plus 19 replays and 48
ordinary drive cameras plus 13 replays. Earth and Vegas also retrieved
live observations. The gallery passed 2,497 frames in 163 files.
The three [offline viewers](https://github.com/xberenguer/mini-world-blood/releases/tag/city-storms-20261229)
rebuilt byte for byte. All six published files matched their hashes on
download.

**Next.** Compare archived wind, dust and traffic near the state line.
Check the canceled September ballgame against the next day's doubleheader.
Make room for more dates by sharing identical observation files on the
website. Keep each offline viewer self-contained.

### Check a storm at ground level or from Earth

The [live desktop modes](docs/VEGASWEATHER.md) now read NOAA radar
and GOES-West clouds away from the drawing thread. Move around to sample
different one-kilometre cells. A local scan wins at its own clock.
An old reply cannot follow a time jump. Choose a [weather replay](docs/VEGASWEATHER.md#replay-a-storm)
on either desktop to look further back. Missing records leave gaps.

[Look down on both cities](docs/world/EARTHMOJAVE.md) and compare the same
view during and after the storm. The global layer uses an hourly model.
GOES-West measurements add detail where available. A fixed regional
survey supplies mountain relief, city outlines and coastal water.
Vegetation, snow frequency and night lights on this layer are seasonal
or typical values. The survey reaches the western end of Lake Mead.

* At [Playa del Rey](docs/la/BALLONA.md#playa-del-rey) follow the
  changing shoreline past the jetty. The tide is fitted to observations.
* Compare [the river at Victorville](docs/world/VICTORVILLE.md),
  [snow beside the Halloran queue](docs/world/HALLORANGROUND.md) and
  the open lane markings in Barstow. Stream width and snow margins are
  modeled. They cannot establish the condition of a travel lane.
* Watch [umbrellas in two neighborhoods](docs/VISITORRAIN.md),
  [westbound traffic bunching](docs/BELTWAY.md#one-rainy-monday-between-gilespie-street-and-las-vegas-boulevard)
  and [practice resuming](docs/CLUBRAIN.md). Records support the events
  or measured intervals. Individual movements are simulated.

**Checks.** The two native hosts matched all 192 comparison frames.
Both passed 525 full-screen ASCII checks. A real request during a seek
was discarded and both returned the same dated radar and cloud cells.
The Mac checks covered fixed frames, motion, four sizes and restart.
Served and offline browser tests covered 93 LA views plus 14 replays,
48 highway controls and Earth gestures with missing layers. Three offline
downloads rebuilt identically from 35 verified public inputs.
The gallery check read 2,248 frames and 28,533,474 cells across 143 files.

**Next.** Add the missing station and grid times for the February 6
coast, river and practice scenes. Match traffic volumes and speeds
only where the reporting lanes cover the surveyed carriageway. Include
a dry lakebed comparison outside February and verify the city clocks
against the same measurements as the route.

### Watch the February 2024 storm reach the road, creek and coast

[Try the five Vegas replays](docs/VEGASWEATHER.md) ·
[Ride through a closure](docs/world/HALLORAN.md) ·
[Collect sandbags in Long Beach](docs/la/VETERANS.md) ·
[See the remaining boom at Ballona Creek](docs/la/BALLONA.md)

The [Nellis Boulevard gauge](docs/FLAMINGOWASH.md) supplies 631 paired
readings. At the same local hour two days apart, flow rose from 3.72 to
643 cubic feet per second. Compare the [northbound counts at Russell](docs/RUSSELLFLOW.md)
and [Allegiant’s field cover](docs/FIELD.md#a-rain-cover-for-february-5-2024).
The closure reports on I-15 control the affected lanes independently
of each radar scan. The queue, stream surface and people are animated.
The [source guide](docs/world/WEATHERARCHIVE.md) separates measurements,
reports and inferred timing.

The hosted Vegas viewer can request radar and cloud data at the chosen
clock after opt-in. On the staged page, a current request and a February
2024 request returned different scans. The storm example showed 1.40 mm/h
and 100% cloud. No requests started after reset. Both new
[offline downloads and the gauge](https://github.com/xberenguer/mini-world-blood/releases/tag/storm-replay-20261229)
matched the published checksums. The desktop uses recent station reports
and local replay files.

On macOS 2,323 tests passed and on Linux 2,318 passed. All 160 paired
native frames matched, including 132 unchanged controls. Both builds
passed 525 printable frames. Mac checks covered four sizes, restart,
five weather choices, clock steps and return to live time. Served and
offline Chromium checked 93 LA views, 14 LA replays, 48 drive views,
the reported closures, rewind and release. The gallery verified 1,932
frames and 233 guides.

Next, bring on-demand radar and satellite data to the desktop, check
cloud continuity at globe scale and compare measured tides and modeled
snow cover with the road and coast replays. Preserve dry readings, gaps,
offline playback and manual navigation.

### Follow a winter storm from space to the street

[Replay the February 2024 storm](docs/world/WEATHER.md) ·
[Wind hold at Bellagio](docs/BELLAGIOWIND.md) · [Sources and date ranges](docs/world/OBSERVATION-SOURCES.md)

The browser viewers can use the same dated stations and regional radar
and cloud values. The Earth comparison uses two of the 18 regional
scans with global model fields and wider satellite coverage. LA and the
interstate can request stations for other dates. The live desktop can
use recent Vegas observations during its 24-hour preview. Missing data
leave simulation in place. The four viewers still open separately.

On macOS 2,285 tests passed and two Linux-specific tests were skipped.
On Linux 2,280 passed and seven macOS tests were skipped. All 52 LA, 76
road and four globe frame hashes matched between the native builds.
The Mac checks passed 525 printable frames and two 96-update window
runs across four sizes. Linux checked every metre of the route and
78 full frames. The two Chromium editions passed 93 LA cameras plus
11 weather scenes, 48 drive views, the Earth comparison, controls and
restart. The Vegas preview survived a corrupt archive and a retry.
The gallery verified 1,660 frames, including the empty stadium and the
race moved ahead of the rain. A clean offline rebuild with the 34
registered public inputs produced three identical downloads.

The [Pages build](https://github.com/xberenguer/mini-world-blood/actions/runs/52529663356)
published 980,542,237 bytes. All 37 streamed assets matched staged data
after decompression.

### Drive from the Las Vegas Strip to City Hall in LA

[Start at Flamingo Road](https://xberenguer.github.io/mini-world-blood/drive/) or
[see the checkpoint and freight train](docs/world/DRIVE.md). The same car
follows 427,323.74 m of connected pavement. The 7,020 tiles contain
classified ground at 8 m, terrain at 32 m, seasonal samples, street
geometry and 119,261 measured roof solids. This is an opt-in trip. The
regular desktop and city maps keep their manual cameras.

Both native hosts passed 128 focused tests and checked all 427,324
metre positions, 78 full ASCII frames and a forward run sampled every
second. All 26 comparison frames matched on macOS, Linux, offline
Chromium and staged Chromium. Both browser players arrived at Broadway
at 900×. Checks included a rewind through Jean, the six-second station
hold, Cajon freight, daylight saving time, resize, restart, malformed
downloads, and all 73 public gallery files.

To make room on the website, five LA layers use lossless predictors.
All 18 decoded hashes and 93 reference frames matched the original
viewer. Staging saved 12,863,414 bytes including the page. A local cold
decode rose from 1.38 to 2.04 seconds. The work runs once per load.

Next, improve the land between towns. Resolve drainage, cuts, ridges,
plants and shadows at finer scales. Use independently dated weather
for LA and the valley with explicit gaps on replay, preserve the
offline view and align cloud cover across map scales. Survey the other
carriageway before introducing an interactive return journey.

### Shadows from low roofs, airport traffic and the edges of LA

[Compare the same street at 9 AM and 3 PM](docs/la/YARDS.md). The
[coastal edition](https://github.com/xberenguer/mini-world-blood/releases/tag/la-coastal-20261229)
adds 621,106 Orange County building records, 9,383 northern outlines,
the first 204 repaired outlines, and 2,619 additional measured heights
for existing northern records. Heights and finishes can still be absent.
The [northern audit](docs/la/NORTHBUILDINGS.md) lists the remaining holes.

The 48 × 24 km yard layer distinguishes material at 8 m and overhead
foliage in 4 m quadrants. It complements the finer central districts.
[Grand Avenue](docs/la/CONCERTHALL.md), [Dance DTLA](docs/la/MUSICCENTER.md),
[Ferraro](docs/la/FERRARO.md) and [LAX](tools/terrain/LAX.md) have dated
replays. Aircraft traffic and the action at the events are modeled.

Checked the two native hosts and offline browser against 93 public
frames, with a separate local-only artwork pass. All 34 LA gallery
files passed the complete-cell test. The Las Vegas browser decodes
the original ridge data from a lossless row difference, saving
26,681,796 bytes on the hosted site.

Next, carry one car from West Flamingo Road to North Broadway on
the continuous I-15, I-10 and US 101 route. Keep the existing city
cameras stationary until the user chooses a drive. Expand measured
canopy toward the north and east, then revisit the remaining LA
outlines where dated heights can be verified.

### From Downtown LA to the coast

[Explore Los Angeles](docs/la/README.md) or open the
[offline neighborhood release](https://github.com/xberenguer/mini-world-blood/releases/tag/la-neighborhoods-20261229).
The [regional pass](docs/la/BASINBUILDINGS.md) adds 2,641,552 building
records to the three central districts. The 128 × 96 km ground extends
beyond the building survey. [Freeway traffic](tools/terrain/LA_REGIONAL_TRAFFIC.md)
uses measured traffic volumes. [Holiday Ice](docs/la/PEACOCKPLACE.md)
and [Coliseum game days](docs/la/COLISEUM.md) follow dated schedules.

All 49 public frames matched on macOS, Linux and Chromium. Both native
builds passed 101 targeted tests. The offline viewer and data archive
matched the files retrieved from GitHub. Next up are the remaining
county boundaries, LAX, the Bunker Hill cultural district and the
camera transition between the [Earth and city](docs/world/README.md).

## 28 December 2026

### Freeway lights and bridge edges

The [regional road update](docs/REGIONALTRAFFIC.md#freeway-lighting-and-pavement) adds 300 mapped lights and joins 67 pairs of strokes on continuous roads. High masts cast a softer light onto nearby pavement at night. By day the shoulder ends at the outside of a raised crossing, with the highlight on the deck. The survey also keeps cars behind the earlier building outlines on machines using the smaller building download.

### More buildings and a check on night lighting

The [expanded neighborhoods](docs/OUTERHOMES.md#what-the-data-can-tell-us) now include 214,334 additional outlines. The new edition adds 17,097 of those and uses source heights for 140,470 buildings. The [regional audit](docs/REGIONALTRAFFIC.md#finding-places-to-check-at-night) separates missing measurements from empty sections. It now counts roofs on both sides of each section boundary.

### Keeping streets and roofs aligned during a pan

The [offline panning check](docs/OUTERHOMES.md#install-or-reproduce) matched 692,772,990 overlapping ground samples across 810 comparisons on each of macOS and Linux. A separate check of the displayed frames compared the six outer blocks and four approaches to the original city at 9:30 a.m. and 2 a.m. on December 28. All 46,267,200 pixels in the shared complete 5 × 7 cells agreed after a move of 520 by 518 pixels. The display clips the top and bottom rows, so those partial letters were excluded. Repeat the check after updating the six map files or changing the tile cache. Check actual roof coverage separately at the two subdivisions below.

### Northbound Horizon exit and outer blocks

[Follow one car down Exit 20](docs/OUTERHOMES.md#take-exit-20) from the approach to the last split. An ordinary simulated week now routes 18,900 of the existing 532,000 freeway reservations down this ramp. The [hourly report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030899.pdf) supplies the observed traffic pattern. The guide identifies the ten missing hours and the modeled braking, timing and end of the route. Check the junction beyond the ramp against turning counts and signal phases before extending the trip.

The roof renderer skips rows north of the farthest possible shadow and avoids reserving surfaces when a neighboring section contributes nothing. In a comparison against the previous renderer, all 2,191 nearby sections matched in four light settings, including two long casts. Across five runs on one Mac, median time spent in this pass fell by about 5–13% depending on lighting. This measures the roof pass alone.

The Mac and Linux guard suites passed 1,763 and 1,758 checks respectively. In the staged browser, 41 regional replay links and 529 original city links opened at the recorded camera and time. The regional gallery check decoded 1,256 frames. Two previous full views changed at the exit, so their image links have fresh versions.

Two places to revisit are [Ridgeland Street and Thorntree Avenue](https://www.openstreetmap.org/way/724298581) at `-6988 -7324` and [Flowing Breeze Street](https://www.openstreetmap.org/way/630884221) at `14070 6268`. In a 56 × 48 sample area centered at map coordinates `-2858 -3245`, 35 otherwise plausible outlines fell below the 2021 built-up threshold. A [county land-use check](https://maps.clarkcountynv.gov/arcgis/rest/services/GISMO/Address/FeatureServer/2) confirms [single-family parcels](https://www.clarkcountynv.gov/assets/documents/government/assessor/final-land-use-code-table.pdf) there. Parcel boundaries alone cannot establish a roof or construction date. Compare recent independent outlines on both streets before revising the six-layer survey. Keep existing roofs, water and mapped pavement clear.

### Outer neighborhoods and Henderson traffic

[Visit the new blocks](docs/OUTERHOMES.md) and [replay the freeway](docs/OUTERHOMES.md#past-college-drive). The six-layer survey adds 197,237 building outlines. At 4,441,907 distinct ground samples the offline audit found no conflict with road cores, roof tags, water tags or the original city. The road finish keeps the mapped width through the neighborhood layer. The Speedway now has pit road and three frontstretch seating sections.

The four new cameras each gain between 4,417 and 7,568 building outlines. The [survey notes](docs/OUTERHOMES.md#what-the-data-can-tell-us) separate these counts from the existing buildings. The guarded suites passed 1,758 checks on macOS and 1,753 on Linux. The Mac, Linux and local browser builds matched on 132 expansion test frames and 52 original city test frames. All 568 guide links opened at their recorded camera and time in a clean browser session. The four new cameras reused their terrain tiles throughout the fixed-camera day and evening tests.

Next, check recent subdivisions where the land-cover year disagrees with the outlines, then verify more through roads and ramps against counts. Keep the annual volume, hourly samples, and estimates of individual movement separate. Preserve manual panning and whole-cell ASCII captures on every host.

### Scenes in the guides

The [place guide](docs/EVENTS.md) and [replay calendar](docs/REPLAYS.md)
now show the scenes alongside their times. Follow the same car [in and
out of a space](docs/HOUSEHOLDS.md), visit the [South Point shuttle](docs/SOUTHPOINT.md)
or browse [all 56 Sphere designs](docs/SPHERE-SHOWS.md). The Home animation
presses the shared camera key and checks both travel and landing. Offline
aircraft and Lake Sahara exercises stay separate from public camera links.

For the next venue, choose a recognizable before and after, record its
time, and check the finished [ASCII frames](DEVELOPMENT.md#ascii-gallery)
with and without animation. The public gallery contains captures only.

### Tropicana and the Southeast

The [Tropicana replays](docs/EVENTS.md#tropicana-and-nearby-stops) separate three dated restrictions. The single eastbound lane by OYO belongs to March and April 2024. The [reports reviewed](docs/TROPICANA.md) did not confirm a December 2026 repeat. The gas work is westbound on its reporting date. The ballpark power work leaves equipment in place overnight on Frank Sinatra Drive. Compare the parked trucks with an active [freeway crew](docs/I15WORK.md) and five [South Strip bays](docs/WORKZONES.md). On the stadium site, the [long working arm and short brace](docs/BALLPARK.md) now turn together.

Start at [The Orleans](docs/ORLEANS.md), find the [Decatur pickup window](docs/DECATUR.md) and wait for a [hockey shuttle](docs/PUBSHUTTLE.md). Farther east, the [Route 202 detour](docs/RTC202BRIDGE.md) uses RTC trip times. Look for [disc golf](docs/DISCGOLF.md) at Sunset Park and compare the two seasons at [Opportunity Village](docs/OAKEY.md). The [Airbus lamps](docs/AIRBUSLIGHTS.md) use type-specific positions on the taxiway and runway. All new animation runs in shared Blood. The guide now has 161 entries with 208 timed links and the [close-up index](docs/WATCH.md) has 51 animations.

The first cross-platform comparison matched 706 fixed Mac and browser frames. A separate redraw check caught the missing parked equipment in the test's reference view at two adjacent camera positions. Restoring that layer in the independent projection fixed the comparison without changing the display. For the next update, check the next county work plan, verify any new Tropicana lane restrictions against dated notices, and compare transitions between adjoining work zones with both past and current clocks.

### West of the Strip

[Summerlin](docs/SUMMERLIN.md) and [Desert Shores](docs/SHORES.md) extend the same camera to the second western survey. The [first six-map release](https://github.com/xberenguer/mini-world-blood/pull/120) passed 1,519 guarded checks on macOS and 1,514 on Linux ARM64. At fixed times with live observations off, all 509 staged browser frames matched the Mac. Both desktops passed animation, resize and restart checks. The [Sphere examples](docs/SPHERE-SHOWS.md) cover each simulated design twice. An optional private recording takes precedence where installed.

Follow the [December 18 parade team](docs/PARADE.md) below the ballpark. On a Sunday look for a [reader leaving St John’s bookstore](docs/BOOKSTORE.md). Compare the two [Spanish Trail pools](docs/GATEPOOLS.md) in winter and summer. These three scenes bring the [field guide](docs/EVENTS.md) to 152 entries with 171 replay links. Keep dated exceptions tied to the published season. Recheck the [calendar](docs/CALENDAR.md) before adding a new year.

The [short shadows](docs/SHADOWS.md) now sample matching height and coverage on both western sheets. A comparison at the seam and outer edges matched 100 moving and fresh camera pairs over 400 full ASCII frames. The [public survey](DEVELOPMENT.md#ascii-gallery) passed a separate 291-frame check. Ten gallery files changed with the new light and screen behavior. Every one of the 31 files passed the post-encoding ASCII check.

[Loading a new map](docs/BROWSER.md#timing-map-preparation) interrupts motion for less time. The median worst gap across four sheets fell from 279 to 61 ms in the browser comparison. That still misses a 33 ms frame. Profile the remaining gaps on a physical phone, check the displayed frame during large cross-map jumps and test the [Mac launch](docs/UPLOAD.md#comparing-signed-starts) on a second display.

### The Sphere with or without a recording

[All 56 designs](docs/SPHERE-SHOWS.md) now have an individual Home replay. The day, clock, time zone and daylight determine the simulated show. Valid local packs still play their own frames at source speed. No recordings ship with the project. Keep both paths when integrating new playback work.

The signed Mac build of f9f8662 passed 70 targeted checks, 216 full ASCII frames and a 96-update resize and animation run. A second render at the first instant reproduced the original screen after a 1.5-second jump. The expanded schedule check includes December 31 so it can exercise the countdown. For each guide entry, the new test checks the design and motion inside the glass, excluding reflections. Check the local recording override against a documented pack when one is available.

### Follow the sun at Home

The [sun guide](docs/SHADOWS.md) compares a tower at the same hours on both solstices. Central ground and both bordering strips now receive daylight casts from the same registered height field that shades the outer districts. Separate Paris receivers, lamps and pre-existing roof detail keep their own lighting. [Ethel Pearson Park](docs/PEARSONTREES.md) uses the shared low-sun limit. Remaining work includes shorter house shadows at high elevations of the sun, older painted casts without matching open ground, and Downtown’s fixed landmark shading.

The [animation guide](docs/WATCH.md) pairs 30 close-ups with matching whole views. The [dated calendar](docs/REPLAYS.md) gives 118 additional times and camera positions. The [detail list](docs/DETAILS.md) describes how to find each scene. The [ideas page](docs/IDEAS.md) keeps proposals separate from features in the release.

### Where to look and what to check next

The earlier [field guide](docs/EVENTS.md) had 142 entries and 121 distinct, paired browser and desktop replays. The [calendar](docs/CALENDAR.md) had 36 checks. Start with [the new stops](docs/EVENTS.md#neon-and-the-growing-year). Entries 16–21 now describe arrivals, departures and queues at the Sphere. The recording-only version needed a verified local LED4 recording to light the display. The simulated designs returned in [#119](https://github.com/xberenguer/mini-world-blood/pull/119). Entry 116 is a training-flight diagnostic.

[Aircraft changes](https://github.com/xberenguer/mini-world-blood/pull/113) added detail to airframes, lights and movement. The [Gold Coast replay](docs/GOLDCOAST.md#route-202) revealed a browser-only gap. A compact sunlight layer hid Route 202 at that stop. The [fix](https://github.com/xberenguer/mini-world-blood/pull/115) restored all three missing character cells. The [published build at a92b738](https://github.com/xberenguer/mini-world-blood/actions/runs/52246482619) matched all 209 offline browser and Mac views, including the illustrated Strip and western survey. The 73 paired Mac and Linux views also matched.

[Playing fields, illustrated gardens and the Spring Valley dog run](https://github.com/xberenguer/mini-world-blood/pull/116) extend the same shared renderer. The new checks found 8,831 supported grass samples at 16 playing fields and registered 14,165 planted samples in the illustrated map. Keep testing custom illustrations and synthetic pitches for unintended changes. Check the dog run on a cool weekend afternoon, a weekday and in summer heat.

At `018f8ac`, macOS and Linux ARM64 passed 1,448 and 1,443 guarded release tests. Both matched on all 97 fixed views and passed animation, resize and restart checks. The full ASCII sweep covered 180 frames and 21,934,080 cells. The staged illustrated browser matched all 233 Mac frames, or 992,542,720 pixels. Comparisons used identical maps, timetables and times, with external observations disabled. The two gallery checks passed all 31 public files and all 86 illustrated site files.

The [hosted release](https://github.com/xberenguer/mini-world-blood/actions/runs/52248494602) matched the same 233 frames. All 121 guide links and 30 additional animation starts landed on the selected place and time, then advanced with the clock. The browser used a non-Pacific timezone during the test. The western map transferred once.

Next, keep the western edge continuous as Summerlin and Las Vegas Ballpark come forward. Recheck the public hours for the smaller park and neighborhood scenes. Track dated changes separately from recurring activities.

### A continuous landscape toward Los Angeles

The next scale is the entire corridor between Las Vegas and Los Angeles. Start with a separate regional view and use it to check the terrain, the interstate, sunlight, seasonal vegetation and nighttime exposure across state lines. A 200 m regional sample cannot establish a storefront, driveway or individual tree. Preserve the detailed valley at its existing scale and keep the regional survey optional. Track the measurements, the gaps between years and any simplified geometry before advertising coverage.

## 27 December 2026

### Ethel Pearson Park and the Neon Museum

[Park trees](docs/PEARSONTREES.md) at `-1700 -3170` compare 19 independently supported planting sites with the original park ground. Try July and December. The [Neon Boneyard](docs/BONEYARD.md) at `-1452 -3300` has daylight visitors, ground lighting near sunset and a quiet, lit yard after closing. Its current-site model needs a dated update when the move is announced.

The integrated build passed 280 selected tests on macOS and 280 on Linux ARM64. The final grid check covered 130 frames. All 102 paired park replays matched after cache resets, including the moving camera. Six more tree locations need independent confirmation. Keep the public survey and illustrated edition in sync when testing the next browser release.

### Seasonal ground and Spanish Trail

Start with [the growing-year notes](docs/GROWING.md) and the [Spanish Trail year](docs/gallery/spanish-trail-year.gif). The calibration covers 155 monthly panel observations on 58 dates. The public district map registered 924,725 exposed samples in the initial four-sheet trial. No new map downloads are needed for an installation with matched sunlight and terrain.

On the first test build, all 540 public frames were printable. The 180 views covered 12 individual months, leap day, both clock changes, a year boundary, cloudy conditions and nine cameras. Each was checked when first shown, held, and after forcing a redraw. Nine fixed comparisons against the identical renderer with the response disabled changed zero night pixels. On one Mac, medians of three isolated runs at Spanish Trail were 0.126 ms held, 2.880 ms in a slow pan and 8.628 ms forcing the entire crop new each time. The same runs with the response disabled took 0.125, 2.882 and 7.302 ms. These exclude display uploads.

The [browser release at 13f0443](https://github.com/xberenguer/mini-world-blood/actions/runs/52241187460) included the district, manual replay links, Route 201 and the Springs Preserve train. Its 157 browser frames matched the desktop and its 33 Linux comparisons matched the Mac. That release predates this seasonal work, the keeper at the Flamingo, the Gold Coast approaches and Desert Breeze.

For the next integration, build from the combined source, including the current gallery tools. Use the same five verified surveys on both hosts. Check the January and July cameras and both sides of the western join, then compare the browser at the same times. Keep the simulation offline-capable and scenes fully ASCII. Follow up with registered Strip planting, species-specific park trees and verified natural sports turf. Keep uncertain pitches unchanged.

### A year in Las Vegas

The [field guide](docs/EVENTS.md) describes 123 details in the illustrated preview at `0af59a1`, including 73 fixed replay examples. It distinguishes dates, simulated chance, routines, optional reports and features limited to diagnostics. Separate entries cover the newer parks, festival and South Durango. The [calendar register](docs/CALENDAR.md) tracks 20 checks for dated changes and source gaps. The project now keeps a contributor on small discoveries and treats seasonal realism as a continuing goal.

The [illustrated release](https://github.com/xberenguer/mini-world-blood/actions/runs/52236876360) matched the desktop on 148 fixed views totaling 630,456,320 pixels. Both used the same map, dates and schedules with observations off. Desktop and phone browser checks passed. The native release passed 1,330 guarded tests on macOS and 1,325 on Linux ARM64 and matched all 20 paired views. The desktop stayed at its held position.

Next check the Springs Preserve train, measure how vegetation varies through the year and confirm the closest calendar deadlines. Keep examples and proposed activities separate.


### Western travel and motion in the browser

The [browser changes](https://github.com/xberenguer/mini-world-blood/pull/85) keep the prior view while the western map arrives. With matching local artwork, five map layers and the same 785 trip patterns, the preview at `040ac07` matched the Mac image in 100 full frames (425,984,000 pixels). These included approaches to both ends of 12L/30R, a stop on [Meadows Lane](docs/WESTBUS.md), a closed-door signal wait, a quiet street, and the return home. The comparison deliberately split all four bytes of the western checksum across separate transfers.

Chrome passed manual map limits, clock controls, reload, seven solar failures and five rejected western files. The late arrival after cancel did not move the camera. The public viewer still uses the public map unless matching private inputs are supplied.

Next, reduce the last frame cost of checking a completed western download, then retest a canceled jump and network interruptions.

### Printable gallery

Rebuilt the [20 stills](docs/GALLERY.md) and nine animated examples from the public survey. The rink, skaters, lights and credit go through the same 5 × 7 font as the city. [The gallery check](DEVELOPMENT.md#ascii-gallery) passed all 650 decoded frames and 3,328,342 cells. It rejected the previous rink and a third colour introduced into the final cell of a test animation.

For future scenes, check a full frame in motion and at rest. Regenerate any affected gallery views and inspect them at native size before publishing.

### Illustrated browser scene

Built [the illustrated edition](docs/BROWSER.md#illustrated-edition) in a clean Linux ARM64 directory. Both registered image planes agree with the reference desktop across all 8,519,680 bytes. The published RTC archive yields the same 785 trip patterns. A fresh browser loaded both without file selection. Phone and desktop checks covered the survey link, airport jump, manual override, time step, reset, reload, independent missing files, modified data, truncation and a stalled transfer. The source JPEG and personal files stay out of the release.

[The deployed preview](https://github.com/xberenguer/mini-world-blood/actions/runs/52230279169) at `3fa3e90` matched 124 fixed desktop frames across 528,220,160 pixels at the same simulated clock, with observations off. Chrome passed fresh desktop and phone-sized visits. Selecting the survey and blocking, changing, damaging or delaying either optional download preserved the expected scene. The matching preview uses a labelled simulated Sphere fallback in the absence of a local recording.

### Optional airport weather in the browser

[Use airport weather](docs/NWS.md) is off on a fresh visit. Blood validates a single public NWS reading and uses it for live exposure, cloud cover, wind and precipitation. The switch sends no device location. Moving the clock restores simulated weather.

The Linux Wasm build, 50 focused native release guards and 14 intercepted Chromium cases passed. A separate check used an actual KLAS response, entered a preview and returned to the current clock with one GET. Browser tests covered a phone-sized screen, the byte limit, interrupted and expired requests, late replies, clock changes, timeouts and reloads. Changing the weather back restored all 4,259,840 pixels at a fixed clock.

Next, recheck the opt-in and the response timestamp on the published illustrated build. Keep the desktop and web observation sources explicit when comparing live frames.

### Spanish Trail Country Club

[Spanish Trail](docs/SPANISHTRAIL.md) now spans the West and Valley surveys. Public course geometry, measured surface colours and clubhouse heights guide the scene. Daylight, wind and rain affect simulated groups and carts. A date-specific event uses the organizer's published start time. Older sheets still load and only matching areas show activity.

On macOS, 100 focused guards passed. All 143 moving and stationary ASCII frames matched cold redraws across current, older, mixed and Valley-only maps. The prepared survey passed the 80-frame ASCII check.

Debian ARM64 passed 144 focused guards and all 9,748,480 cells in the 80-frame check. The five rebuilt files matched macOS byte for byte. A full gallery refresh with the two new input digests reproduced all 29 committed files exactly.

Next, confirm course visibility when the browser attaches the West layer after the Valley. Compare the nearby public parks against their own surveys before extending this treatment.

### Echo Trail and Paul Meyer parks

[Spring Valley parks](docs/SPRINGPARKS.md) now use measured ground colors, mapped paths, seasonal water play, date-specific events and simulated visitors. Echo Trail retains its open land. At Paul Meyer, play and evening lights stay on the registered baseball field. The raised community center roof shades the lower section as the sun moves.

On macOS, all 125 focused guards passed. All 312 held and moving frames matched cold redraws, including 24 without West. The 80-frame ASCII check passed and the six district files retained their checksums.

Next, confirm that the browser's incremental West attachment and the Linux renderer produce the same field, roof and activity at the documented times.

### Memory during map loads

[Incremental northern decoding](docs/BROWSER.md) brought the Wasm allocation at the first northern frame from 269.81 to 207.19 MiB and after opening the west from 432.50 to 382.88 MiB. All 156 paired frames matched, including failed transfers and retries, the previous northern layer and missing sunlight data. The mixed-version check covered another 33 frames in each worker and program combination. Four paired browser launches had overlapping startup times.

Next, replay the five new layers with matching desktop inputs, then test the failed-load controls on the actual public build.

### North Las Vegas circuits and Meadows Lane

The western survey now shows [two Cessna types](docs/VGTTRAINING.md) practising daylight touch-and-goes on 12L/30R when using the simulated clock. The live feed stays separate. [Route 207](docs/WESTBUS.md) coaches use five published stop times on Meadows Lane. The dwell, signals and exact movements are simulated. The checked calendar ends on August 21, 2027.

After integrating the updated event calendar and parking rows, macOS and Linux ARM64 passed 151 selected release tests each. All 18 fixed frames matched across those systems, including both touchdown directions, boarding, a signal wait and a quiet street. Relative to the prior renderer, the quiet street and after-hours runway were unchanged.

Next, check clock transitions and the full browser presentation with the same inputs. Verify any additional ground reports against field pavement and avoid placing moving aircraft on the adjacent roads.

### North Las Vegas Airport and the western join

The [airport bake and renderer](docs/VGTHOURS.md) matched 13 frames and the full western cache on macOS and Linux ARM64. A held camera crossed a simulated pilot-light expiry and rewound. All seven frames matched cold redraws. A six-strip layout, cut twice through the airport, gave the same file as the usual four. This survey has 449 blue fixtures and 171 runway lights. Daytime and after-hours demand are modeled.

The [north](docs/NORTH.md) and [southern](docs/VALLEY.md) fixes recover roof and land-use context across the old survey boundary. The measured daytime change across the boundary fell from 22.87 to 19.15 in average absolute luma difference, compared with 18.85 for nearby columns. Regenerating all three earlier maps and the shared Sun file preserved the central south map and produced 595,785 ground corrections.

Next, compare the combined five maps, test daylight and after-hours seeks in the browser, and check the stationary Mac camera before updating the local preview.

### West valley rollout and the next comparison

The [public viewer](https://xberenguer.github.io/mini-world-blood/) at `d2e59ff` and the [native build](https://github.com/xberenguer/mini-world-blood/commit/1e3b464) reached all three western stops. The desktop release passed 1,147 macOS, 1,142 Linux ARM64 and 1,106 portable tests. The replay covered 708 activity frames, 140 held views and 70 release blends. Two native windows each animated through four backing sizes and 96 updates. The signed app also passed a restart with a held camera. One update in the signed launch check took 54.8 ms. The CPU timings in [the fleet comparison](docs/PERFORMANCE.md) exclude app startup, display transfers and presentation.

The hosted page passed the western trip, clock, manual tour and exit, phone layout and restart. With matched local assets, all 58 full frames agreed across native and browser builds. The two [western arterials](docs/WESTTRAFFIC.md), [business jets](docs/BUSINESSJETS.md) and [latest sign evidence](docs/STRIP-LIGHTS.md) are separate changes for the next comparison. In four fixed scenes the 525 changed pixels in each integrated sign frame matched the RGB differences on main exactly.

Next, repeat the five-map comparison with the [western edge correction](docs/NORTH.md) and test the lighting of the three North Las Vegas runways during tower and quieter hours.

### Browser travel beyond Downtown

The [browser](docs/BROWSER.md#reaching-the-west-valley) now streams North Las Vegas Airport, Springs Preserve and Lake Sahara on demand. The public staging build passed all three destinations, a manual crossing and return, camera cancellation, clock controls, seven solar failure cases and five rejected west transfers. With matching private inputs, all 58 frames matched the native renderer. The [Pages file list](https://github.com/xberenguer/mini-world-blood/pull/77) accepts both previous releases and the extra public survey.

Next, check memory use on a physical mobile device and measure map transition timing independently of network speed. A phone-sized desktop browser only checks layout and input.

### West valley, camera handoff and browser checks

The optional [western map](docs/WEST.md) adds 13,074,432 ground samples. Six guarded tests exercised coverage, camera bounds, manual destination selection, the final half sample of the left wing and checkpoint compatibility. The first complete Mac and Linux ARM64 renders matched all nine fixed frames and the new map file. Each platform passed 120 independent crop checks and 144 cold redraws.

The [live Mac camera](https://github.com/xberenguer/mini-world-blood/pull/72) now waits for a manual tour request. Its integrated successor at `26d3730` passed 1,099 Mac, 1,094 Linux and 1,061 portable tests. Both native window runs drew 96 updates across four sizes. The signed release confirmed a single held camera after restart.

The [hosted viewer](https://xberenguer.github.io/mini-world-blood/) at `2b08c7e` passed reload, manual movement, clock and local tower playback checks. With matching private inputs, 46 fixed browser frames matched all 195,952,640 native pixels. User artwork, clip packs, feeds and saved positions stay outside Git.

A second preparation using five different cuts matched all 84,983,844 bytes of the four-strip map. Both native builds matched eleven proof frames including the two [Lake Sahara outings](docs/SAHARA.md). The lake check rewinds each trip to an hour when boats are absent and verifies exact replay. The same signed camera and millisecond arguments can now be used on both platforms with `--view-proof`.

Next, verify late loading of west.bin in the browser, measure the join with the earlier map and connect surveyed traffic to the airport and preserve.

### Aircraft profiles and lighting

The [regional sample](docs/LIGHTTYPES.md) covers 712 hours of a 720-hour Pacific window. Within 25 nautical miles of LAS up to 12,000 feet, the 487-designator catalog recognized 990,137 of 1,051,796 observations. Another 61,179 had no type and 480 used the generic ULAC or ZZZZ codes. Within eight nautical miles the respective counts were 405,130, 20,668 and 53 out of 425,851. These are 30-second observations. Aircraft that remain in the area longer contribute more samples.

The shared renderer now distinguishes additional [engine layouts](docs/ENGINELAYOUTS.md) and [thirteen light aircraft](docs/LIGHTPROFILES.md). [Jet lighting](docs/FLIGHT-LIGHTS.md) follows simulated ground and flight phases. Reports do not identify switch positions or a specific paint scheme.

Next, check the last eight archive hours when available. Keep unknown reports generic and compare how these models read against the busy terminal backdrop in changing light.

### Unlit blocks and park lighting

A [night exposure curve](docs/NIGHT.md) keeps saturated lamps bright while lowering the gray floor in the city, fields and airport. The 17:41 Sunset Park view showed fields 8 and 10 in use and 9 quiet. The lit outfield samples dropped from median luma 69.9 and 67.9 to 41.4 and 35.3 in the field lighting comparison. The schedule and surface reflectance are simulated.

The 1,027 macOS release tests passed. The four updated portable proofs agreed on macOS and Linux ARM64. Next, test the same camera positions with separate daytime casts and apron lighting, including poses after a clock rewind.
### Surveyed building shadows

[Separate casts](docs/SHADOWS.md#keeping-casts-out-of-the-night-exposure) keep sun direction out of the night exposure. The corrected bake uses the same daylight, roads and height data. The registered sites, four New Year roofs, stadium events and 708 activity redraws passed both with and without the optional solar file.

Next compare dawn, noon, dusk and midnight, check partially clipped towers through a camera move, then confirm that the browser loads the same optional relief.

### Sunset Park night seam

The [shared radiance grid](docs/VALLEY.md#night-light) now includes 82 missing medians derived from 410 VIIRS monthly readings. A single world lookup covers the central view and all three surveys. A strip of airport pavement used to transition away from a distant cell at the edge of the original plate. Its two neighbouring samples now both read 67. All 28,016,640 day samples and the road metadata remained identical after a fresh bake.

The coverage test visits every ground position and checks overlapping exposures at eight joins. The release passed 1,023 macOS and 988 portable tests. Four fixed images matched on macOS and Linux ARM64. With and without the solar companion, the event and New Year checks passed, all four roof sites registered and the activity replay matched 708 redraws, 140 holds and 70 release blends.

Next, separate sun shadows from the night bake and check the same pavement after the shadow contrast pass. Rebuild all four companion files together.

### Browser launch

[Explore the city](https://xberenguer.github.io/mini-world-blood/) in a regular browser. The [release notes](docs/BROWSER.md) explain how to reproduce the public map, load personal artwork locally and verify a release. GitHub Pages built the Blood renderer and map from pinned public inputs on Linux x86-64. The published app passed a Chrome walkthrough from the Strip to Downtown and Sunset Park, with time shifts, touch movement and a clean restart.

Next, compare the locally supplied Strip and bus timetable with the desktop at fixed times. Check night water and shoreline lighting across the public view, then record frame intervals while the map moves.

### Combined city with 63 registered views

The [integrated sources](https://github.com/xberenguer/mini-world-blood/commit/a63092c277d9060f65090d1bf6778d9f82b5b9f5) combine the stadium and UNLV controls, aircraft types and fitted stands, operator colors, Symphony Park and the printable glyph cache. The release passed 966 tests on macOS, 961 on ARM64 Linux and 931 portable. Both hosts matched 65 ASCII frames, 121 valley redraws, 63 dated activity views, 648 activity redraws, 126 holds and 63 release blends. The stadium, New Year, RTC and Sway replays passed as well. The live deployment uses one feed client. The core simulator remains shared Blood code.

On the M4 a local timing build ordered the non-activating test window behind applications and buffered interval samples until the end of the run. It used the ordinary steady replay after 30 warm-up submissions. The central window delivered 600 updates in 10.000 s and the tour from Tropicana to KLAS delivered 600 in 19.995 s. The respective 99th percentile submission intervals were 17.67 ms and 36.01 ms with no gaps above 1.5 periods. Process CPU averaged 16.4% and 21.9% of a core. These figures include the AppKit upload. They exclude WindowServer and cannot measure the display itself. This is one run during other build work.

Next integrate the children's museum, test the faster camera projection and connect a party's parking, walk and exit queue. Preserve the same outcome through clock changes and camera holds.

### Aircraft colors and live coverage

[Aircraft colors](docs/airpaint.md) distinguish operating-carrier estimates, dated commercial fleet matches and modeled gate visits. Restricted data clears colors on delayed and fading positions. The LV menu and both hosts’ data checks report regional counts. They do not log individual aircraft.

Build `af4e431` passed 955 macOS, 950 Linux ARM64 and 920 portable tests. Ten standard palettes at eight headings and three light levels exercised 240 paired outputs after the character conversion. The catalog and stand assignments stayed separate. A brief live test on the combined scene had 28 simultaneous tracks at peak, 27 by type and one by category, with 17 color matches. This sample cannot establish typical fleet coverage.

Next, compare the visible tail area with the colored report marker and expand the regional fleet evidence. Test small rotorcraft separately from fixed-wing aircraft.

### Aircraft at LAS stands

The [gate survey and operator counts](docs/GATE-TURNS.md) inform 39 of 57 parked positions and four moving turns. The 2026 replay applied monthly operator counts to 66,280 of 96,554 parked visits. The remaining visits retained the airport-wide fallback. All 34,369 moving bookings retained their original size from approach to climb. Annual fitted shares were within 0.18 percentage points in the combined 39-stand sample.

The integrated tree at `1e4bdc9` passed 929 macOS release, 924 ARM64 Linux and 894 portable tests. The four reference images and both 56-frame replays passed. Next, separate the colors of modeled flights from confirmed reports. More complete gate-use evidence would let shared stands handle multiple carriers.

### Mac camera controls

**LV → Move map** nudges the desktop in four directions or holds the last visible tour frame. **Central Strip** centers the camera independently of the clock. In the focused window, W A S D tap or hold an edge and H or Home recenters. Both use the [shared camera](src/controls.blood). The desktop still passes clicks through to Finder. [Map limits and keyboard scope](docs/CAMERA.md) include the side-only fallback.

After the shared border glide and home spring landed, Blood 0.0.22 passed 94 guarded input and menu checks, 886 macOS release tests, 881 on ARM64 Linux and 852 portable. The southern cache and 15 fixed RGB files matched across hosts. Each host checked 7,920,640 printable cells across 65 frames. A headless Sway replay verified tap, drag, held clock, return to live, single history ownership and restart at (2560, 1408).

Two CLI and two packaged AppKit launches each completed 96 animated updates and three resizes at 1×. The largest submission gaps were 28.4 ms from the CLI and 306.8 ms in the signed app during concurrent builds. The detached menu exercised AppKit actions. Key transitions, handoffs and returns from the limits used synthetic input. Next check physical Retina scaling and key delivery on alternate layouts. Measure sustained presentation separately for [issue 6](https://github.com/xberenguer/mini-world-blood/issues/6).

### I-15 coaches, motorhomes and flatbeds

A few of the existing long vehicles on I-15 now carry charter passengers, camping equipment or flatbed loads. Coaches have a continuous roof, dark glass, paired air conditioners and soft cabin light after dusk. Motorhomes have a short cab, roof vent and offset solar panel. Flatbeds can run empty, carry strapped lumber or take a covered load. The details are easier to see in daylight. At night, head and tail lamps remain the strongest cues.

The [vehicle model](src/fleettrim.blood) assigns the same appearance to both legs of a booking. The mix is illustrative. These vehicles reuse existing freeway space and keep the same clearance, corner markers, brake response and dispatch times. [Fleet checks](src/fleettrimtests.blood) cover 15 equipment layouts on eight headings after ASCII projection. A repeatable view at 10:55 and 18:55 Pacific on 27 December 2026 includes all three additions along I-15.

A simulation check sampled the centre view every five seconds on Sunday, 27 December 2026, Pacific time. Among 49,940 distinct I-15 legs seen at least once, 189 were charter coaches, 205 were motorhomes and 175 were flatbeds (142 loaded, 33 empty). All three appeared in every hour. Across the 14 central road streams, 25,647 driver IDs appeared on both outward and return legs. Every one kept its vehicle, equipment and paint. The count uses the lane, scheduled start and booking ID for each leg. It excludes the separate RTC bus, south and north traffic layers. These are simulation checks, not observed traffic volumes.

### Regional and long-range aircraft

The [389-designator catalog](docs/jettypes.md) from `5703728` includes the seven types that fell back to categories in a short LAS sample. It supersedes an earlier 43-designator expansion. The integrated change refines the projected engines, sweep and shadows of 27 types. [Five nominal dimensions](docs/AIRPORT.md#reported-shapes) now use manufacturer figures.

After integration, `6e1f370` passed 899 macOS release tests, 894 on ARM64 Linux, 867 portable and 21 selected guarded tests. The ASCII replay covered 54 representative types at eight headings each. The portable run included four reference hashes and two 56-frame sequences. Next compare these shapes with anonymized frequencies across a longer Las Vegas sample, including rotorcraft and light aircraft.

### Small aircraft

[Light aircraft and business jets](docs/AIRPORT.md#light-aircraft-and-business-jets) use four additional reported types. A Skyhawk now has straight wings, a King Air has twin nacelles and both Citations carry their engines near the tail. Their shadows turn with them.

### Airport people movers

A new southern bake adds four outdoor [Green and Blue tram tracks](docs/APM.md) from Terminal 1. The cars disappear inside stations and tunnels. Both lines follow simulated trip and dwell times, with the published December maintenance pauses. The underground Red line stays hidden. The old map still works without the new trams. All 43 comparison scenes and both bakes matched between macOS and Linux. The release runs passed 673 and 669 tests respectively. The portable check passed 652. Recheck the headways and fleet dimensions as the airport publishes new operating details.

### Terminal 1 buses

[Route 108 and RED LINE](docs/TERMINAL.md) meet at Level Zero. A coach waits on the approach while another boards. A fresh southern bake adds the four routes and hides vehicles behind roofs and inside the tunnel. Old maps remain usable without the buses. The shared schedule has 827 calls across the three daily patterns. Movement is simulated. Two new bakes and 43 comparison scenes matched across macOS and Linux. Recheck the service calendar and mapped branches at the next data update.

### Terminal 1 arrival forecasts

[Direct RTC stop predictions](docs/TERMINAL.md#live-timing-at-terminal-1) now shift Route 108 and RED LINE calls on the live clock. The same refresh serves the Deuce. Both hosts fall back to the schedule on preview, expiry or ambiguous matches. Two December 27 samples each supplied five direct forecasts for ten scheduled calls. Positions between stops and attendance are modelled.

The release suites passed 678 tests on Apple silicon, 674 on ARM64 Linux and 654 in the portable runner. Both hosts produced matching map caches and 43 fixed pictures. The Deuce calendar replay covered 92,955 trips and 1,022,562 crossing scenarios. Synthetic timing shifts exercised 12,338,468 shared-lane comparisons. Next, refresh the route keys when RTC publishes the next service calendar and measure how often forecasts reach Level Zero at other hours.

### Helicopters

[Reported rotorcraft](docs/AIRPORT.md#helicopters) use a short cabin, tail boom, rotor disc and compact shadow. A slow hover stays visible with fresh reports. The New Year update also includes the Plaza and four more Strip launches.

[Twenty-three helicopter profiles](docs/ROTORCRAFT.md) now use representative dimensions, tail and landing gear with two to six blades at rest. The S-64 has a separate cockpit pod, high beam and fixed outriggers. The K-MAX has a synchronized pair of intermeshing rotors. The Cavalon gyroplane has a rear propeller, fixed tricycle gear and a two-blade rotor. Only reports select these appearances. On Apple silicon 906 release checks passed, with two Linux-only checks skipped. All 2,880 cached ASCII views matched fresh redraws across the 24 profiles. Check shadow placement against surveyed ground elevations when those become available.

### Gateway shadows and evening lights

The [Gateway Arches](docs/GATEWAY.md#light-on-the-boulevard) now cast their moving shadow across open pavement. At night the existing sweep lights the ground at the supports. The v2 northern survey supplies the building mask. Earlier maps keep their original view. The release runs passed 670 tests on macOS and 666 on Linux, plus 649 portable checks. Both map builds and 43 scene comparisons matched across hosts. In a separate replay, 912 full redraws matched with time changes, clipped pans and weather. Check intervening buildings along long rays when a height grid becomes available.

### Gateway Arches and west sidewalk

The [arches and suspended sign](docs/GATEWAY.md) cross Las Vegas Boulevard beside the STRAT. Pedestrians can continue from the Bob Stupak crossing toward the hotel and pause for a photo. Laser survey points constrain the two curves. The lamp animation, foot traffic and photo stops are estimates. Both hosts matched 43 offline scenes. Verify the platform approach and give walkers priority before adding hotel turns.

### Convention Center West Hall

The [West Hall survey](docs/LVCC.md) fills the empty patch left when the importer skipped a building relation with two inner openings. The roof and glass entry fit the local height survey. CES shuttles use the published January 5–9, 2027 service blocks. Coach movements and visitor counts are estimates. No map rebuild is needed. The release passed 674 tests on macOS and 670 on Linux. The portable suite passed 653 checks. Both maps and all 43 scene comparisons matched across hosts. A closer check matched 1,922 full redraws and kept the connector and public roads clear. Verify any updated stop assignments, freight windows and service dates against the next event plan.

### North Strip Monorail

Four-car trains move between SAHARA and the Convention Center and pause at Westgate. [Both guideways](docs/NORTH.md#monorail) follow mapped curves. The release also includes solar aircraft shadows and the faster shared character renderer.

### Rain on the extended map

[Rain, drizzle and diffuse light](docs/OBSERVATIONS.md#weather-across-the-map) now follow the camera across the margins, KLAS and Downtown. One station at the airport drives the whole map, so local showers can differ. Current weather stays out of clock previews. Both hosts matched 43 offline scenes and the wet replay matched 1,452 fresh redraws. Measure frame delivery on each host during a shower.

### Linux display

The Linux wallpaper can now present the city through shared GL textures. It keeps the existing memory path for displays without desktop GL and for slow readers. See the [comparison and pixel test](docs/PERFORMANCE.md#shared-gl-textures).

### Allegiant field and rail bed

The [natural-grass tray](docs/FIELD.md) moves over 65 minutes on eight dated Raiders bookings. UNLV and the December concert shorten the modelled lead. The 2022 elevation survey and the December map fix its position. Transfer hours and work lights are estimates. The existing South Strip file is sufficient.

macOS passed 671 release tests, Linux passed 667 and the portable suite passed 650. Both host bakes and 43 fixed pictures matched. Another 916 held, clipped and time-changing frames matched fresh renders. Next, check the field schedule against any newly published changeover times and verify the December 27 finish when the game book is available.

### Taxis and roadside assistance

On [Aria Place](https://www.openstreetmap.org/way/52133906), up to three cabs slow, wait and leave in order. On I‑15, a disabled sedan occasionally draws a service pickup onto the shoulder. The incidents and dispatches are simulated.

### East Fremont weekend

The [Llama Lot](docs/FESTIVAL.md) follows the December 26–27 outdoor and indoor timetable. The lot fills, the stage goes dark between sets, and groups gradually turn back toward Fremont. Cars wait at the three published pickup streets. Lighting, passenger timing and crowd density are simulated. All 43 comparison images matched across hosts. Each northern map version passed 884 local redraw and movement checks. Verify through traffic before extending the short curb routes.

### West Fremont and the airport

[Circa, Plaza and Golden Nugget](docs/FREMONT-HOTELS.md) have separate silhouettes and lighting. Look east of Westgate for the [Joe W. Brown Drive cyclists](docs/NORTHWALK.md#cycling-by-westgate). The [airport](docs/AIRPORT.md) now has surveyed taxiway paint, a parallel arrival and short ground-service trips. Regenerate the southern map to see the taxiway surface changes.

The joint build passed 588 Linux and 570 portable tests, 36 geographic camera checks and 81 redraws. Two independently generated southern maps matched byte for byte. Across the nine affected views of stadium events, every changed character sampled a changed part of the airport. The three service paths kept the same terrain in both exposures.

### Welcome sign and photo line

[The visitor island](docs/WELCOME.md) now has a measured sign, three solar trees, 33 parking spaces, arriving and departing cars, and parties waiting to pose. A companion steps aside to take a photo. The approach stays clear of moving road traffic. Occupancy and visitor timing are modelled. Try December 27 at noon and watch the lawn for four seconds.

The release suite passed 671 tests on macOS, 667 on ARM64 Linux, and 650 portable tests. Both maps and 43 fixed pictures matched between hosts. All changes against the previous pictures stayed on the island and 1,948 full frames matched fresh redraws. Next, check sidewalk signals, turning phases and the exact accessible spaces before extending the paths beyond the parking lot.

### Northbound to Sahara

[Las Vegas Boulevard traffic](docs/NORTHTRAFFIC.md) keeps its body, driver, lane and clock across the map boundary. A northbound queue clears the Sahara crossing on the same simulated 96-second cycle as the pedestrians. The southbound lane enters below that crossing. The local timetable also drives [boarding and exits at Paris and Park MGM](docs/RIDERS.md).

The combined build passed 560 Linux and 542 portable tests. All 81 cached redraws matched new projections, including the instant the last row of the original Strip leaves the screen. Replaying two Saturday Deuce trips in half-second increments showed three riders waiting at each stop. One rider left the bus at Paris and two at Park MGM. These are simulated passenger counts.

### Town Square, Sunset Park, Silverton and South Point

The [valley map](docs/VALLEY.md) brings the survey to 5760 × 4864 without rescaling the original scene. A local optional cache adds 14,499,840 samples, 959 satellite light medians and an [8.5 km I-15 continuation](docs/VALLEYROADS.md) each way. The new band recognizes the actual bank and island at Sunset Lake. The [Silverton lodge](docs/SILVERTON.md) includes a seasonal pool and timed curb visits. On the Mac desktop choose any of the four destinations or use the 480-second tour. On either host, drag from a border.

The standalone branch at `0c81741` passed 693 macOS, 689 Linux arm64 and 671 portable checks. The three cache files and 55 fixed images matched across hosts. The valley replay verified 120 full ground views and 121 cold redraws. In the larger integration, held views exposed two stale edges around the stadium and field apron. After correcting both, 765 Mac, 761 Linux and 740 portable checks passed. Two Mac launches animated through all four sizes. The slowest submission gaps were 185 and 111 ms under concurrent builds. A subsequent packaged launch reached 66 ms. In headless Sway the corner at (7226, 4736) survived restart, temporary fallback to (4154, 1408) and the return of the full map.

Next, extend the active routes through the I-215 junction, compare the park pitches with published field plans and measure the longer tour separately from presentation overhead.

### A continuous camera to Downtown

[North Strip and Downtown](docs/NORTH.md) now work with the vehicle variants, the southern road updates and native gesture timestamps. Western I-15 bridge openings use the same half-sample rounding as the map. On the northern extract, the eight-level parking structure at SAHARA keeps its parking facade and the Convention Center can preserve separate wall and roof colors. Rebuild the northern cache in an empty working directory to see those two survey changes.

Replays cover a tap spanning native clock wrap, a hold through the northern boundary, a drag, a cancelled gesture, a missing map and a damaged primary checkpoint. The same route can be restored after temporarily running with a smaller map.

### Vehicles and the Koval crossings

Eight chassis now support twelve additional finishes or equipment layouts. Look for white taxis with colored roofs, passenger shuttles, black cars, convertibles, glass roofs, touring motorcycles, two kinds of pickup beds, ladders on work vans, refrigerated trucks, containers and tankers. Short bookings favor cabs along Las Vegas Boulevard. The paint and equipment follow each driver home. Vehicle dimensions and queue spacing stay unchanged.

[LAS taxi information](https://www.harryreidairport.com/taxi-and-ride-share/taxis), [airport shuttles](https://www.harryreidairport.com/busses-shuttles/additional-shuttles?menu=true) and a [local taxi directory](https://www.vipgolfservices.com/taxis/) informed the vehicle mix and cab roof palette. These are small illustrative details. The program does not track individual cabs or identify operators. A fictional gathering of three coupes uses a parking row west of I-15 starting 14 minutes before sunset on the fourth Saturday of the month.

At East Flamingo and Koval, walkers wait at two curbs, cross with parallel traffic and return eleven cycles later. The south walk gets more visitors, informed by a [Clark County study](https://www.clarkcountynv.gov/assets/documents/government/departments/public_works_department/240430-flamingo-koval-bridge-final-study.pdf#page=11). [North](https://www.openstreetmap.org/way/1436536639) and [south](https://www.openstreetmap.org/way/1436536640) crossing references © OpenStreetMap contributors. The 74 s cycle and pedestrian timings are modeled.

Harrah’s south frontage has a violet ledge and an animated panel beside Carnaval Court. [Caesars](https://caesars.gcs-web.com/node/30911) and [Daktronics](https://www.daktronics.com/news/caesars-entertainment-partners-with-vision-sign-and-daktronics-for-multiple-las-vegas-marquee-renovations) describe the lighting. Three local color fields stand in for ads.

### Waiting for the Deuce

Watch northbound at Paris and southbound at Park MGM. With a local RTC timetable, [people gather on the curb](docs/RIDERS.md), wait for the coach to stop, board at the front and step away from the rear. A delayed coach keeps the line waiting. People stay off the bus when it skips their stop. The schedule and stop locations come from RTC. Group sizes, door locations and dwell are estimates.

The next step is to survey a stop where a changing foreground can hide part of the platform. Check the passing coach and the waiting riders against the same obstruction before extending service there.

### Wynn podium and Linux frame delivery

The lower roof below Wynn’s curved glass now follows solar direction. A 162 m height estimate sets the shadow length. Roof color and a traced boundary keep the light off windows, trees and pools. Cloud reduces direct light. The original illustration still supplies the general shading elsewhere.

The Linux window now copies groups of eight changed glyphs into a reusable frame. A separate mask records marks made after projection, including a pedestrian or a fountain jet that moves within one cell. GDK retains an immutable reference to every frame for as long as it needs it. See [frame measurements](docs/PERFORMANCE.md#linux-picture-uploads).

### Las Vegas Boulevard, Sands and Flamingo

The north approach follows the bend of the median. Cars, the Deuce, the raised island and the curb lights now share the same curve. People use two more stretches of the [Flamingo footbridges](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A04723e54-e22d-4a80-9e36-547aa0037d8c/original/as/pedestrian-bridge-maps-7-21-26.pdf#page=4).

[RTC FAST](https://challenger.nvfast.org/SPM/Images/PerformanceMeasuresBrief.pdf#page=2) includes clearance in a phase split. The simulation starts four seconds of amber when through traffic stops entering, with at least two seconds of red before the opposing release. Those timings sit within [Clark County’s published ranges](https://www.clarkcountynv.gov/assets/documents/government/departments/public_works_department/signal-timing-230424.pdf#page=2). At Sands and Flamingo, a stopped leader waits 320–640 ms after green before starting. At Flamingo the next three drivers can hesitate another 360, 220 and 100 ms. These are estimates of [queue startup](https://ops.fhwa.dot.gov/publications/fhwahop08024/fhwa_hop_08_024.pdf#page=60). The program does not read live controllers.

### Sphere

Each ten-minute block selects 20 different animations from a [library of 56](docs/SPHERE.md), including 18 yellow-face sequences. A scene lasts 21–39 seconds. Seeking to the same instant restores the same scene. An analog clock opens the hour, with digital fireworks taking precedence at New Year. Solar scenes follow the local sunrise and sunset. If either coincides with the hour the clock plays first.

The [Sphere gallery](https://www.thesphere.com/partnerships/gallery) and [XO/Art](https://www.thesphere.com/xo-art) inspired the subjects. The last 30 seconds of the year and two July 4 openings draw on the [2024 countdown](https://www.sphereentertainmentco.com/sphere-new-years-eve-celebration/) and [anniversary program](https://www.sphereentertainmentco.com/sphere-to-celebrate-one-year-anniversary-of-the-exospheres-illumination-with-dazzling-fourth-of-july-exosphere-show-and-launch-of-xo-stream-and-xo-audio/). Blood draws the images procedurally. The schedule is a local interpretation of those events.

### Dated Strip construction

The [county look-aheads](docs/WORKZONES.md) schedule 27 overnight shifts between Reno Avenue and Four Seasons Drive. The scene keeps two through lanes in each direction, slows approaching cars and shows equipment and crews in the work area. Visit December 28 at 04:30 Pacific, then repeat after 09:00 to see the road clear. The last scheduled shift ends at 08:00 Pacific on January 22, 2027.

On `6e700f4`, the release suites passed 598 Mac, 595 Linux and 577 portable checks. The hosts matched all 37 fixed scenes. A separate 192-frame comparison covered four camera parities with the roadworks active. For a future update, compare the next dated plans with both work blocks and holiday exceptions before extending the calendar.

### Southern demand through the week

[NDOT counts](docs/SOUTHROADS.md#counts-and-dates) now set separate hourly profiles for each direction on the South Strip and the two airport approaches. Friday, Saturday and Sunday differ from the Monday–Thursday median. Russell weekend hours use scaled West Tropicana counts. These historical patterns estimate through traffic at the map scale. Reported incidents and live congestion remain unavailable.

The release passed 671 Mac, 667 Linux and 650 portable tests with matching caches and 43 matching pictures across platforms. A seven-day replay measured 1,594,247 crossings against 1,594,261 expected with the freeway fallback. Next, compare the I-15 joins on the wider map and replace the two partial station profiles when complete weeks become available.

### Traffic and underpasses

The central roads and the extension share six short body types. I-15 adds box trucks and tractor-trailers. A booking keeps its paint, front running lights and switching threshold for the return trip. Some vehicles run unlit by day. Other drivers leave the front or both sets of lights on. Braking adds rear red light independently. The simulated mix and paint finishes are visual choices. The marked West Twain bike lanes carry occasional cyclists in both directions with a modeled stop at South Valley View.

A narrow curb and its contact shadow separate the two streams. At the three original I-15 crossings the hidden run now follows the width of the illustrated deck, about 9 to 15 source samples. Lamps fade into shade and individual samples pass under the upper road. The same rule applies to the stacked Spring Mountain crossing and the [southern lane masks](docs/SOUTHROADS.md).

The combined build passed 441 Linux tests and 428 portable tests. Both camera hosts use the same road relief. In four center replay comparisons all changed cells lay in the traffic and crossing corridors. Independent southern map preparations retained the surveyed geometry, changed only the freeway corridor and gave identical output. The game replay now holds each ticket's event demand fixed at entry. The tests cover the instant a pulse change used to move an active car backwards.

### South road reservation reuse

The [lane dispatcher](docs/SOUTHROADS.md#reservation-reuse) reuses future signal and queue reservations up to the next exact boundary. It reevaluates position and following distance on every frame. Work zones, overlapping stops, capacity limits and outgoing clock blends retain the full planner. No map or save format changes.

The private eight-stop replay took 5.2% less shared CPU overall and 0.9% more on an accelerated clock. All 13,680 frame pairs matched. The standalone branch passed 669 macOS, 665 Linux and 648 portable release tests. Both maps and all 43 fixed pictures matched the baseline.

The [eight northern streams](docs/NORTHROADS.md) now use vacant slots in that same allocation. A new set of 14,400 paired frames matched. Downtown CPU fell 11%, the two STRAT stops fell 11.3% and the whole replay fell 1.1%. A storm at the Plaza cost 1.5% more. The combined branch passed 672 macOS, 668 Linux and 651 portable tests with both caches and all 43 fixed pictures unchanged. Next, profile glyph colours during continuous travel and check memory against the wider valley tour.

### Rio and T-Mobile Arena

[The Rio](docs/VENUE.md) now links each simulated group's ride, parking, walk and departure to a single dated booking. [Arena](docs/ARENA.md) arrivals, pickups and departures also affect the [approach roads](docs/SOUTHROADS.md). The [event replay](DATA.md#event-checks) covers a late departure after midnight and a quiet evening at the same local hour. The dates come from public calendars. The people, vehicles, queue lengths, signals and [marquees](docs/MARQUEES.md) are simulated.

The shared district pass preserves the surveyed stands, runway lights and aircraft silhouettes during time changes. On maps prepared with freeway data the original I-15 drivers cross the image edge. Older files use the alternative through routes. The renderer always chooses one source for that road.

The initial event integration passed 418 tests on the Mac, 414 on ARM64 Linux and 401 in the portable suite. The twelve southern frames, airport proof, two center captures and five event frames matched on both systems. Two independently prepared caches contained all four runways, 57 aircraft stands and both freeway directions. The five-event comparison excludes I-15. At 18:15 on January 2 the game raised the simulated local count from 351 to 422. At 21:55 it rose from 262 to 347. At 18:15 on January 3 both counts were 337.

Both 96-frame Mac launches animated through four backing sizes with the menu controls. The runs each had five submission gaps over 25 ms, including scripted resizes. All 180 scene frames changed, 15 of the 480 pan frames exceeded 16.67 ms and the motion check found no outliers. The moving portion of the eight-view tour averaged 11.24 ms on the Mac and 8.60 ms on Linux. These timings include competing workloads. The next performance check isolates fixed-size display uploads.

### Allegiant Stadium exterior

[Allegiant’s roof and glass](docs/STADIUM.md) now follow the surveyed 25.2° axis, curved membrane and outward lean. The southwest ribbons pick up a moving highlight and the opening under the south lip stays in shadow. The gate lights draw on the same fixture calendar as the parking lots. Blood passed 669 native tests on macOS, 665 on Linux and 648 portable checks. Both map caches and all 43 scene comparisons matched across systems. The local replay also matched 624 warm frames and 630 frames through time changes and release. The next detail to check is the natural grass field tray on the south apron, including which fixtures use it.

### Allegiant Stadium and Luxor

[The southern landmarks](docs/LANDMARKS.md) use measured footprints and heights. The stadium has an inset, curved skylight, dark glass, white trim and two arcs of lettering. The Luxor beam follows elapsed time since sunset. Thirteen dated fixtures animate the gate lighting, [parking, coaches and walks](docs/STADIUMLOTS.md). Seven historical replays use published durations and paid attendance. The other finishes, individual visits and route demand are estimates.

The integration with `51e369c` passed 467 Mac, 463 Linux and 450 portable tests. The two native hosts matched 26 images, including all six stadium views. Both 96-frame Mac runs cycled through four backing sizes. All 180 animation frames changed, and the motion check reported zero outliers. Under concurrent builds, the resize runs had 11 gaps over 25 ms including one 370 ms stall. A heavily loaded headless Sway session interpreted one 120 ms input as a hold. The shorter 60 ms press clicked as expected. Both sessions restored their recorded camera after restart. Check input timestamps under load and update the calendar as official results arrive.

### Hacienda on game days

Fans cross [Hacienda](docs/HACIENDA.md) toward Allegiant Stadium before ten dated games and walk back toward the Strip in a denser wave after play. Two December reports and the January championship plan anchor the closure calendar. Other access times, crowd counts and staff placements are estimates. The release runs passed 671 checks on macOS, 667 on Linux and 650 in the portable suite. Both bakes and 43 scene comparisons matched. An integrated replay matched 884 fresh redraws through camera and dial changes. Check the west turn when the new north entry opens and update closure times as dated reports become available.

### East and south map edges

The join now follows local changes in the ground instead of cutting a straight line across the city. Both hosts use the same path at every hour. We checked 24 map views across noon, sunset and night, camera limits in eight directions and a restart at the airport. The white roof on Trump Tower stays visible at night. A planned Linux update can carry a preview through a single restart. A normal launch still follows Las Vegas time.

### Character shading during camera travel

[Full projections](docs/PERFORMANCE.md#glyph-projection-during-travel) now reuse the same brightness levels for cells with equal peak channel and ink coverage. In a paired 384-second tour, mean CPU per travel frame fell from 11.675 to 9.773 ms. Across all 11,520 frames including stops it fell from 4.532 to 4.173 ms. These measurements end before upload. Sparse updates keep the direct calculation.

On the isolated branch, 668 Mac, 664 Linux arm64 and 647 portable tests passed. Both hosts reproduced the two map caches and all 43 images. The next comparison should include the additional camera routes as the map grows and keep submission latency separate from rendering CPU.

### Paired scanlines on the Mac

The [Mac upload loop](docs/UPLOAD.md#pairing-full-scanlines) stages up to two complete scanlines per copy, leaving partial rows and their gaps intact. In two paired tours, mean surface CPU per tick fell 17.8% for eight stops and 18.8% for fifteen stops. The measured differences correspond to about 0.37 and 0.43 percentage points of one core at 30 Hz. This uses 10 KiB more temporary storage. A deliberately alternating damage pattern took 4% longer.

The isolated build passed 667 Mac, 662 Linux arm64 and 645 portable tests. The two native builds reproduced both maps and 43 fixed images. Two AppKit launches passed animation, four backing sizes and restart, with peak submission gaps of 188 and 123 ms during builds. The CPU replay matched 46,044 upload sizes and 5,796 idle ticks. All 1,348 independent pixel readbacks matched. Continue checking sparse damage during busy events and actual presentation cadence separately from upload CPU.

### Mac surface uploads

Each Mac surface now remembers which parts of the city changed while the compositor held it. This frees 2,918,832 bytes per full pool and avoids a complete glyph comparison on each submission. [Paired window measurements](docs/UPLOAD.md#paired-appkit-runs) show a 20% and a 37% saving in trip upload CPU. Total process CPU varied at center. The next check is an idle-machine run on a physical Retina display.

### Grouped pointer movements on Linux

A delayed GTK refresh can hide the start of a drag. The Linux host now recovers the first movements that cross the two [camera tolerances](DEVELOPMENT.md#pointer-timing). In eight paired headless Sway runs, both ordinary drags and all six paused cases landed on the pixel predicted by the sender's timestamps. The prior build overshot in all six paused runs. The next check is sustained movement on a physical high-rate pointer with fractional scaling.

### Camera input during slow frames

[Pointer timing](DEVELOPMENT.md#pointer-timing) now uses native press and release timestamps. One busy Linux session had turned a short press into a hold. On the corrected build, headless Sway reported a 122 ms click to (320, 224), a drag to (2560, 1408) and the same camera on restart. Deliberately suspending the test client across a release and then an entire hold produced a 128 ms click and a 259 ms hold with the expected 99-pixel displacement.

Tests on `2137a20` passed on the Mac (504, two Linux-only skips), Debian (501, five Mac-only skips) and the portable runner (484). Both native hosts matched 26 fixed images. Next, compare event timestamps under a variable physical display refresh rate.

### Walking parties and flights

Hotel guests now share a walking pace and leave space for each other on bends. Their first departure and final room arrival are unchanged. The two center reference frames changed by 778 and 361 pixels with City 1. Every difference was inside the old or new footprints of a walking party.

Late aircraft observations no longer pull a fading flight forward. A short delay can be absorbed while the lamp is fully lit. Longer gaps finish the previous fade and require two fresh positions. The airport view reuses unchanged ground and restores the last aircraft marks before projecting new ones. On the original Strip, a row mask tracks the figures and fountain spray that need erasing.

The combined code passed 327 Linux tests and 318 portable tests. Four fixed images and two 56-frame window runs passed with the updated walker positions. The Apple silicon host compiled to ARM64 objects. The airport integration below includes these changes on both hosts.

### Main Street, Fourth Street and Casino Center

[Downtown drivers](docs/NORTHROADS.md) follow eight streams with 61 directional signals. Three Nevada DOT stations shape the hourly demand. The selected clock diverts traffic around Fremont on New Year’s Eve and holds remaining traffic for the Plaza. The exact turns, signals and extra hold are estimates. Rebuild `north.bin` in a separate directory to add street coverage. The old map still loads with its original traffic.

On `24141f5`, 635 macOS, 632 ARM64 Linux and 614 portable tests passed. Both caches and 37 images matched. All 117 northern redraws passed. A full simulated week produced 214,185 crossings, within 15 of the three scaled daily counts over seven days. The same counts set demand. The figure tests the implementation, and is not an independent traffic forecast. Next, check the effect of real side-street turns and new counts on queue lengths around the canopy.

### North Strip and Downtown

The [optional extension](docs/NORTH.md) adds 8,208,384 source samples. Both hosts can pan from KLAS through the original Strip to the STRAT and Downtown. The older southern map keeps its original file format. The baker recognizes mapped roof and wall colors. A further 500 satellite radiance samples guide the night exposure. [Forty routes](docs/NORTHWALK.md) bring visitors to sidewalks, crossings, photo stops, Container Park and the hourly Fremont shows.

The test build based on `853d482` passed 503 native Mac, 498 ARM64 Linux and 482 portable tests. Five Mac tests were skipped on Linux. Both native hosts built identical northern caches and matched 11 northern images, 36 scalar comparisons, 36 forced redraws and all 14 tour redraws. The moving northern segment averaged 6.194 ms on the Mac and 6.780 ms on Debian. Two Mac launches reached four backing sizes, with three submission gaps over 25 ms across 192 updates. Sway also restored the negative camera after restart on the previous display integration. Next, check northbound traffic against the surveyed crossings and refine the downtown hotel silhouettes.

### Fremont Street hotel facades

Around the western end of the canopy, look for the blue fins on Circa, the Plaza deck and the Golden Nugget's Rush Tower. The [facade survey](docs/FREMONT-HOTELS.md) describes the original graphics, pool lighting and limitations. Buildings keep the dimensions in the local map. The changes are drawn at load time, and each hotel falls back independently if the survey no longer matches.

On `607e35d`, 558 macOS, 555 Linux and 537 portable checks passed. The native builds agreed on all 37 scenes. Before extending the model, verify the next tower's visible surfaces against the same street, canopy and pedestrian masks.

### New Year 2026–27

[The midnight previews](docs/NEWYEAR.md) include MGM Grand, Resorts World, Fontainebleau, The STRAT and the separate Plaza celebration. The Strip runs for the announced eight minutes. The downtown sequence follows its own confirmed eight-minute schedule. Earlier scattered fireworks are approximate. Four simulated spectators use the west sidewalk. Use `--newyear-check` to see six fixed views without changing the system clock.

Both map caches and 43 images matched on macOS and ARM64 Linux with `8701e23`. The release suites passed 618 Mac, 615 Linux and 597 portable tests. The only central reference changes came from the MGM burst at the east margin during `--nye-proof`. Recheck the independent downtown duration and event status when new information is available.

### North Strip pedestrians

Ten short routes around Wynn, Encore, Fashion Show, Treasure Island, Palazzo and the Venetian add up to 28 walking slots. Guests keep the same small glyph, pause, walk in groups and return to their rooms. The two new decks follow the road occlusion masks. Occupancy is simulated.

The new paths passed 315 Linux tests and 307 portable tests. The shared and Linux renderers produced matching reference frames. Compared with the map merge, changes in the two City 1 proofs were confined to the north Strip.

### South Strip venues and northern approach checkpoint

The [ballpark](docs/BALLPARK.md) follows dated construction with a simulated delivery lane. The [UNLV courts](docs/MACK.md) have separate schedules, approaches and parking. The [airport](docs/AIRPORT.md) adds a modeled 19R arrival and monthly aircraft sizes. The full desktop route visits 20 stops. The new menu destinations bring Allegiant Stadium and Thomas & Mack into view directly. The original window controls and the desktop's click-through behavior remain separate.

The integrated build at `929c3a0` passed 918 release tests on macOS, 913 on ARM64 Linux, 883 portable checks and 50 additional guarded tests. Both hosts matched on the 58 dated views, 588 redraws, 112 held frames and 56 release blends. They also matched on the north, valley, game and New Year’s Eve replays. All 92,955 RTC trips cleared the last stop on time.

The [desktop camera](DEVELOPMENT.md) now has four directions, hold and a return to the central Strip. Two launches of the signed local app each exercised the LV menu, 96 changing frames and four backing sizes with no full-copy fallback. The Linux Sway input and owner tests passed. Four AppKit runs had worst submission gaps of 259, 22, 60 and 56 ms, rounded to milliseconds. These are functional checks. Physical display pacing still needs measurement on both systems.

Next, test the [fitted stays](https://github.com/xberenguer/mini-world-blood/pull/59) and the Symphony Park calendar in the same scene as the newer aircraft catalogs and glyph cache. Keep checking the earliest frame intervals independently of steady playback.

### Window launch and tour measurements

A [Blood worker](src/macstartup.blood) can read the optional map while AppKit starts a regular Mac window. AppKit stays on the main thread. The first frame waits for both operations, including on a read error. Desktop launch and Linux keep the same sequence. Four paired offscreen starts measured median time to first raster of 434 ms before and 339 ms after. The [timing notes](docs/UPLOAD.md#resizable-window-startup) give the range of the comparison and the separate visible-window check.

Release `abec5e8` passed 856 tests on macOS and 851 on ARM64 Linux. The portable runner first caught a new AppKit reference in the timing checks. It now leaves the host code out and passes 826 tests plus all four image hashes. The hosts matched three map bakes, 89 image comparisons and two more with the RTC calendar. Both ran 354 complete redraws, 92,955 Deuce trips and 1,022,562 crossing scenarios.

Two launches of the inactive Mac check each animated 96 submissions and three resizes across four sizes. Time through ordering was 1.76 and 1.72 seconds with all three maps and an empty timetable. Three gaps exceeded 25 ms on the first run and one on the second, with a maximum of 37.08 ms. Both windows stayed behind normal apps with restoration off. Headless Sway passed pointer timing, single ownership, restart and map fallback. The valley check reported 359 presentations at 22.77 fps with zero discards. Native Linux GPU speed remains unmeasured.

The first packaged check stalled after AppKit hid the bundle. The revised diagnostic stays visible and inactive during that notification. Release `6628b51` passed 857 Mac, 852 Linux and 826 portable tests. All 91 image comparisons and three bakes matched. A separate CLI restart then stopped on a queued activation event. The diagnostic now withholds that event and still checks actual focus and visibility. On `0a71d8d` seven focused guarded tests and six alternating launches passed, three CLI and three packaged with RTC. Each animated 96 submissions at four backing sizes. One event was withheld, three buffer copies fell back and twelve gaps exceeded 25 ms, worst 136.48 ms on a shared host. Full suites and the guest pointer runs remain to repeat after this last diagnostic-only change.

The previous live 18-stop desktop loop ran for 576 seconds and used 98.12 process CPU seconds, averaging 17.03% of one core at the 30 Hz target. Issue #6 still needs a sustained 60 Hz measurement and lower cost per frame in the normal window. Check interactive resize and foreground activation separately from the inactive diagnostic.

### Seasonal stops and pedestrian work

The [Fontainebleau deck](docs/OASIS.md) has swimmers and 15 scheduled cinema evenings in summer, then skating and a winter viewing party. The [Henderson garden](docs/GARDEN.md) follows the holiday calendar, 38 listed performances and one dated evening with artificial snow. The model uses light on seats and paths. It contains no films, music or source art.

The Mac menu now offers both views. With all maps the tour takes 576 seconds over 18 stops. South-only and north-plus-south tours retain their earlier routes. The [shared replay](docs/VALLEY.md#follow-a-journey) samples the two new venues on both operating systems and moves its test offsets inwards at the limits.

The [pedestrian cache](docs/OUTINGS.md) reuses known parties until their booking expires. In 25,296 paired frames, time jumps, clocks, positions, damage and final pixels matched. Renderer CPU fell 4.0% at center and 1.3% on the earlier 480-second route. The per-frame benchmark now uses the same cache as normal playback and retains an independent uncached reference.

Release `d08723d` passed 852 Mac, 847 Linux ARM64 and 825 portable tests. Three map caches and 89 image checks matched, plus two proofs using the same public bus timetable. Both machines matched 354 complete redraws including 70 held frames and 35 release blends. The two 96-frame Mac launches exercised every menu destination, animated at four sizes and had four and three submission gaps over 25 ms. The longest was 61 ms. The headless Sway guest passed pointer, restart, history and cache-fallback checks. It presented 359 frames with no discards at 16.98 fps in the valley input run. Native Linux GPU performance is unmeasured here.

Next, test the dated construction site near Tropicana, trace arrivals from the north and measure first-window latency independently of steady playback.

### Air and road traffic in the valley

At South Point, [Route 117](docs/RTC117.md) now turns in for 14,809 scheduled visits over the published service year. Passengers alight and walk toward the hotel while other groups board. [I-15 traffic](docs/INCIDENTS.md) slows and moves around two vehicles and a service pickup. The model uses direction, hour and clearance distributions from 396 qualifying NDOT records. A five-year replay generated 406 fictional stops. Individual trips, delays and incidents are simulated.

[Airport traffic](docs/AIRPORT.md) follows a northbound departure arc and can arrive from the southern valley on 01L. The aircraft exits onto M, waits for the crossing and reaches its stand. Against the historical inputs for 48 monthly day and night runway percentages, mean absolute error fell from 2.64 to 0.44 percentage points. [Paired aircraft shadow tests](docs/SHADOWS.md) saved 2.1% of renderer CPU on a complete 480-second replay. The largest gains were at the airport in daylight.

The `5074754` release passed 833 Mac, 828 Linux arm64 and 807 portable tests. Both hosts built identical map caches and agreed on 79 image comparisons plus two proofs with the optional timetable. The new [activity replay](docs/VALLEY.md#follow-a-journey) matched 234 full redraws, including 42 held frames and 21 release blends. The trip and crossing checks covered 92,955 scheduled Deuce trips and 1,022,562 scenarios.

Three Mac launches animated 96 frames each across four backing sizes. They had 6, 4 and 6 gaps over 25 ms, all within their first 23 frames. The longest gap was 211 ms. A separate steady window ran 600 submissions in 10 seconds after warmup with no gaps over 25 ms and no fallback copies. Those are application timings on a shared Mac. Linux ran under headless Sway in an ARM64 guest. Pointer, hold, time reset, restart, southern and northern limits and fallback with absent, linked or truncated valley files passed.

Next, compare congestion near the beltway to published speed data, trace arrivals from the north, and check the Tropicana ballpark against dated construction milestones. Keep all local inputs, renderings and device state out of Git.

### Life in the expanded valley

The 15-stop tour now passes [shoppers and a timed noon celebration](docs/TOWNSQUARE.md), [eleven Sunset Park diamonds](docs/SUNSET.md) and [South Point parking and arena arrivals](docs/SOUTHPOINT.md). [I-215 and the airport connector](docs/BELTWAY.md) carry traffic across Exit 10. Aircraft continue across the original boundaries, including a detached sun shadow. Venue calendars and measured paths constrain the simulations. All visitors are simulated.

The release source at `be104f0` passed 810 macOS tests, 805 Linux tests and 784 portable tests. All 55 rendered comparisons matched across ARM64 hosts. The cache checks covered 139 northern redraws, 120 independent valley terrain checks and 121 full valley redraws. Both Mac window launches animated for 96 frames and changed size three times. Sway accepted regular and delayed input and restored all three camera ranges, including the fallback for missing, linked or short valley files. A clean preparation on both hosts produced identical maps. The transit audit covered 92,955 trips and 1,022,562 crossing scenarios.

[Projection measurements](docs/TRAVEL.md) found 12.3% less process CPU in the median camera movement run and 7.2% less over 14,400 complete tour frames. The isolated comparison kept the inputs fixed. Changing whether the bus timetable was installed changed 13 of 54 common views. Repeating all 55 image comparisons with matching inputs restored exact agreement.

Next, connect scheduled Route 117 calls to the South Point entrance, check northern departure turns against measured flight tracks and make simulated roadside assistance affect passing drivers.

### Combined city replay

The combined branch keeps the heads of #31 through #49 as merge parents on top of `1a928d2`. It resolves overlaps in the order of the map layers, weather observations, terminal forecasts, moving crowds, field tray, foreground damage and camera reuse. The two hosts share the same Blood simulation. Source and documentation are sufficient for review. The existing preparation steps still need the local input files.

The combined source at `896ddf9` passed 773 release tests on Apple Silicon, 768 in an ARM64 Linux guest and 747 portable tests. Three independently prepared maps and 55 image comparisons matched across hosts. Replaying movement and clock changes matched 139 northern redraws, 120 independent valley terrain checks and 121 valley redraws. The RTC check covered 92,955 scheduled trips and 1,022,562 crossing scenarios.

Two launches of the resizable Mac window animated for 96 updates each across four backing sizes. The first had three submission intervals over 25 ms and the second had four, with the longest during startup. The headless Sway tests exercised queued and delayed input, a return to live time and restarts at the southern, northern and far valley limits. A missing, symlinked or truncated valley layer fell back to the smaller map. Returning the intact file restored the wider camera position.

Next, check the busiest travel frames and add timed park, shopping district and arena activity to the new map. Record the observations and assumptions behind new events alongside each model.

### Integration checks

The combined window and map passed 313 Linux tests and 305 portable tests. The original center proofs held with the same artwork, prepared margins and timetable. This early integration run exercised Linux and cross-compiled the Apple silicon entry. Native checks followed after the sky changes.

The headless Wayland check reached the far corner (+4154, +1408), restored the airport (+3438, +986), recovered a backup and retained the position across a missing map. The offline map check compared all samples in 24 views. The airport ground reference and aircraft now share one projection.

### Earlier branch checks

- [The Mac window](https://github.com/xberenguer/mini-world-blood/pull/7) shares the simulation and ASCII renderer with Linux. All 232 release tests passed on both ARM64 targets. Both fixed RGB proofs matched the Linux reference twice. The resizable Mac window and a headless Sway layer animated and restarted. The physical Retina panel used 1× backing. Tests also exercised 2× coordinate conversion.
- The local [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated 26 December yielded 51,245 ways and 388,888 point references in the Strip and airport region. The Blood importer produced both exposures of a 3456 × 1536 map. The counts depend on the extract date. See [map preparation and limitations](MAP.md).

- [Southern coverage](https://github.com/xberenguer/mini-world-blood/issues/2) passed 240 release tests on macOS and ARM64 Linux. Two independent map preparations and the three 2560 × 1664 seam proofs matched byte for byte. The camera check covered 15 views. The original center proofs still matched #1. A headless Wayland pointer test reached (+320, +224) with a corner click and (+2560, +1408) with a drag, then reset the clock and relaunched. The Mac test exercised earlier, later, live, four camera choices and resizing.

### Southern display cost

The southern stops reuse projected stadium letters, the stadium shell and the Luxor glass while the relevant lighting is unchanged. Painting outside the visible city is limited without discarding offscreen traffic history. A [paired comparison](docs/PERFORMANCE.md#southern-stops-and-travel) against the Sahara integration matched 4,096 frames and reduced mean CPU time from 5.97 to 5.17 ms on the sampled full tour. The next target is character selection during a pan. Check that it also works on sparse stationary frames.

### Visible rows on the way north

[The northern crop](docs/PERFORMANCE.md#mixed-northern-views) retains the neighbouring source pixels on half-step pans and skips work hidden beyond the edge. Across 7,372 paired frames the complete output and traffic state matched. Two independent release binaries used about 5% less process CPU on a noon trip from the centre to The STRAT, 8% less at dusk and 57% less at the last mixed row. Longer controls at the centre and Tropicana stayed within 0.3%.

With the Westgate monorail from `24141f5`, 629 macOS, 626 ARM64 Linux and 608 portable tests passed. Two map preparations and 37 fixed images matched across systems. Next, measure display transfers independently of the offline scene.

### Map movement and aircraft detail

[Reusing the overlapping map](docs/PERFORMANCE.md#eight-stop-desktop-tour) and skipping clear aircraft corners reduced renderer CPU by 12.4% over an offline 384-second tour. Moving views used 22.4% less CPU. All 11,520 frames matched. Rapid cloud transitions still exceed the 60 Hz budget in some views. Next, measure movement through the original Strip under changing light and compare live frame delivery.

### Parked aircraft

[Stationary aircraft](docs/PERFORMANCE.md#parked-aircraft-on-the-desktop-tour) reuse body colour and coverage while the ground, light and shadows continue to change. On a shared Apple silicon Mac, the paired 384-second scene replay used 18.5% less CPU over KLAS and 1.6% less across the tour. The comparison matched 13,320 paired frames. The standalone build passed 667 native macOS tests, 663 Linux tests and 646 portable checks. Both bakes and 43 scene comparisons matched. Next, profile the southern signals and keep cold and fast-seek timings separate.

### Southern traffic CPU

[Local road timings and coverage](docs/SOUTHROADS.md) compare the same vehicle tickets, masks and rendering before and after clipping unseen lanes, walking the route knots once and reducing repeated work in the traffic queue. Two paired runs measured median CPU reductions of 31.9% and 32.8% for the local roads. The eight full tour views used 4.5% less CPU on average. This leaves the 20% whole-app target open.

The integration on `2137a20` retained the Allegiant and arena calendars. Release tests passed on macOS (502 with two Linux-only skips), Linux (499 with five Mac-only skips) and the portable build (482). The two native hosts matched 26 images. Both Sway launches agreed on the camera after a drag. Next, profile the cost of drawing and projecting parts of the original Strip outside the viewport.

### Faster camera travel

[Shared glyph projection](docs/PERFORMANCE.md#glyph-projection-during-travel) reuses RGB sums for edge selection and colour while preserving both rounding steps. All 1,290 isolated comparisons and 9,200 full frames matched their earlier builds. On Apple silicon the airport trips took 12–13% less process CPU and the two northern trips about 20% less. The centre at noon was essentially unchanged. These measurements exclude display submission.

With the airport, construction and assisted taxi changes from `08da970`, 617 macOS, 614 ARM64 Linux and 596 portable tests passed. The two systems built identical map caches and matched all 37 fixed images. Next, sample the steady window and Wayland layer separately and check CPU on the busiest camera transitions.

### Parallel renderer comparison

The combined build passed 318 Linux tests and 309 portable tests. The new map colors change all four southern sunset views while preserving the eight noon and night views byte for byte. The extended camera recovered its position after a restart and a missing map. The merged e40bd2a revision subsequently passed all 318 native macOS tests. The matching Linux run, two 96-update window checks at four backing sizes and both fixed center images passed.

The [second map revision](https://github.com/xberenguer/mini-world-blood/commit/6144988f3167356f7504887561fda39074493783) passed 303 native tests on each platform and 296 shared tests. Its macOS checks exercised resizing and the detached menu. The subsequent integration keeps its three-channel twilight on both sides of each join. An independent per-channel calculation now checks all sampled pixels at sunset. The return-trip test checks every output pixel after moving the camera, scrolling and returning to live time.

### Mac display checks and startup

The [desktop](docs/UPLOAD.md#desktop-display-checks) now checks for a display bounds change once per elapsed second, independent of whether a new image was submitted. At one quiet stop the previous counter waited 755 ticks in a 30 Hz replay. The replacement waited 30. A normal window still uses AppKit's sizing events.

The isolated release passed 670 Mac, 666 Linux arm64 and 649 portable tests. The two map caches and 43 frame proofs matched. Two AppKit restarts at `d432078` each animated 96 submissions through four backing sizes. All six resize intervals lasted 15.72–18.98 ms. Both launches had an 85 ms gap immediately after the initial show. The interval trace is only enabled by `--window-check`. Follow up with physical display attachment and removal on a multi-display setup and keep comparing startup against steady operation.

### Mac frame delivery

The [Mac window and desktop layer](docs/UPLOAD.md) reuse up to three private surfaces and retain a full-copy fallback. At fixed size, two offline center runs used 22.5% and 24.7% of one CPU core at 60 Hz. Full copies used 41.7% and 50.7%. The trip to the airport used 26.5% at 30 Hz. None of the 3,000 steady submissions exceeded 1.5 nominal intervals. Two resize runs showed six such gaps in 192 submissions. The 20% target and physical Retina checks remain open.

The traffic integration at `e3ef13f` plus the upload changes passed 448 Mac, 443 Linux and 428 portable tests. Five Mac-only checks were skipped on Linux. Both hosts reproduced the two center proofs, twelve southern views, airport view and five event frames. Two 96-update Mac launches showed four backing sizes apiece. Sway preserved the camera and rejected a second history writer. Next, profile traffic and moving views on the extended map.

### Parallel macOS and Linux verification

[The map follow-up](https://github.com/xberenguer/mini-world-blood/pull/8) uses the same three-channel sky on either side of the original image. An independent scalar check verifies all samples in 24 views. The [round trip test](src/southtests.blood) checks every pixel on return to the original district across a clock hold, release and reset.

The [parallel build](https://github.com/xberenguer/mini-world-blood/commit/240561145e9acae195244ae6aba817e95a111f6a) passed 316 tests on both ARM64 hosts with the north Strip changes from 254f1b1. Independent preparations, 12 southern RGB images and both center proofs matched byte for byte. The portable suite passed 308 tests, four fixed proofs and two 56-frame motion runs. The Mac presented 96 updates at four sizes twice, passed all LV menu actions, and changed 180/180 city frames. Eleven city frames exceeded 16.67 ms during concurrent builds. A separate local test sent AppKit key events directly through the focused window handler and verified both holds, both releases and live reset. Physical backing was 1×. Coordinate tests covered 1× and 2×.

Headless Sway accepted a corner click, drag, clock hold, release and live reset. A temporary private history rejected a second writer and restored the camera at (+2560, +1408) on restart. No personal history was read or saved.

### Airport, observations and tour timing

The [airport scene](docs/AIRPORT.md) now includes a curved 26L arrival via A5, a hold short of 26R on taxiway C and quieter nights. The 26L to 26R allocation is illustrative. Official statistics combine those runways. A fresh local `--south-prepare` draws 60 hold markings and 65 centerline lights on the December 26 extract. Prepare in a separate directory to keep the previous terrain available.

The `17c3ee0` integration passed 526 macOS, 523 Linux and 506 portable tests. The two hosts generated identical terrain and 26 fixed scenes. Both Mac window launches changed all four backing sizes, with 96 updates per run. All 180 motion frames changed. Linux restored the dragged camera on restart. The next candidate is a mapped northbound route with a verified crossing sequence.

[Airport operations](docs/AIRPORT.md) covers the four simulated gate turns and current surface reports. The same track can land, slow down, park and leave. [Mac data](docs/OBSERVATIONS.md) uses the shared aircraft, weather and trip logic. Live airport views label [adsb.fi](https://adsb.fi/) observations with cyan tails. Simulated planes use amber. Current reports disappear in preview.

The combined `6d36a0d` build includes the walking parties and airport updates from `28ba5df`. It passed 355 Apple silicon and 351 ARM64 Linux release tests. Four native Foundation tests apply only to macOS. The portable run passed 338 tests, both 56-frame sequences and all four reference hashes. Independent map preparation, twelve district proofs, the gate-turn proof and both center proofs matched byte for byte. Sample comparisons covered 24 terrain views. A separate paired sampler replay matched 7,280 frames including glyph keys, damage and output pixels.

Each of two AppKit runs animated 96 updates at four sizes including menu controls and feed selection. Physical backing was 1×. The camera check covered 480 positions and all 180 city frames changed. The motion test found zero outliers. Virtual Sway passed click, drag, hold, release, live reset, exclusive writing and restart at (+2560, +1408) with a disposable history. [Timing results](docs/PERFORMANCE.md) include rendering and upload costs. Both AppKit runs showed two long submission gaps.

The opt-in network checks during integration received four aircraft packets each, 22 regional tracks on macOS and 23 on Linux, eight matching RTC trips and KLAS weather. A separate 24-second Mac window check showed up to 15 reported aircraft in view, zero in preview and a return to current reports on reset. These counts depend on coverage. No reports or locations were saved in Git.

### Next checks

1. Verify physical 2× backing on a suitable screen. Measure steady macOS uploads and actual display gaps for [performance](https://github.com/xberenguer/mini-world-blood/issues/6). Continue testing Linux presentation separately.
2. Extend event travel to the stadium. Verify pedestrian approaches, game-day congestion and parking against a quiet date. Keep calendar releases distinct from estimates.
3. Check the [Caesars and Flamingo facades](https://github.com/xberenguer/mini-world-blood/issues/4) at all exposures against dated references. Audit masks around roads and foreground objects.
4. Verify mapped taxiway connections and add published work-zone dates. Distinguish dated arrangements from simulated incidents. Test expiry, rewind and restart.

Keep the source art, map extracts, generated caches, local feeds, history, credentials and test captures outside Git. Record reproducible checks and public sources here or in the linked notes.

### Sunlight at Harry Reid

[Aircraft shadows](docs/AIRPORT.md#aircraft-shadows) now follow the selected sun, cloud cover and distance above the airport. A shadow can enter the view before the aircraft, and it approaches the fuselage as the wheels reach the runway. The ground height is an estimate. Obstructions between the sun and the ground are still omitted.

On top of `08da970`, both map caches and 37 fixed images matched between macOS and ARM64 Linux. Release tests passed 620 on macOS, 617 on Linux and 599 portable. Additional private replays checked 296 warm redraws, 80 reloads and 60 release frames. Next, check the shadows on the terminal approach and model taller aircraft separately where type data supports it.

### Shared airport integration

The airport and the macOS observation work now share the latest terrain join, guest and clock changes. Linux initializes the flight mode before the first frame. A live startup waits for reports, including when the network is unavailable. Time previews start with the offline model.

The integrated build passed 354 Linux and 341 portable tests. Both fixed artwork frames and both synthetic frames retained their approved hashes. The 960 timed tour frames and eight clean redraws passed. On Linux ARM64, the airport view averaged 384 µs of CPU drawing per frame at noon and 626 µs near sunset. Moving between neighborhoods averaged 3,838 µs. Display composition and the network are outside those timings. The Darwin cross-build produced 70 ARM64 objects. Native window checks remain separate.

### Northbound departures

Watch the D gates before a northbound roll. The modeled aircraft wait on D, cross an empty 26R, stop again and depart on 01R. [The seasonal schedule](docs/AIRPORT.md#seasonal-departures) uses published 01L and 01R shares together. The six-hour choice and the specific 01R assignment are illustrative. They do not prescribe the track of a reported plane.

On `07c1836`, 596 Mac, 593 Linux and 575 portable checks passed. All 37 fixed frames and both map caches agreed between hosts. The next check is shadow shape and fade at low sun, including views showing only the shadow.

### Runways and aircraft size

Two independent map builds matched byte for byte with all four runway axes recognized. The aircraft tests include late metadata, both directions of the slow ground transition, moving shadows, wing clipping and redraws at 36 headings. The combined build passed 363 Linux tests, 350 portable tests and the eight-view tour. Four AppKit network tests are specific to macOS.

### Surveyed stands and approach lights

The December 26 Nevada extract produced 51,442 ways, 389,504 point references and 57 accepted aircraft positions. Two preparations matched. A week of five-minute samples averaged 32.77 simulated parked aircraft and 3.94 active carts. A nearby reported plane suppresses its parked counterpart. The sparse airport renderer matched a full redraw through arrivals, departures and approach pulses at odd camera offsets. The current build passed 375 Linux and 362 portable tests.

### I-15 to the southern edge

The four streams keep their lamp direction at the join. The tested Nevada extract preserved every ground RGB value and gate byte. The sparse view matched full redraws after a camera move, a time change, release and rewind. All four center proof hashes remain the same. 379 Linux and 366 portable tests passed.

### Caesars Palace and Flamingo

[The facade survey](docs/FACADES.md) records the dated references, visible surfaces and a reproducible before-and-after comparison. All four fixed proofs changed in the same 19 character cells. The full daylight image held, the loop closed and the two-way coach masks passed. The integration passed 387 native macOS tests, 383 on Linux and 370 portable tests. Recheck the southeast corner when the source illustration includes the new pylon.
