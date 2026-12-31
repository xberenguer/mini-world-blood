# Earth from two arc minutes

[Download the standalone viewer](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html) · [Numeric release and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/earth-relief-20261230) · [Coast measurements](SHORE.md) · [Barcelona region](../BARCELONA-REGION.md)

Open the downloaded Earth.html in a desktop browser. Zoom or drag to any
location. The included files work offline. The original monthly surface
and settlement lights are still available when the higher resolution
chart cannot be loaded. For native views put earth-relief.bin alongside
earth.bin. Barcelona uses barcelona.bin and barcelona-region.bin.

## What the grid resolves

The extra layer has 10,800 columns and 5,400 rows. Sample centres lie
two arc minutes apart, about 3.7 km north to south, versus 14.8 km in
the base chart. The [GMT Earth Relief 02m pixel grid](https://www.generic-mapping-tools.org/remote-datasets/earth-relief.html)
is filtered at 11 km. It uses [SRTM15+ V2.7, Tozer et al. 2019](https://doi.org/10.1029/2019EA000658).
Natural Earth land, minor islands, lakes and ice shelves are rasterized
separately. See [data versions and attribution](SHORE.md). Inputs were
retrieved on 30 December 2026. [Base chart credits](README.md#rebuild-the-coarse-global-survey)
also apply. A closer view of an unmapped valley still has a finite limit.
Monthly colour, cloud measurements and the 2016 night observations
retain their own original resolutions.

EGR1 fits one sample in one byte. Zero means water. Values 1–15
carry sixteenths of land in a mixed coastal cell. Dry land has 16
negative height bins followed by a square-root scale for elevations
above sea level. A depression remains dry. The native and browser
decoders both check the header, exact byte count, registered CRC32C
and payload. The browser additionally checks the raw SHA-256.

The renderer blends area coverage, local slopes, seasonal land colours
and seafloor depth across neighbouring samples. The time of day follows
the same UTC clock as the other scales. There is no automatic camera
movement. The current globe remains spherical. Terrain shading uses the
same sixfold vertical exaggeration as the base layer.

## Reproduce and verify

Use an empty working folder outside the repository. Follow [the shoreline
steps](SHORE.md#build-outside-git) to create DIR/shore.u8. Use the named
18 JPEG 2000 files from [the input list](../../tools/earth_relief_inputs.txt).
Keep the original names in DIR/grids. Python needs NumPy and Pillow with
JPEG 2000 support.

```sh
python3 tools/pack_earth_relief.py DIR/grids DIR/shore.u8 DIR/earth-relief.bin
./projector --earth-view 1782028800000 38000000 24100000 650000
node tests/earth-relief.cjs DIR/Earth.html
node tests/earth-relief.cjs DIR/Earth.html --corrupt
```

Run the native command in the map folder containing EAR1 and EGR1 only.
The worker test isolates the same two global files from regional detail.
The published pack is 58,320,068 bytes with SHA-256
`4b1cfc66afb3cf18c9f75534afe2228c091891b48ae6457a591941a7d7b21ae0`.

## Verification and handoff

All 22 [fixed UTC views](../../tests/earth-relief-frames.txt) matched
byte for byte on macOS, Linux and in the browser worker, including the
date line, both poles, daylight, darkness, coastlines and mountain
ranges. The test replays six cameras in reverse and verifies the 5 by 7
printable ASCII cells. A corrupted hosted file and a corrupted embedded
file both reproduced the original EAR1 frame. The guarded Earth and
atlas suites passed on Mac (121, one Linux-only skip) and Linux (122).
Chrome exercised the staged and offline viewers with zoom, drag,
pause, play, resize and restart.

Follow up on finer regional data before increasing close zoom. Verify
compressed site size and both optional map layers before shipping
these bytes through the hosted viewer.
