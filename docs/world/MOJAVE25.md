# Mojave ridges and washes at 25 metres

Try **Sheephole Valley** at 10 am Pacific on December 28, 2026. Zoom to
32 km across and toggle **25 m terrain**. Look along the small ridges
where the slopes meet the valley floor. Keep the camera still and switch
to 3 pm to see how the sun changes the shaded side. The same grid reaches
all the way to the Black Mountains and Charleston Peak, including land
far from any road. For a wider look, [compare the same region at
128 km across](MOJAVEMIDDLE.md).

## Follow the wash

The two morning views use the same camera and sunlight. Follow the thin
drainage channels where the ridge on the right reaches the open valley.
The last view moves the sun five hours west without moving the camera.

| Sheephole Valley at 10 am, 50 m | Same time and view, 25 m |
| --- | --- |
| ![50 m ridges above the valley](../gallery/mojave-sheephole-wide0.webp) | ![25 m ridges and the small washes at their foot](../gallery/mojave-sheephole-wide1.webp) |

![Sheephole Valley at 3 pm with the western slopes lit](../gallery/mojave-sheephole-pm-wide1.webp)

At Bristol Dry Lake the flats have little relief. Compare the margins of
the salt bed to see where the colour observations add detail.

| Bristol Dry Lake, 50 m | Same time and view, 25 m |
| --- | --- |
| ![Bristol salt bed and fans at 50 m](../gallery/mojave-bristol-wide0.webp) | ![Finer differences along the salt bed at 25 m](../gallery/mojave-bristol-wide1.webp) |

All five images are unscaled crops of complete ASCII cells. Each pair
switches both relief and colour. The Sheephole camera uses the closest
regional view, 8 m per render sample. Its underlying terrain still has
25 m spacing. Bristol uses 25 m per render sample.

To reproduce them, put the extracted survey, relief and material files
in one directory outside Git. Set `data` to that directory, then run

```sh
tools/gallery.sh render --mojave-wide "$data" "$data" "$data" ../mojave-comparison
tools/gallery.sh check --mojave
```

## Open the survey offline

[Download the current regional viewer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-slopes-20261230/Regional.html) and the [25 m layers](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-25m-20261230).

| File | Use |
| --- | --- |
| `Regional.html` | Open locally with the base survey, full 50 m relief and road network already included. |
| `Choose.html` | Smaller viewer for people who have the [three base files](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-regional-20261229). |
| `mojave-25m.zip` | Extract `mojave-25m.bin` for daylight relief. |
| `mojave-cover.zip` | Optional [25 m ground colour](MOJAVECOVER.md). Also requires [50 m ground colour](MOJAVEMATERIAL.md). |
| `SHA256SUMS` | Check the downloaded files before extracting them. |

1. Open either page. In `Choose.html`, select `mojave.bin`,
   `mojave-relief.bin` and `mojave-network.bin`. Use the full
   [50 m relief](MOJAVERELIEF.md) file of 47,893,416 bytes.
2. Under **Layers & info**, use **Open layer files** to select the
   extracted `mojave-25m.bin`. Choose one elevation layer per session.
   The smaller [Black Mountains](MOJAVEFINE.md) file covers one area.
3. Choose a landmark and zoom in. The 25 m effect fades in between
   64 and 32 km across. The closest view spans 10.24 km, shown as
   10.2 km in the scale readout. Toggle the layer to compare at the
   same zoom. The point readout still uses the 200 m survey.

The optional elevation pack occupies about 168 MiB. The regional viewer
also caches up to 1,176 lighting tiles, about 4.6 MiB, plus the base
layers and working memory. To conserve memory, leave the layer unopened.
Closing the page releases the data. The viewer does not fetch the layers.

## Reproduce a view

Run a current native projector in a separate data directory with
`mojave.bin`, `mojave-relief.bin` and `mojave-25m.bin`. Set `projector`
to the executable's absolute path. Each command writes `mojave.ppm`.
Save the image between commands if you want both. The arguments are UTC
milliseconds, UTM easting and northing in metres, then metres per sample.

```sh
"$projector" --mojave-view 1798480800000 633307 3788310 25
"$projector" --mojave-view 1798498800000 633307 3788310 25
```

For a baseline, repeat in a directory with only the two base files.
The regional command checks the 25 m elevation pack below 50 m per
sample when full relief is present. A mismatched pack fails validation.
At 50 m and above the command skips it. The existing 200 m skyline
remains in use at every scale.

## Source and coverage

Mini World resampled the [U.S. Geological Survey 3D Elevation Program](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services)
[1/3 arcsecond bare-earth elevation grid](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3).
The [manifest](../../tools/mojave_25m_inputs.txt) pins 22 geographic
NAD83 sheets with NAVD88 heights in metres. Their editions run from
May 14, 2025 through October 23, 2026. The contributing publication
windows extend from [January 1943](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n34w119/USGS_13_n34w119_20250826.xml)
to [September 2025](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n34w117/USGS_13_n34w117_20260915.xml).
These dates cannot establish when an individual slope was measured.
USGS provides no accuracy warranty and has not endorsed these changes.
Use the display for illustration. Keep this source note and the relevant
[base](MOJAVE-NOTICE.md) and [colour](MOJAVECOVER-NOTICE.md) notices
with the corresponding files.

