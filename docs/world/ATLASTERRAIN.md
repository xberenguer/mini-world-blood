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
| [mojave-25m.bin](MOJAVE25.md) | MJF2 at 25 m. USGS elevations for fine slopes and local shadows. |
| [mojave-cover.bin](MOJAVECOVER.md) | MJL1 at 25 m. Local colour differences within the 50 m surface. |
| [mojave-CC-RR-4x2.mjz](MOJAVE10.md) | Optional 10 m USGS heights for [close mountain views](#mountain-detail-at-desktop-zoom) over the 25 m elevation grid. |

The two 50 m files each work with MJV1 and can be omitted independently.
Each 25 m file needs its corresponding 50 m parent.
The desktop checks the bounded regular files without following symbolic
links. A bad pack leaves the remaining compatible layers available.
It never writes a map back to disk. With MJV1 installed, the desktop
can reconstruct the exact five-byte records of a missing
[compact survey](DESKTOP.md) in memory. MJC1 alone keeps its original
rendering. Without either base survey the Earth layer remains available.
No network access is needed. With the first three files, allow about
262 MiB more than the compact setup, including the colour and shadow
caches. Both 25 m layers together add about 263 MiB.

## Mountain detail at desktop zoom

These are the same three places as the [regional comparisons](MOJAVE10.md#three-views-away-from-the-highway)
at 10 am Pacific on December 28, 2026. The camera is at the desktop's
normal 1× limit. Each lossless crop contains 128 × 62 complete characters.
Follow the slopes into the darker rock gullies. Colour and time stay fixed.

### Little Maria Mountains

The [Little Maria Mountains](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/CA/CA_Little_Maria_Mountains_20211210_TM_geo.pdf)
lie east of Palen Pass. Look for the branches below the bright ridge on the left.

| 25 m heights | With 10 m heights |
| --- | --- |
| ![Broad sunlit ridge above a dark gully](../gallery/atlas-terrain-palen-ten0.webp) | ![Finer side channels break up the same sunlit ridge](../gallery/atlas-terrain-palen-ten1.webp) |

### Southern Sierra Nevada

Compare the shadow on the steep slope above the
[Coyote Creek headwaters](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/CA/CA_Kern_Lake_20211204_TM_geo.pdf).

| 25 m heights | With 10 m heights |
| --- | --- |
| ![Sierra rock faces in the original desktop view](../gallery/atlas-terrain-sierra-ten0.webp) | ![More distinct Sierra rock faces in the same light](../gallery/atlas-terrain-sierra-ten1.webp) |

### Eastern Panamint Range

Thin folds cross the [slope above Death Valley](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/CA/CA_West_of_Furnace_Creek_20211203_TM_geo.pdf).
The source sheets meet at 117° W inside this view.

| 25 m heights | With 10 m heights |
| --- | --- |
| ![Soft edges along the Panamint slope](../gallery/atlas-terrain-panamint-ten0.webp) | ![Smaller shadows along the same Panamint slope](../gallery/atlas-terrain-panamint-ten1.webp) |

### Use the survey offline

1. Extract the [Mojave download](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-ten-20261230).
   Keep the survey outside Git. Use the prepared [desktop](DESKTOP.md)
   with `earth.bin`, `mojave.bin`, `mojave-relief.bin` and `mojave-25m.bin`.
   Include `mojave-material.bin` and `mojave-cover.bin` to match the colours.
2. Put the 240 `.mjz` files in the same data directory, or select the
   [sections you want](MOJAVE10.md#install-a-smaller-area). On Linux this is the
   wallpaper's working directory. On macOS stage them in `Contents/Resources`
   **before signing**. Modifying an installed bundle breaks its signature.
   Restart the desktop to pick up previously missing sections.
3. On Mac, open **LV → Explore the world**. On Omarchy, search for
   `terrain` in **Vegas Places**. Pick **Coyote Creek · Sierra Nevada**,
   **Panamint Range** or **Little Maria Mountains**. Each opens at 1×
   without changing your clock. For the lighting in these crops, use
   10 am Pacific on December 28, 2026. The stops also work with the
   base survey alone. Extra layers add detail wherever installed.
4. The [offline browser](MOJAVE10.md#open-the-regional-viewer)
   also reads the download. The hosted Earth page and I-15 viewer keep
   their existing resolutions.

The three 1× views need just [three sections](MOJAVE10.md#three-views-away-from-the-highway)
on top of the survey layers. The files together take 7,019,110 bytes.
Panning farther away can bring adjacent sections into view.

| Desktop destination | 10 m section |
| --- | --- |
| Coyote Creek · Sierra Nevada | `mojave-04-00-4x2.mjz` |
| Panamint Range | `mojave-20-00-4x2.mjz` |
| Little Maria Mountains | `mojave-44-34-4x2.mjz` |

From the prepared desktop data directory, point `projector` at the release
executable. These examples visit the Sierra, Panamint and Little Maria
views in order. The CLI writes full local PPM frames into that directory.

```sh
"$projector" --atlas-views \
  1798480800000 36347915 -118477716 3007 \
  1798480800000 36380925 -116997547 3007 \
  1798480800000 33898126 -114932852 3007
```

To reproduce just the public crops, point `maps` at the public Earth and LA
inputs used by `--atlas`, plus `earth-relief.bin` and the five Mojave base
files above. The two northern sites sit in the transition to global relief.
Point `parts` at the extracted sections. Pick a new directory outside Git.

```sh
tools/gallery.sh render --atlas-ten "$maps" "$parts" ../desktop-mountains
tools/gallery.sh check --atlas
```

### What the extra heights change

The [reader](../../src/corridorten.blood) changes slope light and short shadows.
A four-pixel survey step spans about 14.8 m along its longer axis at 1×.
At a supported interior sample the 10 m layer supplies 135/256 of the
slope correction at that zoom. Its share falls to zero as the step
approaches 20 m. No extra inspection zoom is needed. Ground colour still
uses the 25 m survey. Water, missing heights and unlit terrain keep the
existing response.

Each view needs at most four 8 km pages. One decoded section, resident
pages and lighting caches cost about 22 MiB, plus temporary decoding
space. A missing or damaged section leaves the coarser surface intact.
The correction fades within 256 m of an unsupported neighbour. Only
lighting blocks touching the oblique view and interpolation margin get
shaded. The shadow rays still use the full measured border. A clock jump
through darkness invalidates old sunlight even when the renderer skips
the fine pass.

### Desktop checks on December 30, 2026

The gallery captures matched all six native crops byte for byte. Luma
uses (54R + 183G + 19B) / 256. Contrast is its standard deviation.
The last column counts pixels with any channel at 255.

| Crop | Changed cells of 7,936 | Mean luma, 25 m → blended | Contrast | At channel limit |
| --- | ---: | ---: | ---: | ---: |
| Little Maria | 7,314 | 137.78 → 135.86 | 50.82 → 51.10 | 1.572% → 1.392% |
| Sierra | 7,239 | 140.21 → 139.82 | 51.01 → 51.14 | 0.438% → 0.547% |
| Panamint | 6,582 | 88.40 → 88.05 | 36.40 → 36.27 | 0% → 0% |

At 16:20 Pacific the full-frame mean changed by at most 0.04 on the
0–255 scale. All three views matched the coarser render at 17:10 and
22:00. At Panamint, jump from UTC ms `1798480800000` to `1798524000000`
then back to `1798480829000`. The last frame must match a fresh start at
that time. Also cross the four-section junction at UTM 11N 512000,
4016000, reverse direction and check the matching frames.

On one Mac, three passes per build visited those four locations in
daylight. Each visit included six small eastward steps. Skipping
off-screen lighting reduced median first visits from 107.81 to 83.31 ms
and median warm draws from 15.03 to 14.91 ms. All 168 output frames
matched their references. The junction still took a median 163.50 ms
to enter. These numbers time rendering under load and exclude display
scheduling. Next, measure decoding and lighting separately and test
prefetching the next section without delaying manual navigation.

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
The larger axis of a four-pixel terrain step controls the blend from
50 m detail to [groups of four measurements](MOJAVEMIDDLE.md). Between
35 and 100 m the grouped response replaces the fine one, then fades out
by 200 m. Its centres map to `2*p+0.5`. The optional 25 m response
fades out by 50 m. The 200 m skyline fades out by 400 m. This keeps
the same ground detail during a drag, a hold and a zoom reversal.
The geographic edge and night exposure still apply after terrain.

Only visible demand loads a fine tile. Fixed pools hold up to 256,
1,024 and 4,096 tiles at 25, 50 and 100 m respectively. They check
ownership on every reuse. The shared UTC clock invalidates
lighting in 30-second intervals. The standalone replay sweeps all
3,072,000 sites for its horizon. The desktop instead traces the local
sun over measured heights, spacing samples farther apart toward the
horizon. Narrow distant ridges can be missed, especially at low sun.
This approximation and the oblique projection can make shadows differ
from the rectangular replay.

## Initial fine terrain checks on December 30, 2026 UTC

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
  Cold wide views can still exceed that range. Compare low-sun
  shadows against the full sweep before extending the finer pages.

## Zooming out across the Mojave

<picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/atlas-mojave.webp"><img src="../gallery/atlas-mojave.gif" alt="The same ridges and dry lake stay centered through a round trip from 72 to 136 km over the Mojave."></picture>

The camera holds 35.0014° N, 115.7225° W at 20:00 UTC on December 28,
2026. Follow the sunlit slopes across 104 km in both directions. The still
is a 120 × 70 character crop at that altitude. The gallery renders each
frame in Blood and checks the printable cells before publication.

Run `tools/gallery.sh render --atlas MAPS NEW_DIRECTORY` with the public
`earth.bin`, `mojave.bin` and the LA viewer's pinned survey files. The
gallery reads only these numerical inputs. The last field in `tools/atlas-shots.txt` is
starting altitude in metres. The step field gives the additional metres
at the far end of the zoom. The scene clock stays fixed.

With MJV1 installed, the desktop keeps the four-pixel land sampling
grid on both sides of the 104 km camera change. At about 53 km it
begins blending the monthly 200 m layer into a hierarchy of area
averages at 400 m, 800 m, 1.6 km, 3.2 km and 6.4 km. Each group of
four child sites keeps its centre. The renderer averages February,
May, August and November surface colours, local slope directions and
horizon corrections. It interpolates between seasons and applies
the selected UTC sun. Low sun will miss some individual rock shadows.

The night averages use the displayed light response at each of the
original 200 m sites. A point inside the lit area can resolve a finer
footprint than the surrounding ground. The Strip keeps its shape
without assigning light to roads inferred from the map. Brightness
still represents a composite observation. During the transition from
80 to 104 km the globe takes over the sky outside the survey. Coverage
fades to zero by 1,240 km. The area cache costs 27.3 MiB, included in
the estimate above, and is rebuilt at load without another download.

Use the same timestamp and centre to check a one-metre step across
the camera boundary and the more distant night view.

```sh
./projector --atlas-views \
  1798480800000 36114200 -115172800 103999 \
  1798480800000 36114200 -115172800 104000 \
  1798480800000 36114200 -115172800 104001 \
  1798480800000 36114200 -115172800 104002 \
  1798514508000 36114200 -115172800 195000 \
  1798514508000 36114200 -115172800 415000
```

### Distance checks on December 30, 2026 UTC

Each route used 48 successive desktop views at daylight, dusk and
night. The table gives median renderer times on one Mac, in
milliseconds. The first pair covers the full 65–801 km sequence.
The last pair compares the three 415 km views. Timings include
visible city layers and exclude the display, file output and startup.

| Centre | Previous | Filtered | Previous at 415 km | Filtered at 415 km |
| --- | ---: | ---: | ---: | ---: |
| 36.1693 N, 116.594 W | 40.47 | 10.92 | 93.04 | 14.98 |
| Las Vegas Strip | 28.14 | 14.46 | 54.71 | 7.86 |
| Downtown Los Angeles | 60.17 | 61.40 | 52.86 | 11.66 |

* The 104,000 to 104,001 m daylight step fell from 2.142 to 0.009
  mean absolute luminance units in the desert and from 1.779 to 0.006
  on the Strip. Measurements average each 5 × 7 glyph before taking
  the difference. The neighbouring one-metre steps were 0.008–0.009
  in the desert and 0.006–0.007 on the Strip, on a 0–255 scale.
* All 24 wide pan reversals and 18 return shots matched byte for byte.
  The 25 compact-only comparisons still matched. Three of the 25 full
  comparisons changed at 84 km. Six standalone regional replays at
  daylight, dusk and night remained identical at 25 and 300 m.
* In eight 640 × 490 centre crops per route, red pixels at 255 fell
  from 226 to 120 across the desert and 789 to 648 on the Strip,
  out of 2,508,800 pixels per route. All remaining desert and Strip
  clips were in daylight. LA kept the same 65 red and 32 green clips.
  The existing tone checks flagged the same number of frames on each
  route, two in the desert, one on the Strip and thirteen over LA.
* First visible city setup took about 350 ms on one run. LA below
  200 km still pays for its dense city layers. These measurements
  describe one workstation under concurrent load. They do not predict
  sustained frame rates on other systems.
