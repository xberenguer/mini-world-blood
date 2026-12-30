# Industrial roofs and facades in San Pedro Bay

Compare the [lighter and darker roof bays on Terminal Island](https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,-2230000,-35242000,3900)
with the [long sheds in northern Long Beach](https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,1945000,-30695000,3900).
At [night on Terminal Island](https://xberenguer.github.io/mini-world-blood/la/#view=1798514508000,-2317000,-35253000,12000)
look for narrow strips of high windows and individual lit loading doors.

## What is measured

The [county building release](../../docs/la/BASINBUILDINGS.md) supplies
the footprints, courtyards and heights. All **1,749 distinct county
records** in the two study areas have a positive recorded height.
A single record can span several roof bays. Newer structures can be
missing from the survey.

| Study area | LAH1 records | Nonzero heights | Existing regional roof color | Independent OSM candidates | Candidate area covered by county polygons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Los Angeles | 935 | 935 | 295 | 1,041 | 578,831 of 646,149 m² |
| Long Beach | 815 | 815 | 238 | 715 | 473,869 of 500,592 m² |

The two study masks overlap at one county centroid, counted once in
the renderer. Both use City Hall offsets from the common EPSG 32611
origin. The classifier checks the [repair layer](../../docs/la/NORTHBUILDINGS.md)
for additional port records. No repair centroid fell inside either mask.

* The [Los Angeles County survey and credits](../../docs/la/BUILDINGS.md#dated-sources-and-permission)
  cover the 2020 release, which includes older captures. The existing
  ring includes the regional 3DEP height checks. This pass changes no
  measured height or footprint.
* Los Angeles uses way 703209962 from the [dated harbor survey](harbor.osmql).
  The [separate building query](harbor_buildings.osmql) uses the same
  December 30, 2026, 02:14:05 UTC snapshot. Map data ©
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
  The OSM-derived selection is available under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
* Long Beach uses the City of Long Beach
  [zoning layer](https://www.arcgis.com/home/item.html?id=429114cf9e314736b41703c117a4614e),
  symbol IP, record 638, edited December 4, 2026 UTC. This is a working
  area for visual comparison. Consult the [city terms](https://maps.longbeach.gov/pages/termsofuse).
  Neither mask establishes legal jurisdiction.
* Eight local 1 m RGB samples from the USDA FPAC
  [2024 NAIP service](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  cover all selected footprints. They use the same locked raster IDs as
  the [container yard measurements](PORTYARDS.md). Input photography
  stays outside the repository.

The independent audit accepts valid, closed OSM building polygons above
5 m². It compares each one with the union of nearby county polygons.
The denominator sums individual candidate areas, so a relation and its
member can both contribute. In Los Angeles 283 candidates had less than
25% overlap, including 24 above 500 m². Long Beach had 75 and 4
respectively. The building tag can also capture a docked vessel.
In the 2024 sample, one apparent 6,751 m² gap lies on the hull moored
along the San Pedro waterfront. Two large white roofs around local
east 1,331 m, north −30,545 m in Long Beach warrant a follow-up
outline and height check. The renderer does not fill gaps speculatively.

## How it looks up a finish

[The preparation tool](harbor_buildings.py) erodes each footprint by
1.25 m plus one tenth of its height, capped at 5 m. It rejects deep
shadow and strong color outliers, requires twelve good samples and
at least 75% support. **1,257 roofs** passed that check. The others
retain their regional or fallback color. For large roofs the tool
groups samples in 4 m squares along the longest straight wall.
A different material needs at least 11 samples per square, a mean
brightness difference greater than 23 from the roof median and a
solid rectangle at least 12 m wide and 240 m² in area. The result is
69 coarse light or dark sections on 38 roofs. Their appearance alone
cannot identify a roof material or prove the presence of solar panels.

The [compiled table](../../src/harborfinishes.blood) occupies 14,544
bytes of numeric entries. There is no new map download. The
[shared Blood pass](../../src/harborarchitecture.blood) checks the
ring edition CRC, record offset and height before applying a finish.
An absent ring or unknown record falls back to the previous path.
Changes to the ring require regeneration and review of the table.

Shape rules identify 251 broad industrial plans, 109 long plans,
304 round caps and 1,085 smaller, taller or irregular plans. These
are appearance classes. They do not establish building use. Sheet
joints, weathering, ribbing, loading doors, high windows and their
occupancy are modeled. Entrance light stays inside the individual
door. Exposure and directional relief follow the shared sun and
clouds. The old office windows remain on ordinary plans. The
geometry pass still draws every silhouette, courtyard and foreground
depth sample. Only the roof finish evaluation is shared within each
2 × 2 group of working samples, smaller than one printed 5 × 7 cell.
Details fade with projected span and zoom. The building survey
remains static during historical weather replay.

## Reproduce offline

Use the [LA preparation environment](../../docs/la/BUILDINGS.md#reproduction)
with NumPy, Shapely, PyProj and Pillow. Put the registered ring and
repair files in the map directory. Keep the observations in a separate
scratch directory. The two Overpass requests are only needed to
prepare the masks and cross-check coverage. The viewer needs neither
request. The optional fetch flag retrieves the city boundary and USDA
windows. Omit it after the first run. Changed digests require review.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_harbor_buildings tools.terrain.test_la_basin
curl --fail --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$scratch/harbor.json"
curl --fail --data-urlencode data@tools/terrain/harbor_buildings.osmql \
  https://overpass-api.de/api/interpreter -o "$scratch/buildings.json"
python3 -B tools/terrain/harbor_buildings.py "$maps" "$scratch" --fetch --audit
python3 -B tools/terrain/harbor_buildings.py "$maps" "$scratch" --write "$scratch/harborfinishes.blood"
cmp src/harborfinishes.blood "$scratch/harborfinishes.blood"
blood test --release --guard -k 'Harbor architecture' -k 'LA basin' -k 'LA terrain shade' \
  -k 'LA roof occlusion' -k 'LA blocks' -k 'LA suites' -k 'LA crown lighting' -k 'LA civic'
```

## Matched checks on December 30, 2026 UTC

The macOS release comparison against `55883f06` kept personal plates
off. Both builds passed printable ASCII checks on 50 fixed cameras.
Try these examples by day, at dusk, at night and in archived weather.

```sh
./projector --la-view 1798480800000 -2230000 -35242000 3900
./projector --la-view 1798504370000 2450000 -34204000 6000
./projector --la-view 1798514508000 -2317000 -35253000 12000
./projector --la-weather 1707170160000 -2230000 -35242000 3900
./projector --la-weather 1707774960000 -2230000 -35242000 3900
```

The two weather checks use the [regional replay](../../docs/la/WEATHERPLAYBACK.md).
The TOA observation site 10.4 km away reported rain and overcast in
the first replay and dry, clear conditions one week later. Both
versions passed at both dates.

For each time, the 15 comparison views use offsets in metres of
(−2,317, −35,253), (2,450, −34,204) and (1,905, −30,742) at
0.42×, 1×, 6×, 12× and 48×. The central 780 × 455 final pixels
start at (890, 606). The adjacent sample starts at (1,670, 606).
Values are mean full-cell luma, luma standard deviation and fraction
of pixels with any channel ≥250. Luma uses integer RGB weights
54, 183 and 19 divided by 256. High-channel pixels include the
bright ink of ordinary light roofs.

| Time | Centre luma | Centre contrast | Centre bright fraction | Adjacent luma | Adjacent contrast | Adjacent bright fraction |
| --- | --- | --- | --- | --- | --- | --- |
| Day | 139.14 → 140.89 | 49.11 → 48.95 | 14.13 → 14.45% | 130.73 → 133.91 | 47.11 → 47.11 | 10.59 → 11.40% |
| Dusk | 91.64 → 90.70 | 38.56 → 37.35 | 0.02 → 0.23% | 83.13 → 83.66 | 36.18 → 35.68 | 0.05 → 0.21% |
| Night | 38.47 → 35.19 | 23.07 → 16.31 | 0.46 → 0.04% | 36.83 → 33.13 | 24.87 → 18.10 | 0.83 → 0.08% |

The largest central night change was 55.22 → 42.36 at Terminal
Island at 12×. The previous multi-storey grid of lit rooms now reads
as a continuous industrial wall with a few lit bays. The three control
frames at City Hall, Belmont and the distant 0.125× basin matched
byte for byte. The other two fixed checks cover the western and
southern Los Angeles waterfront.

The isolated ring pass alternated both paths in one process on the
same three cameras and sky levels with eight paired repetitions per
condition. Median incremental cost was 0.46 ms at 1×, 0.46 ms at
6×, 0.40 ms at 12× and 1.92 ms at 48×. A separate complete renderer
sweep panned, zoomed from 0.145× to 48×, reversed and held at 1×.
The median moving time changed from 58.8 to 62.4 ms at Terminal
Island and 71.2 to 62.7 ms in Long Beach. Stationary medians were
1.76 → 1.74 ms and 2.23 → 1.86 ms. These are renderer times on a
shared machine, with noticeable run-to-run noise. Full redraws
remain above the 16.7 ms target. Display presentation and other
platforms require separate checks.
