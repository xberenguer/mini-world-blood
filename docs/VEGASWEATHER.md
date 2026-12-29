# Local weather in the Las Vegas desktop view

| Feb 5, 2024 · 1:56 p.m. PST | Feb 12 · the same hour |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707170160000,384,302,wx"><img src="gallery/weather-vegas-rain.webp" alt="Rain in the Las Vegas street survey near Bellagio" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707774960000,384,302,wx"><img src="gallery/weather-vegas-clear.webp" alt="The same stretch of the Strip a week later" width="100%"></a> |

Click a picture to open the public street survey with archived observations. [Weather guide](world/WEATHER.md) · [Wind hold](BELLAGIOWIND.md)

With `--city-weather` or `--desktop-live` and live feeds enabled, put either
or both regular files in the working directory before startup.

* `regional-weather.csv` supplies station reports (up to 512 KiB).
* `regional-replay.csv` supplies the public replay set if no local report file is present.
* `regional-skies.bin` supplies 18 MWX1 scans in the public edition.

Each file is checked independently. An invalid, missing or linked file
contributes nothing. Loading adds no network requests. Going offline
releases the archive and re-enabling feeds reads it again. Without an
eligible local estimate, the live clock uses the usual fresh NOAA KLAS
report. Only that unblended airport report can enter saved history.

The time dial covers the preceding 24 hours. After a selection settles,
only observations at or before that instant can affect the preview.
Station reports last up to 90 minutes, radar rates 10 minutes and cloud
coverage 20 minutes. Outside these windows the preview stays simulated.
Current KLAS, flights and RTC updates stay out of previews.

## Replay a storm

On macOS open **LV → Weather replays**. On Omarchy use the place picker
or run `python3 tools/vegas_places.py --go 'Replay rain here'`.
**Rain here** and **Clear here** compare the current camera on February 5
and 12, 2024 at 1:56 p.m. PST. The [wind hold](BELLAGIOWIND.md) jumps to
Bellagio. The two [wash views](FLAMINGOWASH.md) visit Nellis Boulevard.
The picker offers those jumps only with the necessary layers.

Start with [the observation archive](https://github.com/xberenguer/mini-world-blood/releases/download/earth-weather-20261229/observations.zip).
For the wash, also put the [verified gauge file](https://github.com/xberenguer/mini-world-blood/releases/download/storm-replay-20261229/flamingo-wash.bin)
beside the expanded survey. Use the public replay files without an
overriding local report file. Neither the viewer nor the installer needs
to change the system clock.

After a jump, the clock keeps ticking. Step by a minute or hour to cross
midnight. The ordinary [live reset](CAMERA.md) clears the historical date.
The [Russell detector replay](RUSSELLFLOW.md) and
[Allegiant field cover](FIELD.md#a-rain-cover-for-february-5-2024) follow
the scene date even if there is no sky report at that instant.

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
