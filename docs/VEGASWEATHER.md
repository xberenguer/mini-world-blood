# Local weather in the Las Vegas desktop view

### Sunlight on lower roofs

In an empty staging directory, the existing `--district-prepare` or `--sun-prepare` flow now writes `roof-sun.bin` alongside `sun.bin`. Keep the matching south, north and valley files together. The extra file is optional on older installations. It contains heights and corrections generated from the original map sources. It does not change the SUN1 layout. A missing, damaged or differently registered file leaves the original ground-only path in place.

The [bake](../src/roofbake.blood) keeps four depth-tested surface heights per visible sample, with zero for ground and 255 for excluded faces. A repair requires the expected daylight color. The [loader](../src/roofsun.blood) checks the source stamps, checksums, bounds and sample ownership after site registration. The renderer then uses the actual height of the receiving surface relative to each sun ray. Low roof shadows can move off the roof while recesses and vertical wall materials keep their own shading.

Check the low white roofs around Mandalay Bay at pan (1560, 1200) in the morning, at noon and in the afternoon. Replaying the same instant with the time key held and released must preserve the same valid weather observation. Check again at night. A cloud can soften sunlight, and a stale radar request cannot light the scene after a seek.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798387200000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-blocks.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-blocks.gif?v=two-expressions-1" alt="Moving shadows around the red roofs east of Las Vegas Boulevard" width="545"></picture></a>

Shadows east of the Strip on December 27, 2026. The clip starts at 8 a.m. PST and advances one hour per second.

Compare archived weather at the same [illustrated Strip](BROWSER.md) camera a week apart.

| Feb 5, 2024 · 1:56 p.m. PST | Feb 12 · the same hour |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1707170160000,384,302,wx">Replay the rain near Bellagio</a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1707774960000,384,302,wx">Compare the clear afternoon</a> |

[Weather guide](world/WEATHER.md) · [Wind hold](BELLAGIOWIND.md)

On Linux start `--city-weather`. On macOS use `--desktop-live` or
`--city-weather`. With the live feed enabled, a worker reads NOAA
radar and GOES-West cloud observations for the current clock or a past
selection. The downloaded grid covers both cities and the route. Moving
the camera samples it locally. To use archived observations first, place
these optional regular files in the working directory before startup.

* `regional-weather.csv` supplies station reports (up to 512 KiB).
* `regional-replay.csv` supplies the public replay set if no local report file is present.
* `regional-skies.bin` supplies 96 MWX1 scans in the public edition.

Each file is checked independently. An invalid, missing or linked file
contributes nothing. Any eligible local radar or cloud scan takes
precedence over downloading a grid for that instant. A local station
report can contribute alongside a downloaded grid. A fresh KLAS report
can fill in for missing regional data on the live clock. Only the unblended
airport report can enter saved history.

The worker waits 0.8 seconds at live time and 1.8 seconds after a seek.
It refreshes about every five minutes, sooner near expiry or when a
source was missing. Each request has a time limit. A time change or
switching off live feeds clears the grid immediately. An outstanding
transfer can finish, but its reply cannot update the new clock. No
background process survives closing the app. On a single-worker host
local archives and station reports still work. The offline modes make
no NOAA requests.

The time dial covers the preceding 24 hours. Holding a time key uses
the same local observations for sunlight and clouds as releasing it at
that instant. The preview only uses reports at or before the selected time.
Station reports last up to 90 minutes, radar rates 10 minutes and cloud
coverage 20 minutes. Outside these windows the preview stays simulated.
Current KLAS, flights and RTC updates stay out of previews.

## Replay a storm

On macOS open **LV → Weather replays**. On Omarchy use the place picker
or run `python3 tools/vegas_places.py --go 'Replay rain here'`.
**Rain here** and **Clear here** compare the current camera on February 5
and 12, 2024 at 1:56 p.m. PST. The [wind hold](BELLAGIOWIND.md) jumps to
Bellagio. The two [wash views](FLAMINGOWASH.md) visit Nellis Boulevard.
The viewer checks the required map layers before moving the camera.

