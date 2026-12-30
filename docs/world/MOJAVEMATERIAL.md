# Fine-scale ground colour across the Mojave

Look at the edge of Bristol Dry Lake in the morning. Pale fans break up
the basin floor, with thin traces across the flatter salt bed. On
Charleston Peak, changes in vegetation and rock colour follow both sides
of the shaded ridges. These places share one continuous 50 m grid across
the full 384 × 320 km [regional survey](MOJAVEPACK.md).

[Regional viewer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-material-20261230/Regional.html) · [Optional 50 m layer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-material-20261230/mojave-material.zip) · [Small file picker](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-material-20261230/Choose.html) · [Checksums](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-material-20261230/SHA256SUMS)

## What the extra measurements reveal

The left column uses the elevation survey and the original 200 m colours.
The right adds the measured 50 m surface. The sunlight, scale and camera
stay fixed. Open either image to see the printable cells at their native size.

| Existing surface | With the 50 m layer |
| --- | --- |
| [![Bristol Dry Lake before](../gallery/mojave-bristol-ground0.webp)](../gallery/mojave-bristol-ground0.webp) | [![Bristol Dry Lake with salt and fan detail](../gallery/mojave-bristol-ground1.webp)](../gallery/mojave-bristol-ground1.webp) |
| [![Charleston Peak before](../gallery/mojave-charleston-ground0.webp)](../gallery/mojave-charleston-ground0.webp) | [![Charleston Peak with more vegetation and bare rock detail](../gallery/mojave-charleston-ground1.webp)](../gallery/mojave-charleston-ground1.webp) |

## Compare the same place offline

Use a `Regional.html` build with **Layers & info**. The December 29
viewer predates this control. Extract `mojave-material.zip`, then use
**Open layer files** to select `mojave-material.bin`. Choose **Bristol
Dry Lake** in the landmark list. Turn **Ground colour** off and on
without moving the camera or changing the clock. Try the same comparison
at **Charleston Peak**. The signal is strongest at widths of 32 and
44.8 km in this release. The original viewer fades the effect at 64
and 96 km, then removes it at 128 km. Current source builds also
[show groups of four sites](../../docs/world/MOJAVEMIDDLE.md) at
128 and 192 km.

For weather, extract the existing [observations archive](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip)
and keep its notices. Select `regional-replay.csv` and `regional-skies.bin`
together in **Open layer files**. Choose **Los Angeles** and compare
February 5 and 12, 2024 with the two buttons. They keep the same camera
and Pacific time of day. The station count applies to the whole survey.
Radar and satellite readings expire separately. Outside the 96 selected
skies and reporting windows the viewer shows the ordinary sun and terrain
and reports that observations are missing. **Now** sets the clock only.
See [measurement limits and source times](MOJAVEWEATHER.md).

`Choose.html` is the small viewer for people who already have
[the three base files](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-regional-20261229).
Select these and any optional layers together at startup, or add the
optional files later. The viewer checks them locally. A rejected layer
can be retried without restarting the survey. Closing the page releases
the measurements. It never downloads or stores them.

## Native comparison

Place the optional `mojave-material.bin` beside `mojave.bin` and the
[relief survey](MOJAVERELIEF.md). To compare the same camera without the
material layer, run a second copy of the command in a directory containing
just the original survey files. The projector writes `mojave.ppm` in its
working directory and checks all 121,856 printable ASCII cells.

```sh
./projector --mojave-view 1798480800000 620295 3816158 25
./projector --mojave-view 1798480800000 617169 4014930 25
./projector --mojave-view 1798480800000 491996 4002697 25
./projector --mojave-view 1798503720000 617169 4014930 25
./projector --mojave-view 1798514508000 617169 4014930 25
./projector --mojave-weather 1707170160000 384000 3766000 25 --roads
./projector --mojave-weather 1707774960000 384000 3766000 25 --roads
```

The last two checks need `mojave-network.bin` and both weather files.
Use a separate directory so a local `regional-weather.csv` cannot
override the archive.

The number following the northing is metres per working sample. At 25 m, the 50 m
measurements are interpolated. Their full response lasts through 35 m.
Current builds blend toward 100 m groups, then reduce that contribution
to zero by 200 m. Roads, weather and the ASCII conversion follow the
material pass.

## Evidence and limits

* [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221)
  supplies the surface class. Each 50 m square uses the mode at nine
  equally spaced subcell centres in the 10 m product. Ties favour the
  lower class code. At least five samples must have a valid class.
