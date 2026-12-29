# Los Angeles survey credits

Keep these credits with the fifteen public numeric layers in this edition. This
is an independent simulation. Source organizations do not endorse it.
For the data definitions and reproduction steps, see the
[Los Angeles guide](https://github.com/xberenguer/mini-world-blood/tree/la-neighborhoods-20261229/docs/la).

## Roads and streetlights

The three district road files contain a derived database © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright) distributed under
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Changes
include clipping, simplification, lane and surface classification and
transformation to local UTM offsets. The database is available in full
in [la-survey.zip](https://github.com/xberenguer/mini-world-blood/releases/download/la-neighborhoods-20261229/la-survey.zip).
Road and Echo Park outlines and selected building material tags use
OpenStreetMap. Lamp positions and
families come from the [City of Los Angeles Bureau of Street Lighting](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0).
Simulated US 101 and regional freeway traffic use [Caltrans Traffic Census](https://dot.ca.gov/programs/traffic-operations/census) reference counts. The regional routes use 2024 annual average daily and peak-hour volumes. The vehicles, routes between counting points, lights and time profiles are modelled.

The separate regional road file uses the [U.S. Census Bureau 2026
TIGER/Line All Roads](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/)
and the [California Department of Transportation (Caltrans), Public Road
Functional Classification](https://publish.data.ca.gov/dataset/public-road-functional-classification),
July 3, 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Geometry is selected, reprojected and simplified. Corridor matches and
display priorities are added.

## Buildings and ground

* County of Los Angeles, LARIAC, Pictometry and EagleView,
  [Countywide Building Outlines](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a),
  2020. [Los Angeles County Enterprise GIS terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use).
  For informational purposes. The County supplies the data without warranty.
* U.S. Geological Survey [3D Elevation Program](https://www.usgs.gov/3d-elevation-program),
  CA_LosAngeles_1_B23, 2023–24. Classified surfaces and adjusted building
  elevations use these height measurements.
* USDA Farm Production and Conservation Business Center, Geospatial
  Enterprise Operations, [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery),
  California, May 6, 2024 for the detailed districts, May through September
  2024 for the regional ground. Public domain. Ground samples are two-metre
  classifications. A per-tier estimate supplies a roof color and confidence
  where interior samples agree. Outside the central districts, a separate
  estimate uses interior samples from the 32 m grid on large roofs. The original photography is excluded.

## Regional background

* [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/). Produced using
  Copernicus WorldDEM-30 and WorldDEM-90 © DLR e.V. 2010–2014 and © Airbus Defence and Space
  GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA.
  All rights reserved. Contains modified Copernicus data.
* [ESA WorldCover, Zanaga et al. 2022](https://doi.org/10.5281/zenodo.7254221).
  © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data
  (2021) processed by ESA WorldCover consortium.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* [NASA MOD13Q1, Didan 2021](https://doi.org/10.5067/MODIS/MOD13Q1.061)
  supplies seasonal measurements. The regional survey aggregates the
  observations to 200 m.
* Modified 2025 [VIIRS monthly measurements](https://eogdata.mines.edu/products/vnl/)
  from the Earth Observation Group, Colorado School of Mines.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
