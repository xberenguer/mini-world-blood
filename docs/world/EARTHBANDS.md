# Follow a ridge down from Earth

Open [the offline globe](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html) with the
[200 m Mojave layer](EARTHMOJAVE.md). Under **Los Angeles to Las Vegas**,
expand **Closer terrain · 50 m** and select either file or both.
Choose **Use 200 m only** to compare at the same position. The 50 m
measurements cover the same 384 × 320 km rectangle as the 200 m layer,
including the mountains away from I-15.

| File | What to look for | Source and verification |
| --- | --- | --- |
| `mojave-relief.bin` · 47,893,416 bytes | The sides of narrow gullies catch the morning sun. | [Full MJR2 survey](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-regional-20261229/mojave-relief.bin) · [Copernicus data, digest and credits](MOJAVERELIEF.md#rebuild-the-full-survey-and-comparisons) |
| `mojave-material.bin` · 98,304,064 bytes | Darker patches of trees, lighter soil and changes in shrub cover follow the slopes. | [MJM1 archive](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-material-20261230/mojave-material.zip) · [WorldCover and Sentinel-2, digest and credits](MOJAVEMATERIAL.md) |

## Two morning views

| Base · 200 m | Local layers · 50 m |
| --- | --- |
| ![Nevada gullies, base survey](../gallery/earth-detail-canyon-200.webp) | ![The same Nevada gullies with finer relief](../gallery/earth-detail-canyon-50.webp) |
| ![San Bernardino forest, base survey](../gallery/earth-detail-woods-200.webp) | ![The same forest with finer relief and measured surface color](../gallery/earth-detail-woods-50.webp) |

Both sides use the same UTC time and camera. Each crop preserves the
original 5 × 7 characters. The two local surveys stay in this tab.

Both cameras use June 1, 2026 at 16:00 UTC and 16 km above the surface.
Hold the time still and move in from 49 km to 8 km, then return.

* [Nevada ridge](https://xberenguer.github.io/mini-world-blood/earth/#view=1780329600000,36117960,-115499106,16000,0) · trace the dark channels between the bright spurs.
* [San Bernardino Mountains](https://xberenguer.github.io/mini-world-blood/earth/#view=1780329600000,34191819,-117017636,16000,0) · compare the tree cover on the two sides of the clearing.

For native replay, start in a working directory containing `earth.bin`,
`earth-mojave.bin` and `earth-mojave-200.bin`. Run each command once
with just those files, then again with the two extra files alongside.
Each run replaces `earth.ppm` in that directory.

```sh
"$projector" --earth-view 1780329600000 36117960 -115499106 16000
"$projector" --earth-view 1780329600000 34191819 -117017636 16000
```

## What changes with zoom

A moving and a held view use the same weights. The four-sample
gesture pitch is four times the camera altitude divided by 970.
Between 48.5 and 24.25 km, a smooth blend adds 100 m measurements,
grouping four adjacent 50 m sites. Below 24.25 km a second blend
brings in the original 50 m samples, reaching full strength at
8.49 km. The Earth camera keeps its [regional boundary fade](EARTHMOJAVE.md).
Closer zooms magnify these observations. The [25 m regional
view](MOJAVE25.md) uses separate files.

The 3,072,000 EMD1 heights, primary classes, night values and albedos
match the parent MJV1 grid exactly. Blood reconstructs the finer heights
from the local residuals, including the 13 signed wide values. It adjusts
the original sunlight by the difference in slope incidence. The globe
keeps its own seasonal interpolation and weather. The regional viewer
also models short cast shadows and more distant horizons. Those shadow
rays are absent here. Pigment comes from the 2021 surface survey.
Snow and twilight reduce its contrast. The correction leaves built-up,
water and ice receivers alone. Full night uses the existing lights.

## Cost and verification

The web worker verifies each selected file against its complete SHA-256
before retaining a local file handle. Blood then requests adjacent
1.6 km strips, checks their directory and prepares visible pages with a
one-sample slope halo. No extra survey is bundled with the page.
A selection change or failed read invalidates the strip and shade
caches. A UTC change invalidates the shade pages. The largest material
read is 17,694,720 bytes. Both layers together use at most 33.7 MiB of
additional Blood arrays. That count excludes initial browser hashing
buffers and the existing Earth layers. Native fixed frames check both
complete files in memory before sampling.

On macOS, 126 alternating render calls compared the same camera path
with and without both local files. The centre was 35.266336° N,
115.318755° W at 20:00 UTC on June 1. Each step moved east 0.004°
six times and returned to centre for three full frames. The path went
from 33 km through 24.25 and 16 to 8 km and back. Repeat visits matched
the original surface checksums. These medians include the ASCII pass.
They exclude file reads, browser events and display presentation.

| Height | Moving, 200 m only | Moving, both files | Held, 200 m only | Held, both files |
| --- | ---: | ---: | ---: | ---: |
| 8 km | 15.4 ms | 17.0 ms | 195.9 ms | 217.7 ms |
| 16 km | 15.3 ms | 19.5 ms | 197.5 ms | 267.8 ms |
| 24.25 km | 15.1 ms | 17.1 ms | 197.9 ms | 228.2 ms |
| 33 km | 15.4 ms | 17.2 ms | 202.4 ms | 255.0 ms |

The first native check of both files and page preparation at 33 km took
138 ms in this run. The 16 km transition still costs the most because
both grids contribute. Separate seven-step 16 km drags on December 29, 2026
at 00:22 and 00:40 UTC took 20.6 and 27.6 ms with both layers, against
16.6 and 16.4 ms without. At 03:21 UTC the renderer skipped both
layers and the two medians were 9.8 and 10.0 ms. These short runs
include machine load variation. Check presentation timing separately
on each device.

The 52 targeted Blood checks passed on macOS and Linux. A synthetic
ridge crossing the 1,024-sample cache wrap shaded both sides correctly
at 50 and 100 m. Removing the adjacent page or marking it as water
suppressed the invalid slope. The footprint test covers all corners,
including rotated UTM grid edges. Across 84 native frames at 31 cameras,
all 12 controls without optional files matched the earlier build.
Night, the 48.5 km boundary, a distant storm and an overseas camera
matched even with both files present. Sixteen further checks covered
short, oversized, damaged and symlinked files alone and next to a
valid companion.

```sh
blood test --release --guard -k Earth -k MJM1 -k 'Mojave 100' -k MJR
```