* The [ESA WorldCover annual composites](https://registry.opendata.aws/esa-worldcover-vito-composites/)
  supply the 2021 Sentinel-2 median red, green, blue and near-infrared
  bands. The packer uses the 4× reduced grids embedded in the 10 m files,
  with 1.2 arcsecond spacing, about 30–37 m here. It interpolates across
  sheet edges in WGS 84. Every required input must have all four bands
  in the range 1–10,000 at scale 0.0001.
* The survey covers 49,152,000 sites. **48,073,468** have both inputs.
  Of the rest, 1,075,537 have a water classification, 719 lack a cover
  vote and 2,276 have another class but incomplete optical support. A
  missing sample leaves the base response unchanged. Buildings, water,
  ice and fully snow-covered ground retain their original shading.
* On steep ground the annual median can contain shadows from the time
  of acquisition. The packer suppresses brightness variation by 22%
  grade using the local maximum gradient from MJR2. Relative colour and
  vegetation remain available. Residual shadow, haze, mixed pixels,
  seasonal bias and misclassification are possible.
* The bands describe typical 2021 surfaces. The ratio of median near
  infrared and red bands estimates vegetation contrast. The [annual
  cycle](MOJAVEPACK.md#source-measurements-and-limits), snow signal,
  moving sunlight and regional weather still come from separate layers.
  No part of MJM1 measures current vegetation, lamp locations, flood
  water or the precise location of an active channel.

Keep the [data notices and licences](MOJAVE-NOTICE.md) with this layer
and any redistributed viewer.

## Verification

The little-endian 64-byte header identifies MJM1, EPSG:32611, the
bounds, cell dimensions, source year, overview factor, MJV1 and MJR2
revisions and field widths. Each unsigned 16-bit record runs west to
east, then north to south. The centre of site (x, y) is
(320025 + 50x, 4031975 − 50y) m. A missing site has word `0xffff`.

| Bits | Measurement |
| --- | --- |
| 0–3 | Class index in the [MJV1 code order](MOJAVEPACK.md#source-measurements-and-limits) |
| 4–6 | Red minus blue divided by their sum, relative to 0.20, at 0.05 per step around 4 |
| 7–10 | Local departure of (NIR − red) / (NIR + red), at 1/32 per step around 8 |
| 11–15 | Grade-attenuated brightness contrast at 1/64 per step around 16 |

The [packer](../../tools/pack_mojave_material.py) uses a 550 m reference
window. It excludes urban, ice, water and missing readings from the
local mean. Brightness is (2R + 3G + B) / 6 and the contrast is its
departure from that mean divided by the mean plus 0.05 reflectance.
All fields round and saturate. The [Blood reader](../../src/mojavematerial.blood)
interpolates response gains, preserving the original light and shadow.

| Check | Expected value |
| --- | --- |
| Length | 98,304,064 bytes |
| SHA-256 | `6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9` |
| CRC32C | `ad363234` |
| Charleston site (5943, 341) | `8425` |
| Bristol site (6005, 4316) | `8c65` |

## Rebuild outside the checkout

Use Python 3.12 with NumPy 2.3.5, SciPy 1.18.1, pyproj 3.8, rasterio
1.5.2, tifffile 2026.12.12, imagecodecs 2026.11.11 and Pillow. Set
`survey` to the folder with verified MJV1 and MJR2. Use a new cache or
reuse matching source files. The [source inventory](../../tools/mojave_material_inputs.txt)
pins four WorldCover files and the precise byte ranges of 21 Sentinel-2
headers and 132 compressed blocks. The initial fetch needs about 1 GB.

```sh
cache=$(mktemp -d)
mkdir "$cache/cover"
while read -r name offset size digest; do
    case "$name" in ESA_*_Map.tif)
        curl -fsS "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/$name" \
            -o "$cache/cover/$name"
    esac
done < tools/mojave_material_inputs.txt
python3 tools/pack_mojave_material.py "$cache/mojave-material.bin" --build \
    "$survey/mojave.bin" "$survey/mojave-relief.bin" "$cache/cover" "$cache/s2" --download
python3 tools/pack_mojave_material.py "$cache/mojave-material.bin"
python3 tools/test_pack_mojave_material.py
blood test --release --guard -k MJM1 -k MJR1 -k MJR2 -k Mojave
```

Omit `--download` and choose a new output path to repeat the build
offline. The packer checks the final digest before creating the file.
On December 30, 2026, two builds from the pinned inputs matched byte
for byte. A 2 km east and 1.75 km north pan at Charleston Peak matched
every interior pixel over the shared 2,400 × 1,510 crop. The original
viewer matched the base survey at night and at 100 m. Recheck the
night and 200 m controls in current builds and
refresh the land and optical layers together before using a new edition.

To reproduce the four public crops, point each directory at the respective
verified numerical file and keep the output directory outside the checkout.

```sh
bash tools/gallery.sh render --mojave-ground "$base" "$relief" "$material" "$out"
bash tools/gallery.sh check
```

## Prepare the separate offline release

The release tag is `mojave-material-20261230`. Keep the regional base,
MJM1 and historical weather independently downloadable. This leaves the
hosted city and Earth pages unchanged. Use a fresh output directory
outside Git. Set `maps` to a directory containing the three base survey
files, MJM1 and both weather files. Set `projector` to the native Blood
executable built from the same source.

```sh
bash web/mojave/build.sh "$out/atlas.wasm"
python3 -BS web/mojave/assemble.py "$out/atlas.wasm" "$out/Choose.html"
python3 -BS web/mojave/assemble.py "$out/atlas.wasm" "$out/Regional.html" \
    --survey "$maps/mojave.bin" --relief "$maps/mojave-relief.bin" \
    --network "$maps/mojave-network.bin"
python3 -BS web/mojave/archive.py "$maps/mojave-material.bin" "$out/mojave-material.zip"
node tests/mojave.cjs "$out/Regional.html"
node tests/mojave-material.cjs "$out/Choose.html" "$projector" "$maps"
(cd "$out" && shasum -a 256 Choose.html Regional.html mojave-material.zip > SHA256SUMS)
```

The archive contains just the verified numerical pack, this guide and
the source notice. Both HTML variants leave MJM1 and the weather pair
out of the initial load. In a local WebAssembly replay, memory grew from
176.4 MiB for all three base files to 270.4 MiB with MJM1 and 361.8 MiB
with both extra layers. Browser buffers, the page and temporary file
reads cost additional memory. Toggling preserves the validated data for
quick comparison. Reload the page to reclaim that memory.
