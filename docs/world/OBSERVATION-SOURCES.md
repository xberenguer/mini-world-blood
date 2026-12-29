# Earth and regional weather

This edition supplies numeric data for the [Mini World Blood](https://github.com/xberenguer/mini-world-blood)
viewers. Use the matching scene at the specified UTC time. All positions
and times belong to the simulated world. The files contain no device
location, private art, tracking IDs, personal preferences or saved games.
Conditions between observations, wet surfaces, shadows, snow boundaries,
spray and apparent water motion are rendered estimates. These data are
unsuitable for travel, weather warnings or flood assessment.

## Observation times

* `regional-replay.csv` contains 6,297 routine and special reports at 32
  public Southern California and Nevada stations. The
  [Iowa Environmental Mesonet at Iowa State University](https://mesonet.agron.iastate.edu/request/download.phtml)
  supplies this ASOS/AWOS and METAR archive under its
  [data policy](https://mesonet.agron.iastate.edu/disclaimer.php).
  The 15 windows cover Jan 1, 2022, Aug 26 and 28 and Sep 2, 7 and 9, 2023,
  Jan 30 and parts of Feb 3–6, 9 and 10–13, 2024, plus Mar 12, 16 and 20,
  2026. Times are UTC. Each interval excludes its end minute. The scene
  ignores reports more than 90 minutes old and never fills the gaps from
  another date.
  [Exact requests and input checksums](https://github.com/xberenguer/mini-world-blood/blob/main/tools/weather/regional_reports.py)
  allow a repeat build. A report can describe the prior hour's
  precipitation even if no rain is falling now.
* `regional-skies.bin` concatenates 46 MWX1 observations in increasing time
  order. NOAA [Multiple Radar Multiple Sensor](https://registry.opendata.aws/noaa-mrms-pds/)
  precipitation estimates and composite radar reflectivity are independent
  of [GOES-West](https://registry.opendata.aws/noaa-goes/) satellite cloud
  mask, daytime optical depth and cloud-top height. The renderer samples a
  1 km UTM 11N grid, checks individual measurement times and ignores poor
  or missing retrievals. The recorded snapshots use measurement time.
  A product may have reached the archive later. The live feed also checks
  the publication time. Every source key, length, publication time and
  digest is in the [NOAA inventory](https://github.com/xberenguer/mini-world-blood/blob/main/tools/weather/mojave_events.txt).
* `earth-ecl.bin` uses [NOAA Global Forecast System](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
  estimated total cloud fraction. `earth-ecm.bin` contains a separate
  GOES-18 satellite overlay above the American West. Both files contain
  the Feb 5 and Feb 12, 2024 comparisons at 21:56 UTC. Satellite scan
  times and model valid hours can differ from the requested instant.
  This product incorporates modified NOAA data. NOAA has not endorsed it.
* `sepulveda.bin` uses approved quarter-hourly streamflow and gauge
  heights from [USGS 11092450](https://waterdata.usgs.gov/monitoring-location/USGS-11092450/).
  The gauge represents the Los Angeles River below Sepulveda Dam. Water
  shape and color are illustrative. A gauge height cannot establish water
  depth at another location.
* `i15-snow.bin` combines [NOHRSC SNODAS snow depth, 2004](https://doi.org/10.7265/N5TB14TC),
  [U.S. National Ice Center IMS snow cover, 2008](https://doi.org/10.7265/N52R3PMC)
  and categorical evidence from two Sentinel-2 passes near Mountain Pass
  and Halloran Summit. Contains modified Copernicus Sentinel data 2024.
  The estimates apply only during the replay window. Paved roads retain
  their usual appearance. See [I-15 snow](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/I15SNOW.md)
  for the observed footprint, NSIDC dataset versions and access dates. The
  survey boundary uses the I-15 route from © OpenStreetMap contributors
  under ODbL 1.0, linked below.

## Geography

* `earth.bin` is a quantized globe. Monthly surface color comes from
  [NASA Earth Observatory, Blue Marble Next Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/)
  (2004). Settlement brightness is estimated from
  [NASA Earth Observatory, Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)
  (2016). Land and seafloor heights aggregate
  [GMT Earth Relief](https://www.generic-mapping-tools.org/remote-datasets/earth-relief.html),
  SRTM15+ V2.7, [Tozer et al. (2019)](https://doi.org/10.1029/2019EA000658).
  No current city lighting or new terrain is implied by a weather update.
* `la-sepulveda-ground.bin` covers both banks. Service ways and paths
  are derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  made available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  The numeric derivative, [query, processing details and source links](https://github.com/xberenguer/mini-world-blood/blob/main/docs/la/SEPULVEDAGROUND.md)
  accompany this release. Additional inputs come from the City of Los
  Angeles sidewalk and lamp inventories, County of Los Angeles, LARIAC,
  Dudek (land cover and canopy), and USGS 3DEP B23. See
  [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use).
  Generic parked silhouettes and evening lighting are simulated.

The database sources retain their respective terms and attribution
requirements. None of these agencies sponsors the simulation. For
limitations and build instructions see the [world guide](https://github.com/xberenguer/mini-world-blood/blob/main/docs/world/README.md).
