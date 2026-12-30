# Telescope Peak and Bristol Dry Lake at 128 km across

[Download the regional viewer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-slopes-20261230/Regional.html) · [Use the 25 m terrain layers](MOJAVE25.md)

At this zoom the old renderer showed the 200 m survey alone. Look at
the shaded gullies on either side of Telescope Peak and the edge of the
salt bed at Bristol. The new view groups four 50 m measurements at a
time. Both locations use the same rule, however far they are from I-15.

## Telescope Peak

**200 m survey**

![The mountain crest and the dark slopes to its west](../gallery/mojave-telescope-middle0.webp)

**Same view with slope and ground colour at 100 m**

![Additional branches in the shaded gullies on the mountain slopes](../gallery/mojave-telescope-middle1.webp)

## Bristol Dry Lake

**200 m survey**

![The pale bed with a broad transition into the surrounding fans](../gallery/mojave-bristol-middle0.webp)

**Same view with slope and ground colour at 100 m**

![Narrower transitions around the salt bed and traces across the fan to the north](../gallery/mojave-bristol-middle1.webp)

## Reproduce the comparison

These are 128 × 74 complete characters from the native 5 × 7 grid.
Both pairs use 18:00 UTC on December 28, 2026. Each full frame spans
128 × 83.2 km. The camera stops at the survey's northern boundary
before Telescope Peak reaches the centre, so its crop is above centre.

| Subject | Camera in UTM 11N metres | First column and row |
| --- | --- | --- |
| Telescope Peak | 491996 E, 3990400 N | 192, 47 |
| Bristol Dry Lake | 620295 E, 3816158 N | 192, 82 |

Use a build from this source. Previously downloaded HTML viewers
contain their own renderer. Run the following commands in a directory
with [mojave.bin](MOJAVEPACK.md) alone, then repeat after adding the
47,893,416-byte [mojave-relief.bin](MOJAVERELIEF.md) and
[mojave-material.bin](MOJAVEMATERIAL.md). Keep a copy of each
`mojave.ppm` before the next command replaces it.

```sh
./projector --mojave-view 1798480800000 491996 3990400 100
./projector --mojave-view 1798480800000 620295 3816158 100
```

To regenerate the four gallery files from the repository root, put
all three verified public packs in `$data` and choose a new output
directory outside the checkout. The [capture list](../../tools/mojave-shots.txt)
fixes the framing. The script isolates the two editions and rejects
unexpected pack hashes or non-ASCII cells.

```sh
tools/gallery.sh render --mojave-middle "$data" "$data" "$data" ../middle-views
tools/gallery.sh check
```

## What changes as you zoom

The [desktop camera](ATLASTERRAIN.md) measures the projected ground
step. The regional browser and native replay use metres per working
sample, before the final conversion to characters.

| Sample spacing | Regional width | Daylight detail |
| --- | --- | --- |
| 25 m | 32 km | Full 50 m response, plus the optional [25 m layers](MOJAVE25.md) |
| 35 m | 44.8 km | The 50 m response is still at full strength |
| 50–75 m | 64–96 km | Gradual blend toward the grouped measurements |
| 100 m | 128 km | Four 50 m sites per 100 m square |
| 150 m | 192 km | Half of the grouped correction remains |
| 200 m | 256 km | The 200 m survey stands alone |

[Shared Blood code](../../src/mojavemiddle.blood) takes the mean height
in each square, including signed elevation differences. It estimates
slope between the two neighbouring centres 200 m apart. The same
200 m skyline still blocks the sun. Finer and coarser lighting corrections
blend before the renderer changes brightness once. A missing, disputed,
urban, water or permanent ice sample blocks the grouped local slope.

For colour, each site contributes its decoded red, green and blue gains.
Averaging a land class number would mix unrelated surfaces. Snow cover
and the local sun still limit the resulting colour change. No new
light appears at night. The [2021 material measurements](MOJAVEMATERIAL.md#evidence-and-limits)
and [surveyed heights](MOJAVERELIEF.md#data-notices) can show drainage
patterns. They cannot tell us if a wash is flowing now. Keep the
[data notices](MOJAVE-NOTICE.md) with any redistributed packs.

The lighting and material files work independently. The older MJR1
road strip still uses its original fade. The compact desktop survey
and the browser Earth page do not supply these extra layers.

## Checks and cost

In the Telescope Peak pair, the average difference between horizontally
adjacent character cells rose from 6.60 to 9.10 on a 0–255 scale.
Bristol rose from 3.12 to 4.59. The mean brightness changed by less than
one level in each pair. These figures use the mean Rec. 709 luma of
all 35 pixels per cell. Bright red ink is common over the pale salt bed.
The share of Bristol pixels with red at 255 rose from 0.65% to 1.46%.
No pixel in either pair reached 250 in all three channels.

The desktop reserves up to 4.52 MiB for the new pages. The regional
viewer uses up to 4.26 MiB for slope lighting and an additional 9.57 MiB
for decoded colour when the 100 or 150 m views need it. Existing map
files stay unchanged. Repeated pans reuse visible measurements.
Lighting follows the selected time, while the colour cache stores
only the fixed survey response.

The [worker controls](../../tests/mojave.cjs) include the two fade
boundaries and a rewind. [Material checks](../../tests/mojave-material.cjs)
compare a pan, a night jump, daylight restoration and a rain replay
against native Blood. See the [viewer build and test commands](MOJAVEMATERIAL.md#prepare-the-separate-offline-release).

### Performance on December 30, 2026

The same 38 moving views ran twice in each build on one Mac. The
first build already includes the new 100 m detail. The second reuses
the measured colour response and shades four samples together. The
128 × 74 character crops matched byte for byte across all runs.

| Regional step | Views per build | Initial 100 m implementation | With reuse |
| --- | ---: | ---: | ---: |
| 100 m, first view | 4 | 57.79 ms | 43.37 ms |
| 100 m, warm pan | 36 | 30.41 ms | 13.58 ms |
| 150 m, first wider view | 4 | 69.44 ms | 48.23 ms |
| 150 m, warm pan | 32 | 40.18 ms | 15.84 ms |

For each run, start at 633307 E, 3788310 N and repeat at 540000 E,
3910300 N using the fixed time above. Move 17 m east and 12 m south
per frame. Take six frames at 100 m, six at 150 m, four at 100 m
and three at 150 m. The medians cover projection, slope, material
and ASCII conversion, after creating the 200 m plane. They exclude
file reads, roads, weather, browser transfers and screen presentation.
Drawing the 200 m plane alone is still faster. First views and pans
across new pages can exceed a 60 Hz frame budget.

At this revision 48 targeted guards passed on macOS and Linux.
The regional WebAssembly worker matched 59 wide, 36 legacy and 36
base survey frames with the road network. Another 126 checks used
104 native reference frames with optional ground colour, 25 m detail,
weather and malformed inputs. At each of 75, 100 and 150 m, an
80-sample east and 70-sample south pan preserved all 3,624,000 shared
interior pixels. This tests the worker output before presentation.
