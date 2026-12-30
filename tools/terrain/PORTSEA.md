# A shared water palette for Los Angeles

The west-facing coast, Cabrillo and San Pedro Bay use one north-aligned fit. Prepare it once per backdrop with `let sea=port_sea(l)`, then sample `port_sea_sample(sea,e,n)` in LA survey metres over known water. Apply foam, walls, wakes, lamps and vessels afterward. The color calculation neither defines the shoreline nor floods dry cells.

## Inputs, terms and dates

The [NOAA Office of Coast Survey, ENC Direct to GIS](https://www.fisheries.noaa.gov/inport/item/39973/full-list) metadata lists unrestricted data access and a non-navigational GIS use constraint. The [Harbor depth-area layer](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/227) provides the first choice. The [Approach depth-area layer](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/232) fills unsupported water probes. The services update weekly. Keep the original files outside Git. Source attribution is to NOAA Office of Coast Survey. NOAA has not certified or endorsed these colors. **For visualization only. Never use this simulation for navigation.** The separate [electronic chart agreement](https://www.charts.noaa.gov/ENCs/Agreement.shtml?US5LGBCD=) governs the original chart products. The renderer contains no electronic chart, chart image or downloadable soundings.

- Retrieved 2026-12-30 UTC. The Harbor extraction returned 819 features from 16 cells. Approach returned 273 from 12 cells. [NOAA's catalog](https://charts.noaa.gov/ENCs/ENCsIndv.shtml) on that date gave issue dates from 2025-12-02 through 2026-11-25. The two west-coast harbor cells US5CA59M and US5CA63M both showed 2026-09-15. The central harbor cell US5LGBCD showed 2026-09-28. The services did not supply an individual survey date in `SORDAT`. Issue and retrieval dates are not dates of bathymetric observation.
- Positions are WGS84 projected into UTM 11N, EPSG 32611. The lower and upper depth bands `DRVAL1` and `DRVAL2` are in metres. Local chart depths reference mean lower low water (MLLW). The US5LGBCD base-cell parameters were spot-checked for sounding datum 12 and depth units 1. [IHO S-65 Annex B](https://iho.int/uploads/user/pubs/standards/s-65/S-65%20Annex%20B_Ed%202.0.1_FINAL.pdf) documents the datum codes. [Los Angeles station 9410660](https://tidesandcurrents.noaa.gov/datums.html?id=9410660) lists the local tidal datums. Individual GIS `VERDAT` values were null. Neither [Harbor](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/224) nor [Approach](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/229) returned an overriding sounding-datum area for this window.
- In the [Approach named area](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/242) called Santa Monica Bay, the four dissolved parts cover about 851 km² in UTM 11N. Harbor bands with a positive upper bound cover about 782 km², or 91.8%. Adding Approach reaches about 848 km², or 99.7%. These are area comparisons of GIS bands. They do not imply complete depth measurements, accurate live water color or engine coverage of every inlet.

## How the fit works

The offline helper takes 64 probes around each 768 m anchor. It integrates an illustrative 13 m exponential color falloff across the reported depth *interval*, so a broad band never pretends to give an exact bottom depth. A deeper blue-green and a lighter, muted shallow-water tint vary with the shared LA sky. Sediment, plankton, turbidity and reflected clouds are not measured by this source. There is no live tide correction.

The result has 3,874 supported color weights on an 88 by 72 grid. Four bits per coefficient occupy 3,168 bytes. A zero coefficient denotes missing coverage. Blood interpolates supported neighbors at the geographic sample, fading to the open-water palette where the local fit runs out. Both sides of Palos Verdes and Cabrillo use identical coordinates. This small optical fit is deliberately unsuitable for depth recovery.

## Reproduce

Use a private scratch directory and Python with NumPy, pyproj and Shapely 2.1 or later. A weekly refresh may differ. Inspect cell issue dates, units, available datum overrides, sample coverage and fixed frames before passing `--write`.

```sh
work=$(mktemp -d)
for item in enc_harbour:227 enc_approach:232
do
  service=${item%:*}
  layer=${item#*:}
  curl -fsSG "https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/$service/MapServer/$layer/query" \
    --data-urlencode f=geojson --data-urlencode 'where=1=1' \
    --data-urlencode 'outFields=DRVAL1,DRVAL2,VERDAT,SORDAT,DSNM' \
    --data-urlencode 'geometry=-118.820,33.600,-118.100,34.080' \
    --data-urlencode geometryType=esriGeometryEnvelope \
    --data-urlencode spatialRel=esriSpatialRelIntersects \
    --data-urlencode inSR=4326 --data-urlencode outSR=4326 -o "$work/$service.json"
done
python3 tools/terrain/port_sea.py "$work/enc_harbour.json" "$work/enc_approach.json"
python3 -m unittest discover -s tools/terrain -p 'test_port_sea.py'
blood test --release --guard -k "Port traffic" -k "Cabrillo"
```

Inspect shoreline and deep-water contrasts at `--la-view 1798478546000 -706000 -34733000 185` and a closer Cabrillo frame at `--la-view 1798478546000 -4163000 -38256000 850`. Sweep across the overlap at both day and night. The tests sample Dume, Santa Monica, Venice, Dockweiler, Manhattan Beach, King Harbor, Redondo Canyon, Palos Verdes, Cabrillo and both ports. Next verify water-color changes against dated local optical or turbidity observations when coverage allows.
