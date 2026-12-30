# The Mojave at 10 metres

**[Download Mojave-10m.zip (793 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Mojave-10m.zip)** · [Release notes, sources and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-ten-20261230)

Explore a 384 × 320 km rectangle between Los Angeles and Las Vegas.
Look for narrow gullies and the shadows they cast on nearby slopes.
The 10 m measurements describe **elevation**. The finest
[ground colour](MOJAVECOVER.md) in this download has 25 m spacing.

## Open the regional viewer

1. Extract the entire ZIP. Allow about 1.8 GB for the ZIP and extracted
   files together. Open `Choose.html` in a desktop browser.
2. Click **Open survey files** and go inside the extracted `Terrain`
   folder. Select all 246 files with **Command+A** on Mac or **Ctrl+A**
   on Linux, then click **Open**. The six `.bin` files supply the base
   layers and roads. The 240 `.mjz` sections stay compressed on disk.
3. Set **28 December 2026, 10:00 Pacific**. Under **Close mountain views**
   pick **Sierra Nevada**, **Panamint Range** or **Palen Pass area**.
4. In **Layers & info**, toggle **10 m terrain** to compare the same
   ridge with [25 m relief](MOJAVE25.md). Leave the colour layers on.
   Drag to explore. Look in daylight with the view narrower than 25 km.

No network or account is needed after download. Reopening the page
clears the selection. To use less memory, leave out `mojave-material.bin`
and `mojave-cover.bin` together and choose the remaining four `.bin` files
with [just the sections you need](#install-a-smaller-area). You can add
sections later with **Layers & info → Open layer files**. Places without
a selected section keep their 25 m relief.

The smaller [Regional.html (71 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Regional.html)
opens on its own with the base survey, 50 m relief and the road network.
The ZIP includes the finer layers and its own viewer. You only need
one download.

## Three views away from the highway

The sun, camera and colour measurements stay fixed at 10 am Pacific
on December 28, 2026. Only the height grid changes. Open an image
at its native size to inspect the 128 by 74 complete ASCII cells.

### Southern Sierra Nevada

Follow the dark cuts below the centre ridge and the smaller rock
faces above the green slopes near the
[Coyote Pass trail](https://nfs.fs2c.usda.gov/r05/sequoia/recreation/trails/farwell-gap-trail).

| 25 m heights | 10 m heights |
| --- | --- |
| ![Southern Sierra slopes and pale ridges at 25 m](../gallery/mojave-sierra-ten0.webp) | ![Narrower shadows between the Sierra ridges at 10 m](../gallery/mojave-sierra-ten1.webp) |

### Panamint Range

On the [Death Valley](https://www.nps.gov/deva/learn/publications.htm)
side of the range, compare the branching shadows along the lower edge
of the sunlit slope. The view crosses the 117° W source sheet boundary.

| 25 m heights | 10 m heights |
| --- | --- |
| ![Panamint slopes above Death Valley at 25 m](../gallery/mojave-panamint-ten0.webp) | ![Deep gullies and small side channels in the same Panamint slope at 10 m](../gallery/mojave-panamint-ten1.webp) |

### Little Maria Mountains

East of Palen Pass in the [Little Maria Mountains](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/CA/CA_Little_Maria_Mountains_20211210_TM_geo.pdf),
look at the short spurs either side of the bright central ridge.
The finely divided edge comes from the terrain normals and shadows.

| 25 m heights | 10 m heights |
| --- | --- |
| ![Desert ridge near Palen Pass at 25 m](../gallery/mojave-palen-ten0.webp) | ![More distinct rocky spurs around the central ridge at 10 m](../gallery/mojave-palen-ten1.webp) |

### Reproduce the comparison

All three views use 8 metres per working sample. Each crop is centred
in the native 2560 by 1664 frame. The road distance is from that centre
to the nearest segment of the regional `mojave-network.bin` survey.
It describes the roads in that dataset. Smaller roads and trails exist.

| Area | UTM 11N east, north | Section | Road distance |
| --- | --- | --- | ---: |
| Sierra | 367400, 4023552 | `mojave-04-00-4x2.mjz` | 110.7 km |
| Panamint | 500220, 4026200 | `mojave-20-00-4x2.mjz` | 72.5 km |
| Palen | 691140, 3752784 | `mojave-44-34-4x2.mjz` | 22.0 km |

Set `maps` to a directory containing `mojave.bin`, `mojave-relief.bin`,
`mojave-material.bin`, `mojave-25m.bin` and `mojave-cover.bin`.
Set `parts` to the folder with the three files above. The
[gallery plan](../../tools/gallery_ten.py) checks that each pair has
identical framing and selects only the needed registered sections.
Use a new output directory outside the checkout.

```sh
python3 -BS tools/test_gallery_ten.py
tools/gallery.sh render --mojave-ten "$maps" "$parts" ../mojave-ten-comparison
tools/gallery.sh check --mojave
```

The six lossless files matched their native RGB crops pixel for pixel.
A changed cell has at least one different pixel in its 5 by 7 grid.
Luma uses (54R + 183G + 19B) / 256. Contrast is its standard deviation.
The final column counts pixels with any channel at 255.

| Area | Changed cells of 9,472 | Mean luma, 25 → 10 m | Contrast | At channel limit |
| --- | ---: | ---: | ---: | ---: |
| Sierra | 8,478 | 128.83 → 128.02 | 50.87 → 50.87 | 0.261% → 0.280% |
| Panamint | 8,671 | 102.58 → 101.37 | 45.40 → 45.55 | 0.252% → 0.247% |
| Palen | 8,885 | 131.48 → 128.61 | 49.82 → 49.55 | 0.912% → 0.801% |

## Coverage

The [section audit](../../tools/check_mojave_sections.py) and
[25 m comparison](../../tools/check_mojave_pages.py) decode the whole
384 by 320 km rectangle. These figures use projected area in UTM
zone 11N. Each valid centre counts for one cell of the named size.
The counts describe the elevation inputs. Lighting also needs adjacent
heights and a supported surface.

| Measure | Result |
| --- | ---: |
| Entire survey | 122,880 km² |
| Inside the sparse 512 m drive tile inventory | 1,840.25088 km² |
| Outside that inventory | 121,039.74912 km² |
| Pages entirely outside the drive tiles | 1,819 |
| 25 m pages complete / partial / empty | 1,865 / 22 / 33 |
| Valid 25 m sites | 192,205,067 of 196,608,000 |
| 25 m voids on 10 m WorldCover water / unclassified / other | 4,400,067 / 2,866 / 0 |
| 10 m pages complete / partial / empty | 1,865 / 22 / 33 |
| Valid 10 m sites | 1,201,292,338 of 1,228,800,000 |
| 10 m voids on WorldCover water / unclassified / other | 27,489,764 / 17,898 / 0 |
| 10 m supported area | 120,129.2338 km² (97.7614% of the rectangle) |
| 10 m supported area outside the drive tiles | 118,288.98292 km² |

The drive inventory measures the reach of a particular road dataset.
There may be other roads in the mountains and valleys. Neither the
source selector nor the elevation sampler considers distance to a road.
All 25 m voids fall on 200 m cells classified as water. The independent
[ESA WorldCover 2021](MOJAVECOVER-NOTICE.md) check uses the 10 m class
at each void. All 17,898 unclassified 10 m sites lie in page (1, 37).
The check leaves these sites unknown and fills no missing heights.

## Install a smaller area

For native captures, use the extracted `Terrain` folder as your map
directory or keep any subset of the [registered MJZ1 files](../../tools/mojave_10m_sections.txt)
beside `mojave.bin`, `mojave-relief.bin` and `mojave-25m.bin`. A section
holds eight 8 km pages in a rectangle 32 km east-west by 16 km
north-south. The complete collection occupies 491,388,277 bytes.
The largest individual file is 3,180,317 bytes. In
`mojave-CC-RR-4x2.mjz`, CC and RR identify the northwest page. Columns
run east from 0 to 47 and rows run south from 0 to 39. The transport
files work directly, without unpacking. The earlier `mojave-10m.bin`
is optional. It provides coverage only where the selected MJZ1 files
leave gaps.

For example, `mojave-20-00-4x2.mjz` and `mojave-24-00-4x2.mjz` join
at easting 512000. To check the cache and cross the shared edge, set
`maps` to your map directory and `projector` to the native executable.

```sh
python3 -B tools/check_mojave_sections.py "$maps" --partial
cd "$maps"
"$projector" --mojave-view 1798480800000 500000 4027500 8
"$projector" --mojave-view 1798480800000 512000 4020000 8
"$projector" --mojave-view 1798480800000 520000 4024000 8
```

A camera can touch up to six sections including its 266 m interpolation
margin. The [Blood reader](../../src/mojavesections.blood) validates
each position's length, compressed CRC32C, geometry and uncompressed
CRC32C. Bad, missing, oversized and unregistered inputs contribute
nothing. The loader decompresses one file at a time. It keeps up to
20 pages of signed heights (32,112,640 bytes), plus lighting, the
current transfer buffer and 11,180,032 decoded bytes. None are read
at 20 m or coarser. These limits apply to the regional viewer
and native `--mojave-view` command. The [native Earth camera](ATLASTERRAIN.md#mountain-detail-at-desktop-zoom)
uses these same files in a smaller four-page cache. Its standard 1×
view blends 10 m and 25 m slopes. The Earth viewer on GitHub Pages and
the I-15 drive still use their own data.

## Check the download

Compare the ZIP with the release [SHA256SUMS](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/SHA256SUMS).
The extracted folder also contains its own `SHA256SUMS`. From that
folder, run `shasum -a 256 -c SHA256SUMS` on macOS or
`sha256sum -c SHA256SUMS` on Linux to check the 250 extracted files
listed there.

The [offline browser test](../../tests/mojave-archive.cjs) opened all 246
extracted files in one selection. Switching the 10 m layer off and on,
resizing, then zooming out and back restored the Panamint frame. Reload
returned to the file picker. The [regional viewer test](../../tests/mojave-browser.cjs)
also checked all three mountain views and the night transition.

The [worker test](../../tests/mojave-sections.cjs) checked all 240 section
hashes and matched 23 printable frames against native Blood. The macOS
and Linux runs matched all 12 native frame hashes, including the four
corners, a section boundary, night and a weather replay. The weather
replay used [separate historical observations](MOJAVEMATERIAL.md#compare-the-same-place-offline).

## Close terrain lighting cost

The native loader skips the 10 m files when the regional sunlight pass
is off. At scales 8–10 a fully supported 10 m correction replaces the
25 m correction directly. Where a 10 m neighbour is absent, the
renderer still computes the 25 m result for the transition.

A ray from a four-by-four group of sample centres can touch at most
five consecutive grid lines on either axis at a given step. The
[shadow pass](../../src/mojavetenlight.blood) bounds this area using
an overlapping eight-by-eight maximum. It stops testing a ray only if
every remaining step clears the terrain within the existing 4 m
contact margin. The bound reserves a centimetre for rounding.
Each atlas reuses 73,152 bytes of optional heap storage. Small strips
of exposed ground use the original 40-step walk. Water and excluded
urban cells keep their existing lighting.

These macOS measurements compare the relief pass with commit
`5419f666` at UTC millisecond `1798480800000`. Each pair gives the
median milliseconds before and after, with six cold lighting-cache
runs and eighteen repeats for each implementation. The two passes
alternated in the same process over the same registered terrain.
These times exclude loading, colouring, ASCII conversion and display.

| East, north | Metres per sample | Cold (ms) | Repeat (ms) |
| --- | ---: | ---: | ---: |
| 520000, 4024000 | 8 | 131 → 97 | 30.2 → 20.9 |
| 416000, 4000000 | 8 | 131 → 92 | 29.7 → 20.7 |
| 512000, 4020000 | 10 | 187 → 121 | 33.6 → 24.0 |
| 512000, 4020000 | 14 | 266 → 189 | 32.5 → 32.9 |
| 385000, 4016000 | 19 | 379 → 299 | 30.3 → 31.1 |
| 665000, 4000000 | 8 | 28 → 27 | 18.3 → 18.6 |

The intermediate zoom and masked city views cost up to 0.9 ms more
on repeat in this run. All 384 measured relief buffers matched their
references exactly across eight camera and lighting combinations.
The full ASCII comparison also matched 26 native captures and 27
centre crops during day, dusk and night zoom reversals.
Use `blood test -k MJT1 -k MJZ1 --release --guard` to compare the
bounded rays with the full walk in eight directions, including
broken ridges, voids, negative heights and near-horizontal sunlight.

## Rebuild independent sections

Use the dependencies below and zlib 1.2.12 for release bytes. A change
of compressor can change the file digest even with identical elevations.
Start with a single section. Existing range files under `cache` are
read-only. New elevation ranges use a temporary directory under `parts`.
A source range is discarded after its final consumer passes verification.
A stopped run leaves verified sections in place. Rerun the command with
the same destination to continue. Keep every output outside Git.

```sh
mkdir -p "$cache" "$parts"
export PROJ_NETWORK=OFF
python3 -B tools/test_mojave_sections.py
python3 -B tools/stage_mojave_sections.py "$cache" --download --rect 20 0 4 2 --output "$parts"
python3 -B tools/check_mojave_sections.py "$parts" --partial
```

Omit `--rect` for all 240 sections. A complete sweep needs an explicit
source budget. The following checks the geographic inventory, retrieves
the data and independently checks the result against the release
registry. Use `--count N` on the staging command to limit the next run to
N new sections. This can require fetching some shared ranges again.
Use `--partial` for an incomplete local delivery. For a new source
revision, `--output NEW_DIRECTORY` on the checker writes candidate pins
and, with `--report`, an area CSV for review. Use `--worldcover "$esa"`
on the checker to count missing 10 m centres on WorldCover water,
unknown and other classes independently. Keep the source tiles external.

```sh
python3 -B tools/stage_mojave_sections.py "$cache" --download
python3 -B tools/stage_mojave_sections.py "$cache" --download --source-limit 3963068628 --output "$parts"
python3 -B tools/check_mojave_sections.py "$parts" --report "$maps"
```

The source directory pins and ranges come from the 25 m manifest. No
25 m sample is upscaled. A complete cold plan uses 6,064 native blocks
and 546 distinct ranges. The row-major source sweep reaches 205,690,453
bytes in use before read-ahead. New temporary ranges, including at most
one prefetched section, are capped at 220 MiB by default. The default
output limit is 780 MiB and the free-space reserve is 3 GiB. The checker
and packer compare all 3,752 shared 960 m borders in full, including
corners and voids. The assembly check also confirms that every one of
the 15 original pilot pages agrees with its corresponding new file.
Pass `--pilot` and the older MJT1 file to compare overlapping data.

Each file has a 64-byte little-endian header. The first eight 32-bit
words are the magic `MJZ1`, column, row, width 4, height 2, site count
5,590,016, step 10 and the 25 m CRC32C. The next 32 bytes are the
SHA-256 of signed little-endian heights in row order, including the
48-cell halo. A zlib stream follows. It stores 3,296 by 1,696 mixed
differences modulo 65,536, zigzag encoded with the low byte plane first.
The one-dimensional edge terms preserve absolute height. The 0x8000
void round trips with all other 16-bit values.

## Reproduce the pilot

The original 15-page pilot includes a continuous run across Death
Valley to the Black Mountains, five pages near the Sheephole Mountains
and an I-15 crossing. Its 9,563,890 valid sites cover 956.389 km².
The independent files above now include this area.

In a fresh directory containing the verified `mojave.bin`,
`mojave-relief.bin`, `mojave-25m.bin` and `mojave-10m.bin`, run one of
these commands with the projector's absolute path. The units after
UTC milliseconds are easting, northing and metres per working sample.
Each command writes `mojave.ppm`. Keep frame outputs outside the repo.

```sh
"$projector" --mojave-view 1798480800000 500000 4020000 8
"$projector" --mojave-view 1798480800000 512000 4021300 8
"$projector" --mojave-view 1798480800000 516800 4021600 8
"$projector" --mojave-view 1798480800000 633307 3788310 8
"$projector" --mojave-view 1798480800000 582598 3901093 8 --roads
```

For the road view add `mojave-network.bin`. For the full colour comparison
also include `mojave-material.bin` and `mojave-cover.bin` in both runs.
Repeat in a second directory without the 10 m file. At the first camera
the frame crosses the 117° W sheet join. At the third camera compare
8, 12, 19, 20 and 25 m. The 10 m weight reaches zero at 20 m, and is
full at 10 m and closer. Across a missing page it fades over 256 m.
Valid neighbouring pages share 96 identical border rows or columns.
A spot readout from another camera still reports its own survey.

The local 10 m incidence replaces the previous relief correction under
the same 200 m horizon. The 400 m near-shadow search stops at missing
terrain. City, ice, water and disputed cells retain their earlier
treatment. The optional pack has no effect at night. A bad pack falls
back to the prior layer. The camera allocates up to 5,529,600 lighting
bytes on demand, plus tags and the 9,316,556-byte survey. Moving within
a lit 1.6 km block reuses those samples at the same time.

## Rebuild and check

Use the Python dependencies in [the 25 m guide](MOJAVE25.md#rebuild-outside-git).
Set `cache` and `out` to fresh directories outside Git. The two commands
with `--download` below allow network access. The proof uses 97 native
blocks, 19 pinned HTTP ranges totalling 148,644,301 bytes plus metadata.
The full planning command checks 22 source directories without requesting
elevation ranges. Its 546 unique ranges total 3,963,068,628 bytes.
Planning all addresses does not establish valid elevation coverage.

```sh
mkdir -p "$cache" "$out"
export PROJ_NETWORK=OFF
python3 -B tools/test_mojave_pages.py
python3 -B tools/pack_mojave_pages.py "$cache" --proof --download --output "$out/mojave-10m.bin"
python3 -B tools/pack_mojave_pages.py "$cache" --plan-all --download
blood test -k MJT1 -k MJF2 -k MJR1 --release --guard
```

The [packer](../../tools/pack_mojave_pages.py) refuses to replace
existing results. Repeat without `--download` to use cached sources.
Use `--metadata DIR` to reuse pinned `SHEET/head.tif` and `SHEET/meta.xml`
files and `--black DIR` to reuse the [pilot](MOJAVEFINE.md) native blocks.
Use repeatable `--page COL ROW` instead of `--proof` to cost or encode
other sections. Omitting `--output` only prints a plan. By default
the packer allows 160 MiB in new range payloads and 16 MiB in output.
Only the known proof file passes the native renderer's pin.

For the area report, point `maps` to the directory with `mojave.bin`,
`mojave-25m.bin` and `i15-land.bin`. Supply the four original ESA files
from [the surface survey](MOJAVEMATERIAL.md) for the independent water
check. Omit `--worldcover` to use only the local binary inventories.

```sh
python3 -B tools/check_mojave_pages.py "$maps" --worldcover "$esa" --detail "$out/mojave-10m.bin" --csv "$out/coverage.csv"
```

| MJT1 proof | Value |
| --- | --- |
| Bytes | 9,316,556 |
| SHA-256 | `2f9c97fe1407e47ac66eed3a10140befb27abccb213ee40e5e14d5b30e783fc4` |
| CRC32C | `630e1511` |

A 64-byte little-endian header and 1,921 absolute offsets index the
48 by 40 address grid, west to east then north to south. Repeated
offsets mean absence. Each payload holds an 800-square grid with 48
extra cells on every side, 12,545 relative offsets and the same
8 by 8 minimum-and-delta blocks as MJF2. The last four bytes are zero.
Heights are signed quarter metres, with −32768 reserved for voids.

## Sources and limits

This is an independent resampling of the U.S. Geological Survey
[3DEP 1/3 arcsecond bare-earth grid](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3).
The [same edition manifest](../../tools/mojave_25m_inputs.txt) pins
NAD83 geographic source tiles with NAVD88 heights. The
[sampler](../../tools/mojave_page_sources.py) projects the centre
of each 10 m UTM square into that native grid, interpolates adjacent
heights and blends valid sheet collars within 0.00030° of a join.
A missing centre in the owning sheet remains missing. The spacing
and quarter-metre encoding do not imply corresponding survey accuracy.
USGS has not endorsed these changes. Retain this credit, the
[regional source notice](MOJAVE-NOTICE.md) and the
[WorldCover attribution](MOJAVECOVER-NOTICE.md) with related outputs.
