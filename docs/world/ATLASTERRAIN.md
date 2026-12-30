# The Mojave in the desktop camera

Navigation between the two cities can use the same 384 × 320 km survey as
the [regional viewer](MOJAVEPACK.md). The clock, camera, existing 8 m
road strip, city layers and printable 5 × 7 font stay in control. This
change concerns the native geographic camera. The browser's Earth page
has its own data budget.

## Optional local files

Place these numerical packs beside the other desktop data. See the
linked recipes for source dates, hashes and redistribution notices.

| File | What the desktop uses |
| --- | --- |
| [mojave.bin](MOJAVEPACK.md) | MJV1 at 200 m. Monthly vegetation and snow estimates from 2020–25, measured reflectance, terrain, cover and 2025 night radiance. |
| [mojave-relief.bin](MOJAVERELIEF.md) | MJR2 at 50 m. Slope and short terrain shadows from the full Copernicus survey. |
| [mojave-material.bin](MOJAVEMATERIAL.md) | MJM1 at 50 m. Local colour variation from 2021 WorldCover and Sentinel-2. |

The two finer layers each work with MJV1 and can be omitted independently.
The desktop checks the bounded regular files without following symbolic
links. A bad pack leaves the remaining compatible layers available.
It never writes a map back to disk. With MJV1 installed, the desktop
can reconstruct the exact five-byte records of a missing
[compact survey](DESKTOP.md) in memory. MJC1 alone keeps its original
rendering. Without either base survey the Earth layer remains available.
No network access is needed. With all three files, allow about 229 MiB
more than the compact setup, including the fixed colour and shadow caches.

## Compare a ridge and a dry lake

Run from a prepared desktop data directory. This command exercises the
desktop path without opening a window. It checks printable ASCII before
writing the frames. Keep the outputs local if the directory includes
private material.

```sh
./projector --atlas-views \
  1798480800000 36339308 -116812793 7600 \
  1798480800000 36169000 -117088998 9500 \
  1798480800000 34515900 -115720000 3007 \
  1798504370000 36339308 -116812793 7600 \
  1798514508000 36339308 -116812793 7600
```

Look for branching gullies below the Black Mountains ridge, dark
north-facing slopes near Telescope Peak and pale lines across Bristol
Dry Lake. Repeat from a directory with only the compact Mojave layer.
The colour model represents seasonal averages. It cannot determine
today's snow cover, surface wetness or whether a lake holds water.

## How the layers join

The 200 m grid starts 100 m from the northwest corner. A 50 m centre
starts 25 m from that corner, so each compact coordinate `p` maps to
`4*p+1.5`. The camera interpolates measurements across 1.6 km tiles,
including a real neighbour on each side of the local shadow. It blends
colour gains after slope lighting and protects snow, ice and water.
The larger axis of a four-pixel terrain step controls the 35–100 m
fade. The 200 m skyline fades at four times that footprint. This keeps
the same ground detail during a drag, a hold and a zoom reversal.
The geographic edge and night exposure still apply after terrain.

Only visible demand loads a fine tile. A fixed pool of 1,024 slots
checks ownership on every reuse. The shared UTC clock invalidates
lighting in 30-second intervals. The standalone replay sweeps all
3,072,000 sites for its horizon. The desktop instead traces the local
sun over measured heights, spacing samples farther apart toward the
horizon. Narrow distant ridges can be missed, especially at low sun.
This approximation and the oblique projection can make shadows differ
from the rectangular replay.

## Checks on December 30, 2026 UTC

* All 25 compact-only frames matched the previous build byte for byte.
  With the full survey 23 changed. Two near Charleston Peak remained
  covered by the existing Vegas scene. All 21 night frames matched
  across the close and regional zoom paths.
* All 24 pan reversals returned to the same frames. Each of five
  eight-frame holds stayed stable. Forty cameras crossed the four
  survey edges. Eleven damaged, wrong-sized or linked inputs fell
  back to the expected frames. Reconstructing MJC1 recovered every
  byte of the 15,360,036-byte file.
* At 36.1693 N, 116.594 W and 8,200 m the average vertical difference
  between adjacent glyphs rose from 0.67 to 2.49 luminance units.
  Mean luminance moved from 124.8 to 112.8. Bristol's high reflectance
  raised mean luminance from 122.7 to 165.4. Red reached 255 in 3.29%
  of display pixels there. Neither green nor blue clipped.
* Comparing 122,880 sites at each of five times, the horizon mask
  matched the full sweep at 99.84% of sites at 10 a.m. Pacific and
  90.53% near sunset. Mean absolute mask differences were 0.06 and
  10.74 on a 0–255 scale. Disabling the conservative summit bounds
  changed none of the 614,400 ray results.
* The full 48-view pan test on a Mac took a median 11.3 ms per
  rendered frame, with a 24.0 ms maximum. These are renderer timings
  under concurrent load. They exclude display and window scheduling.
  Cold wide views can still exceed that range. Further work should
  reduce the distant projection cost and compare low-sun shadows
  against the full sweep before extending the finer pages.
