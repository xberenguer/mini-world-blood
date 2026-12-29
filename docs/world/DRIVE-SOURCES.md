# Las Vegas to Los Angeles survey credits

Keep the [terrain notices](REGIONAL-TERRAIN.md) with this survey.

[Drive guide and build instructions](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/DRIVE.md) · [Public source inventory](https://github.com/xberenguer/mini-world-blood/tree/main/tools/terrain)

The release contains eight derived numerical layers. The car, weathering,
road markings, lighting, traffic and stops are simulated in Blood. Distances
refer to the surveyed route. These data do not report current road conditions.

## Roads

* [Route](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/I15ROUTE.md) and [overpasses](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/I15PROFILE.md). © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The derived routing database is available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
* U.S. Census Bureau, [TIGER/Line All Roads, 2026](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html), Clark, San Bernardino and Los Angeles counties. Roads are split at tile edges and simplified to decimetre coordinates. The route follows the passenger branches through the Mountain Pass inspection station.
* FHWA [National Bridge Inventory](https://www.fhwa.dot.gov/bridge/nbi/ascii.cfm) for bridge checks. Lane transitions and the height of the overhead crossings are approximations.

## Land, terrain and seasons

* USDA Farm Production and Conservation Business Center, Geospatial Enterprise Operations, [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery), 2024. Forty-five 16 km windows supply material classes on an 8 m grid. The archive excludes photography.
* [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/), resampled on a 32 m grid. Produced using Copernicus WorldDEM-30 and WorldDEM-90 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA. All rights reserved. Contains modified Copernicus data.
* [ESA WorldCover, Zanaga et al. 2022](https://doi.org/10.5281/zenodo.7254221). © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cover classes are combined with measurements of ground materials.
* [Mojave regional measurements](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/MOJAVEPACK.md) provide four seasonal and night records per tile. Sources include [NASA MOD13Q1, Didan 2021](https://doi.org/10.5067/MODIS/MOD13Q1.061), 2020–25, and modified 2025 [VIIRS monthly data](https://eogdata.mines.edu/products/vnl/) from the Earth Observation Group, Colorado School of Mines, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Buildings

* For the separately identifiable northern outlines, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Overture Maps Foundation](https://docs.overturemaps.org/attribution/), 2026-12-16.0, and [Microsoft ML Buildings](https://github.com/microsoft/GlobalMLBuildingFootprints). This derived database is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
* San Bernardino County, [2D Building Footprints, 2021](https://www.arcgis.com/home/item.html?id=195a5bcffd164274bb84575d87305d8f). The County notes possible use of AI and provides no accuracy or completeness warranty. County of Los Angeles, LARIAC, Pictometry and EagleView, 2020 Countywide Building Outlines, including earlier capture years.
* U.S. Geological Survey, [3D Elevation Program](https://www.usgs.gov/3d-elevation-program), for building heights and canopy dimensions. See the [building derivation, credits and limitations](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/TRIPBUILDINGS.md) for coverage by district and record type.

## Local relief, plants, water and traffic

* U.S. Geological Survey [3D Elevation Program](https://www.usgs.gov/3d-elevation-program). The [8 m surface](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/TRIPRELIEF.md) uses a bare-earth mosaic sampled from individual projects. Local displacements and shade are rendered in Blood.
* USDA [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery). [Verge data](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/TRIPPLANTS.md) encode measured vegetation support, ground material and surface contrast. Plant shapes, sizes, color and seasonal change are modeled.
* The [northbound track](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/I15RETURN.md) and [Cajon Wash survey](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/CAJONWASH.md) include derived road and water geometry. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). U.S. Census Bureau, FHWA and Bureau of Transportation Statistics for street and bridge checks.
* [USGS 11063510](https://waterdata.usgs.gov/monitoring-location/USGS-11063510/) supplies 385 approved quarter-hour records. Flood report from the National Weather Service via the Iowa Environmental Mesonet. Times and crossings are documented in the wash guide. Colored water, channel width and response at the fords are estimates. The report does not establish an interstate closure.
* [Traffic sources](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/OPPOSING.md) include federal traffic monitoring data, Nevada DOT and Caltrans. Vehicles, waits and the timing of trains are simulated. No device, account, license plate or person is tracked.

No endorsement is implied. Source geometry, imagery and physical features
can refer to different survey years. Equipment, signal phases and vehicle
movements are illustrative.
