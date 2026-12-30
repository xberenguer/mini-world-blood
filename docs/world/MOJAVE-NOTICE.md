# Mojave survey data notices

Keep this notice with the survey files. It applies to the following
numerical products and their displays.

* [`mojave-material.bin` (MJM1)](MOJAVEMATERIAL.md) combines modified
  ESA WorldCover 2021 v200 land cover with the [ESA WorldCover Sentinel-2
  annual composites](https://registry.opendata.aws/esa-worldcover-vito-composites/),
  accessed December 30, 2026. The 2021 median RGBNIR measurements are
  resampled, converted to relative brightness, vegetation and soil colour
  indices, and quantized. MJR2 slopes limit the brightness correction.
  The elevation notices below also apply.
  © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
  data (2021) processed by ESA WorldCover consortium.
  [Zanaga et al., 2022](https://doi.org/10.5281/zenodo.7254221).
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* `mojave-relief.bin` (MJR2) uses the same two elevation sources as
  MJR1. It samples 21 GLO-30 sheets, including 12 additional sheets,
  across the full 384 × 320 km rectangle. Differences are recorded at
  50 m spacing against the MJV1 surface. It replaces MJR1 for this view.
* `mojave-network.bin` (MJN1) contains projected and simplified road
  centerlines and junctions derived from the three U.S. Census Bureau
  2026 TIGER/Line All Roads files below. These geographic traces do
  not include direction of travel, legal access or turn restrictions.
* `mojave-relief.bin` (MJR1) stores 50 m elevation differences between
  [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) and the GLO-90-derived
  surface in MJV1. The selection and taper follow a route derived from
  U.S. Census Bureau [2026 TIGER/Line All Roads](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
  in Clark, San Bernardino and Los Angeles counties.
* `mojave.bin` (MJV1) uses averaged GLO-90 elevations on a 200 m grid
  together with the land cover, vegetation, snow and light data below.

## Modified elevation data

The [official Copernicus DEM licences](https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf)
cover GLO-90 on pages 19–21 and GLO-30 on pages 22–24. Articles 3–6
grant rights to adapt, combine and distribute the data worldwide and set
the conditions for their use. These data retain their own terms.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.

> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM-30.

> produced using Copernicus WorldDEM™-90 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.

> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM™-90.

No endorsement is implied. Anyone redistributing or publicly displaying
these data, including modified versions, must comply with Article 6 of
the applicable licence. Keep the relevant notices and require downstream
distributors to observe the same obligations.

## Other data in the 200 m survey

* [ESA WorldCover 2021 v200, Zanaga et al. 2022](https://doi.org/10.5281/zenodo.7254221).
  The survey aggregates the 10 m land cover classifications.
  © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
  data (2021) processed by ESA WorldCover consortium.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* [NASA Terra MOD13Q1.061, Didan 2021](https://doi.org/10.5067/MODIS/MOD13Q1.061).
  Seasonal colour and snow indicators use 2020–25 composite observations.
* This product was made utilizing VIIRS Nighttime Lights data produced by
  the Earth Observation Group, Payne Institute for Public Policy,
  Colorado School of Mines.
  This survey combines and resamples five [monthly radiance
  grids](https://eogdata.mines.edu/products/vnl/) from 2025.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  See [EOG data credits](https://eogdata.mines.edu/files/EOG_products_CC_License.pdf)
  and [Elvidge et al. 2021](https://doi.org/10.3390/rs13050922).
