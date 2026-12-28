# Planted ground on the illustrated Strip

`plate_plants(day,md,map)` identifies lawns and tree crowns that agree
with the local [OpenStreetMap survey](https://www.openstreetmap.org/copyright).
It returns an empty vector when the survey is missing, registration fails
or the artwork differs. The two 1280 × 832 byte planes of a successful
result follow the central image and the packed margins in that order.
A zero leaves the material alone, 1 marks lawn and 2 marks canopy.
The caller can reuse the index as the camera and calendar change.

## Where to measure

Call once at the start of `join_exposures`. Native and browser loaders have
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
| Center after road relief | `2d7bd9698111a379` |
| Packed margins at either stage | `6efe0cd2de62183c` |

Use source coordinates throughout. The center occupies x = 0 through 1279.
The west and east margins use `join_address` columns x + 99 and x − 100.
A neighborhood can cross either seam. The output excludes the maximum
reach of all four survey blends, leaving x = −25 through 1305 and
y = 17 through 802 eligible. Unused and overlap columns remain zero.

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

## Calibration and checks

In the December 26, 2026 survey, 17,612 painted candidates agreed in
place, versus 16,525 for the strongest displaced comparison. Shifting
the survey by a single sample in each cardinal direction disabled the
mask in all four trials. Changing the survey date alone left it intact.

The registered pair produced 10,288 lawn samples and 3,877 crown samples.
Most were around the Wynn course. Only one qualified in the east margin
and none in the west. All 14,165 independently matched the sunlight
cache's ground flag. The tested lake, canal, pools, signs, painted green
surfaces, asphalt, roofs and hotel facades had zero matches. These are
checks of selected sites and one survey edition.

Run `blood test --release --guard -k 'Plate plants'` for synthetic checks
of the neighborhood rules, packed seams, transition bounds, survey
alignment and rejection of unregistered images. Local artwork and map
data are unnecessary for these tests.
