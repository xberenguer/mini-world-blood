# From Flamingo Road to Los Angeles City Hall

**[Take the drive](https://xberenguer.github.io/mini-world-blood/drive/)** · [Download one offline HTML file](https://github.com/xberenguer/mini-world-blood/releases/download/drive-i15-20261229/I-15.html) · [Numerical survey](https://github.com/xberenguer/mini-world-blood/releases/download/drive-i15-20261229/drive-survey.zip)

Press **Drive** to follow the orange car west from the Strip. Take I-15 south
past Jean, Primm, Baker, Barstow and Victorville. Descend Cajon Pass and take
I-10 west at Ontario. US 101 and the Spring Street exit lead to North
Broadway by City Hall. At **900×** the 265.5-mile trip takes about 18 seconds.

| Beyond the old map edge at Jean | Passenger lanes at Mountain Pass |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,43818500,9500"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/drive-jean.webp"><img src="../gallery/drive-jean.gif" alt="The car keeps moving down I-15 after the old Las Vegas terrain ends" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1781640000000,73324000,14000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/drive-booths.webp"><img src="../gallery/drive-booths.gif" alt="The car stops before the inspection canopy, crosses under it and leaves" width="100%"></picture></a> |

The first clip starts 6.23 m before the old survey limit. The second follows
the passenger lanes rather than the separate truck branch. Choose a picture
to open its starting point, then press **Resume**. The inspection pause lasts
six simulated seconds. Lane lights and stop times are modeled.

## Controls

| To | Use |
| --- | --- |
| Follow or pause the car | **Drive** or **Pause**, or Space with the map focused |
| Find a place | **Along the route** or the distance slider |
| Step 10 seconds either way | Focus the map and press the left or right arrow. Hold Shift for a minute |
| Adjust distance | Focus the slider and use the arrows for 100 m. Hold Shift for 1 km |
| Change scale | Scroll, use **−** and **+**, or select the middle value to reset to 7× |
| Set the departure | **Depart**, choose a Pacific date and time, then **Set time**. **Now** fills the current minute |
| Replay an instant | Pause in the hosted viewer and copy the URL, including the part after # |
| Start over | Use the restart button beside **Drive**, or press Home on the map. End goes to City Hall |

## Along Crowder Creek

<a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,326650000,7000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/drive-freight.webp"><img src="../gallery/drive-freight.gif" alt="An intermodal train follows Crowder Creek under the camera on the descent through Cajon Pass" width="100%"></picture></a>

Look for the freight train below I-15. It follows a surveyed bend of the
BNSF line. Trains visit at simulated times and leave long gaps. The track,
bridge and creek banks stay visible between trains.

## At the far end

<a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,427323740,3100"><img src="../gallery/drive-arrival.webp" alt="North Broadway and the stepped white City Hall tower at the end of the drive" width="100%"></a>

**Explore here** opens the Los Angeles viewer at the car's position and
clock once it enters LA coverage. The Strip and City Hall links open the
departure and arrival views. City maps use their own detail layers. The drive
follows one connected road in a corridor between them. Leaving the city or
returning to it is a manual choice. Ordinary map panning and the wallpaper
stay under your control.

<a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1798438000000,393440200,4900"><img src="../gallery/drive-night.webp" alt="The approach to Los Angeles after dark on I-10 west" width="100%"></a>

The default 8:30 AM departure on December 27, 2026 reaches downtown after
4 h 24 min 37.788 s of simulated time. Changing departure changes the light
and the urban traffic model. A backward seek rewinds that same car.
Other traffic consists of short local encounters. There is no live road feed
or general-purpose route planner.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
· [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
· [Survey credits and limitations](DRIVE-SOURCES.md)

## How the road stays together

The [route](I15ROUTE.md) uses 3,680 points and eight road stages in one
UTM coordinate system. Blood computes a speed and braking profile at 10 m
intervals, including three stops and a partial final interval. It follows
the distance between samples without restarting when a tile changes. The
[road profile](I15PROFILE.md) supplies lane transitions and 66 overhead
crossings. See [the car](TRIPCAR.md), [the inspection station](MOUNTAINPASS.md)
[Cajon Pass freight trains](CAJON.md) and [the 119,261 surveyed roof solids](TRIPBUILDINGS.md).

The 7,020 occupied 512 m tiles include 28,753,920 ground samples at 8 m
resolution, a 32 m elevation grid and four seasonal samples per tile. The
side streets use 212,074 road segments. Overlapping segments of the driven
carriageway are removed so that the same pavement is drawn once. Unobserved
buildings, details of side roads and exact operation of signals remain
incomplete. A vehicle's display size is exaggerated at the wider views
to keep it legible on the character grid.

## Reproduce a frame

Build the [native viewer](../../README.md#build). Extract the four survey
files to an empty directory and run the executable there. The first command
checks every metre, the eight stages, a continuous one-second simulation
pass and 78 full ASCII frames. The second starts 6.23 m before the original
terrain boundary. The third shows the stopped car at Mountain Pass.

```sh
"$projector" --drive-check
"$projector" --drive-at 1798389000000 43818500 9500
"$projector" --drive-view 1781640000000 2654304 14000
```

The last two write `drive.ppm`. Both take a UTC departure in milliseconds.
The middle value is the distance in millimetres for `--drive-at` and elapsed
milliseconds for `--drive-view`. Final zoom is in thousandths from 1500 to
14000. Each capture checks the fully composed 2560 × 1664 ASCII frame.

To rebuild the public layers, follow [the route preparation](I15ROUTE.md#rebuild-from-public-geometry)
and [the roof survey](TRIPBUILDINGS.md). For terrain, keep the [pinned inputs](../../tools/terrain/trip_inputs.txt)
and [Mojave pack](MOJAVEPACK.md) outside Git. `trip_land.py --sources`
lists the input requests. Use the TIGER/Line ZIPs prepared for the route
when extracting local streets. Use fresh output paths.

```sh
python3 -B tools/terrain/trip_land.py "$route" "$inputs" "$worldcover" "$mojave" "$out/i15-land.bin"
python3 -B tools/terrain/trip_streets.py "$route" "$roads" "$out/i15-streets.bin"
python3 -B tools/terrain/check_trip_streets.py "$route" "$roads" "$out/i15-streets.bin"
```

For a browser build, use the [web toolchain](../BROWSER.md).
The offline file loads its own Wasm and numerical layers. The web release
uses four same-origin downloads with the same decoded hashes.

```sh
web/drive/build.sh "$out/interstate.wasm"
python3 -BS web/drive/assemble.py "$out/interstate.wasm" "$maps" "$out/I-15.html"
python3 -BS web/drive/test_stage.py
node web/drive/check.cjs "$out/I-15.html"
python3 -BS web/drive/stage.py "$archive" "$out/interstate.wasm" "$site"
DRIVE_HOSTED=1 node web/drive/check.cjs "$site/drive/index.html"
tools/gallery.sh render --drive "$maps" "$out/drive-gallery"
tools/gallery.sh check
```

The browser tests use Playwright and Chromium. Set `CHROME_PATH` to a
local Chromium executable when needed. A second argument can supply
native PPM SHA-256 files named after the cases in the test.
