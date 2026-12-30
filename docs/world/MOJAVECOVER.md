# Local ground colour at 25 m across the Mojave

Look at Bristol Dry Lake in daylight. The salt bed and adjoining fans
share the same broad land class, yet the measured surface varies within
a single 50 m square. On Charleston Peak, the most useful signal comes
from vegetation. Here the terrain is steep enough to reject the fixed
brightness pattern in the annual measurements.

[Download the two 25 m layers](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-25m-20261230) · [Compare five ASCII views](MOJAVE25.md#follow-the-wash)

## Compare the same view

Use a regional viewer that offers **25 m colour**. Open
`mojave-material.bin` and `mojave-cover.bin` together in **Layers & info**.
Choose **Bristol Dry Lake**, zoom to a width of 32 km or less and switch
**25 m colour** off and on. Keep **Ground colour** and the clock fixed.
Try 10.24 km across for the closest look. At 64 km across the added
colour fades to zero. Night, water, ice and full snow cover keep their
existing appearance.

The optional index adds 93.75 MiB of working data plus 80 bytes.
Leave it closed for the lower-memory view. The 25 m elevation file
`mojave-25m.bin` is independent. It can be used together with the
colour index to light ridges at the same grid spacing. The camera
first shades the relief, then applies [50 m ground colour](MOJAVEMATERIAL.md)
and the fine contrast once each, followed by roads, weather and the
shared ASCII font.

The native viewer reads the index beside the 50 m material file for
scales below 50 m per working sample. To compare against the base view,
use a second directory containing the same survey files except
`mojave-cover.bin`. The commands write `mojave.ppm` in the current directory.

```sh
./projector --mojave-view 1798480800000 619200 3814000 8
./projector --mojave-view 1798480800000 617169 4014930 10
./projector --mojave-view 1798480800000 572800 4003200 15
./projector --mojave-view 1798503720000 517700 4021600 25
./projector --mojave-view 1798514508000 617169 4014930 25
./projector --mojave-view 1798480800000 619200 3814000 50
```

## What was measured

The grid covers **384 × 320 km**, including land away from the route
network. Each row runs east from 320,000 m. Rows start at 4,032,000 m
north and move south. Coordinates are UTM zone 11N, EPSG 32611.
The first site centre is (320012.5, 4031987.5). The index has
15,360 × 12,800 sites. The [packer](../../tools/pack_mojave_cover.py)
uses the following observations.

* [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221)
  supplies class labels. All native 10 m product centres are projected
  and counted within each 25 m square. The vegetation fraction counts
  tree cover, shrubs, grass, crops, herbaceous wetlands, mangroves
  and moss or lichen. Built surfaces, water, ice, snow and unknown
  classes exclude the whole 50 m parent. The same exclusions apply
  when the [50 m layer](MOJAVEMATERIAL.md) lacks support.
* [ESA WorldCover Sentinel-2 annual composites](https://registry.opendata.aws/esa-worldcover-vito-composites/)
  provide 2021 median red, green, blue and near-infrared values. The
  embedded 2× overview has 0.6 arcsecond spacing, about 15–18 m here.
  Bilinear resampling crosses source block and degree boundaries. All
  four bands at every contributing tap must lie in 1–10,000. These
  reflectances have scale 0.0001.
* [MJR2 elevation](MOJAVERELIEF.md) supplies a 50 m gradient. The
  maximum over a three-by-three neighbourhood reduces brightness
  contrast above 6% grade and removes it at 22%. This limits shadows
  inherited from the median composite. Residual haze, misclassification
  and acquisition shadows can remain.
* The monthly vegetation and snow signals come from the existing
  [200 m survey](MOJAVEPACK.md). The annual contrast stays geographically
  fixed while seasonal greenness changes its strength. This cannot
  resolve the current condition of an individual tree or wash.

### Keeping the light consistent

For brightness, vegetation fraction and the near-infrared vegetation
index, the packer averages each four-site group. It interpolates that
50 m reference back to the 25 m centres and keeps only the difference.
If a neighbour lacks support, the group uses its own average. This
removes large-scale patterns already represented at 50 m.

Brightness uses (2R + 3G + B) / 6. The contrast score is 40 times
the difference divided by local brightness plus 0.05 reflectance,
attenuated by grade. The vegetation score combines 6 times the fraction
difference and 32 times the difference in (NIR − R) / (NIR + R).
A neighbourhood with no measured plant cover cannot introduce a
vegetation correction.

The four siblings have three possible ways to form pairs. The packer
selects the pairing and signal that reduce squared error the most.
Both observations must have opposite signs, and the weaker one limits
the magnitude. Missing siblings invalidate the group. The two signed
gains in a pair cancel in every channel, even when the season changes.
This conserves the correction before interpolation, multiplication by
different underlying colours, rounding and clipping. It does not force
the final pixels to have an identical average.

The [Blood reader](../../src/mojavecover.blood) interpolates gains,
fades to neutral at unsupported boundaries and applies the same solar
and snow attenuation as the 50 m layer. A smooth curve reduces the
correction between 25 and 50 m per sample, with zero slope at both ends.

## Audit

The packer counted 1,748,080,689 native class centres. Of 196,608,000
sites, 21,333,384 received a brightness correction, 27,543,404 a
vegetation correction, 125,515,532 stayed neutral and 22,215,680
were excluded. The following 3.2 km squares use 128 × 128 sites
anchored on an integer grid corner.

| Location | Centre E, N | Brightness | Vegetation | Neutral | Excluded |
| --- | --- | ---: | ---: | ---: | ---: |
| Bristol Dry Lake | 619200, 3814000 | 1,684 | 0 | 14,692 | 8 |
| Black Mountains | 517700, 4021600 | 1,334 | 622 | 14,412 | 16 |
| Interior valley | 572800, 4003200 | 210 | 4,688 | 11,250 | 236 |
| Charleston Peak area | 617150, 4014950 | 0 | 6,304 | 10,076 | 4 |

Recomputing the Bristol square as a single window from 144,727 class
centres, four optical bands and the 50 m inputs produced the same
16,384 codes as the production strips. It crosses a strip boundary.

### Binary format

The little-endian 64-byte header holds MJL1, byte length, EPSG code,
west and north edges, dimensions, spacing, bits per site, source year,
overview factor, the three parent CRCs (MJV1, MJR2, MJM1) and maximum
brightness and vegetation steps. The low nibble is the western site.
Zero means neutral, 1–3 brighter, 4–6 darker, 7–10 more vegetation,
11–14 less vegetation and 15 excluded. The final 16 bytes contain the
east and south edges, site count and MJL1 magic.

| Check | Value |
| --- | --- |
| File size | 98,304,080 bytes |
| SHA-256 | `94ef34b94bcae3c81578042150a353f9f01a57cbd8d8cec25e4955167f8bac8a` |
| CRC32C | `b093262c` |

## Reproduce outside Git

Use the same [Python environment and four land-cover files](MOJAVEMATERIAL.md#rebuild-outside-the-checkout)
as MJM1. The survey directory must contain the verified `mojave.bin`,
`mojave-relief.bin` and `mojave-material.bin`. The [existing input list](../../tools/mojave_material_inputs.txt)
pins the four maps and 21 composite headers. The [25 m inventory](../../tools/mojave_cover_inputs.txt)
adds 471 compressed blocks totalling 1,848,049,009 bytes. Explicit
`--download` retrieves missing ranges into a temporary rolling cache.
At most 220 MiB of compressed blocks need to remain staged. The cache
is cleared on exit. For offline rebuilding, prepopulate the cache with
the pinned files named `SHEET-OFFSET-BYTES.bin` and omit `--download`.
Existing files are validated and preserved.

```sh
python3 tools/pack_mojave_cover.py "$out/mojave-cover.bin" --build \
    "$survey" "$cache/cover" "$cache/s2" --download
python3 tools/pack_mojave_cover.py "$out/mojave-cover.bin"
python3 tools/test_pack_mojave_cover.py
blood test --release --guard -k MJL1 -k MJM1
python3 web/mojave/archive.py --cover "$out/mojave-cover.bin" "$out/mojave-cover.zip"
```

The verifier checks every group for balanced gains and consistent
support. The packer accepts only the pinned digest and creates a new
output file. Keep the [surface notice](MOJAVECOVER-NOTICE.md) and
[base survey notices](MOJAVE-NOTICE.md) with redistributed copies.
