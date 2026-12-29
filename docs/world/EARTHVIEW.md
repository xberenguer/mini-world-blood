# Earth in a browser

The view starts over 35° N, 117° W, 11,700 km above the sphere. It takes
one UTC reading on open. The camera and clock stay still until you move
them. Drag to pan, click a point to center it, or pinch or scroll to zoom
at the pointer. Arrow keys pan, + and − zoom, Home restores the opening
camera, and [ and ] change the hour. Choose **Coordinates** to enter any
latitude, longitude and altitude in metres.

The [global survey](README.md) has one sample per eight arc minutes, about
15 km at the equator. Zooming magnifies this information. The hosted
viewer offers explicit links to the detailed LA and Las Vegas maps. When
the center is in the chosen survey it transfers that point. Otherwise it
opens City Hall or the Strip. The I-15 link uses the same departure time
and starts at Flamingo. City and trip clocks accept a smaller date range
at the edges of 2020 and 2099. Those links fall back to their default
view outside that range. The separate Mojave page is offline.

A settled URL carries UTC milliseconds, latitude and longitude in signed
millionths of a degree, altitude from 50 to 15,600,000 m and a final 1 or
0 for clouds. The input accepts UTC years 2020–2099. Try these fragments
on the hosted page or the standalone HTML file.

```text
#view=1707170160000,35000000,-117000000,11700000,1
#view=1707774960000,35000000,-117000000,11700000,1
#view=1707170160000,35100000,-117000000,560000,1
```

## Cloud comparison

The Cloud archive menu selects 5 or 12 February 2024 at 21:56 UTC. **Clouds**
switches the layer on or off at the same camera and time. These are the
only two instants that use the archive. Without a matching record the viewer
shows the base survey. Clouds fade below 60 km and disappear by 12.5 km.

The [NOAA GFS model](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
estimates global coverage. [GOES-18](https://registry.opendata.aws/noaa-goes/)
measurements take priority in a swath of the North Pacific and western US.
The [Mojave observations](MOJAVEWEATHER.md) provide finer samples on approach.
Texture and lighting are illustrative. Neither edition asks the browser
for the device location.

## Current global forecast

On the hosted page, **NOAA now** loads one forecast for the current UTC
hour's model field. The camera stays in place. The clock advances to the
request time on success and then stays fixed. The footer shows the forecast
hour. Its tooltip gives the model cycle and publication time. Select **Now**
to update just the clock. A selected time before the request or beyond the
hour cannot use that field. A shared link restores the point and time.
It never initiates another forecast download.

The button starts a separate same-origin worker. It receives no camera or
browser location. It reads the [NOAA GFS quarter-degree product](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
on public AWS storage with credentials and referrer omitted. Like any web
request, this exposes the connection IP and site origin to the provider.
The worker requests a UTC-based file index and a single range for
instantaneous whole-atmosphere cloud cover. Allow 3.5 hours for publication
of each six-hour model cycle. A late index permits one older cycle for the
same valid hour, with forecast lead bounded to 11 hours. Index bodies are
capped at 128 KiB each, the data response at 2 MiB. A 15-second timeout,
unavailable product or incompatible data leaves the previous view intact.
No automatic refresh or browser storage is used.

The decoder accepts a single GRIB2 message using [representation 5.3](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp5-3.shtml)
and [data template 7.3](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp7-3.shtml).
It verifies HTTP 206, length, dates, grid, parameter, section bounds,
units and both poles. The browser may hide Content-Range. A matching
ECL1 record reaches Blood for CRC, clock checks, sampling and shading.
The modified NOAA data are illustrative and carry no NOAA endorsement.
The check at 12:16:29 UTC on 29 December 2026 used the 06Z cycle at lead
six. Transfers were 40,467 and 866,339 bytes. All 1,038,240 percentages
matched the GDAL reference. The browser frame matched native Blood.

## Build

Run from the repository root with the web toolchain, Blood, Binaryen and
Python 3.11+. Use a fresh output directory outside the checkout. The first
command requires the same WebAssembly target as the LA viewer. The base
build needs only the pinned `earth.bin` in `$maps`.

```sh
bash web/earth/build.sh "$out/earth.wasm"
python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/Base.html"
```

For the optional comparison, use the two [Earth cloud samples](EARTHCLOUDS.md)
and the matching MWX1 files. Pair the earlier record first in each file.
The [assembler](../../web/earth/assemble.py) checks lengths and SHA-256
before writing any output. The two-record regional file is specific to
this page. Keep a larger city or drive archive separate.

```sh
cat "$work/storm-ecl.bin" "$work/clear-ecl.bin" > "$maps/earth-ecl.bin"
cat "$work/storm-ecm.bin" "$work/clear-ecm.bin" > "$maps/earth-ecm.bin"
cat "$work/storm.bin" "$work/clear.bin" > "$maps/regional-skies.bin"
python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/Earth.html" --weather
mkdir "$out/earth"
python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/earth/index.html" --weather --online
```

The standalone page contains all inputs and has no network worker. Serve
the hosted HTML, SHA-named gzip files and SHA-named worker script together
over HTTPS or localhost. The base view fetches only the same-site grids.
The tested build used 12,594,188 bytes for the global grid, 1,159,787 for
the optional layers, 101,643 for HTML with Wasm and 8,867 for the opt-in
worker script. Compression
groups the sixteen survey fields into planes, XORs consecutive monthly
palette indices and stores signed height deltas. The worker reverses this
before verifying all 58,321,092 EAR1 bytes. Blood checks the header and
CRC. Both normal and reduced sampling use the shared projection, lighting
and 512 × 238 printable glyph pass. During movement the worker samples
every fourth row and column. After 135 ms of inactivity the full projection
uses the exact coordinates in the shared link.

## Check

```sh
bash tests/earth-camera.sh
python3 -B tests/earth-assemble.py
node tests/earth-gfs.cjs
for page in "$out/earth/index.html" "$out/Earth.html" "$out/Base.html"
do
    node tests/earth.cjs "$page"
    node tests/earth-browser.cjs "$page"
done
```

The worker check verifies every glyph and compares full-frame SHA-256
with native Blood controls. The browser check uses Playwright with an
isolated Chromium session. Set `CHROME_PATH` to select a local executable.
It checks anchored zoom, touch, coordinate input, clock and replay, a
motionless initial view, narrow and landscape layouts, city links and a
missing optional file. It serves the hosted edition on loopback and
intercepts NOAA requests with a numeric fixture. To compare against the
three original GDAL references without network access, pass the cached
GFS directory to `node tests/earth-gfs.cjs "$work/gfs"`.
