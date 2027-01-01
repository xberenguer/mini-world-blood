# Daylight grass and field paint in Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798401600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-day.webp?v=vegas1" alt="Grass and baseball diamonds at Sunset Park in daylight"></a>

Use the diamonds at Sunset Park to compare the green of the field with the infield dirt.

The five city sheets share a small set of textured brushes. At their central
shade, the original graded lawn has RGB (95, 127, 38) and a generic pitch
has (72, 128, 60). Both have a conspicuous green channel. The table shows
the new **modeled** full-day colors at the monthly anchors. It describes
the survey before shadows and glyph fitting.

| Brush | January 15 | July 15 | Peak green excess |
| --- | --- | --- | ---: |
| Lawn | 121, 103, 77 | 84, 106, 72 | 29 |
| Fairway | 76, 100, 72 | 76, 99, 72 | 31 |
| Green or tee | 111, 119, 89 | 104, 124, 89 | 31.5 |
| Rough | 110, 96, 68 | 93, 101, 68 | 25.5 |
| West natural diamond | 119, 95, 76 | 73, 102, 75 | 30.5 |
| Sunset natural diamond | 113, 97, 74 | 87, 102, 74 | 31.5 |
| Verified soccer grass | 109, 97, 77 | 75, 104, 74 | 29.5 |
| Other pitch paint | 77, 103, 75 | 77, 103, 75 | 27 |
| Other ball-field paint | 76, 102, 72 | 76, 102, 72 | 28 |

Green excess is `G − (R + B) / 2` on 8-bit RGB. Measure it on the same
ground samples throughout the year. The peak can occur outside July.
The [existing local observations](GROWING.md) still set the timing,
including the September fairway dip and the winter decline on lawns.

## Eligibility

[Registration](../src/growingmaterials.blood) requires an exact graded
shade and the solar mask's open-ground bit for all four source taps. The
ordinary sheet checks run first. The sparse row index holds one entry per
sample. All shades of one brush receive the same signed RGB offset, so
stripes and grain survive. The three sky weights scale that offset to
zero at night. Original exposures and fingerprints stay intact.

Both field paints occur on natural, synthetic and untyped surfaces.
Only the [verified windows and fence cuts](GROWINGPITCHES.md) select a
natural field cycle. All other matches get a fixed daytime finish. A
missing window match removes seasonal eligibility. A missing solar
registration disables the pass. Retire a sparse entry when a later
site-specific ground replacement takes ownership of its sample.

The illustrated Strip, hand-painted diamond stripes, Spanish Trail,
scrub, crowns and mixed park brushes keep their existing colors. The
outer basin has its own quantized material palette. Its indices and
other cities do not inherit the five-sheet correction.

## Comparing overview materials

Use a disposable neutral daylight city and the overview's registered
local date. Keep the pan, site decisions, camera, sun and source sheets
fixed. After successful neutral initialization, repeat these calls for
each crop, checking both return values each time.

1. Call `neutral_turf(mut city,false)`, then `neutral_region_draw(mut city)`.
   Save the reference crop or its reduced values before the next draw.
2. Call `neutral_turf(mut city,true)`, then `neutral_region_draw(mut city)`.
   The selector invalidates the exposed crop. The same registered rows
   serve both draws. The two added paint IDs have zero reference ink.
3. Use [region_reduce](../src/regionbake.blood) with the same column,
   row and multiplier 1 for each draw. It averages each 4 × 4 source area
   with rounding and stores B, G, R. For a verified matching baseline,
   add the signed difference of the two **rounded** results to the
   original fine sample once. Skip separately replaced sites. Investigate
   mismatched source coverage before applying any difference.
4. Recompute affected 2048 × 1344 samples from the final 8192 × 5376
   plane, using `(sum + 8) / 16` per channel over each 4 × 4 block.
   The loader derives the intermediate plane with `wide_half`. Keep the
   RGD2 role and paired date, refresh CRC32C and verify both files.
   The night file stays byte-identical. A probe is only for comparison.

For a single sparse row, use `turf_palette(growing_date(t),sky_bands(level),false)`
and the same call with `true` in separate `growing_span` calls on identical
inputs. When sites or buildings occlude the row, compare complete neutral
crops instead. If site ownership changes, compare the two separate row
lists before and after the change.

## Regression checks

Run the Blood test filters `Turf`, `Growing cover`, `Growing pitches`,
`Sunset pitch`, `Plate plants`, `Pearson` and `Neutral overview`, followed by
`./projector --ascii-check` on the prepared survey. Inspect final glyphs
in January and July, at dusk and after dark. Compare green excess, mean
brightness and contrast with nearby blocks at the same clock and pan.
Check moving and settled cameras on both sides of widths 128, 170, 256,
456, 660, 912 and 1320. Recheck known signs, water, roofs, road markings,
court paint, clay, trees and a Los Angeles control at fixed clocks.

Map geography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The [seasonal series](GROWING.md) contain modified Copernicus
Sentinel data 2023–2026.
