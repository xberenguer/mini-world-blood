# Rebuilding the 200 m Mojave survey

[The offline packer](../../tools/pack_mojave.py) converts prepared numerical
grids into the MJV1 file used by the [regional viewer](../../web/mojave/).
No network access, artwork or credentials are needed. The repository
contains the [input manifest](../../tools/mojave_inputs.txt) and synthetic
tests. Supply the arrays separately. Acquiring and reprojecting the
original satellite products is a separate step.

The optional [50 m relief supplement](MOJAVERELIEF.md) uses the same
survey to resolve finer slopes across the full region in MJR2.
[Middle distances](MOJAVEMIDDLE.md) use the same measured inputs.
Include
the [data notices and licences](MOJAVE-NOTICE.md) when sharing either
survey or its viewer.

From the repository root, with Python and NumPy available, run

```sh
python3 tools/test_pack_mojave.py
python3 tools/pack_mojave.py INPUT OUTPUT
```

Use a new output filename such as `mojave.bin` in an existing directory
that supports hard links. The packer streams 64 rows at a time, checks
all records and the final digest, then creates the file without replacing
anything. It needs roughly 140 file descriptors. Keep the grids and the
output outside Git.

The December 28, 2026 check with Python 3.12 and NumPy 2.3.5 matched
**73,728,068 bytes** from the original survey, including the CRC32C.
The SHA-256 is `ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a`.

## Input contract

All grids use WGS 84 / UTM zone 11N (EPSG:32611). Shape is 1,600 rows
by 1,920 columns. Cell (x, y) has centre (320100 + 200x, 4031900 − 200y)
metres. Write C-order, little-endian NPY 1.0 arrays. NPZ archives may be
stored or deflated. Each digest covers the named array's raw data bytes,
excluding NPY headers and ZIP metadata. For each granule the two hashes
cover `values` and `snow`, in that order.

| Relative input | Arrays and units |
| --- | --- |
| `ground.npz` | `height` int16, −400…5,000 m. `cover` uint8 with a final axis of 11 class counts summing to 25 per cell. |
| `radiance.npy` | Finite nonnegative float32, nW/cm²/sr. |
| `green/YYYY-MM-DD.npz` | `id` scalar Unicode U41, exact MOD13Q1 granule ID. `values` int16 NDVI × 10,000 in −2,000…10,000 or −3,000 missing. `snow` uint8 vector of 384,000 bytes, flattened row order and high bit first. Each flag requires a missing NDVI. |
| `green/red-YYYY-MM-DD.npy` | Six int16 red reflectance grids × 10,000 in 0…10,000 or −3,000 missing. Mask out cells without accepted NDVI for that date. |

The manifest fixes each start date and processing revision. Use day
`DDD` of year `YYYY` in `AYYYYDDD` for the filename. Grids for other
dates, including the 2026 comparison observations, are ignored. A new
source revision requires a separate review of the inputs and output.

## Source measurements and limits

* **Surface and cover.** Interpolate [Copernicus GLO-90](https://registry.opendata.aws/copernicus-dem/)
  bilinearly at nine evenly spaced subcell centres (3 × 3), average and
  round to metres. Count [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221)
  classes at 5 × 5 subcell centres from the containing 10 m pixels, in
  code order 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100. The original
  preparation treated 1,117 missing offshore subsamples as water after
  checking zero elevation and an eight-sample water rim. MJV1 retains
  the two leading classes, resolving ties in code order.
* **Night.** The five [EOG VIIRS](https://eogdata.mines.edu/products/vnl/)
  [monthly radiance grids](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer)
  cover January, June, August, October and December 2025. Use raw values
  on a 1,044 × 708 grid from 119.05° W to 114.70° W, 33.50° N to 36.45° N.
  Take the pixelwise median, clamp negative values to zero and interpolate
  bilinearly at cell centres. Cloud-free observation counts
  were unavailable to the packer. Treat the result as relative brightness.
* **Vegetation.** Sample [Terra MOD13Q1.061](https://doi.org/10.5067/MODIS/MOD13Q1.061)
  tile h08v05 at cell centres. Keep [reliability class 0](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1/)
  for NDVI and class 2 for snow or ice. There are 23, 23, 23, 22, 21 and
  15 composites respectively for 2020–25. Eight consecutive starts are
  absent from July 12 through November 1, 2025. The nominal 250 m source
  limits spatial detail.
* **Seasonal cycle.** Select 16-day composite midpoints within 24 days
  of each monthly 15th, clipping the final composite at year end. Take
  the median within each start year, then across at least three years.
  Fill gaps around the annual cycle and record the number of supported
  months. The [Blood reader](../../src/valleyseason.blood) blends anchors
  at Pacific noon. The six summer red bands use their median with at
  least three valid values. Code zero means missing.
* **Snow signal.** Require at least two detections. Divide by all selected
  composites, including unknowns, fade from 1,200 to 1,700 m and quantize
  to 16 levels. Sparse observations can suppress the signal. Zero cannot
  establish clear ground. This describes typical detections only and
  gives no current snow depth or travel conditions.

## Reading back the bytes

After the 64-byte header, tiles run west to east, then north to south.
The same ordering holds within each 64 × 64 tile. Each 24-byte record
starts with a little-endian uint16 elevation offset by 512 m, followed
by the two class indices (primary low nibble), primary share of their
combined count scaled to 255, and `round(28 × log1p(radiance))` capped at
255. Byte 5 combines supported month count (low) and red code (high,
0.04 units). Bytes 6–17 hold January through December NDVI in steps of
0.005 from −0.2. Bytes 18–23 hold paired snow codes, earlier month low.
The final four bytes hold the little-endian CRC32C over header and records.