The playable rectangle is 384 × 320 km in WGS 84 / UTM zone 11N
(EPSG 32611). It runs from 320000 to 704000 m east and 3712000 to
4032000 m north. The northwest sample centre is at 320012.5, 4031987.5.
A further 32 sites on every side provide 800 m of neighbouring relief.

| Interior grid audit | Count |
| --- | ---: |
| Total 25 m sites | 196,608,000 |
| Supported heights, from −85 to 3,782.5 m | 192,205,067 |
| Missing heights, all within base cells classified as water | 4,402,933 |
| Sites in base cells classified as non-water | 190,433,728 |
| Missing heights among those non-water sites | 0 |

Of 480 squares measuring 16 × 16 km, 463 have every height, 12 have
partial coverage and five offshore squares have none. The base land
classification is coarser than the shoreline. These counts describe
height availability, independent of which surfaces receive shading.
All 704 × 704 heights in the earlier Black Mountains file, including its
border, match the same coordinates in the new grid.

### How the light stays continuous

The [sheet processor](../../tools/mojave_wide_sheets.py) averages four
bilinear samples at offsets of ±6.25 m in both axes around each centre.
It rounds to the nearest quarter metre. This is a storage increment.
The accuracy of the source measurements varies. A missing tap leaves
an explicit void. The sheet containing the centre owns the site.

At degree boundaries the processor compares overlapping measurements of
the same ground within 0.00030° of a sheet edge. It weights them by
distance to the edge, preserving missing owner samples. It checks a
four-height profile across each interior join and keeps the original
values where the blend would sharpen the slope break or cross a void.
This changed 3,373 heights across the bordered grid by at most 4.25 m.
The void mask stayed identical. Real terrain and differing source years
can still produce sharp changes.

[Blood](../../src/mojavewide.blood) reads 64 × 64 sites per lighting
tile. Adjacent tiles share neighbouring heights. The [light calculation](../../src/mojavefine.blood)
checks 16 sites towards the sun, covering 400 m along the dominant axis.
The 25 m and 50 m corrections share one reference and blend before
brightness is applied once. Missing neighbours retain the coarser
result. Water, ice, urban areas and disputed relief keep the existing
treatment. The fine terrain adds no light at night.

## Rebuild outside Git

Use Python 3.12 with NumPy 2.3.5, SciPy 1.18.1, pyproj 3.8.0 (PROJ 9.8.1),
tifffile 2026.12.12 and imagecodecs 2026.11.11. From the repository root,
set `cache` and `out` to separate absolute directories outside the checkout.
Allow about 2 GiB of free disk space for the sheets, temporary files and
outputs. The packer creates new files and refuses to replace old ones.

```sh
mkdir -p "$cache" "$out"
export PROJ_NETWORK=OFF
python3 -B tools/test_pack_mojave_wide.py
python3 -B tools/mojave_wide_sheets.py "$cache" --download --workers 3
python3 -B tools/mojave_wide_sheets.py "$cache"
python3 -B tools/pack_mojave_wide.py "$cache" --output "$out/mojave-25m.bin" \
    --archive "$out/mojave-25m.zip"
python3 -B tools/pack_mojave_wide.py "$out/mojave-25m.bin" --check
```

Only the `--download` command requests USGS data. It verifies each XML
record, the first 32 KiB of each GeoTIFF and 565 compressed byte ranges
totalling 3,967,943,379 bytes. It decodes only complete native tiles.
Use `--sheet n37w117` to try one sheet first. Rerunning the full command
reuses verified files. A changed source or cached digest stops the run.
Keep all 22 `SHEET/aligned` files (432,472,011 bytes total) to rebuild
offline by skipping the download step. The tests use synthetic data and
the checked-in text manifest only.

### File checks

| MJF2 | Expected value |
| --- | --- |
| Unpacked bytes | 176,284,256 |
| SHA-256 | `20bfd1f354f81c2dcbfc16fa2d1b04e0208d3a21d8758874a905b8ef0a6d8f10` |
| CRC32C | `9bcbb6c4` |
| ZIP bytes, zlib 1.2.12 | 162,907,925 |
| ZIP SHA-256 | `5b5bbc3eb9aa89b2392172f2b64ec4cdc6c339c840d4e3c9d5280327d79d8526` |

The [packer](../../tools/pack_mojave_wide.py) verifies the unpacked
digest before writing the file. ZIP compression can vary by library.
The little-endian 64-byte header carries the geometry, units, date,
block width, base survey and relief checksums, and format revision.
Then 3,100,225 absolute 32-bit offsets bound 3,100,224 row-major
8 × 8 blocks. Each starts with a signed 16-bit minimum in quarter
metres. A flat block ends there. Otherwise 64 unsigned differences
follow, packed low bit first in row order. The bit width is the block
length minus two bytes, divided by eight. The reserved signed value
−32768 marks a void. Four zero bytes after the last block permit
bounded 32-bit reads at the end.

The [native and browser comparison](../../tests/mojave-material.cjs)
matched 589 frames against 570 distinct references, including one view
centred in each of the 480 reporting squares. The viewer constrains
cameras near the boundary to keep the map filled. This checks rendering
agreement at selected places, scales and times. It cannot establish
survey accuracy or validate every possible camera.
