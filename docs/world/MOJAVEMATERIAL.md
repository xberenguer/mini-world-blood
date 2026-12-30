# Fine-scale ground colour across the Mojave

Look at the edge of Bristol Dry Lake in the morning. Pale fans break up
the basin floor, with thin traces across the flatter salt bed. On
Charleston Peak, changes in vegetation and rock colour follow both sides
of the shaded ridges. These places share one continuous 50 m grid across
the full 384 × 320 km [regional survey](MOJAVEPACK.md).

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
```

The last argument is metres per working sample. At 25 m, the 50 m
measurements are interpolated. The layer has full weight through 35 m,
fades smoothly up to 100 m and contributes nothing beyond that. Roads,
weather and the ASCII conversion follow the material pass.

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
every interior pixel over the shared 2,400 × 1,510 crop. The night and
100 m views matched the original survey. Recheck those cameras and
refresh the land and optical layers together before using a new edition.
