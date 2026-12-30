# Optional daylight materials for Greater Los Angeles

The camera and wallpaper share the [regional ground pass](../../src/laregion.blood).
A local LAM8 file adds a small colour correction to the daylight ground.
The [32 m regional ground](BASIN.md) remains the fallback. Both modes
smooth the growing-season colour and snow between observation centres.
The web bridge uses that same seasonal code with its existing assets.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1774044000000,-5710000,17775000,14000,wx"><img src="../gallery/weather-la-stough-closed.webp" alt="The public ground behind the trail gate at Stough Canyon in daylight."></a>

Open [Stough Canyon](STOUGH.md) to see the public version in daylight.
This replay uses the regional fallback. The optional 8 m colour
correction requires a separate native pack.

## Evidence and exclusions

The [offline compiler](../../tools/terrain/la_soil) uses the 40 USDA NAIP
2024 RGB windows already [pinned for LAG1](../../tools/la_basin_inputs.txt).
See [survey credits](SOURCES.md). Each 16 km window is checked against its
byte count and SHA-256. Each eligible 4 by 4 parent must reproduce the
trimmed LAG1 RGB565 value. The 32 m comparison uses a shared one-cell halo
at input boundaries. No photo, structure, shadow direction, canopy height
or lighting observation is added.

Of 192,000,000 sites, 120,450,416 qualify for comparison and 34,922,240
receive a correction. Water, missing observations, eight offshore windows,
the entire existing LAV1 rectangle and a conservative review hold are
neutral. These exclusion counts overlap. The hold covers regional metres
[80000,85120) east and [66048,70400) south. Land cover alone does not
establish an approved boundary. Only the underlying regional interpolation
is used there. The correction fades over 128 m outside both exclusions
and inside the sheet perimeter. The existing LAV1 fade is unchanged.

## Registration and lighting

The asset is 96,000,064 bytes. Its 16 little-endian u32 header words are
checked in [lasoil.blood](../../src/lasoil.blood). They specify LAM8,
length, EPSG 32611, northwest corner (320000 E, 3808000 N), width 16000,
height 12000, step 8 m, four bits, one plane, 32 m parent, 2024, LAG1
and LAV1 CRC32C values, edition 1 and zero. No trailer. CRC32C over the
whole asset is 855492f5. Its SHA-256 is
`8dbbc1496fde572b207ed5406bb8c743b4febe95d3c82b30e5cbe3c76096739c`.

Rows run south. Cell (0,0) is centred at (4,4) regional metres. Read
byte 64 + 8000*y + floor(x/2), low nibble first. The bottom two bits
select a light increment from 0, 5, 11, 18. The top two select a tint
from (0,0,0), (8,0,-8), (-6,6,-6), (2,3,-8). Each tint has zero weighted
brightness under (1,2,1) before clamping. Dim observations cannot encode
a dark residual. Decode the four taps before bilinear interpolation.
Apply the signed correction before season, solar slope and sky. Its cubic
weight rises from zero at LaView.zoom 0.125 to one at 0.56. A missing
or invalid file gives zero weight. Night radiance always uses the
original ground. Nearest water remains water. Depth, roads, crowns,
coastal masks and subsequent building passes retain their ownership.

[Seasonal sampling](../../src/laseason.blood) evaluates the existing month
phase at each of four 200 m centres. A missing vegetation observation
contributes neutral weight. The existing 700 m snow gate applies per
observation. Interpolate the signed growing response and snow, then use
bilinear land cover at the current 32 m or 128 m colour taps. Tree cover
receives half strength. Each pass retains only its last observation
quad. The sparse drag preview and orbit use this climate grid without
8 m taps. Orbit retains its own area-weighted cover and water fractions.

## Rebuild and check offline

Run from the checkout using Python 3.10+ on a little-endian host with
Pillow or libpng 1.6. SCENE contains the matching la-basin.bin and
la-yards.bin. INPUTS/samples contains the pinned original windows.
Choose a new output path outside the checkout. The compiler never
downloads, replaces an existing file or writes into the input cache.

```sh
python3 -B -m unittest tools.terrain.la_soil.test_codec tools.terrain.la_soil.test_pack
python3 -B -m tools.terrain.la_soil "$SCENE" "$OUT/la-materials.bin" --build "$INPUTS"
python3 -B -m tools.terrain.la_soil "$SCENE" "$OUT/la-materials.bin" --check
blood test --release --guard
```

Stage the verified file beside the two existing packs in a private
test directory. From there run the candidate with `--la-soil-check`.
It verifies registration and compares the actual ground sampler with
and without LAM8 at noon and midnight Pacific on December 28, 2026.
Compare day, dusk and night in both zoom directions. Look for jumps at
the yard and hold edges and at 200 m intervals. The supplement should
have zero effect in darkness or on water. Removing it from the next
test launch restores the regional ground with season smoothing intact.