| Compare these replays | What to watch |
| --- | --- |
| [Airport dust](world/TRIPDUST.md#the-same-moment-in-las-vegas) and Airport visibility improves | On February 21, 2023, dust moves across the unlit ground. At 1 a.m. the following morning it has cleared locally. |
| [Airport ramp queue](BELTWAY.md#airport-traffic-before-the-northbound-merge) | Brake lights on the northbound approach on February 5, 2024. The detector measured the slowdown. Its cause is unknown. |
| [Aviators rainout, Aviators change sides and Between games](AVIATORS.md#the-september-2023-rainout) | September 1, 2023 against two moments in the September 2 doubleheader. |
| [First Friday postponed and Art Square food trucks](ARTSQUARE.md) | Same time on September 1 and 8, 2023. The market moved to the second Friday. |
| [Alexander Road closure](PUEBLA.md) | At 4:10 p.m. on September 2, 2023, look for a hold at Puebla Street. The road was closed even though the local radar cell was dry. |
| [Kyle Canyon water pickup and departure](KYLEWATER.md) | In the days after Hilary, a modeled pickup visits the firehouse on September 7 and 9, 2023. |

Try `python3 tools/vegas_places.py --go 'Replay Airport dust'` on Omarchy.
The picker lists these shortcuts even on partial installs. Blood ignores
a jump without the local map and a recent station report for that date.
On Mac the menu hides unavailable comparisons. Replay availability uses LAS at the
airport, LSV at Alexander Road and VGT in Summerlin, the Arts District
and Kyle Canyon. Each radar or satellite sample must also pass its own
time and coverage checks. An airport report cannot establish conditions
up the mountain.

Start with [the observation archive](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip).
For the wash, also put the [verified gauge file](https://github.com/xberenguer/mini-world-blood/releases/download/storm-replay-20261229/flamingo-wash.bin)
beside the expanded survey. Use the public replay files without an
overriding local report file. Neither the viewer nor the installer needs
to change the system clock.

After a jump, the clock keeps ticking. Step by a minute or hour to cross
midnight. The ordinary [live reset](CAMERA.md) clears the historical date.
The [Russell detector replay](RUSSELLFLOW.md) and
[Allegiant field cover](FIELD.md#a-rain-cover-for-february-5-2024) follow
the scene date even if there is no sky report at that instant.

For a clear-weather comparison, [watch the field move and the flyover](STADIUMFEBRUARY.md).
The first scene starts on February 9 at 8 AM PST. The second starts
just before 3:30 PM on February 11.

To capture the gauge in a local test directory with the verified native
layers, run `./projector --weather-proof 1707159329000 4069 -4620`.
Repeat with `1706996700000` for the lower flow. Each command writes
`view-proof.ppm` to the working directory.

## Check an archived rain boundary

Use the [February 2024 archive](la/WEATHERPLAYBACK.md) and both matching
scans with a fixed test clock. Call `vegas_region(book,scans,pan,ms)`
with validated data. At `1707170160000` UTC ms, the radar rate in mm/h
and modeled rain density out of 256 differ across the valley.

| Pan x, y | Nearest station | Radar | Density |
|---|---|---:|---:|
| 0, 0 | LAS | 1.40 | 74 |
| 3365, 1715 | LAS | 2.00 | 80 |
| -6388, -3316 | VGT | 0.80 | 80 |
| 10696, 5034 | HND | 0 | 0 |
| 42, -9745 | LSV | 0 | 0 |

At `1707774960000` all five return zero rain. Rewind to repeat.
For a read-only preview use `vegas_select` with wall time `ms+60000`,
dial value `-60000`, online true and the same selected time `ms`.

The camera centre follows [Strip registration](../tools/terrain/registration.py)
and [USGS transverse Mercator equations](https://pubs.usgs.gov/publication/pp1395)
in UTM 11N. The nearest station identifies a blended estimate. Wind
drift is limited to 18 knots in the animation. The sampled velocities
stay in metres per second. Run `blood test --release --guard -k 'Vegas local sky'`
for checks with synthetic data.

## Compare live and historical NOAA readings

On macOS or Linux run the signed executable or a local build with one
of these arguments. The check opens no window and writes no files.

```sh
./projector --noaa-check 1707170160000
./projector --noaa-check 1707774960000
./projector --noaa-check now
```

Each command requests [MRMS precipitation rate](world/MRMSRATE.md)
and [GOES-18 cloud mask](world/GOESMASK.md) for the same fixed region.
It prints the request time, acquisition and publication times, count,
total data bytes, elapsed milliseconds and readings at the Strip, LAX
and Santa Monica Airport. A value of −1 means unavailable. Exit 0
means both sources passed. Exit 1 means invalid date or arguments, 2
means neither product survived and 3 means just one was available.
The command makes no request for a future time.

| Date at 13:56 PST | Strip | LAX | Santa Monica | MWX1 CRC32C |
| --- | ---: | ---: | ---: | ---: |
| February 5, 2024 | 1.40 mm/h | 2.60 mm/h | 2.70 mm/h | 982011852 |
| February 12, 2024 | 0 | 0 | 0 | 689664044 |

These are radar estimates. The acquisition at 21:56 UTC on February 5
appeared in the archive 176 seconds later. A historical request can use
it at 21:56. A live clock at that instant would have had to use an older
scan. A GOES scan needs to have finished by the requested whole second.
The reader checks live age again after download, independently for each
product. It never treats a missing rate as measured zero.

To exercise a real live request, opt-out, cancelled replay and two dated
comparisons without opening a window, run
[`tools/weather/check_native.sh`](../tools/weather/check_native.sh).
This optional network test needs the Blood compiler, at least two workers,
both NOAA products and internet access. The normal regression tests run offline.

Both desktop hosts use the system `/usr/bin/curl` for bounded HTTPS
transfers only. The commands use an empty environment and disable curl
configuration. They send fixed product identifiers and UTC times to
NOAA’s public S3 buckets. They send no camera coordinates, account,
artwork or saved state. The Blood reader validates each response and
decodes the numeric records in memory. It rejects redirects, changed
objects, incomplete ranges and shifted grids. A cloud scan reads up to
12 byte ranges with a 220,000-byte total limit. A radar object is at
most 3 MiB. The regional grid has 122,880 one-kilometre cells, with
the same mask, units and time limits as the [browser](world/WEATHERARCHIVE.md).
