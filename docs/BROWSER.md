# Las Vegas in your browser

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/return-home.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/return-home.gif?v=vegas1" alt="The city slides past the camera and settles on the central Strip." width="570"></picture></a>

[Open the starting view](https://xberenguer.github.io/mini-world-blood/#view=1798437700000,560,350) · Press **H** or **Home** to make this move yourself. The clip slows the return down.

[Open the city](https://xberenguer.github.io/mini-world-blood/). It opens on the same illustrated Strip as the desktop, at Las Vegas local time. A [replay link](#replay-a-moment) can take you to a different place and time.

## While the city loads

A prerendered still of the illustrated Strip appears while the city loads.
Traffic starts moving once the browser has verified the artwork and loaded
the renderer and base map. On a warm start the browser can reuse cached
files. It still checks the Strip before showing the first interactive frame.

If the Strip download fails or the artwork fails verification, startup
stops. Check your connection and reload the same link to retry. Keep the
`#view=` fragment to reopen a replay at the same place and time. Optional
lighting and map downloads can fail without replacing the illustrated Strip.

## Neighborhood trips

Select **Full map** and wait for the valley to load. Under **Help → Neighborhood trips**, choose all seven files from a matching local household simulation together. The browser checks each file and the surrounding roads before using them. If registration fails, the existing traffic continues. Reloading clears the selection. The website does not upload these files or supply the private trip data.

The trips are estimates. Regional traffic and lighting data must both load. Additional district visits also require compatible city and district routes.

## Controls

| To | Use |
| --- | --- |
| Move | Click toward a side, drag, swipe or use the arrow keys |
| Return to the central Strip | The target button or Home |
| Pick a spot or start a tour | Destinations |
| Stop a tour | Move the map or press Space |
| Move one minute | Tap a time arrow or press − or + |
| Speed up | Hold a time arrow, then release |
| Set a time | The clock between the arrows |
| Return to the present | Now or 0 |

## Mountains and Lake Mead

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-17592,7598"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-red-rock.webp?v=28r2" alt="Desert slopes and bands of relief at High Point Overlook on the Red Rock scenic loop." width="840"></a>

[Go to High Point Overlook](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,-17592,7598) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-red-rock.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

Choose **Full map** on the toolbar and confirm with **Load map**. The [full map link](https://xberenguer.github.io/mini-world-blood/?region=full) opens that same prompt. Both keep your position and time setting. A green dot beside **Full map** indicates that the regional terrain has loaded.

To start somewhere else, open **Destinations → Mountains & Lake Mead** and choose a stop. Try [Calico Hills in the morning](https://xberenguer.github.io/mini-world-blood/#view=1798393056000,-14394,7460) or [Hemenway Harbor at noon](https://xberenguer.github.io/mini-world-blood/#view=1797364800000,25032,-9710). The city stays available while the map loads. The camera moves to the destination once all six files are ready. **Home** takes you back to the central Strip.

The [original neighborhoods](INNERBLOCKS.md), [second survey](INNERGAPS.md) and [6,543 additional roofs](INNERDEPTH.md) share one 1.59 MB startup file. The [road survey](PAVEMENT.md) adds 0.56 MB and [open ground](GROUND.md) adds 1.60 MB. These layers add detail around the illustrated Strip. Visit [Living Rose Street](https://xberenguer.github.io/mini-world-blood/#view=1798412115000,7122,3160) without requesting the regional atlas.

With [traffic and streetlights](REGIONALTRAFFIC.md), [outer buildings](RIMBLOCKS.md) and [roof colors](ROOFCOLORS.md), the region adds **293 MB** to the city download. The browser reserves about **1,435 MiB** of WebAssembly memory in total. If there is only room for the original building file, the viewer can still load traffic and streetlights. If memory is tighter, it can use just the six original layers. Browser overhead and textures use more. A slow connection, limited memory or an older browser can prevent loading. Normal startup and panning within the city do not request these files. An outer replay link also waits for your approval. You can cancel with Escape, the Cancel button or Home. The browser can keep the memory reservation until you refresh. Retrying reuses it.

At Calico Hills, move east toward Summerlin. The old streets and the new terrain share a camera, a clock and a single final ASCII grid. See [coverage and limitations](VALLEYWORK.md#exploring-the-full-rectangle) for the difference in survey detail.

The published version uses [lossless elevation packing](VALLEYWORK.md#a-smaller-terrain-transfer-with-the-original-elevation-grid).
For a local site, the ordinary archive takes about 90 MB more space. Keep
it through native staging and gallery checks. To prepare the same packed
site as Pages, run `python3 -BS tools/terrain/repack_ridge.py "$site"`
as the last step on a fresh illustrated release with all survey layers.
Keep the six original gzip files for native reconstruction.

### Stage the optional region

For an illustrated build with the western and district surveys already staged, run the following command from the project root. Use a new site directory outside Git. The [release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-region-20261228) provides five layers. The installer also fetches the [original building layer](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-lots-20261228). Add `--source /path/to/archives` to use local copies of the same gzip files.

```sh
python3 -B tools/terrain/stage.py site "$site" --supplements --homes --details --streets --infill --neighborhoods --pavement --ground
```

The [expanded building layer](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-homes-20261228) goes in `lots-77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef/lots.bin.gz` in an offline archive directory. Keep `lots.bin.gz` in the root as well. The website keeps both building archives for compatibility. A visitor downloads a single building layer after the page, worker and renderer agree on the edition. Omit `--homes`, `--infill`, `--neighborhoods`, `--pavement` and `--ground` for the original outlines. Omit all optional flags for the original six layers without traffic.

The [road details](REGIONALTRAFFIC.md#freeway-lighting-and-pavement) require `--supplements` and work with either building edition. Keep `mountain-details.bin.gz` in the archive root when installing offline. The installer stages it under its content hash on the website. Only viewers that recognize that edition request the file.

Select `regional_infill` in the release workflow to add all five
[neighborhood archives](VALLEYWORK.md#download-prepared-data). It requires
`regional_supplements`, `regional_homes` and `regional_streets`. The worker
checks building, pavement and ground data independently at startup. Regional roof colors
need both expanded surveys and the matching infill stream. Missing optional
data leaves the other compatible layers available. The 9 MiB reservation
covers the regional additions and the shared 7.5 MiB cache.

On a fresh page load, the browser uses the same build ID for the viewer, worker and WebAssembly module. The installer derives this ID from all three files, so changes to the renderer reach returning visitors even when the map data stays the same. Reload an open tab to pick up a new release.

The [street update](MOUNTAINSTREETS.md#residential-subdivisions) uses
`regional_streets` in the release workflow or `--streets` on a site with
`--supplements`. Keep both [archive names](VALLEYWORK.md#download-prepared-data).
After permission for regional travel, current workers and Blood agree
on the replacement size and CRC before reserving the extra 902,184 bytes.
The worker checks the new file through gzip EOF and SHA-256 before sending
any street bytes. A missing or damaged download falls back to the base streets.
Once a transfer starts, a rejected chunk discards the batch. Older viewers,
or browsers without the extra memory, can still request the six original files.

The installer checks the compressed and decoded sizes and hashes before it adds the menu to the generated page. The worker reads the six base files and optional supplements from the same origin in sequence. Blood accepts each layer into staging, checks its length and content, then attaches the set at a frame boundary. A missing, damaged or oversized response leaves the previous map in place. A stalled transfer expires after 90 seconds without progress. Offline checks run with `python3 -B tools/terrain/test_stage.py`, `python3 -B tools/terrain/test_homes.py`, `python3 -B tools/terrain/test_details.py` and `node --max-old-space-size=64 tests/worker-streams.mjs`.

## Replay a moment

Choose **Weather replays** for [rain near the Strip](https://xberenguer.github.io/mini-world-blood/#view=1707170160000,384,302,wx), [the same hour one week later](https://xberenguer.github.io/mini-world-blood/#view=1707774960000,384,302,wx) or the [Bellagio wind hold](BELLAGIOWIND.md). These links add `,wx` to the usual bookmark. The viewer reads two size and digest checked files from the hosted LA survey. The [Flamingo Wash](FLAMINGOWASH.md) views also load a small gauge file with the expanded map. Ordinary bookmarks skip these weather downloads. A manual move during loading cancels the weather jump. Choose **Now** for live time at the current location.

On the hosted site open **?** and check **NOAA radar and clouds** for
the current or selected time. This requests public observations from NOAA
on AWS and may refresh every five minutes. The help panel shows available
observation times, the precipitation estimate and local cloud coverage.
Check **Use airport weather** separately for the KLAS report. Changing to a
packaged replay cancels the optional grid request. No location permission
or API key is needed. The provider receives your IP address and requested
time. [Radar data](world/MRMSRATE.md) · [Cloud data](world/GOESMASK.md)

Use [Earth, LA and I-15](world/WEATHER.md) to follow the same storm across scales. The clock on Earth uses UTC. LA, Las Vegas and the drive use Pacific time. Each viewer opens separately.

[Open Fontainebleau on December 27, 2026 at 7:30 p.m.](https://xberenguer.github.io/mini-world-blood/#view=1798428600000,-368,-1243) The link sets the camera and starts the Las Vegas clock at that instant once the required map is ready. The clock then runs at normal speed. **Preview** shows the local date and year. You can move freely, step across midnight or set a time on the displayed date.

Reload to replay the original moment. **Now** or **0** returns to live time at the same camera and removes the replay fragment. Moving around never rewrites the link. During a download, move the camera or use a clock control to cancel the pending replay. If a map extension fails, you can keep exploring the loaded city.

The fragment stores `#view=UTC_MILLISECONDS,PAN_X,PAN_Y`. Use decimal integers and a Las Vegas date in 2020–2099. The city spans −12486 to 7226 horizontally and −3328 to 4736 vertically. With the optional region those limits extend to −37888 through 25088 and −21504 through 19840. A link at −7110 can still use the earlier west map. Farther west, the viewer waits for a matching pair of western maps before moving the camera or starting the replay clock. Invalid links leave the normal startup unchanged. The browser sends no fragment to the server and saves no view preferences. Replays use simulated weather and the installed city model, so they cannot establish what happened on a particular date.

To see [Las Vegas Ballpark](AVIATORS.md) at the 2026 opener, use `#view=1774663860000,-9728,3780` for March 27 at 7:11 p.m. Pacific. Try `#view=1798437600000,-10080,-700` for Desert Shores at 10 p.m. on December 27.

## What runs locally

The renderer, city, camera and clock are written in Blood. A worker runs the compiled WebAssembly. JavaScript delivers browser events, reads files you choose and presents the finished 2560 × 1664 frames. The desktop and browser can show the same frame given the same version, time, map, observations and simulation state.

Every [Las Vegas link](https://xberenguer.github.io/mini-world-blood/) uses [Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, map data © Google. The two required desktop crops total about 3.7 MB. No file selection is needed. The [RTC timetable](../DATA.md#transit) adds 60 KB and supplies scheduled bus positions on covered dates.

Under **Sphere playback**, choose [Flushed](https://xberenguer.github.io/mini-world-blood/#view=1798437512000,0,0), [Crying](https://xberenguer.github.io/mini-world-blood/#view=1798437558000,0,0) or [BEPIS](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,0,0) to start a show. Choose the same title again to restart it. The two faces work offline with a prepared local build. The site loads the [ASCII edition](SPHERE.md#bepis) automatically. A verified local recording joins the cycle. Pick a [simulated design](SPHERE-SHOWS.md) for one visit. Venue hours and estimated crowds continue independently.

The viewer simulates traffic on your device. [Live desktop reports](../DATA.md#live-inputs) can change the aircraft, bus positions and weather. Neither your saved camera nor your optional recordings are published. Open **?** to select your own matching `strip.png` and `margins.png` from [desktop preparation](../README.md#las-vegas). File selections last until reload. Use artwork you have permission to use.

Alongside the Strip artwork, startup needs the program and about 23 MB of compressed map data. The optional sunlight download adds about 6 MB. Downtown adds about 39 MB. Exploring the outer valley adds about 53 MB. The optional [west valley](WEST.md) adds another 53 MB when you pan past the old Downtown boundary or choose North Las Vegas Airport, Springs Preserve, Lake Sahara or Spanish Trail.

To continue into [Summerlin](SUMMERLIN.md), move left to the end of the west map, wait for the next 50 MB and keep going. You can also choose **Las Vegas Ballpark** or **Desert Shores** under **Destinations**. Neither western download is needed for the initial Strip view or the city tour. A current browser with WebAssembly SIMD and gzip decompression is required.

The [solar horizon](SHADOWS.md#what-moves-at-home) moves shadows across the outlying districts and the open ground where the survey and Strip artwork agree. Direct sunlight fades toward sunset and stays off overnight. The browser checks the lighting data against each map. If the light layer is unavailable, the city keeps its original exposure. [Travel farther west](#reaching-the-west-valley) requires matching sunlight data.

### Optional airport weather

Open **? → Use airport weather** to request the [National Weather Service observation at Harry Reid Airport](NWS.md). The switch starts off on every visit. The panel shows the observation time in Las Vegas, which can be earlier than the city clock. Cloud cover affects brightness and shadows. Wind moves fountain spray. Reported rain and thunderstorms affect the simulated scene. A single airport reading cannot describe conditions everywhere in the valley.

Requests use a fixed public station, without credentials or device location. They pause in hidden tabs and during previews. Choose **Now** to resume. If the reading expires, fails validation or cannot be fetched, the city returns to simulated weather. Turn the switch off to discard the observation.

### Local screens

Under **?**, the Sphere accepts a [local motion pack](SPHERE.md) up to 64 MiB. The Resorts World west wall plays an original 130-second light film automatically. Each tower also accepts its own [local wall pack](rwglass.md) up to 32 MiB. Select `rwwest.bin` and `rweast.bin` separately or together. A file for the wrong wall or a damaged clip leaves the previous display intact. Both towers follow the same Las Vegas clock as the rest of the city. The files stay in memory on your device until you close or reload the page.

## Publishing a build

The [first release](https://github.com/xberenguer/mini-world-blood/tree/da77ae6dca1bef66610c811ec9ecf9e1fe441442/web) includes the browser bridge, controls and Linux build instructions in source form. Development continues on [the browser branch](https://github.com/xberenguer/mini-world-blood/tree/codex/browser-city/web). Each release selects a full tested commit so a newer desktop branch does not change what visitors see until it has been checked.

For an authorized local preview, see the [illustration requirements](#illustrated-edition) first. With Blood 0.0.22, Clang, LLD and Binaryen 133 on Linux, run these commands at the repository root. Keep both temporary directories outside Git.

```sh
site=$(mktemp -d) &&
plates=$(mktemp -d) &&
web/build.sh "$site" &&
web/maps.sh "$site" &&
web/illustration.sh "$plates" &&
web/edition.sh "$site" "$plates/strip.bin.gz" &&
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$site"
```

Test a stationary scene, travel in both directions, the clock, map extensions, a narrow screen and a reload. For the [manual Pages release](https://github.com/xberenguer/mini-world-blood/actions/workflows/vegas-pages.yml), select main, provide the tested source revision in full and require the approved City 1 layer. Check the first frame, replay links and gallery against that same illustrated release before publishing.

### Optional district roofs

For 4,258 more building outlines around El Camino Road and Spanish Trail, prefix the `web/maps.sh` command above with `DISTRICT=1`. Keep the trailing `&&` so a failed step stops the preview. This map step needs Python 3 with its standard library, TLS certificates and the ordinary Linux build tools. Continue with the same Strip preparation.

```sh
DISTRICT=1 web/maps.sh "$site"
```

For a Pages release, run the **Las Vegas browser release** workflow on main. Supply the tested full revision and enable **Include the verified El Camino and Spanish Trail district survey**. This changes the district outlines and keeps the illustrated Strip. Older revisions without the district build fail that option before publication. Matching layers enable [Echo Trail and Paul Meyer](SPRINGPARKS.md).

Only this opt-in step retrieves the extra [Microsoft outlines and USDA NAIP exports](NEVADAROOFS.md#optional-aerial-comparison). It checks all lengths and SHA-256 digests, including the dated Nevada extract and the one ZIP member. [Shared Blood code](../web/build/district.blood.in) prepares the district and bakes the same layers used on desktop. Both the [ordinary](../web/build/survey.sha256) and [district](../web/build/district.sha256) manifests cover all six maps, including the paired v2 west and Summerlin layers. The district manifest also covers the intermediate geometry. An unexpected source or bake stops packaging. Generate a complete set in a fresh directory for each release.

The same district bake can also produce an optional `northcast.bin` for the STRAT and Fremont canopy. After all six maps pass verification, the packager checks the 5,716-byte file against its pinned SHA-256 and adds only `northcast.bin.gz`. A missing companion preserves the six-map release. A present but invalid one stops packaging. The ordinary survey omits it. The illustrated option is independent. The browser and the native preview generator apply the correction only to matching maps. If a browser cannot fetch it in time, the original North lighting stays in place.

### Reuse the published district

If a source service is unreachable, a release with an unchanged map can
use the previous public edition. Enable both the district option and
**Reuse the seven verified public district files** in the manual release.
The equivalent map step on Linux, after building a fresh viewer, is

```sh
DISTRICT=1 PUBLISHED_DISTRICT=1 web/maps.sh "$site"
```

This checks each archive against its recorded byte count and SHA-256,
then checks the decoded map against the six district hashes and the
separate northern shadow companion. It reads only those seven public
files. It never imports artwork, observations or browser state. A missing
file, redirect, changed digest or local input stops the release before
any transfer to the site directory. The viewer, timetable, optional
regional layers and ASCII gallery still go through the usual build.

Leave reuse off when updating the survey. Rebuild from sources, verify
the new map and then refresh the archive sizes and digests in
[`district.py`](../web/build/district.py) from the published edition.
The default source build works independently of an earlier deployment.

### Local district inputs

For a fully offline map step, use `DISTRICT=1 DISTRICT_INPUTS=/absolute/input/directory web/maps.sh "$site"` with the same newly built viewer. The directory must contain `nevada-latest.osm.pbf`, `Nevada.geojson.zip` and the eight named PNGs under `naip/` from the [Linux recipe](NEVADAROOFS.md#optional-linux-district-bake). An absolute `PBF` can supply the same extract from another directory. Supplying only `PBF` in district mode stops the build to prevent unexpected network access.

Help credits the additional building outlines © [Microsoft](https://github.com/microsoft/USBuildingFootprints), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), checked against USDA NAIP imagery from May 2024. The imagery and the outline cache stay out of the viewer. The ordinary survey remains available through `web/maps.sh "$site"` with no district variables.

Run `python3 -B web/build/test_district.py` without any source files to check the size cap, altered inputs, links, redirects and offline failure paths. For a local comparison with the native district bake, run this from the repository root with `site` set to the fresh output directory. Use `survey.sha256` for an ordinary release.

```sh
set -euo pipefail
while read -r digest file; do
    [[ "$file" == nevada-roofs.bin ]] && continue
    gzip -dc "$site/$file.gz" | sha256sum | grep -Fx "$digest  -"
done < web/build/district.sha256
```

Before the Summerlin extension, a fresh WebAssembly viewer and the pinned local inputs produced exactly ten public files per edition on Linux ARM64 with Blood 0.0.22 and Binaryen 133. All five decompressed layers matched their respective native references. North and south also matched byte for byte after compression across editions. The build refused a bad mode, local inputs without opt-in, missing inputs, the wrong PBF, a PBF alone in district mode and a previously packaged site. This offline packaging check did not publish the viewer or repeat the downloads.

### Checking replay links

In a scratch copy of the source, stage all three browser modules with the same file names used by the web build. The focused native checks need no downloaded maps or observations.

```sh
scratch=$(mktemp -d)
mkdir "$scratch/src"
cp src/*.blood "$scratch/src/"
cp web/bridge.blood.in "$scratch/src/bridge.blood"
cp web/mountains.blood.in "$scratch/src/mountains.blood"
cp web/terrain.blood.in "$scratch/src/terrain.blood"
sed 's/symbols: \[/symbols: ["vegas_web_*",/' package.blood > "$scratch/package.blood"
(cd "$scratch" && blood test --release --guard -k 'Web ' -k 'Public survey' -k 'NWS KLAS browser')
```

For a browser check, open the Fontainebleau link, change the time and reload. Try the same instant at `-6714,3096` with the west download delayed. Check the first frame there, cancel another attempt with Home, and confirm that **Now** keeps the current camera. Also check a plain link, a date outside the supported years and an out-of-bounds camera.

To test early cancellation, delay `north.bin.gz` and open [Desert Shores](https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700). Choose Home while the north map is loading, then release the response. The camera and clock should stay live at Home. The north map can finish, but no requests for the valley, west or Summerlin should follow. Open a new [Ballpark link](https://xberenguer.github.io/mini-world-blood/#view=1774663860000,-9728,3780) and verify that all three maps can load.

### Illustrated edition

The authorized project site requires the illustrated Strip. The street and building survey supplies the surrounding map. Never publish the intermediate survey build or use it for public Strip previews. Rights to the original illustration remain with its creator. Get permission before distributing a separate copy. Keep the original, cropped images, generated layers, local schedules, observations and recordings out of Git.

The [headless Blood builder](../web/build/illustration.blood.in) uses the same Linux image reader that produced the reference desktop plates. For a local check, on Linux ARM64 with Blood 0.0.22, GDK Pixbuf 2.44.8, GTK 4.24.1 and Glycin 2.2.6, run the following after preparing the survey. The source JPEG and RTC archive have fixed digests. To work offline, set `CITY_SOURCE` and `RTC_ARCHIVE` to absolute paths to the matching files.

```sh
plates=$(mktemp -d)
web/illustration.sh "$plates"
web/edition.sh "$site" "$plates/strip.bin.gz"
```

The builder fits a 1479 × 832 panorama, reads its centre and packs the 99 west and 100 east columns with the overlap required by the desktop. The release ships only the two 1280 × 832 RGBA planes together and a timetable regenerated from the official RTC feed. If the source changes, review the new geometry, service dates and credits before updating digests. A failed build leaves the previous deployment live.

Check a fresh visit, a cached reload and a [weather replay](https://xberenguer.github.io/mini-world-blood/#view=1707170160000,384,302,wx). Delay `strip.bin.gz` beyond the optional downloads and confirm the preview stays in place. Block the file or change one byte. The viewer must report the failure and stop before the first interactive frame. Restore the file and retry the same URL. Verify the illustrated Strip at Home and compare the airport with the desktop at the same clock and camera. A rejected timetable should leave the ordinary bus model available.

## Map and lighting credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [survey build](../web/maps.sh) verifies the [December 26 Nevada extract](https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf) from Geofabrik, then projects the south, north, valley, west and Summerlin layers and their solar data. An identical local extract can be passed via an absolute `PBF` path. No desktop wallpaper is used to build these layers.

This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050). The [lighting model](NORTH.md) interpolates medians of five 2025 monthly radiance composites to guide simulated street lighting.

## Reaching the west valley

Each destination is a manual choice. During a download, click elsewhere, choose Home or adjust the clock to cancel the jump. A map in progress can still finish loading. Further maps for that jump stay queued only while the destination is active. An unavailable map leaves the current city running. Choose the destination again to retry. Reload the page to retry a link or replace outdated maps.

The current worker waits for Blood to confirm that the sunlight data matches the first three maps before requesting the west valley. With the district files, this check saved a 52,977,441-byte download and an 84,983,844-byte buffer on each failed attempt. Older Blood builds can still request the whole west file.

To check, block `sun.bin.gz`, reload [the Ballpark view](https://xberenguer.github.io/mini-world-blood/#view=1774663860000,-9728,3780) and verify that the valley remains usable without requests for `west.bin.gz` or `summerlin.bin.gz`. Unblock the file and reload the same link. With matching maps the replay should open at the ballpark.

A v1 west map stops at −7110 and never triggers a Summerlin download. With a v2 west map, the viewer streams Summerlin through the same bounded transfer buffer, checking its own header, origin, survey time, length and CRC32C before extending the camera. Part 9 carries west, 10 remains reserved for airport weather and 11 carries Summerlin. If the decoded percentage stops changing for 90 seconds, an extension request expires. A retry starts with an empty buffer and a fresh checksum.

### Checking the Summerlin extension

For the December 28, 2026 check, a Linux ARM64 WebAssembly build ran in Chrome 159 on macOS with public survey maps. Both the ordinary and district sets matched their manifests. Twelve guarded native browser tests and three district input tests passed. In each edition, six fixed browser frames passed the full 121,856-cell ASCII check and matched native RGBA checksums. The samples included the opener, a quiet midday at the park, Desert Shores at night, both `-12486,4736` and `-7111,-3328`, and a return to the opener. These comparisons used no artwork, live reports or recordings.

Test the v1 boundary, then cross the same boundary in both directions with v2. Cancel once while west is loading and once during Summerlin. Return Home, adjust the time, interrupt a tour and repeat after reload. In the local check, a missing file, dropped connection, short body, oversized body, stalled stream, changed payload, v1 header, stale survey and swapped sheet each kept Lake Sahara usable. A subsequent request succeeded. The stall test used an accelerated timeout. A cached older worker and a separate run with older WebAssembly both kept west destinations usable without fetching Summerlin or leaving a loading message up. A 390 × 844 touch viewport also passed movement, clock and resize checks.

With the compressed district maps staged locally, the final 49.7 MB request took 681, 702 and 767 ms to its first Summerlin frame at noon, the opener and night. Each run presented ten frames during that interval using OffscreenCanvas. The longest gaps were 211, 212 and 247 ms. Across the touch and desktop checks the WebAssembly high-water mark reached 482 MiB, excluding canvas, browser and stream overhead. These measurements come from desktop hardware. Physical phone memory and the pause when a map joins remain worth checking.

The eleven staged files for the district survey totalled about 226 MB before adding the optional edition or gallery. The workflow checks the complete site after the gallery step. [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) include a 1 GB site size, ten minutes to deploy and a soft monthly bandwidth limit of 100 GB. The checks above used local files and did not measure a deployment.

### Drawing while a map is prepared

The worker can draw the current city and accept controls while Blood prepares the next map. Part 12 negotiates these short calls at startup. Each call resumes the loader without advancing the clock or consuming a key. On the normal drawing tick, Blood installs a completed map and its ground index together. Earlier workers and programs still use their synchronous handoff.

North checks and unpacks 256 KiB at a time. The valley checks up to 1 MiB per call directly in its final vector. The other two sheets still accumulate their checksums during download. Blood registers the same landmarks in the same order as the desktop, then indexes vegetation in batches of 64 rows. The worker can yield between batches. A 100% transfer means all bytes arrived. The camera can cross the new boundary after preparation succeeds.

Only North adds seams to the illustrated Strip. Blood holds 85,453 original night samples around those edges until North loads, then joins both exposures and applies the night curve once. Later extensions refresh lighting and camera caches without rebuilding the Strip. Choosing a new local pair always replaces the earlier registration. The public survey needs no illustration or saved edge samples.

For the focused checks, copy `package.blood` and `src/*.blood` into a scratch project. In that copy, add `"vegas_web_*"` to the package's FFI symbol list as in [the browser build](../web/build.sh). Keep the native entry point. Copy the three browser modules as shown in [Checking replay links](#checking-replay-links). Run `blood test --engine native --release --guard -k 'Web map' -k 'Web plate' -k 'Growing cover batches'`. The tests compare every word in four exposure arrays, verify row offsets across uneven batches and check that unfinished sheets cannot change the active map.

In a local check against `819715e`, SHA-256 values matched for all 20 survey frames and all 23 frames using a synthetic registered pair, including a rejected change and recovery. Every frame passed a full ASCII check. Another six frames for each of the ordinary and district surveys matched native RGBA checksums. These tests ran without source artwork.

A local server streamed the 49,736,595 compressed Summerlin bytes in blocks of up to 256 KiB separated by 65 ms. Chrome 159 presented 391 frames during the 13.7 seconds to the first Summerlin frame. A second run reversed from the previous boundary to `-6790,25`, stepped the clock and selected Now while the map loaded. The camera stayed there through attachment. Moving back across the boundary to `-7430,25` reused the one download. The worker presented 381 frames over the 13.4 seconds of that request.

### Timing map preparation

An initial profile of three public survey loads on `dc66026` isolated two costs after download. Decoding and registering North took a median 239 ms. Building the seasonal ground index took a median 244 ms for Valley, 244 ms for West and 231 ms for Summerlin. Those measurements guided the work split. The comparison below used a later baseline that also included central solar shading.

Compare `819715e` and `facc335` with the same six compressed district layers on a loopback server. Use a fresh page for each load, a fixed host clock, OffscreenCanvas and a direct link to `-9728,3780`. The December 28 check ran twice at each of `1798401600000`, `1774663860000` and `1798437600000` in headless Chrome 159 on macOS. Each build went first once at each time.

The worker measured from the start of each request through the first completed drawing of its sheet. The gap is the longest interval between completed worker frames during that request. The draw is time spent rendering and attaching the sheet on the last tick. Each column shows a median over six loads.

| Sheet | Prior gap (ms) | New gap (ms) | Prior draw (ms) | New draw (ms) |
| --- | ---: | ---: | ---: | ---: |
| North | 227.8 | 59.5 | 197.5 | 12.0 |
| Valley | 279.3 | 55.0 | 249.1 | 12.5 |
| West | 207.4 | 59.3 | 176.9 | 15.4 |
| Summerlin | 207.4 | 59.6 | 175.2 | 21.9 |

Over each four-sheet journey, the median longest gap fell from 279.3 to 61.2 ms. The worst observed gap fell from 320.5 to 75.8 ms. The new attachment draws took at most 24.9 ms. Gaps between frames still exceeded a 30 Hz interval during every request.

Median combined request time changed from 2.628 to 2.632 seconds while the median number of frames presented grew from 37.5 to 55. Peak WebAssembly linear memory reached 478 MiB in both builds. The separate synthetic plate replacement test reached 488.4 MiB in each. Browser and canvas allocations are separate. A slower device can take longer to finish loading while serving additional frames.

The new worker also received a Home press and a one-minute step after the last network byte, during preparation of each sheet. In two runs the worker received a simulated hidden-tab signal until preparation finished. All four sheets attached at Home, the minute applied once, and no subsequent sheet was requested until the next explicit selection.

Eight rejection checks covered an invalid North cover mask, a nonzero high byte outside that mask, invalid survey dates and checksums in North and Valley, the wrong Valley version and an ordinary west map paired with district layers. Each left the last complete map usable. Retrying with matching files reached Desert Shores and the ballpark. Pairing the new worker with the WebAssembly from `819715e` also reached both destinations, as did the reverse pairing.

### Earlier west valley checks

The browser and Mac matched 58 fixed frames across all 247,070,720 pixels with identical local plates, a 785-trip timetable and no live observations. The added frames cover all three western stops at several hours, including daytime and evening [Lake Sahara outings](SAHARA.md). The public view also crossed the old boundary in both directions, reached the far-left limit and returned to Home. A phone-sized viewport and reload kept the camera under manual control.

A missing transfer, short or oversized file, bad checksum and well-formed file from a different survey each left the previous map and clock usable. The test canceled a jump before a good retry finished and checked that the camera stayed at Home until the next selection.

## December 27, 2026 rendering checks

The browser and native renderer agreed on all 195,952,640 output pixels across 46 full frames with the same local plates, bus schedule and simulated observations. The sequence covered the central Strip, airport, UNLV, Fremont, Sunset Park, South Point and Cactus Garden at several hours, including the evening and New Year. The 1,057 macOS release checks included the survey bridge and the band boundary tests. An independent Linux build produced the same four uncompressed map hashes.

The public map reached the outer valley and accepted a clock step in seven additional browser runs. Those runs covered an absent, truncated, corrupt or stalled shadow file and a valid file with an outdated checksum for each of the three map layers. Browser checks also covered both pan directions, an explicit tour and manual stop, dragging, time holds, the Las Vegas clock, reload and phone layouts.

Future checks should compare the public map on either side of the centre crop at the same instant, then measure drawing costs on low-memory devices. Keep the original source image, personal observations and local playback files out of the public release.

### Panning through daylight

The public centre and its margins hold 1,230,528 exposure samples. Solar rays start from fixed map coordinates, so overlapping grid cells keep the same shadows as the camera moves during a ten-second sun interval. With unchanged lighting, the browser restores samples leaving the grid and shades those entering it. A new interval, a lighting change or a map reload still invalidates stale data. The illustrated centre caches its own set of eligible ground samples and shades the daylight exposure before moving ink is added.

To run the focused checks, copy `package.blood` and `src/*.blood` to a scratch project with the same layout. Copy `web/terrain.blood.in` there as `src/terrain.blood`. Run `blood test --release --guard -k 'Web sunlight' -k 'Public survey' -k 'Solar field'`. The overlap test compares every word of the centre and both margins, including hidden samples, with a full rebuild after horizontal, diagonal and disjoint moves.

Before and after this change, all 161 full public frames matched at 102 camera positions in headless Chrome. Offline WebAssembly checks matched all 161 frames without the optional solar data and all 174 frames while loading, removing and restoring the local plates. Each comparison used identical inputs and clock values.

On one Mac with headless Chrome 159, median worker time for ten noon grid moves fell from 19.1 to 14.0 ms. Across the 80 frames showing both the centre and the eastern survey in a 32-pixel-per-frame drag, the 95th percentile fell from 19.2 to 14.5 ms. Night drag medians were 11.5 and 11.4 ms with a noisier 95th percentile of 12.9 and 15.0 ms. These measurements include canvas drawing and exclude the worker timer. Next, measure the remaining shadow calculation and memory use on smaller devices.

### Northern map memory

The worker still downloads and decompresses the same file. Blood reads it through a 256 KiB buffer into two new rasters and a v2 cover mask, checks the channel rules and accumulates the CRC32C. Only a valid transfer can replace the current map. A zero-length query lets Blood fall back to reading the whole file from older workers. The new worker still accepts an older program's whole-file request.

Four pairs of fresh headless Chrome 159 launches on an Apple silicon Mac compared the public site at `d2e59ff` with this change. Each launch used the same loopback files and canvas. After six Strip frames the test requested the remaining layers in order. The live desktop and ordinary user activity continued. WebAssembly linear memory reached the same sizes in all four pairs.

| Completed layer | Before, MiB | After, MiB |
| --- | ---: | ---: |
| Strip and solar relief | 143.19 | 143.19 |
| North | 269.81 | 207.19 |
| Valley | 351.44 | 295.63 |
| West, after 30 frames | 432.50 | 382.88 |

These sizes measure `memory.buffer.byteLength`. The worker's download buffers, canvas and browser overhead are separate. A fixed-clock run with movement and time changes peaked at 432.88 and 385.25 MiB. Median worker draw time on the frame attaching North went from 153 to 147 ms. The first frame arrived after a median 454 and 415 ms respectively, with overlapping ranges and the same startup path. The next step is to reduce the pause when a large layer arrives.

The before and after programs matched full RGBA frame hashes and camera, clock and layer state for 72 normal frames, 46 failed-transfer and retry frames, 19 with a v1 North layer and 19 without solar relief. All four combinations of worker and program matched on 33 additional frames. The complete page recovered from a delayed, corrupt North download and a missing West download, reached Lake Sahara on retry and returned Home. Run `blood test --release --guard -k 'North raster' -k 'North cache'` for the split-channel and checksum checks.

### Western map transfer

A worker and program that both support streaming pass each decoded west chunk directly into Blood. The worker resumes the suspended program to copy and check the chunk. Input remains queued and the simulation clock advances on the next scheduled frame. The renderer keeps the prior map until the entire file passes the existing length, header, survey and CRC checks. Either mixed-version combination still uses a whole-file transfer.

Four more pairs of launches compared `c96a2fb` with this transfer on the same Mac. West previously required an 81.05 MiB worker array. The largest incoming chunk observed in these runs was 64 KiB. Browsers choose the chunk size. The test tracked all 84,983,844 bytes into contiguous slices of the final Blood vector, including the four-byte checksum.

Peak WebAssembly linear memory plus the worker's explicit map buffers fell from 457.73 to 382.88 MiB. Both versions ended at 382.88 MiB of linear memory. These counts exclude stream internals, garbage collection, canvas storage and other browser overhead. The west request to its first frame took a median 486 ms before and 461 ms after. That frame's draw fell from 56.7 to 42.7 ms, still above one 30 Hz interval.

The public page stayed responsive through a missing file, interrupted connection, short and oversized bodies, an older survey and an invalid checksum. Further checks removed the entire checksum and flipped each of its four bytes separately. After the missing-file check, all 19 consecutive failed transfers held linear memory at 376.69 MiB. The next valid request succeeded. Canceling the jump, dragging the map, returning Home, hiding the page and finishing the download kept the camera at Home. A queued one-minute click ran once on return. A reload during another transfer reopened the live Strip.

The previous and streaming programs matched 72 full 2560 × 1664 RGBA frame hashes and 46 more during failures and retries. All four combinations of worker and program matched another 33 frames.

### Rebuilding the public viewer

At `623508e`, a clean Linux ARM64 build of the browser program and all five layers produced exactly the ten public files. On macOS, 93 focused native tests and eight public map and solar checks passed with release guards. The fresh build passed Chrome checks for manual west travel, the last survey column, clock controls, reload, seven solar failures, five west failures, delayed completion after cancellation and local wall media. No private files are required for those tests. Physical phone memory and the final attachment pause remain useful follow-up measurements.

### Western checksum

A profile of `85a5290` separated the final draw into validation, solar geometry, rendering and presentation. Reading the 84,983,840-byte payload again for CRC32C took a median 32.9 ms at noon, 33.7 ms at dusk and 33.2 ms at night, three runs per time. Solar geometry took about 1 ms to allocate and copy.

Blood now checks the appended bytes after each successful worker copy. It counts only bytes preceding the four-byte footer, even when a packet splits the header, a word or the footer. A canceled transfer or failed copy discards the bytes and checksum together. Attaching the map still requires the complete file, the expected header and survey, the full checked byte count and a matching footer. Desktop and older whole-file transfers compute the checksum in one pass.

A native guarded test compared uneven 65,533-byte chunks and all footer splits against the whole-file checksum. It also passed AddressSanitizer and UndefinedBehaviorSanitizer. A public-only browser test forced single-byte footer fragments. All 72 regular and 46 failure and retry frames matched the previous full RGBA hashes and camera data. The four combinations with the pre-stream worker and program matched another 33 frames each.

Headless Chrome 159 ran each public build six times on the same Mac, twice each at noon, dusk and night. Each build went first in three pairs. The median draw that attached the west map fell from 46.8 to 11.9 ms. Each new draw took 9.2–17.5 ms. Checking the incoming chunks still takes time. Median total time from the local west request to the first west frame was 473 ms before and 469 ms after. Peak linear memory plus explicit worker map buffers matched in every pair, reaching 383.25 MiB at noon and 382.88 MiB otherwise. These results measure local transfers with the live desktop running. They do not predict network speed.

Run `blood test --release --guard -k 'West transfer'` to repeat the checksum comparison.

### Keeping controls responsive during map downloads

When many decoded chunks are already waiting, the worker can keep copying them while the draw timer waits. A visible worker now yields to the timer when a frame is due. It then gives the loader at least 8 ms before yielding again, even if rendering runs behind. Loading continues on the same connection, independently of draw callbacks. Hidden pages skip these yields.

The same six launch sequences also included this worker with the checksumming program. The table compares it with the preceding worker on that same program. Each gap is the median of the longest interval between presented frames during each request, including the frame that attached the map.

| Map | Earlier gap | New gap | Earlier time to first frame | New time to first frame |
| --- | ---: | ---: | ---: | ---: |
| North | 264.8 ms | 169.8 ms | 463.7 ms | 535.8 ms |
| Valley | 245.4 ms | 141.7 ms | 515.4 ms | 652.1 ms |
| West | 210.2 ms | 54.6 ms | 469.1 ms | 581.5 ms |

The worker drew 12–15 frames during each west download, up from 2–3. Median local time to load all three extensions grew from 1.45 to 1.76 seconds while serving those additional frames. Peak tracked memory stayed the same in every comparison. The remaining north and valley pauses include 142 and 106 ms respectively for their first draws. The next step is to profile how much of that work can move to the incoming chunks.

Both workers passed the same failure, retry and mixed-version checks. A deliberately slow, HTTP-decoded west transfer continued while hidden, including with a simulated overdue draw deadline. Resuming the page applied the queued minute step once and kept the camera at Home after a canceled jump. Without sunlight and with the older v1 north layer, the browser kept the prior map and matched all 19 reference frames in each case.

### Combined western survey and airport weather

After integrating the Spanish Trail and optional weather changes at `475ca7c`, 110 focused release tests passed on both macOS and Linux ARM64. Chrome ran the fresh Linux-built Wasm against the public survey. It crossed the old boundary in both directions, downloaded the west layer only once, held each of the three western destinations through animation, returned Home and reloaded at the default time and position. Resizing to 390 by 844 kept the selected destination.

A missing file, short stream, oversized stream, stale header and failed checksum each left the previous camera and working clock intact. A delayed transfer completed after the user returned Home without moving the camera again. Separate weather tests covered opt-in, opt-out, hidden tabs, stale data, timeouts, malformed replies and the mobile layout with synthetic responses. These checks used a desktop browser and a phone-sized viewport.
