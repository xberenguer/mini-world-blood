# Planted ground on the illustrated Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/garden-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/garden-year.gif?v=vegas1" alt="The fairways and tree crowns at the Wynn course change color over a year." width="580"></picture></a>

[Start in January](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,0,0) · One frame every three days. Compare the open lawn to the darker clumps of trees.

At Home, compare the planted areas around the Wynn course and the
Flamingo habitat on [January 15 at noon](https://xberenguer.github.io/mini-world-blood/#view=1768507200000,0,0)
and [July 15 at 1 p.m.](https://xberenguer.github.io/mini-world-blood/#view=1784145600000,0,0)
in 2026. Both views have full daylight. The illustrated Strip uses
the [same seasonal model](GROWING.md) as the public terrain. The links
need a browser build with this feature and the registered artwork.

`plate_plants(day,md,map)` accepts patches of painted lawn and tree
crown that agree with the local [OpenStreetMap survey](https://www.openstreetmap.org/copyright).
It returns empty lists when the survey is missing, registration fails
or the artwork differs. A custom image keeps its original colors.

## Where to measure

`join_exposures` measures each installed pair once. Both loaders have
already normalized the RGB channels, prepared the night exposure and run
`road_relief`. The browser swaps red and blue in `web_swap` before this
point. The first `join_band` mixes the artwork with the survey and would
invalidate the RGB checks. Measuring later in a frame could also mistake
a shadow, sign or seasonal color for a new material.

The existing `lot_stamp` check covers every sample in row order, including
the unused columns of the packed margins. It ignores the alpha byte.
The raw center fingerprint supports checking the original inputs before
the deterministic road treatment.

| RGB plane | 64-bit stamp |
| --- | --- |
| Original center | `2924097a70a54f3f` |
| Center after road relief | `7a317cdf07b1b35a` |
| Packed margins at either stage | `6efe0cd2de62183c` |

Use source coordinates throughout. The center occupies x = 0 through 1279.
The west and east margins use `join_address` columns x + 99 and x − 100.
A neighborhood can cross either seam. The output excludes the maximum
reach of all four survey blends, leaving x = −25 through 1305 and
y = 17 through 802 eligible. Unused and overlap columns are excluded.

## How the survey confirms a match

The daytime illustration supplies muted yellow-green candidates. Unlit
planted ground in the survey has the blue-green night response from
`dusk_sample`. Its RGB values stay fixed when `solar_clear` restores
daytime shadows. Reading only this exposure for the survey check keeps
the result independent of the arrival of optional sunlight data.

A new survey can qualify regardless of its date. At least 8,192 painted
candidates must match the local night response. Their agreement must
also exceed each of four comparisons displaced by four source samples
north, south, east or west by at least 5%. This rejects a uniformly green
survey as well as poorly aligned data.

For each candidate the survey must agree at the center and at six or
more samples in the surrounding 3 × 3 square, counting the center.
Only painted greens contribute to the local luminance range. A flat
patch needs seven painted samples to qualify as lawn. A crown needs
at least five and a luminance range of 25 or more. These are texture
estimates. Uncertain areas keep their original color.

## Applying the color

`South.gardens` holds two sorted lists of 32-bit words. The upper 24
bits address the exposed center (1,280 columns) or wings (99 west
followed by 100 east). The low byte selects `GROW_LAWN` or `GROW_CROWN`.
No source pixels are stored in the index. The December survey uses
56,660 bytes of entries, plus spare vector capacity.

`prepare_light` applies the [daily color](GROWING.md) to newly exposed
samples before lamps, traffic and the ASCII fit. The usual red, green
and blue daylight weights make the correction fade through dusk. Pure
night skips the pass. The public survey and illustrated center use
separate paths so that a location receives one correction.

The reusable center keeps its own date and light level. A large jump
on the clock can draw straight into a temporary frame without changing
those keys. Each wing exposes only new columns on a pan, including the
last sample at odd display offsets. A new daylight date invalidates
both wings, even if the sunlight is unchanged. A return from a distant
view also checks the date before reusing any visible part of the Strip.

## Calibration and checks

With the original artwork and December 26, 2026 survey, 17,612 painted
candidates agreed in place. The strongest displaced comparison had 16,525.
Shifting the survey by a single sample in each cardinal direction
disabled the mask in all four trials. Changing the survey date alone
left it intact.

The registered pair produced 10,288 lawn samples and 3,877 crown samples.
Most were around the Wynn course. Only one qualified in the east margin
and none in the west. All 14,165 independently matched the sunlight
cache's ground flag. The tested lake, canal, pools, signs, painted green
surfaces, asphalt, roofs and hotel facades had zero matches. These are
checks of selected sites and one survey edition. The texture classes
describe the appearance of the planting. They cannot identify individual
species or a golf hole's maintenance schedule.

Recheck the site controls on the next survey refresh. If road relief
changes, compare the marked locations before and after the treatment
before updating the fingerprint. The existing check safely disables
this pass when the corrected artwork differs.

Run `blood test --release --guard -k 'Plate plants' -k 'Growing cover'`
for synthetic checks of alignment, material selection, seams, held and
accelerated exposures, date changes and rewind. The tests use no artwork
or map files.

On a prepared valley with the registered illustration, run
`./projector --ascii-check` for the January and July Home frames and
the rest of the valley. Look for `Strip gardens · center 14164 · margins 1`
on the survey above. Other survey editions can yield different counts.
An empty index omits the line. Run `./projector --tour-check` to compare
held and moving cameras with forced redraws.
