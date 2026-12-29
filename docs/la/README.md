# Explore Los Angeles

[Explore Los Angeles in your browser](https://xberenguer.github.io/mini-world-blood/la/)
or [download Los-Angeles.html](https://github.com/xberenguer/mini-world-blood/releases/download/la-preview-20261229/Los-Angeles.html)
and open it in a recent desktop browser. The file works offline. No install,
account or local artwork is needed. Start at City Hall at 2 PM Pacific on
December 27, 2026. **Live** returns to the current time in Los Angeles.

| Choose | Try this |
| --- | --- |
| Downtown | [Open a 7 PM replay](https://xberenguer.github.io/mini-world-blood/la/#view=1798426884121,-560700,203800,1350) and press Play. Compare the cool office towers, white City Hall crown and warm streetlights. |
| [Angels Flight](ANGELSFLIGHT.md) | In daylight, watch the two cars pass on the hillside. |
| [Hollywood Freeway](../../tools/terrain/LA_ROADS.md#us-101-through-traffic) | Watch the headlights disappear beneath the downtown bridges. |
| [Echo Park Lake](ECHOPARK.md) | Look for the fountain in daylight and the lit boats in the evening. |
| [Grand Park](GRANDPARK.md) | Try a weekday lunch, the autumn exhibition or the two lawns on New Year’s Eve. |
| City Hall countdown | In Dated replays, start six seconds before 2027. Lights move over the visible walls while the crowd faces City Hall. |
| Bunker Hill | Compare morning and afternoon shadows. The sun follows the selected date and time. |

Drag or use the arrow keys. A click recentres the view. Use the wheel,
two fingers or **+** and **−** to zoom. **Home** returns to City Hall.
The two clock arrows move 15 minutes. Hold Shift to move an hour.
Dated replays set the event time and start playback. **Pause** freezes time while you explore. The camera only moves on input.

## What is mapped

The two overlapping districts cover **27.625 km²**, including the Civic
Center, downtown and Echo Park. They contain [22,117 building outlines](BUILDINGS.md),
[418.451 km of carriageways and 9,688 selected lights](../../tools/terrain/LA_ROADS.md)
and [6,906,250 two-metre land-cover cells](COVER.md). Detailed streets and buildings
end at the survey boundary, where only the wider regional backdrop remains.
Greater Los Angeles and the street-level drive to Las Vegas are unfinished.
The [globe and the Mojave](../world/README.md) have separate views in this edition.

Measured locations and estimated behaviour play different roles. Vehicle
movements, boats, window occupancy, lamp brightness and lighting colours
are simulated. Map inputs come from different years. Construction and
demolition since a survey can change what is there today.

## Optional personal illustration

To use the two permitted [Mini World LA wallpapers](https://themini.world/wallpapers/#los_angeles)
by Marcelo Eduardo Oliveira, choose **Wallpapers & info** and select both
original 8K desktop JPEGs, City 1 and City 2. Map data © Google. Respect
the creator's personal wallpaper terms. The browser checks both files
locally. The backgrounds fade in around their registered locations by
day and fade out on close inspection and at night. **Use survey** or
reload to remove them. The application stores and uploads neither file.
No wallpaper or image derived from one is in the release.

## Native reproduction

For fixed-frame tests, download the [six public numeric layers](https://github.com/xberenguer/mini-world-blood/releases/download/la-preview-20261229/la-survey.zip)
and keep the [source notices](SOURCES.md) alongside them. Use the
[release source](https://github.com/xberenguer/mini-world-blood/tree/la-preview-20261229).
From the repository root, with Blood and the normal platform dependencies
installed, put the files in a fresh directory outside your checkout.

```sh
work=$(mktemp -d)
unzip /path/to/la-survey.zip -d "$work"
blood build projector.main --release -o "$work/projector"
cd "$work"
./projector --la-view 1798408836217 0 0 3300
./projector --la-view 1798426884121 -560700 203800 1350
```

Each run checks the 121,856 printable ASCII cells and writes a new
`la.ppm` at 2560 × 1664. Arguments are UTC milliseconds, millimetres
east and north of City Hall, then zoom in thousandths. For a paused web
replay, append `#view=1798426884121,-560700,203800,1350` to the local
file URL and reload. For the optional native background, use local names
`la-city-1.jpg` and `la-city-2.jpg` and append `--personal`. Different
JPEG decoders can round individual pixels differently.

## Rebuild the viewer

Use the [browser toolchain](../../web/build.sh) with Blood, Binaryen and
Python 3.9 or newer. The browser shell passes the user's clock and input
to Blood and presents the finished frame. The camera, lighting, layers,
animation and printable glyph pass run in the same Blood source as native.
The [assembly script](../../web/la/assemble.py) checks lengths and SHA-256
against its fixed list. The output must be new and outside the checkout.

```sh
web/la/build.sh "$work/losangeles.wasm"
python3 web/la/assemble.py "$work/losangeles.wasm" "$work" "$work/Los-Angeles.html"
node web/la/check.cjs "$work/Los-Angeles.html"
```

Run the last command with Playwright and Chromium available. Set
`CHROME_PATH` for a system installation. The optional second argument
is a folder of native PPM hashes, one per line in `atlas-NAME.sha` for
the views in [the browser test](../../web/la/check.cjs). The optional
`LA_PERSONAL` directory enables a separate local-only file test.

Initial checks matched six public frames byte for byte across macOS,
Linux and browser. The offline browser tests cover animation, fixed
time, live time, winter and summer conversion, pause, four-way drag,
click, zoom, resize and restart. See [credits](SOURCES.md) for the
inputs. The next step is to keep a selected point anchored between
this survey, the regional terrain and the whole Earth.
