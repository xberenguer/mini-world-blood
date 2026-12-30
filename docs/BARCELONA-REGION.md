# Barcelona between city and Earth

<a href="BARCELONA-METRO.md#bcn-range"><img src="gallery/bcn-range.webp" alt="Wooded hills northwest of central Barcelona at the edge of the city"></a>

BCR1 covers a 131.072 km square around Plaça de Catalunya. Each 128 m
site combines elevation, terrain, two slopes, outdoor light and transport
coverage. It contains no pictures or game models. The survey keeps the
[city grid](BARCELONA-COAST.md) aligned with Montseny, Montserrat, the
coastal plain and the Mediterranean.

## Rebuild

Use Python 3.10 or newer with NumPy and Pillow. Follow the city build to
prepare the numeric Volta files, including `hz-map.json`, in `DIR/public/data`.
The city also needs its classified ICGC cover file next to the data folder.
Keep all inputs and the output outside the checkout.

```sh
# Only if the city cover has not already been fetched
python3 tools/bcn_terrain.py --fetch-cover DIR/terrain/icgc-2024.png
python3 tools/bcn_region.py DIR/public/data DIR/terrain/region DIR/barcelona-region.bin --fetch
BCN_DATA=DIR/public/data BCN_REGION_CACHE=DIR/terrain/region python3 tools/test_bcn_region.py -v
```

The regional cache is about 64 MiB. Omit `--fetch` for an offline rebuild.
The packer checks the measured values and refuses to overwrite an existing
output. The expected 6,303,814-byte file has CRC32C `6711dc24` and SHA-256
`1c8ddd95b46cf96662a85039241dad17c98a3c5d2cb9636e47981ad6ad86ee4a`.

## Registration and checks

* The 64-byte little-endian header precedes 1,025 southward rows of 1,025
  eastward records. E −65,536 m and N +65,536 m mark the first site.
  Plaça de Catalunya is at row 512, column 512, at 41.387° N, 2.170° E.
* Each six-byte record holds unsigned 16-bit elevation in eighths of a metre,
  the city material code, two four-bit cues and signed east and north slopes
  multiplied by 96. Water carries neither slope nor light nor road support.
* The high nibble stores `clamp(round(3 ln(1 + R) − 1.5), 0, 15)` for
  nonnegative measured radiance R in nW cm⁻² sr⁻¹. The low nibble stores
  transport support from 0 through 15. It uses ICGC road and rail coverage,
  with additional centreline length inside the urban survey. That contribution
  fades over its outer 1.5 km. These cues describe a footprint. They cannot
  locate individual lamps, traffic or lanes.
* All 17,097 coincident local material samples agree. The city height blends
  into the surface model over the outer 1,536 m. Inside that band the finest
  city elevations round to within 6.25 cm of the original grid. The two
  Copernicus sheets join before interpolation. The mean height difference
  across 2° E is 8.55 m, compared with 8.49 m over the adjacent intervals.
* The 2026-12-30 checks found 297,983 sites with positive night cues and
  54,675 with transport cues. The high point near Montseny is 1,685.125 m
  at this sampling scale. All eight regional tests passed, including the
  two ICGC joins, sea clipping, the terrain join and the signed road deltas.

## Measurements and credits

* Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The
  [Volta geographic export](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data)
  supplies the inner survey and 26,801 road and 632 rail polylines. The
  horizon's manually placed hills and estimated town geometry are excluded.
* The Institut Cartogràfic i Geològic de Catalunya provides the
  [2024 land-cover classes](https://www.icgc.cat/en/Geoinformation-and-Maps/Maps/Land-cover-map-Catalonia)
  under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Four [categorical service](https://www.icgc.cat/en/Geoinformation-and-Maps/Online-services-Geoservices/WMS-Land-cover)
  quadrants at 25.6 m provide 25 samples per site. The centre preserves
  shorelines and narrow features. Transparent values in this pinned window
  occur on the open sea and small coastal slivers. The southern edge of the
  measured land is above 41° N. Any new land beyond DEM coverage fails the build.
* This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/)
  data produced by the Earth Observation Group, Payne Institute for Public
  Policy, Colorado School of Mines. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  [Elvidge et al. 2017](https://doi.org/10.1080/01431161.2017.1342050).
  The [Esri raw service](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer)
  supplied Suomi NPP monthly composites for January through October and
  December 2025. November was unavailable. The median retains zeros without
  cloud-count weighting. Resampling a 15 arcsecond observation to 128 m does
  not improve its physical resolution.
* [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/), accessed
  2026-12-30, supplies surface heights including vegetation and structures
  from N41 E001 and N41 E002. The converter averages dry samples, blends the
  inner terrain, clamps negative coastal levels and computes local slopes.
  The product retains the [Copernicus DEM licence](https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf)
  on pages 22–24. Keep these notices with any redistribution.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.

> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM-30.
