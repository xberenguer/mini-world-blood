# Black Mountains at 25 metres

Follow the ridges above [Artists Drive](https://www.nps.gov/places/artists-palette.htm)
and the wash at [Desolation Canyon](https://www.nps.gov/places/desolation-canyon.htm).
This optional test covers 16 × 16 km in Death Valley, over 120 km from
the I-15 route. It changes daylight shading in the **regional** viewer.
The rest of the Mojave keeps its existing surface.

## Compare at the same clock and camera

In a build with **Black Mountains** in the landmark list, open **Layers &
info**, then **Open layer files** and choose `mojave-fine.bin`.
The full 50 m relief survey must be present. Select **Black Mountains**,
set December 28, 2026 at 10 am Pacific and toggle the relief in **Layers &
info**. Compare the 32 km and 44.8 km views. Try 3 pm to see which slopes
move into shade. At 64 km across the viewer returns to the 50 m survey.
Zooming back in returns to the selected point even if the camera had to
move clear of the northern survey edge.

For native replay, place the checked `mojave-fine.bin` next to
[`mojave.bin` and the full `mojave-relief.bin`](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-regional-20261229).
For the colour comparison below also include `mojave-material.bin`.
Each command writes `mojave.ppm`.

```sh
./projector --mojave-view 1798480800000 516800 4021600 25
./projector --mojave-view 1798498800000 516800 4021600 25
./projector --mojave-view 1798480800000 518800 4019850 25
```

The first frame uses the same sun and materials on both passes. SHA-256
covers the complete 2560 × 1664 PPM including its header.

| Local files | First frame |
| --- | --- |
| MJV1, MJR2, MJM1 | `9c0c074e21ec325c9c18d26d9cc3253b654548da9c018212435a12d0bf795112` |
| With MJF1 | `897459b0fbea674daded914d846bf5c01f541b39a2075adb89f94d6a5476e4f4` |

## Source and modifications

Keep this notice with the numerical file. The U.S. Geological Survey
provides the [3D Elevation Program](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services)
seamless 1/3 arcsecond bare-earth grid. This page uses the
[n37w117 raster, June 10, 2026 edition](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n37w117/USGS_13_n37w117_20260610.tif).
The [metadata](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n37w117/USGS_13_n37w117_20260610.xml)
describe the whole sheet. The [source polygons](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n37w117/USGS_13_n37w117_20260610.gpkg)
identify linear-mode lidar project CA_FEMAR9Southeast_D24, work package
300137, over this entire page and its border. The project dates span
April 6, 2024 to September 6, 2025. Individual cells can have different
acquisition dates.

Mini World maps NAD83 sample centres to a WGS 84 UTM zone 11N grid.
Each 25 m site averages four bilinear samples at 12.5 m spacing and
rounds the result to signed quarter metres. Elevations use NAVD88.
The new surface models reflected light and short-range shade. It does
not identify flowing water, recent erosion, vegetation or building
heights. USGS did not produce or endorse these modifications. The source
has no accuracy warranty. Use the display for illustration only.

## Lighting and coverage

The visible square extends from 508800 to 524800 m east and from
4014400 to 4030400 m north. An 800 m border supplies neighbouring
heights for slopes and shade. The 1.6 km lighting blocks share these
samples across their edges. Each block keeps the regional sun vector
and distant skyline. The direct beam tests 16 fine sites towards the sun
over 400 m on its major axis. The local pass replaces the 50 m adjustment
once. It never subtracts heights from different vertical datums.

The fine pass fades into the surrounding relief over the outer 800 m and
between 25 and 50 m per working sample. Urban, ice and water cells keep
their original treatment. Road lines, weather and printable ASCII
conversion follow terrain lighting. With the file absent the viewer
continues to use the existing full 50 m survey.

On the 10 am camera, 11,510 supported neighbour pairs across block edges
had a mean absolute lighting-code difference of 4.72. For 806,030
interior pairs the mean was 4.82. Both 95th percentiles were 23 on the
same 8-bit scale. Of 409,600 sites, 176 kept the existing treatment and
69 reached the upper gain limit. None reached the lower limit. No
elevation sample saturated. The third command shifts the frame 2 km east
and 1.75 km south. All 3,624,000 aligned interior pixels matched the
first frame. At night and at 50 m the baseline and optional renders
matched byte for byte.

The file uses 991,296 bytes and the cached lighting uses another
409,600 bytes for a visible page. In a local native release test at
10 am, rebuilding all 100 lighting blocks took a median 15.0 ms across
nine passes. Finding cached blocks took 3 µs. Applying the fine lighting
added a median 2.6 ms across twelve paired warm pans. These measurements
cover the relief pass on one machine. Total rendering also depends on
the base map, weather, glyph conversion and the display.

## Rebuild and check

The 64-byte little-endian MJF1 header records the grid, bounds, 32-site
border, height scale, NAVD88 code, edition, work package and matching
MJV1 and MJR2 revisions. The 704 × 704 signed 16-bit grid runs west to
east then north to south. The first centre including the border is
(508012.5, 4031187.5) m. The file has CRC32C `74293648` and SHA-256
`a29a5798436503df98408d8e2e8ae52a51e47ebb128ab1ac053dd527b90feae5`.

Use Python 3.12 with NumPy 2.3.5, SciPy 1.18.1, pyproj 3.8, Shapely 2.2,
tifffile 2026.12.12 and imagecodecs 2026.11.11. Choose a fresh `out`
outside Git. The pinned inventory in `tools/mojave_fine_inputs.txt`
limits the download to two metadata files, the TIFF directory and 24
data blocks, about 20 MB. Omit `--download` for an offline rebuild.

```sh
python3 -B tools/pack_mojave_fine.py "$out/mojave-fine.bin" \
  --build "$out/cache" --download --archive "$out/mojave-fine.zip"
python3 -B tools/test_pack_mojave_fine.py
blood test --release --guard -k MJF1 -k MJR1 -k MJR2 -k MJM1
```

Build the two regional HTML files and native projector from the same
checkout. The parity suite takes a folder containing MJV1, MJR2, MJN1,
MJM1, MJF1 and both historical weather files. The last check uses
Playwright and an offline Chromium context.

```sh
node tests/mojave-material.cjs "$out/Choose.html" "$projector" "$maps" --fine
node tests/mojave-browser.cjs "$out/Regional.html" "$maps/mojave-fine.bin"
```

Before extending this test, check the source polygons and dates for each
new page, keep edge samples registered and test overlapping daylight and
shade. Neighbouring pages should share lighting samples. Keep the taper
at the outer boundary of the connected area.
