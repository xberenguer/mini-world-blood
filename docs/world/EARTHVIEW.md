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

The archive button selects 5 or 12 February 2024 at 21:56 UTC. **Clouds**
switches the layer on or off at the same camera and time. These are the
only two instants that use the archive. Other dates and missing grids show
the base survey. Clouds fade below 60 km and disappear by 12.5 km.

The [NOAA GFS model](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
estimates global coverage. [GOES-18](https://registry.opendata.aws/noaa-goes/)
measurements take priority in a swath of the North Pacific and western US.
The [Mojave observations](MOJAVEWEATHER.md) provide finer samples on approach.
Texture and lighting are illustrative. No weather service is contacted and
the page never requests the device location.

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

The standalone page contains all inputs. The hosted page fetches only its
SHA-named gzip files from the same directory over HTTPS or localhost.
The first build used 12,594,188 bytes for the global grid, 1,159,787 for
the optional layers and 96,995 for the hosted HTML with Wasm. Compression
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
missing optional file. It serves the hosted edition on loopback only.
