# Earth in a browser

The view starts over 35° N, 117° W, 11,700 km above the sphere. It takes
one UTC reading on open. The camera and clock stay still until you move
them. Drag to pan, click a point to center it, or pinch or scroll to zoom
at the pointer. Arrow keys pan, + and − zoom, Home restores the opening
camera, and [ and ] change the hour. Choose **Coordinates** to enter any
latitude, longitude and altitude in metres.

The [global survey](README.md) has one sample per eight arc minutes, about
15 km at the equator. Editions with the [Mojave supplement](EARTHMOJAVE.md)
add 800 m terrain and 200 m shoreline and urban detail below 2,000 km.
Open **About Earth** to check for the Los Angeles to Las Vegas section.
Closer zooms magnify the available samples. The hosted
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

[Earth.html](https://github.com/xberenguer/mini-world-blood/releases/download/weather-earth-history-20261229/Earth.html) includes [96 recorded instants](EARTHCLOUDS.md#all-96-comparisons). The eight named comparisons appear first in the Cloud archive menu. On the hosted site, check the menu for the additional dates before using a link for a newer replay.
Compare 5 and 12 February 2024 at 21:56 UTC, or three Saturdays in
2023 at 23:22 UTC. **Clouds** toggles the layer at the same camera
and time. Try moving the February 6 comparison ahead from 18:00 to
[18:18 UTC](https://xberenguer.github.io/mini-world-blood/earth/#view=1707243480000,35100000,-117000000,560000,1).
The 17:58:54 satellite reading still covers the Mojave. At
[18:19 UTC](https://xberenguer.github.io/mini-world-blood/earth/#view=1707243540000,35100000,-117000000,560000,1)
the footer reads **Model only**. At 19:00 the viewer returns to the base survey.

Each recording starts at its requested instant. The model lasts until
the end of that UTC hour. Both satellite grids expire 20 minutes after
scan end. Choosing another minute preserves the exact clock. A manual
NOAA download can replace the displayed field between menu times. The
eight original comparisons always use their own recordings. Clouds fade
below 60 km and disappear by 12.5 km. A descent keeps weather enabled
on links to the ground while the recorded interval is active.

The [NOAA GFS model](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
estimates global coverage. [GOES-18](https://registry.opendata.aws/noaa-goes/)
measurements take priority in a swath of the North Pacific and western US.
The [Mojave observations](MOJAVEWEATHER.md) provide finer samples on approach.
Texture and lighting are illustrative. Neither edition asks the browser
for the device location.

[Follow the 2024 eclipse across North America](SOLARALIGNMENT.md)
or compare the same place one day earlier. The shadow follows the UTC
clock even with clouds switched off.

## One NOAA cloud snapshot

On the hosted page, select a UTC date and time, then **NOAA clouds**.
Choose **Now** first for the current hour. The camera and clock stay
fixed. The footer distinguishes a GFS analysis from a forecast and gives
the forecast lead. When a GOES-West scan is available it gives the scan
end time. Over LA, Las Vegas and the drive, zoom below 2,000 km for the
nearby cloud fraction from the [same grid](GOESMASK.md) used on the
ground. A reading of 0% means all valid samples were clear or probably
clear. **Model only** means the view uses GFS without a satellite layer.
Hover over the footer for valid, cycle, posting and retrieval times.
AWS Last-Modified may reflect a later replacement. Changing hours shows
the base survey until another download or a bundled comparison.
The bundled satellite replays always take priority. Opening a link, selecting
a date and using **Now** never trigger a NOAA request.

The [GFS v16 change notice](https://www.weather.gov/media/notification/pdf2/scn21-20gfs_v16.0_aac.pdf)
dates the first instantaneous whole-atmosphere cloud fractions to
**22 March 2021 at 12:00 UTC**. Earlier data include averages, which the
viewer rejects. Future times and hours before that first run disable
the button. Coverage depends on the available
[NOAA GFS archive](https://registry.opendata.aws/noaa-gfs-bdp-pds/).

* For a completed UTC hour, request the 00, 06, 12 or 18 UTC analysis
  at the start of its cycle or the corresponding +1 to +5 hour forecast.
  This retrospective field can have appeared after the displayed time.
* For the current hour, allow 3.5 hours for publication and require both
  objects to have been posted by the selected second. The existing ECL1
  rule still excludes earlier seconds and all other hours.
* A missing index allows one preceding cycle targeting the same UTC
  hour, with at most 11 hours of forecast lead. No other hour substitutes
  for missing data. Unavailable or malformed data leave the view intact.

From **4 January 2023 at 18:00 UTC**, the same click also requests the
newest eligible [GOES-18 scan](EARTHCLOUDS.md) that ended by the selected
second. **Now** requires publication by that second and checks freshness
again on receipt. A historical query can use a later posting. Both the
western swath and finer grid expire together 20 minutes from scan end.
Moving before the request also drops both grids. GFS fills gaps and
remains available if the satellite read fails. The on-demand snapshot
omits rain, cloud height and optical depth. Cloud texture is illustrative.

Only the button starts a separate same-origin worker. Requests to
NOAA's public AWS archive identify the model cycle and lead, and the
satellite hour and object where applicable. They omit
credentials, referrer and map position. As with any web request, the
provider sees the connection IP and site origin. Budget about 1.5 MB for
the combined snapshot. The GFS index and range usually take 0.9 MB, with
limits of 128 KiB per index and 2 MiB per range. At most two 32 KiB GOES
listings and 950,000 bytes of ranges supply both satellite grids. The
worker stops downloads after 15 seconds. Changing the time or hiding
the page cancels the request. There is no automatic refresh or persistent
browser storage.

The decoder checks HTTP 206, length, dates, parameter, grid, units, both
poles and the [NCEP model identifier](https://www.nco.ncep.noaa.gov/pmb/docs/on388/tablea.html)
(81 for analysis, 96 for forecast). It accepts one GRIB2 message with
[representation 5.3](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp5-3.shtml)
and [data template 7.3](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp7-3.shtml).
The data are modified for illustration without NOAA endorsement.

### Retrospective records

`ECR1` is a separate 1,038,308-byte record with the ECL1 grid, 64-byte
little-endian header and trailing CRC32C. Header words 1–7 match ECL1.
Words 8–15 store the selected second, valid hour, exclusive end, cycle,
product posting, constant 2, retrieval and index posting. Times are UTC
epoch seconds. Retrieval must follow both postings and the end of that
hour. [Blood](../../src/eartharchive.blood) validates these records and
uses the same shading as ECL1. An archived field holds across its hour
while sunlight follows the selected millisecond. The native entry point
is `earth_archive_surface`. Neither ECL1 nor ECR1 accepts the other tag.

Seven archived fields from 2021–2026 matched all 7,267,680 independently
decoded GDAL percentages. The first 12Z analysis used 31,842 index and
810,007 range bytes. At `#view=1616416500879,51000000,9000000,8500000,1`
the native and browser PPM SHA-256 was
`f4ab071563a69d3d69be671c7781a468b5ef4ff74f0bb471ead3042d1a261d85`.

## Build

Run from the repository root with the web toolchain, Blood, Binaryen and
Python 3.11+. Use a fresh output directory outside the checkout. The first
command requires the same WebAssembly target as the LA viewer. The base
build needs only the pinned `earth.bin` in `$maps`.

```sh
bash web/earth/build.sh "$out/earth.wasm"
python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/Base.html"
```

To include the optional regional ground, add
`--mojave "$maps/earth-mojave.bin"` to either `assemble.py` or `stage.py`.
It works with or without the cloud comparisons and adds about 646 KB
compressed. Keep the original `earth.bin` and observation packs unchanged.

For all 96 times, add `--history "$work/history"` to the staging commands below. The [history supplement](EARTHCLOUDS.md#all-96-comparisons) contains the forecast and satellite files. The full regional observations supply the local sky values.

For the [eight original comparisons](EARTHCLOUDS.md), use the
[observation archive](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip).
The staging tool verifies it, pairs the eight exact MWX1 records with
the matching Earth fields and leaves the full regional file intact.
Pass a fresh output directory outside the checkout.

```sh
python3 -BS web/earth/stage.py "$work/observations.zip" "$out/earth.wasm" "$out" --offline
python3 -BS web/earth/stage.py "$work/observations.zip" "$out/earth.wasm" "$out"
```

The standalone page contains all inputs and has no network worker. Serve
the hosted HTML, SHA-named gzip files and SHA-named worker script together
over HTTPS or localhost. The base view fetches only the same-site grids.
The tested build used 12,594,188 bytes for the global grid, 4,581,361 for
the cloud layers, about 133 KB for HTML with Wasm and 50,731 bytes for the
opt-in worker script. Compression groups the sixteen survey fields into planes, XORs consecutive monthly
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
node tests/earth-goes.cjs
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
GFS directory to `node tests/earth-gfs.cjs "$work/gfs"`. An optional
second directory accepts the seven archive ranges named in that test.
Each file is one `cloud_model.fetch(run.key, bounds)` message. Obtain
`bounds` from `cloud_model.locate(index, run)` using the matching `.idx`
in the [numeric producer](../../tools/weather/cloud_model.py).
For the swath comparison, pass local directories containing the 59
[pinned GOES objects](../../tools/weather/mojave_events.txt), plus the
optional 2026 scan, to `node tests/earth-goes.cjs "$work/raw"`.
